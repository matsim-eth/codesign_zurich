"""Tests of the orchestration of many runs, with a scripted fake host."""
from __future__ import annotations

from test_executor import RUNS_ROOT, SlurmFakeHost, make_run, make_settings, prepare  # noqa: F401

from zrt.data import RunRecord, from_yaml_text
from zrt.executor import Orchestrator, RunExecutor
from zrt.hosts import HostError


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


def test_polling_errors_are_retried_and_the_run_completes():
    host, folders, ex, orch, ids = setup(states={"e1-r0001": ["RUNNING", "COMPLETED"]}, n=1)
    submit = ex.submit

    def submit_then_break(folder):
        handle = submit(folder)
        host.sacct_errors = [HostError("ssh: connection timed out")] * 4
        return handle

    ex.submit = submit_then_break
    records = orch.run_all(folders)
    assert records[0].status == "completed"
    assert not any(c == "scancel 1001" for c, _ in host.commands)


def test_an_outage_of_an_hour_does_not_cancel_the_run_and_logs_little(caplog):
    host, folders, ex, orch, ids = setup(n=1)
    submit = ex.submit

    def submit_then_break(folder):
        handle = submit(folder)
        host.sacct_errors = [HostError("ssh: connection timed out")] * 61
        return handle

    ex.submit = submit_then_break
    records = orch.run_all(folders)
    assert records[0].status == "completed"
    assert not any(c == "scancel 1001" for c, _ in host.commands)
    logged = [r.getMessage() for r in caplog.records if "polling run" in r.getMessage()]
    assert len(logged) == 2 and "(1 of 1440)" in logged[0] and "(60 of 1440)" in logged[1]


def test_ten_polling_errors_in_a_row_give_a_failed_record():
    host, folders, ex, orch, ids = setup(n=2, max_parallel=2)
    orch = Orchestrator(ex, 2, poll_seconds=3.0, sleep=lambda s: None, max_poll_errors=10)
    submit = ex.submit

    def submit_then_break(folder):
        handle = submit(folder)
        if folder.run_id == "e1-r0001":
            host.job_errors[handle.job_id] = [HostError("ssh: connection timed out")] * 10
        return handle

    ex.submit = submit_then_break
    records = orch.run_all(folders)
    assert records[0].status == "failed" and "connection timed out" in records[0].message
    assert records[1].status == "completed"
    assert any(c == "scancel 1001" for c, _ in host.commands)
    assert records[0].slurm_job_id == "1001"
    assert from_yaml_text(host.files[folders[0].record_file], RunRecord).slurm_job_id == "1001"


def test_an_error_that_is_not_of_the_host_gives_a_failed_record_after_ten_polls():
    states = {"e1-r0001": ["COMPLETED"], "e1-r0002": ["RUNNING", "COMPLETED"]}
    host, folders, ex, orch, ids = setup(states=states, n=2, max_parallel=2)
    sleeps: list[float] = []
    orch = Orchestrator(ex, 2, poll_seconds=3.0, sleep=sleeps.append)
    host.files[folders[0].build_info_file] = "model_version: [not closed"
    records = orch.run_all(folders)
    assert records[0].status == "failed" and records[0].message.startswith("polling failed 10 times")
    assert records[1].status == "completed"
    assert len(sleeps) == 9


def test_unknown_slurm_state_is_not_a_failure():
    host, folders, ex, orch, ids = setup(states={"e1-r0001": ["REVOKED", "REVOKED", "COMPLETED"]}, n=1)
    assert orch.run_all(folders)[0].status == "completed"


def test_sleeps_use_the_poll_interval():
    host, folders, ex, orch, ids = setup(states={i: ["RUNNING", "COMPLETED"] for i in
                                                 ["e1-r0001", "e1-r0002"]}, n=2)
    seen: list[float] = []
    orch.sleep = seen.append
    orch.run_all(folders)
    assert seen and set(seen) == {3.0}


def test_callbacks_are_called_once_per_run_with_the_final_record():
    states = {"e1-r0001": ["RUNNING", "RUNNING", "COMPLETED"], "e1-r0002": ["COMPLETED"],
              "e1-r0003": ["PENDING", "FAILED"]}
    host, folders, ex, orch, ids = setup(states=states, fail_sbatch={"e1-r0004"}, n=4, max_parallel=2)
    seen: list[tuple[str, str]] = []
    jobs: dict[str, str] = {}
    records = orch.run_all(folders, on_record=lambda f, r: seen.append((f.run_id, r.status)),
                           on_submit=lambda f, h: jobs.update({f.run_id: h.job_id}))
    assert sorted(i for i, _ in seen) == ids                       # once per run, whatever the way it ended
    assert dict(seen) == {r.run_id: r.status for r in records}
    assert [r.status for r in records] == ["completed", "completed", "failed", "failed"]
    assert set(jobs) == set(ids[:3])                               # the fourth submission failed: no job
    assert all(jobs[r.run_id] == r.slurm_job_id for r in records[:3])


def test_a_failing_callback_does_not_stop_the_other_runs():
    host, folders, ex, orch, ids = setup(n=3)

    def broken(folder, record):
        raise RuntimeError("disk full")

    records = orch.run_all(folders, on_record=broken)
    assert [r.status for r in records] == ["completed"] * 3


def test_a_job_of_an_earlier_process_is_polled_and_not_submitted_again():
    host, folders, ex, orch, ids = setup(n=3, max_parallel=1)
    first = ex.submit(folders[1])                                  # the earlier process submitted run 2
    ex.submit_order.clear()
    seen: list[str] = []
    records = orch.run_all(folders, on_record=lambda f, r: seen.append(f.run_id), handles={1: first})
    assert ex.submit_order == [ids[0], ids[2]]
    assert [r.status for r in records] == ["completed"] * 3 and sorted(seen) == ids
