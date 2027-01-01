"""The run executor: one run folder, one Slurm job, one run record."""
from __future__ import annotations

import logging
import os
import posixpath
import re
import shlex
import subprocess
import time
from collections.abc import Callable
from dataclasses import dataclass

import yaml

from zrt.builder.appliers import load_overrides, load_runner_options
from zrt.builder.builder import RunFolder
from zrt.data import PersonalSettings, RunFile, RunRecord, from_yaml_text, to_yaml_text
from zrt.hosts import HOST_ERRORS, Host, HostError

from .slurm import _job_name, map_state, parse_sacct, render_job_script

log = logging.getLogger(__name__)

_JOB_ID = re.compile(r"\d+")
# polling errors in a row before a submitted run is recorded as failed. An error of the host (its connection, Slurm or
# a file) can pass: 24 hours at one poll per minute, so that an outage does not cancel healthy runs. Any other error,
# such as a run file that is not valid, stays.
MAX_POLL_ERRORS = 1440
MAX_OTHER_ERRORS = 10
POLL_LOG_EVERY = 60  # of the errors in a row, the first and then every 60th are logged
# the tries of a submission, a build or a copy that fails with an error of the host or of Slurm, one at each poll (about
# 10 minutes): a short interruption passes within this time
MAX_TRIES = 10
_SBATCH_TIMEOUT = 300  # seconds
_SACCT_TIMEOUT = 120


@dataclass
class JobHandle:
    run_id: str
    job_id: str
    folder: RunFolder


class ExecutorError(RuntimeError):
    """A job could not be submitted or read."""


class _UnknownJob(ExecutorError):
    """sacct gave an empty answer, as it does for a short time after a submission."""


class _UnclearSubmission(ExecutorError):
    """sbatch ended with an error, without an answer or without a job id: its job may wait or run all the same."""


def _is_logged(count: int, exc: Exception) -> bool:
    """Whether the polling error number `count` in a row is logged."""
    return count % POLL_LOG_EVERY == 0 or (count == 1 and not isinstance(exc, _UnknownJob))


def _of_host(exc: Exception) -> bool:
    """Whether the error is one of the host or of Slurm, which can pass, and not one of a run itself."""
    return isinstance(exc, (*HOST_ERRORS, ExecutorError))


@dataclass
class PollErrors:
    """The polling errors in a row of one run. The errors of the host and the other errors count apart."""
    count: int = 0
    limit: int = 0      # with so many errors in a row, the run is given up

    def add(self, exc: Exception, max_poll_errors: int) -> None:
        limit = max_poll_errors if _of_host(exc) else min(max_poll_errors, MAX_OTHER_ERRORS)
        self.count = self.count + 1 if limit == self.limit else 1
        self.limit = limit


def _repository_of(jar: str) -> str:
    """The clone that holds the jar <repository>/switzerland/target/x.jar."""
    return posixpath.dirname(posixpath.dirname(posixpath.dirname(jar)))


def _hide_local_folders(message: str, settings: PersonalSettings) -> str:
    """The message with names for the personal folders of this computer.

    A message can hold a path with /, with \\ or with \\\\ (the quoted form of Windows), and the programs of Git Bash
    write /c for the drive C: all are found.
    """
    folders = {"<results_store_dir>": settings.results_store_dir or "", "<local_cache_dir>": settings.local_cache_dir,
               "~": os.path.expanduser("~")}
    for name, path in sorted(folders.items(), key=lambda p: -len(p[1])):  # the longest first
        parts = [re.escape(part) for part in re.split(r"[\\/]+", path.rstrip("\\/"))]
        if len(parts) > 1:
            if re.fullmatch(r"[A-Za-z]:", parts[0]):
                parts[0] = f"(?:{parts[0]}|/{parts[0][0]})"
            pattern = r"(?<![\w.$~>-])" + r"[\\/]+".join(parts) + r"(?![\w-])"
            message = re.sub(pattern, lambda _, n=name: n, message, flags=re.IGNORECASE if os.name == "nt" else 0)
    return message


