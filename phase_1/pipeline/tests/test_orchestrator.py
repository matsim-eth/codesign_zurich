"""Tests of the orchestration of many runs, with a scripted fake host."""
from __future__ import annotations

import re
import subprocess

import pytest
import yaml
from test_executor import (BUILT_AT, RUNS_ROOT, SlurmFakeHost, make_run, make_settings, prepare)  # noqa: F401

from zrt.data import RunRecord, from_yaml_text
from zrt.executor import ExecutorError, Orchestrator, RunExecutor
from zrt.hosts import CommandResult, ConnectionLost, HostError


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


def test_a_refused_run_has_no_record_and_the_others_go_on():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0002"})
    records: dict[str, str] = {}
    with pytest.raises(ExecutorError, match=r"submitted \(runs waiting: 1, tries: 10\): .*invalid account"):
        orch.run_all(folders, on_record=lambda f, r: records.update({f.run_id: r.status}))
    assert records == {i: "completed" for i in ids if i != "e1-r0002"}
    assert folders[1].record_file not in host.files
    assert ex.max_active <= 2


def test_when_every_submission_fails_it_raises_without_a_record_and_the_folders_run_later():
    host, folders, ex, orch, ids = setup(fail_sbatch=set(f"e1-r{i:04d}" for i in range(1, 4)), n=3)
    sleeps: list[float] = []
    orch.sleep = sleeps.append
    called: list[str] = []
    with pytest.raises(ExecutorError, match=r"submitted \(runs waiting: 3, tries: 10\): .*invalid account"):
        orch.run_all(folders, on_record=lambda f, r: called.append(f.run_id),
                     on_submit=lambda f, h: called.append(f.run_id))
    assert not called and sleeps == [3.0] * 9
    assert not any(f.record_file in host.files for f in folders)
    host.fail_sbatch = set()
    assert [r.status for r in orch.run_all(folders)] == ["completed"] * 3


def test_the_error_names_the_reason_of_the_last_refusal():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0001"}, n=1)
    submit, calls = ex.submit, []

    def lost_first(folder):
        calls.append(folder.run_id)
        if len(calls) == 1:
            raise ConnectionLost("ssh: connection timed out")
        return submit(folder)

    ex.submit = lost_first
    with pytest.raises(ExecutorError, match="invalid account") as e:
        orch.run_all(folders)
    assert "connection timed out" not in str(e.value)


def test_the_jobs_of_the_other_runs_are_passed_on_before_the_refused_runs_stop_the_call():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0001", "e1-r0002"}, n=4)
    events: list[tuple[str, str]] = []
    with pytest.raises(ExecutorError, match="runs waiting: 2"):
        orch.run_all(folders, on_record=lambda f, r: events.append(("record", f.run_id)),
                     on_submit=lambda f, h: events.append(("submit", f.run_id)))
    assert sorted(events) == [(kind, i) for kind in ("record", "submit") for i in ids[2:]]
    assert not any(f.record_file in host.files for f in folders[:2])
    host.fail_sbatch = set()
    assert [r.status for r in orch.run_all(folders[:2])] == ["completed"] * 2


def test_with_a_job_of_an_earlier_process_the_refused_runs_have_no_record():
    host, folders, ex, orch, ids = setup(n=3)
    first = ex.submit(folders[0])
    host.fail_sbatch = set(ids[1:])
    records: dict[str, str] = {}
    with pytest.raises(ExecutorError, match="runs waiting: 2"):
        orch.run_all(folders, handles={0: first}, on_record=lambda f, r: records.update({f.run_id: r.status}))
    assert records == {ids[0]: "completed"}
    assert not any(f.record_file in host.files for f in folders[1:])


