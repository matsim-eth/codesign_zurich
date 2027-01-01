"""Many runs at once: at most `max_parallel` jobs pending or running."""
from __future__ import annotations

import logging
import time
from collections.abc import Callable

from zrt.builder.builder import RunFolder
from zrt.data import RunRecord

from .executor import MAX_POLL_ERRORS, ExecutorError, JobHandle, PollErrors, RunExecutor, _is_logged, _of_host

log = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self, executor: RunExecutor, max_parallel: int = 1, *, poll_seconds: float = 60.0,
                 sleep: Callable[[float], None] = time.sleep, max_poll_errors: int = MAX_POLL_ERRORS):
        if max_parallel < 1:
            raise ValueError("max_parallel must be at least 1")
        self.max_poll_errors = max_poll_errors
        self.executor = executor
        self.max_parallel = max_parallel
        self.poll_seconds = poll_seconds
        self.sleep = sleep

    def run_all(self, folders: list[RunFolder], *, on_record: Callable[[RunFolder, RunRecord], None] | None = None,
                on_submit: Callable[[RunFolder, JobHandle], None] | None = None,
                handles: dict[int, JobHandle] | None = None) -> list[RunRecord]:
        """Run every folder; the records come in the order of the folders.

        `on_record(folder, record)` is called once per run, as soon as its record is final: the job ended, the
        submission failed, or the polling failed too often. `on_submit(folder, handle)` is called once per job,
        as soon as it is submitted. An error in a callback is logged and does not stop the other runs.
        `handles` maps the index of a folder to the handle of its job, submitted by an earlier call (a resume):
        the job is polled and not submitted again.
        While no job of these folders is known (none in `handles`, none submitted), a submission that fails with an
        error of the host or of Slurm is kept open; an error of the run itself fails the run at once. When no job can
        be submitted and runs are kept open, ExecutorError is raised: these have no record and no callback for them was
        called.
        """
        records: dict[int, RunRecord] = {}
        active: dict[int, JobHandle] = dict(handles or {})
        errors: dict[int, PollErrors] = {}
        queue = [i for i in range(len(folders)) if i not in active]
        known = bool(handles)                       # whether a job of these folders is known
        refused: dict[int, Exception] = {}          # refused by the host or Slurm, kept while no job is known

        def final(i: int, record: RunRecord) -> None:
            records[i] = record
            if on_record is not None:
                try:
                    on_record(folders[i], record)
                except Exception as exc:
                    log.warning("the record of run %s could not be passed on: %s", folders[i].run_id, exc)

        while queue or active:
            while queue and len(active) < self.max_parallel:
                i = queue.pop(0)
                try:
                    active[i] = self.executor.submit(folders[i])
                except Exception as exc:
                    log.warning("submission of run %s failed: %s", folders[i].run_id, exc)
                    if known or not _of_host(exc):
                        final(i, self.executor.failure_record(folders[i], str(exc)))
                    else:
                        refused[i] = exc
                    continue
                known = True
                if on_submit is not None:           # before the refused runs: a stop must not lose the job id
                    try:
                        on_submit(folders[i], active[i])
                    except Exception as exc:
                        log.warning("the job of run %s could not be passed on: %s", folders[i].run_id, exc)
                for j, reason in refused.items():
                    final(j, self.executor.failure_record(folders[j], str(reason)))
                refused.clear()
            for i, handle in list(active.items()):
                try:
                    if self.executor.state(handle) in ("pending", "running"):
                        errors.pop(i, None)
                        continue
                    record = self.executor.finish(handle)
                except Exception as exc:
                    # the job may still run on the cluster: retry at the next poll, give up after many errors
                    failed = errors.setdefault(i, PollErrors())
                    failed.add(exc, self.max_poll_errors)
                    if _is_logged(failed.count, exc):
                        log.warning("polling run %s failed (%d of %d): %s", handle.run_id, failed.count,
                                    failed.limit, exc)
                    if failed.count < failed.limit:
                        continue
                    self.executor.cancel_quietly(handle)
                    record = self.executor.failure_record(
                        handle.folder, f"polling failed {failed.count} times: {exc}", handle.job_id)
                del active[i]
                final(i, record)
            if active or (queue and len(active) >= self.max_parallel):
                self.sleep(self.poll_seconds)
        if refused:
            raise ExecutorError(f"no job could be submitted ({len(refused)} tried): {next(iter(refused.values()))}")
        return [records[i] for i in range(len(folders))]