def clean_message(message: str, host: Host | None, settings: PersonalSettings) -> str:
    """The message without personal paths.

    The root folder of the runs, the home and the scratch folder of the host become <runs_root>, $HOME and $SCRATCH.
    Then the other folders of the settings, when they lie elsewhere (for example in the storage of a group), become
    <scenario_dir>, <model clone> and <jar repository>. Last, the folders of this computer become <results_store_dir>,
    <local_cache_dir> and ~ (its home folder). Without a host, only these last folders are replaced.
    """
    if host is None:
        return _hide_local_folders(message, settings)

    def expand(path: str | None) -> str:
        try:
            return host.expand(path).rstrip("/") if path else ""
        except Exception:  # a host that cannot expand: keep the message as it is
            return ""

    scenario_dir = expand(settings.scenario_dir)
    first = {"<runs_root>": expand(settings.runs_root), "$HOME": expand("$HOME"), "$SCRATCH": expand("$SCRATCH")}
    then = {"<scenario_dir>": scenario_dir, "<model clone>": posixpath.dirname(scenario_dir),
            "<jar repository>": _repository_of(expand(settings.jar_path))}
    for names in (first, then):
        for name, path in sorted(names.items(), key=lambda p: -len(p[1])):  # the longest first
            if len(path) > 1:
                message = message.replace(path, name)
    return _hide_local_folders(message, settings)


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
        repo = _repository_of(self.host.expand(self.settings.jar_path))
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

    def _build_info(self, folder: RunFolder) -> dict:
        """What the builder wrote about the folder; an older folder has no such file."""
        if not self.host.exists(folder.build_info_file):
            return {}
        return yaml.safe_load(self.host.read_text(folder.build_info_file)) or {}

    def find_job(self, folder: RunFolder) -> JobHandle | None:
        """The job of the present build of the folder that waits or runs, or None.

        Every other job of the folder that waits or runs is cancelled (`_job_in_queue`).
        """
        return self._job_in_queue(folder, self._build_info(folder).get("built_at"))

    def _job_in_queue(self, folder: RunFolder, built_at: str | None) -> JobHandle | None:
        """The waiting or running job of this build of the folder, or None.

        Every other job of the folder would write into it too: it is cancelled. A job in the state COMPLETING is left
        out, because it is ending: it is neither used nor cancelled. There is no filter of squeue for the states, so
        that a job that is starting (CONFIGURING) or requeued is found.
        """
        name = shlex.quote(_job_name(folder.run_id))
        result = self.host.run(f'squeue -h -u "$USER" -n {name} -o "%i|%T|%o|%k"', login_shell=True, check=False,
                               timeout=_SACCT_TIMEOUT)
        if result.returncode != 0:
            raise ExecutorError(f"squeue failed for run '{folder.run_id}': {result.stderr.strip()}")
        used, others = None, []
        for line in result.stdout.splitlines():
            parts = line.strip().split("|", 3)                 # id, state, job script, comment
            if len(parts) != 4 or parts[1] == "COMPLETING" or parts[2] != folder.job_script:
                continue
            if not _JOB_ID.fullmatch(parts[0]):          # the id becomes a part of the next commands
                raise ExecutorError(f"squeue gave no job id for run '{folder.run_id}': '{parts[0]}'")
            if used is None and built_at is not None and parts[3] == built_at:
                used = parts[0]
            else:
                others.append(parts[0])
        for job_id in others:
            log.warning("job %s writes into the folder of run %s and is not used: it is cancelled", job_id,
                        folder.run_id)
            done = self.host.run(f"scancel {job_id}", login_shell=True, check=False, timeout=60)
            if done.returncode != 0:
                raise ExecutorError(f"scancel of job {job_id} of run '{folder.run_id}' failed: {done.stderr.strip()}")
        if used is None:
            return None
        log.warning("the job of run %s is in the queue already as job %s: it is used", folder.run_id, used)
        return JobHandle(run_id=folder.run_id, job_id=used, folder=folder)

    def submit(self, folder: RunFolder) -> JobHandle:
        """Render the job script of the folder, write it, and submit it with sbatch.

        A job of the present build of the folder that is in the queue already is used, and nothing is submitted.
        """
        self.settings.require("scenario_dir")
        run = self._read_run(folder)
        overrides = load_overrides(self.host.read_text(folder.overrides_file))
        options = []
        if self.host.exists(folder.runner_options_file):  # an older run folder has none
            options = load_runner_options(self.host.read_text(folder.runner_options_file))
        scenario_dir = self.host.expand(self.settings.scenario_dir)
        built_at = self._build_info(folder).get("built_at")
        script = render_job_script(folder, run, overrides, self.settings, scenario_dir, options, built_at)
        self._check_sources(run, scenario_dir)
        queued = self._job_in_queue(folder, built_at)
        if queued is not None:
            return queued
        self.host.write_text(folder.job_script, script)
        try:
            result = self.host.run(f"sbatch --parsable {shlex.quote(folder.job_script)}", login_shell=True,
                                   check=False, timeout=_SBATCH_TIMEOUT)
        except (subprocess.TimeoutExpired, HostError) as exc:
            if isinstance(exc, HostError):
                problem = f"the call of sbatch for run '{folder.run_id}' failed on the host: {exc}."
            else:
                problem = f"the answer of sbatch for run '{folder.run_id}' did not come (time-out {_SBATCH_TIMEOUT} s)."
            raise _UnclearSubmission(
                f"{problem} Its job may run all the same: the next submission of this run looks for it and uses it. "
                f"To look for it yourself: 'squeue -u $USER -n {_job_name(folder.run_id)}'"
            ) from exc
        if result.returncode != 0:
            raise _UnclearSubmission(f"sbatch failed for run '{folder.run_id}': "
                                     f"{result.stderr.strip() or result.stdout.strip()}")
        job_id = result.stdout.strip().split(";")[0].strip()
        if not _JOB_ID.fullmatch(job_id):
            raise _UnclearSubmission(f"sbatch gave no job id for run '{folder.run_id}': '{result.stdout.strip()}'")
        log.info("submitted run %s as job %s", folder.run_id, job_id)
        return JobHandle(run_id=folder.run_id, job_id=job_id, folder=folder)

    def _sacct(self, handle: JobHandle):
        # TZ=UTC: sacct prints the cluster's local time without an offset; with it, the times are UTC
        result = self.host.run(f"TZ=UTC sacct -j {handle.job_id} -X -n -P -o State,Start,End", login_shell=True,
                               check=False, timeout=_SACCT_TIMEOUT)
        if result.returncode != 0:
            raise ExecutorError(f"sacct failed for job {handle.job_id}: {result.stderr.strip()}")
        answer = parse_sacct(result.stdout)
        if not answer[0]:
            raise _UnknownJob(f"sacct does not know job {handle.job_id}: its answer is empty")
        return answer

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
        model_version = self._build_info(folder).get("model_version")
        message = None
        if status == "failed":
            message = self._error_tail(folder, handle.job_id) or f"Slurm state {slurm_state}"
            message = clean_message(message, self.host, self.settings)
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

    def failure_record(self, folder: RunFolder, message: str, job_id: str | None = None) -> RunRecord:
        """Write and return a failed record for a run that never reached the queue, or whose job `job_id` is given up."""
        try:
            code_version = self._read_run(folder).settings.code_version
        except Exception:  # the run file itself may be the problem
            code_version = "unknown"
        record = RunRecord(run_id=folder.run_id, status="failed", code_version=code_version, slurm_job_id=job_id,
                           message=clean_message(message or "submission failed", self.host, self.settings))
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

        An error while polling is retried at the next poll; after too many in a row (PollErrors) the run fails.
        """
        errors = PollErrors()
        while True:
            try:
                if self.state(handle) not in ("pending", "running"):
                    return self.finish(handle)
                errors = PollErrors()
            except Exception as exc:
                errors.add(exc, MAX_POLL_ERRORS)
                if _is_logged(errors.count, exc):
                    log.warning("polling job %s of run %s failed (%d of %d): %s", handle.job_id, handle.run_id,
                                errors.count, errors.limit, exc)
                if errors.count >= errors.limit:
                    self.cancel_quietly(handle)
                    return self.failure_record(
                        handle.folder, f"polling failed {errors.count} times: {exc}", handle.job_id)
            self.sleep(self.poll_seconds)

    def run(self, folder: RunFolder) -> RunRecord:
        """Submit the folder's job and wait for its record.

        A job that cannot be submitted gives a failed record. If the folder already holds the record of an earlier
        job, that record stays and the error goes up.
        """
        try:
            handle = self.submit(folder)
        except Exception as exc:
            if self.host.exists(folder.record_file):
                raise
            return self.failure_record(folder, str(exc))
        return self.wait(handle)
