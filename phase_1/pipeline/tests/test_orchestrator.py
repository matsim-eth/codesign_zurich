"""Tests of the orchestration of many runs, with a scripted fake host."""
from __future__ import annotations

from test_executor import RUNS_ROOT, SlurmFakeHost, make_run, make_settings, prepare  # noqa: F401

from zrt.data import RunRecord, from_yaml_text
from zrt.executor import Orchestrator, RunExecutor


class CountingExecutor(RunExecutor):
    """Records the largest number of jobs that were submitted and not yet finished."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.active = 0
        self.max_active = 0
        self.submit_order: list[str] = []

    def submit(self, folder):
        handle = super().submit(folder)
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        self.submit_order.append(folder.run_id)
        return handle

    def finish(self, handle):
        record = super().finish(handle)
        self.active -= 1
        return record


def setup(states=None, fail_sbatch=None, n=5, max_parallel=2):
    host = SlurmFakeHost(states=states, fail_sbatch=fail_sbatch)
    ids = [f"e1-r{i:04d}" for i in range(1, n + 1)]
    folders = [prepare(host, make_run(run_id=i)) for i in ids]
    sleeps: list[float] = []
    ex = CountingExecutor(make_settings(), host, poll_seconds=3.0, sleep=sleeps.append)
    orch = Orchestrator(ex, max_parallel, poll_seconds=3.0, sleep=sleeps.append)
    return host, folders, ex, orch, ids


def test_five_runs_two_parallel_all_completed():
    host, folders, ex, orch, ids = setup()
    records = orch.run_all(folders)
    assert [r.run_id for r in records] == ids
    assert all(r.status == "completed" for r in records)
    assert ex.max_active == 2
    assert ex.submit_order == ids
    for folder, record in zip(folders, records):
        assert from_yaml_text(host.files[folder.record_file], RunRecord) == record


def test_never_more_than_max_parallel_with_mixed_lengths():
    states = {
        "e1-r0001": ["RUNNING"] * 6 + ["COMPLETED"],
        "e1-r0002": ["COMPLETED"],
        "e1-r0003": ["PENDING", "RUNNING", "FAILED"],
        "e1-r0004": ["RUNNING", "CANCELLED"],
        "e1-r0005": ["PENDING"] * 3 + ["COMPLETED"],
    }
    host, folders, ex, orch, ids = setup(states=states)
    records = orch.run_all(folders)
    assert [r.run_id for r in records] == ids
    assert [r.status for r in records] == ["completed", "completed", "failed", "cancelled", "completed"]
    assert ex.max_active <= 2


def test_records_follow_input_order_when_jobs_end_out_of_order():
    states = {"e1-r0001": ["RUNNING"] * 8 + ["COMPLETED"], "e1-r0002": ["COMPLETED"]}
    host, folders, ex, orch, ids = setup(states=states, n=3)
    records = orch.run_all(folders[::-1])
    assert [r.run_id for r in records] == ids[::-1]


def test_failed_submission_gives_failed_record_and_others_go_on():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0002"})
    records = orch.run_all(folders)
    assert [r.run_id for r in records] == ids
    assert [r.status for r in records] == ["completed", "failed", "completed", "completed", "completed"]
    assert "invalid account" in records[1].message
    assert records[1].slurm_job_id is None
    assert from_yaml_text(host.files[folders[1].record_file], RunRecord).status == "failed"
    assert ex.max_active <= 2


def test_all_submissions_fail():
    host, folders, ex, orch, ids = setup(fail_sbatch=set(f"e1-r{i:04d}" for i in range(1, 4)), n=3)
    records = orch.run_all(folders)
    assert [r.status for r in records] == ["failed"] * 3


def test_sequential_by_default_and_empty_input():
    host, folders, ex, orch, ids = setup(n=3, max_parallel=1)
    records = orch.run_all(folders)
    assert ex.max_active == 1 and len(records) == 3
    assert orch.run_all([]) == []


def test_sleeps_use_the_poll_interval():
    host, folders, ex, orch, ids = setup(states={i: ["RUNNING", "COMPLETED"] for i in
                                                 ["e1-r0001", "e1-r0002"]}, n=2)
    seen: list[float] = []
    orch.sleep = seen.append
    orch.run_all(folders)
    assert seen and set(seen) == {3.0}
