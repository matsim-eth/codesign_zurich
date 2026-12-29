"""The run executor: one run folder, one Slurm job, one run record."""
from __future__ import annotations

import logging
import posixpath
import re
import shlex
import time
from collections.abc import Callable
from dataclasses import dataclass

import yaml

from zrt.builder.appliers import load_overrides, load_runner_options
from zrt.builder.builder import RunFolder
from zrt.data import PersonalSettings, RunFile, RunRecord, from_yaml_text, to_yaml_text
from zrt.hosts import Host

from .slurm import map_state, parse_sacct, render_job_script

log = logging.getLogger(__name__)

_JOB_ID = re.compile(r"\d+")
MAX_POLL_ERRORS = 10  # consecutive polling errors before a submitted run is recorded as failed


@dataclass
class JobHandle:
    run_id: str
    job_id: str
    folder: RunFolder


class ExecutorError(RuntimeError):
    """A job could not be submitted or read."""


class RunExecutor:
    def __init__(self, settings: PersonalSettings, host: Host, *, poll_seconds: float = 60.0,
                 sleep: Callable[[float], None] = time.sleep):
        self.settings = settings
        self.host = host
        self.poll_seconds = poll_seconds
        self.sleep = sleep

    def _read_run(self, folder: RunFolder) -> RunFile:
        return from_yaml_text(self.host.read_text(folder.run_file), RunFile)

    def _check_sources(self, run: RunFile, scenario_dir: str) -> None:
        """The jar's repository must be at the run's code version, and the model clone at its tag."""
        jar = self.host.expand(self.settings.jar_path)
        repo = posixpath.dirname(posixpath.dirname(posixpath.dirname(jar)))  # <repo>/switzerland/target/x.jar
        head = self.host.run(f"git -C {shlex.quote(repo)} rev-parse HEAD", check=False)
        found = head.stdout.strip()
        wanted = run.settings.code_version
        if head.returncode != 0 or not found or not (found.startswith(wanted) or wanted.startswith(found)):
            raise ExecutorError(
                f"the jar's repository {repo} is at '{found or head.stderr.strip() or 'unknown'}' but run "
                f"'{run.run_id}' has code_version '{wanted}'"
            )
        clone = posixpath.dirname(scenario_dir.rstrip("/"))
        tag = self.host.run(f"git -C {shlex.quote(clone)} describe --tags --exact-match", check=False)
        found_tag = tag.stdout.strip()
        if tag.returncode != 0 or found_tag != run.scenario.model_tag:
            raise ExecutorError(
                f"the model clone {clone} is at '{found_tag or tag.stderr.strip() or 'no tag'}' but run "
                f"'{run.run_id}' has model_tag '{run.scenario.model_tag}'"
            )

    def _clean(self, message: str) -> str:
        """Replace the expanded home and scratch folders of the host by $HOME and $SCRATCH."""
        pairs = []
        for var in ("$HOME", "$SCRATCH"):
            try:
                value = self.host.expand(var).rstrip("/")
            except Exception:  # a host that cannot expand: keep the message as it is
                continue
            if len(value) > 1:
                pairs.append((value, var))
        for value, var in sorted(pairs, key=lambda p: -len(p[0])):
            message = message.replace(value, var)
        return message

    def submit(self, folder: RunFolder) -> JobHandle:
        """Render the job script of the folder, write it, and submit it with sbatch."""
        self.settings.require("scenario_dir")
        run = self._read_run(folder)
        overrides = load_overrides(self.host.read_text(folder.overrides_file))
        options = []
        if self.host.exists(folder.runner_options_file):  # an older run folder has none
            options = load_runner_options(self.host.read_text(folder.runner_options_file))
        scenario_dir = self.host.expand(self.settings.scenario_dir)
        script = render_job_script(folder, run, overrides, self.settings, scenario_dir, options)
        self._check_sources(run, scenario_dir)
        self.host.write_text(folder.job_script, script)
        result = self.host.run(f"sbatch --parsable {shlex.quote(folder.job_script)}", login_shell=True, check=False)
        if result.returncode != 0:
            raise ExecutorError(f"sbatch failed for run '{folder.run_id}': {result.stderr.strip() or result.stdout.strip()}")
        job_id = result.stdout.strip().split(";")[0].strip()
        if not _JOB_ID.fullmatch(job_id):
            raise ExecutorError(f"sbatch gave no job id for run '{folder.run_id}': '{result.stdout.strip()}'")
        log.info("submitted run %s as job %s", folder.run_id, job_id)
        return JobHandle(run_id=folder.run_id, job_id=job_id, folder=folder)

    def _sacct(self, handle: JobHandle):
        # TZ=UTC: sacct prints the cluster's local time without an offset; with it, the times are UTC
        result = self.host.run(f"TZ=UTC sacct -j {handle.job_id} -X -n -P -o State,Start,End", login_shell=True,
                               check=False)
        if result.returncode != 0:
            raise ExecutorError(f"sacct failed for job {handle.job_id}: {result.stderr.strip()}")
        return parse_sacct(result.stdout)

    def state(self, handle: JobHandle) -> str:
        """The state of the job: pending, running, completed, failed or cancelled.

        A Slurm state that is not in the table counts as running, with a warning: the job is not lost.
        """
        raw = self._sacct(handle)[0]
        try:
            return map_state(raw)
        except ValueError:
            log.warning("job %s of run %s has the unknown Slurm state '%s'; treated as running",
                        handle.job_id, handle.run_id, raw)
            return "running"

    def finish(self, handle: JobHandle) -> RunRecord:
        """Write and return the run record of an ended job."""
        slurm_state, start, end = self._sacct(handle)
        status = map_state(slurm_state)
        if status in ("pending", "running"):
            raise ExecutorError(f"job {handle.job_id} of run '{handle.run_id}' has not ended (state {status})")
        folder = handle.folder
        run = self._read_run(folder)
        model_version = None
        if self.host.exists(folder.build_info_file):
            info = yaml.safe_load(self.host.read_text(folder.build_info_file)) or {}
            model_version = info.get("model_version")
        message = None
        if status == "failed":
            message = self._clean(self._error_tail(folder, handle.job_id) or f"Slurm state {slurm_state}")
        elif status == "cancelled":
            message = f"Slurm state {slurm_state}"
        record = RunRecord(
            run_id=handle.run_id, status=status, start_time=start, end_time=end,
            code_version=run.settings.code_version, model_version=model_version,
            outputs=folder.relative_outputs() if status == "completed" else None,
            message=message, slurm_job_id=handle.job_id,
        )
        self.host.write_text(folder.record_file, to_yaml_text(record))
        return record

    def _error_tail(self, folder: RunFolder, job_id: str, lines: int = 20) -> str:
        path = f"{folder.root}/slurm-{job_id}.err"
        if not self.host.exists(path):
            return ""
        text = self.host.read_text(path).strip()
        return "\n".join(text.splitlines()[-lines:])

    def failure_record(self, folder: RunFolder, message: str) -> RunRecord:
        """Write and return a failed record for a run that never reached the queue."""
        try:
            code_version = self._read_run(folder).settings.code_version
        except Exception:  # the run file itself may be the problem
            code_version = "unknown"
        record = RunRecord(run_id=folder.run_id, status="failed", code_version=code_version,
                           message=self._clean(message or "submission failed"))
        try:
            self.host.write_text(folder.record_file, to_yaml_text(record))
        except Exception as exc:  # the record is still returned
            log.warning("could not write the record of run %s: %s", folder.run_id, exc)
        return record

    def cancel_quietly(self, handle: JobHandle) -> None:
        """Best effort scancel of a job that is given up; a failure is only logged."""
        try:
            self.host.run(f"scancel {handle.job_id}", login_shell=True, check=False, timeout=60)
        except Exception as exc:
            log.warning("could not cancel job %s: %s", handle.job_id, exc)

    def wait(self, handle: JobHandle) -> RunRecord:
        """Poll the job until it ends, then write its record.

        An error while polling is retried at the next poll; after MAX_POLL_ERRORS in a row the run fails.
        """
        errors = 0
        while True:
            try:
                if self.state(handle) not in ("pending", "running"):
                    return self.finish(handle)
                errors = 0
            except Exception as exc:
                errors += 1
                log.warning("polling job %s of run %s failed (%d of %d): %s", handle.job_id, handle.run_id,
                            errors, MAX_POLL_ERRORS, exc)
                if errors >= MAX_POLL_ERRORS:
                    self.cancel_quietly(handle)
                    return self.failure_record(handle.folder, f"polling failed {errors} times: {exc}")
            self.sleep(self.poll_seconds)

    def run(self, folder: RunFolder) -> RunRecord:
        """Submit the folder's job and wait for its record."""
        return self.wait(self.submit(folder))
