"""Many runs at once: at most `max_parallel` jobs pending or running."""
from __future__ import annotations

import logging
import time
from collections.abc import Callable

from zrt.builder.builder import RunFolder
from zrt.data import RunRecord

from .executor import MAX_POLL_ERRORS, JobHandle, RunExecutor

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

    def run_all(self, folders: list[RunFolder]) -> list[RunRecord]:
        """Run every folder; the records come in the order of the folders."""
        records: dict[int, RunRecord] = {}
        active: dict[int, JobHandle] = {}
        errors: dict[int, int] = {}  # consecutive polling errors per run
        queue = list(range(len(folders)))
        while queue or active:
            while queue and len(active) < self.max_parallel:
                i = queue.pop(0)
                try:
                    active[i] = self.executor.submit(folders[i])
                except Exception as exc:
                    log.warning("submission of run %s failed: %s", folders[i].run_id, exc)
                    records[i] = self.executor.failure_record(folders[i], str(exc))
            for i, handle in list(active.items()):
                try:
                    if self.executor.state(handle) in ("pending", "running"):
                        errors[i] = 0
                        continue
                    records[i] = self.executor.finish(handle)
                except Exception as exc:
                    # the job may still run on the cluster: retry at the next poll, give up after many errors
                    errors[i] = errors.get(i, 0) + 1
                    log.warning("polling run %s failed (%d of %d): %s", handle.run_id, errors[i],
                                self.max_poll_errors, exc)
                    if errors[i] < self.max_poll_errors:
                        continue
                    self.executor.cancel_quietly(handle)
                    records[i] = self.executor.failure_record(
                        handle.folder, f"polling failed {errors[i]} times: {exc}")
                del active[i]
            if active or (queue and len(active) >= self.max_parallel):
                self.sleep(self.poll_seconds)
        return [records[i] for i in range(len(folders))]
