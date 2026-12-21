"""The run executor: one run folder, one Slurm job, one run record."""
from __future__ import annotations

import logging
import re
import shlex
import time
from collections.abc import Callable
from dataclasses import dataclass

import yaml

from zrt.builder.appliers import load_overrides
from zrt.builder.builder import RunFolder
from zrt.data import PersonalSettings, RunFile, RunRecord, from_yaml_text, to_yaml_text
from zrt.hosts import Host

from .slurm import map_state, parse_sacct, render_job_script

log = logging.getLogger(__name__)

_JOB_ID = re.compile(r"^\d+$")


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

    def submit(self, folder: RunFolder) -> JobHandle:
        """Render the job script of the folder, write it, and submit it with sbatch."""
        self.settings.require("scenario_dir")
        run = self._read_run(folder)
        overrides = load_overrides(self.host.read_text(folder.overrides_file))
        scenario_dir = self.host.expand(self.settings.scenario_dir)
        script = render_job_script(folder, run, overrides, self.settings, scenario_dir)
        self.host.write_text(folder.job_script, script)
        result = self.host.run(f"sbatch --parsable {shlex.quote(folder.job_script)}", login_shell=True, check=False)
        if result.returncode != 0:
            raise ExecutorError(f"sbatch failed for run '{folder.run_id}': {result.stderr.strip() or result.stdout.strip()}")
        job_id = result.stdout.strip().split(";")[0].strip()
        if not _JOB_ID.match(job_id):
            raise ExecutorError(f"sbatch gave no job id for run '{folder.run_id}': '{result.stdout.strip()}'")
        log.info("submitted run %s as job %s", folder.run_id, job_id)
        return JobHandle(run_id=folder.run_id, job_id=job_id, folder=folder)

    def _sacct(self, handle: JobHandle):
        result = self.host.run(f"sacct -j {handle.job_id} -X -n -P -o State,Start,End", login_shell=True, check=False)
        if result.returncode != 0:
            raise ExecutorError(f"sacct failed for job {handle.job_id}: {result.stderr.strip()}")
        return parse_sacct(result.stdout)

    def state(self, handle: JobHandle) -> str:
        """The state of the job: pending, running, completed, failed or cancelled."""
        return map_state(self._sacct(handle)[0])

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
            message = self._error_tail(folder, handle.job_id) or f"Slurm state {slurm_state}"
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
                           message=message or "submission failed")
        try:
            self.host.write_text(folder.record_file, to_yaml_text(record))
        except Exception as exc:  # the record is still returned
            log.warning("could not write the record of run %s: %s", folder.run_id, exc)
        return record

    def wait(self, handle: JobHandle) -> RunRecord:
        """Poll the job until it ends, then write its record."""
        while self.state(handle) in ("pending", "running"):
            self.sleep(self.poll_seconds)
        return self.finish(handle)

    def run(self, folder: RunFolder) -> RunRecord:
        """Submit the folder's job and wait for its record."""
        return self.wait(self.submit(folder))
