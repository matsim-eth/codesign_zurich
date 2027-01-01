"""Many runs at once: at most `max_parallel` jobs pending or running."""
from __future__ import annotations

import logging
import time
from collections.abc import Callable

from zrt.builder.builder import RunFolder
from zrt.data import RunRecord

from .executor import (MAX_POLL_ERRORS, MAX_TRIES, ExecutorError, JobHandle, PollErrors, RunExecutor, _is_logged,
                       _of_host, _UnclearSubmission)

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
        A submission that fails with an error of the run itself fails the run at once. A run that the host or Slurm
        refuses goes to the end of the queue and is tried again at the next polls, without limit while a job is
        pending or running. When the answer of sbatch was not clear, the next polls look for the job of the run before
        its turn comes: when a job ends before it is found, its run is simulated a second time.
        After MAX_TRIES polls in a row with a refusal and no such job, the runs that wait are given up: they get a
        failed record when a job of these folders is known (one in `handles`, or one submitted); otherwise
        ExecutorError is raised with the error of the last refusal, they have no record and no callback for them was
        called.
        """
        records: dict[int, RunRecord] = {}
        active: dict[int, JobHandle] = dict(handles or {})
        errors: dict[int, PollErrors] = {}
        queue = [i for i in range(len(folders)) if i not in active]
        known = bool(handles)                       # whether a job of these folders is known
        last_error: dict[int, Exception] = {}       # of each run that the host or Slurm refused
        refusals: dict[int, int] = {}               # the refusals in a row of each run
        unclear: set[int] = set()                   # refused runs whose job may wait or run all the same
        last: Exception | None = None               # the error of the last refusal, of any run
        idle = 0                                    # looks in a row with a refused run and no job at their end

        def started(i: int, handle: JobHandle) -> None:
            nonlocal known, idle
            active[i] = handle
            known, idle = True, 0
            refusals.pop(i, None)
            if on_submit is not None:
                try:
                    on_submit(folders[i], handle)
                except Exception as exc:
                    log.warning("the job of run %s could not be passed on: %s", folders[i].run_id, exc)

        def final(i: int, record: RunRecord) -> None:
            records[i] = record
            if on_record is not None:
                try:
                    on_record(folders[i], record)
                except Exception as exc:
                    log.warning("the record of run %s could not be passed on: %s", folders[i].run_id, exc)

        while queue or active:
            for i in [i for i in queue if i in unclear]:
                try:
                    handle = self.executor.find_job(folders[i])
                except Exception:                   # asked again at the next poll
                    continue
                unclear.discard(i)
                if handle is not None:
                    queue.remove(i)
                    started(i, handle)
            refused: list[int] = []
            while queue and len(active) + len(refused) < self.max_parallel:
                i = queue.pop(0)
                try:
                    handle = self.executor.submit(folders[i])
                except Exception as exc:
                    if not _of_host(exc):
                        log.warning("submission of run %s failed: %s", folders[i].run_id, exc)
                        final(i, self.executor.failure_record(folders[i], str(exc)))
                        continue
                    refused.append(i)
                    if isinstance(exc, _UnclearSubmission):
                        unclear.add(i)
                    last_error[i] = exc
                    last = exc
                    refusals[i] = refusals.get(i, 0) + 1
                    if _is_logged(refusals[i], exc):
                        log.warning("submission of run %s failed, it is tried again at the next polls (%d in a row): "
                                    "%s", folders[i].run_id, refusals[i], exc)
                    continue
                unclear.discard(i)
                started(i, handle)
            queue += refused                        # after the submissions: no run is tried twice at one look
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
            idle = idle + 1 if refused and not active else 0
            if idle >= MAX_TRIES:
                break
            if active or refused:
                self.sleep(self.poll_seconds)
        if queue:                                   # given up
            if not known:
                raise ExecutorError(f"no job could be submitted (runs waiting: {len(queue)}, tries: {MAX_TRIES}): "
                                    f"{last}")
            for i in sorted(queue):
                final(i, self.executor.failure_record(folders[i], str(last_error.get(i, last))))
        return [records[i] for i in range(len(folders))]