def test_no_answer_of_sbatch_for_every_run_says_that_the_job_may_run():
    host, folders, ex, orch, ids = setup(n=2)
    real = host.run

    def run(command, **kwargs):
        if command.startswith("sbatch"):
            raise subprocess.TimeoutExpired(command, 300)
        return real(command, **kwargs)

    host.run = run
    with pytest.raises(ExecutorError, match="job may run"):
        orch.run_all(folders)
    assert not any(f.record_file in host.files for f in folders)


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
    submit = ex.submit

    def submit_then_break(folder):
        handle = submit(folder)
        if folder.run_id == "e1-r0001":                     # the submission reads the file too
            host.files[folder.build_info_file] = "model_version: [not closed"
        return handle

    ex.submit = submit_then_break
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
    host, folders, ex, orch, ids = setup(states=states, n=4, max_parallel=2)
    _own_error(orch, ids[3])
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


def _own_error(orch: Orchestrator, run_id: str) -> None:
    """The submission of this run fails with an error of the run itself, not of the host."""
    submit = orch.executor.submit

    def broken(folder):
        if folder.run_id == run_id:
            raise ValueError("the run file is not valid")
        return submit(folder)

    orch.executor.submit = broken


def test_an_error_of_the_run_itself_fails_it_at_once_beside_a_refused_run():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0002"}, n=2)
    _own_error(orch, ids[0])
    seen: list[str] = []
    with pytest.raises(ExecutorError, match=r"\(runs waiting: 1, tries: 10\): .*invalid account"):
        orch.run_all(folders, on_record=lambda f, r: seen.append(f.run_id))
    assert seen == [ids[0]]
    assert from_yaml_text(host.files[folders[0].record_file], RunRecord).status == "failed"
    assert folders[1].record_file not in host.files


def test_a_single_run_with_an_error_of_its_own_gets_a_failed_record():
    host, folders, ex, orch, ids = setup(n=1)
    _own_error(orch, ids[0])
    records = orch.run_all(folders)
    assert records[0].status == "failed" and "not valid" in records[0].message


def _sbatch_runs(host) -> list[str]:
    """The run ids of the sbatch calls, in their order."""
    return [c.split("/")[-2] for c, _ in host.commands if c.startswith("sbatch")]


def test_one_refusal_is_tried_again_and_no_run_fails():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0002"}, n=3)
    orch.sleep = lambda s: host.fail_sbatch.clear()
    records = orch.run_all(folders)
    assert [r.status for r in records] == ["completed"] * 3
    assert _sbatch_runs(host).count(ids[1]) == 2


def test_a_long_refusal_while_another_job_runs_fails_no_run():
    host, folders, ex, orch, ids = setup(states={"e1-r0001": ["RUNNING"] * 30 + ["COMPLETED"]},
                                         fail_sbatch={"e1-r0002"}, n=2)
    sleeps: list[float] = []

    def sleep(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 20:
            host.fail_sbatch.clear()

    orch.sleep = sleep
    records = orch.run_all(folders)
    assert [r.status for r in records] == ["completed"] * 2
    assert _sbatch_runs(host).count(ids[1]) == 21


def test_a_refused_run_stops_the_call_ten_looks_after_the_last_job_has_ended():
    host, folders, ex, orch, ids = setup(states={"e1-r0001": ["RUNNING"] * 15 + ["COMPLETED"]},
                                         fail_sbatch={"e1-r0002"}, n=2)
    sleeps: list[float] = []
    orch.sleep = sleeps.append
    at: dict[str, int] = {}
    with pytest.raises(ExecutorError, match=r"\(runs waiting: 1, tries: 10\): .*invalid account"):
        orch.run_all(folders, on_record=lambda f, r: at.update({f.run_id: len(sleeps)}))
    assert list(at) == [ids[0]]
    assert len(sleeps) - at[ids[0]] == 9                   # the look in which the job ends is the first of the ten


def test_at_most_max_parallel_tries_per_look_and_the_runs_behind_a_refused_one_get_their_turn():
    host, folders, ex, orch, ids = setup(fail_sbatch={"e1-r0001", "e1-r0002"}, n=4)
    looks: list[list[str]] = []
    orch.sleep = lambda s: looks.append(_sbatch_runs(host)[sum(map(len, looks)):])
    with pytest.raises(ExecutorError, match="runs waiting: 2"):
        orch.run_all(folders)
    assert looks[:2] == [ids[:2], ids[2:]]
    assert all(len(look) <= 2 and len(look) == len(set(look)) for look in looks)


# ---------------------------------------------------------------- sbatch gives no clear answer

class UnclearHost(SlurmFakeHost):
    """The first sbatch gives `answer`, not a job id. squeue lists every job, also the one of this first call when
    `accepts` is true; the errors of `squeue_errors` are raised by its calls, one each (None: the call answers)."""

    def __init__(self, answer):
        super().__init__()
        self.answer = answer
        self.accepts = True
        self.squeue_errors: list[Exception | None] = []
        self.queued: list[tuple[str, str]] = []                # job id, job script

    def run(self, command, *, login_shell=False, check=True, timeout=None):
        if command.startswith("squeue "):
            self.commands.append((command, login_shell))
            error = self.squeue_errors.pop(0) if self.squeue_errors else None
            if error is not None:
                raise error
            return CommandResult(0, "".join(f"{job}|PENDING|{script}|{BUILT_AT}\n" for job, script in self.queued
                                            if re.search(r"-n zrt-(\S+)", command)[1] in script), "")
        result = super().run(command, login_shell=login_shell, check=check, timeout=timeout)
        if command.startswith("sbatch "):
            answer, self.answer = self.answer, None
            if answer is None or self.accepts:
                self.queued.append((result.stdout.split(";")[0], command.split(" ", 2)[2].strip("'")))
            if isinstance(answer, Exception):
                raise answer
            return result if answer is None else answer
        return result


def unclear_setup(answer=ConnectionLost("ssh: connection timed out")):
    """Three runs, one job at a time."""
    host = UnclearHost(answer)
    folders = [prepare(host, make_run(run_id=f"e1-r{i:04d}")) for i in (1, 2, 3)]
    for folder in folders:
        host.files[folder.build_info_file] = yaml.safe_dump({"model_version": "model-test", "built_at": BUILT_AT})
    return host, folders, Orchestrator(RunExecutor(make_settings(), host), 1, sleep=lambda s: None)


def _run_unclear(folders, orch) -> list[tuple[str, str]]:
    """The jobs in the order in which they became known."""
    jobs: list[tuple[str, str]] = []
    records = orch.run_all(folders, on_submit=lambda f, h: jobs.append((f.run_id[-1], h.job_id)))
    assert [r.status for r in records] == ["completed"] * 3
    return jobs


@pytest.mark.parametrize("answer", [subprocess.TimeoutExpired("sbatch", 300),
                                    ConnectionLost("ssh: connection timed out"),
                                    CommandResult(1, "", "sbatch: error: Socket timed out on send/recv operation"),
                                    CommandResult(0, "\n", "")])
def test_a_job_without_a_clear_answer_is_found_before_the_next_run_is_submitted(answer):
    host, folders, orch = unclear_setup(answer)
    assert _run_unclear(folders, orch) == [("1", "1001"), ("2", "1002"), ("3", "1003")]
    assert _sbatch_runs(host) == [f.run_id for f in folders]


def test_a_job_without_a_clear_answer_is_looked_for_until_slurm_answers():
    host, folders, orch = unclear_setup()
    host.squeue_errors = [None, ConnectionLost("ssh: connection timed out")]   # the first call is before sbatch
    assert _run_unclear(folders, orch) == [("2", "1002"), ("1", "1001"), ("3", "1003")]
    assert _sbatch_runs(host) == [f.run_id for f in folders]


def test_without_a_job_in_the_queue_the_run_is_submitted_again_at_its_turn():
    host, folders, orch = unclear_setup()
    host.accepts = False
    assert _run_unclear(folders, orch) == [("2", "1002"), ("3", "1003"), ("1", "1004")]
    assert [r[-1] for r in _sbatch_runs(host)] == ["1", "2", "3", "1"]
