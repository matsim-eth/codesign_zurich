"""Tests of the Slurm script, the sacct parsing and the run executor. No ssh, sbatch or sacct is called."""
from __future__ import annotations

import posixpath
import re
from datetime import datetime

import pytest
import yaml

from zrt.builder.appliers import Override
from zrt.builder.builder import RunFolder
from zrt.data import (
    PersonalSettings, Resources, RunFile, RunRecord, RunSettings, ScenarioRef, Strategy,
    from_yaml_text, to_yaml_text,
)
from zrt.executor import ExecutorError, RunExecutor, map_state, parse_sacct, render_job_script
from zrt.hosts import CommandResult

RUNS_ROOT = "/home/u/zrt_runs"
SCENARIO_DIR = "/home/u/model/scenario"
DEFAULT_STATES = ["PENDING", "RUNNING", "COMPLETED"]


class SlurmFakeHost:
    """An in-memory host: files, and scripted answers of sbatch and sacct (illustrative values)."""

    def __init__(self, states: dict[str, list[str]] | None = None, fail_sbatch: set[str] | None = None):
        self.files: dict[str, str] = {}
        self.commands: list[tuple[str, bool]] = []
        self.states = states or {}
        self.fail_sbatch = fail_sbatch or set()
        self.jobs: dict[str, list[str]] = {}
        self.times: dict[str, str] = {}
        self.next_id = 1001

    def run(self, command, *, login_shell=False, check=True, timeout=None):
        self.commands.append((command, login_shell))
        if command.startswith("sbatch --parsable "):
            script = command.split(" ", 2)[2].strip("'")
            run_id = posixpath.basename(posixpath.dirname(script))
            if run_id in self.fail_sbatch:
                return CommandResult(1, "", "sbatch: error: invalid account")
            job = str(self.next_id)
            self.next_id += 1
            self.jobs[job] = list(self.states.get(run_id, DEFAULT_STATES))
            return CommandResult(0, f"{job};cluster\n", "")
        m = re.match(r"sacct -j (\d+) -X -n -P -o State,Start,End$", command)
        if m:
            seq = self.jobs[m.group(1)]
            state = seq.pop(0) if len(seq) > 1 else seq[0]
            if state == "":
                return CommandResult(0, "", "")
            times = self.times.get(m.group(1), "2026-12-21T10:00:00|2026-12-21T10:09:30")
            return CommandResult(0, f"{state}|{times}\n", "")
        return CommandResult(0, "", "")

    def write_text(self, path, text):
        self.files[path] = text

    def read_text(self, path):
        return self.files[path]

    def exists(self, path):
        return path in self.files

    def mkdir(self, path):
        pass

    def put(self, local, remote):
        raise NotImplementedError

    def expand(self, path):
        return path.replace("$HOME", "/home/u").replace("$SCRATCH", "/scratch/u")


def make_settings(**kw) -> PersonalSettings:
    base = dict(runs_root=RUNS_ROOT, scenario_dir=SCENARIO_DIR, euler_user="u", euler_share="public")
    base.update(kw)
    return PersonalSettings(**base)


def make_run(run_id="e1-r0001", experiment="e1", **settings_kw) -> RunFile:
    s = dict(sample_size=0.01, iterations=3, seed=1, code_version="abc1234",
             outputs_to_keep=["modestats.csv", "ITERS/it.2/*.csv"])
    s.update(settings_kw)
    return RunFile(run_id=run_id, experiment=experiment, scenario=ScenarioRef(model_tag="model-test"),
                   is_reference=False, reference_run="e1-ref", settings=RunSettings(**s))


OVERRIDES = [
    Override("controller.lastIteration", "2", "built-in"),
    Override("global.randomSeed", "1", "built-in"),
    Override("eqasim:networkCalibration.calibrate", "agent,subpopulations", "built-in"),
    Override("some.text", "it's a value", "test"),
]


def folder_of(run: RunFile) -> RunFolder:
    return RunFolder(root=f"{RUNS_ROOT}/{run.experiment}/{run.run_id}", experiment=run.experiment, run_id=run.run_id)


def prepare(host: SlurmFakeHost, run: RunFile, overrides=OVERRIDES, build_info=True) -> RunFolder:
    """Write the files of a built folder, as the run builder would."""
    folder = folder_of(run)
    host.files[folder.run_file] = to_yaml_text(run)
    host.files[folder.overrides_file] = yaml.safe_dump(
        [{"key": o.key, "value": o.value, "source": o.source} for o in overrides], sort_keys=False)
    if build_info:
        host.files[folder.build_info_file] = yaml.safe_dump({"model_version": "model-test", "code_version": "abc1234"})
    return folder


# ---------------------------------------------------------------- the script

def test_script_line_by_line():
    run = make_run()
    folder = folder_of(run)
    text = render_job_script(folder, run, OVERRIDES, make_settings(), SCENARIO_DIR)
    root = folder.root
    assert text.endswith("\n")
    assert text.splitlines() == [
        "#!/bin/bash",
        "#SBATCH --job-name=zrt-e1-r0001",
        "#SBATCH --account=public",
        "#SBATCH --ntasks=1",
        "#SBATCH --cpus-per-task=48",
        "#SBATCH --mem-per-cpu=2560M",
        "#SBATCH --time=04:00:00",
        f"#SBATCH --output={root}/slurm-%j.out",
        f"#SBATCH --error={root}/slurm-%j.err",
        "set -euo pipefail",
        "module load stack/2024-06 gcc/12.2.0",
        "module load openjdk/25.0.2_10",
        'OUT="$SCRATCH/zrt_runs/e1/e1-r0001/output"',
        f'mkdir -p "$OUT" "{root}/work" "{root}/outputs"',
        f'cd "{root}/work"',
        "java -Djava.awt.headless=true -Xmx100g -jar $HOME/codesign_zurich/switzerland/target/switzerland.jar \\",
        f'  --config-path "{SCENARIO_DIR}/zurich_config.xml" \\',
        '  --config:controller.outputDirectory "$OUT" \\',
        "  --config:controller.lastIteration 2 \\",
        "  --config:global.randomSeed 1 \\",
        "  --config:eqasim:networkCalibration.calibrate agent,subpopulations \\",
        "  --config:some.text 'it'\"'\"'s a value'",
        f'for f in "$OUT"/modestats.csv; do [ -e "$f" ] && cp -a "$f" "{root}/outputs/"; done || true',
        f'for f in "$OUT"/ITERS/it.2/*.csv; do [ -e "$f" ] && cp -a "$f" "{root}/outputs/"; done || true',
    ]


def test_script_modules_are_separate_lines_and_not_piped():
    run = make_run()
    text = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    modules = [ln for ln in text.splitlines() if "module load" in ln]
    assert len(modules) == 2 and all("|" not in ln for ln in modules)


def test_script_without_overrides_and_patterns_ends_with_output_directory():
    run = make_run(outputs_to_keep=[])
    text = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    lines = text.splitlines()
    assert lines[-1] == '  --config:controller.outputDirectory "$OUT"'
    assert not any(ln.startswith("for f in") for ln in lines)


def test_script_account_from_share_else_settings():
    run = make_run()
    run2 = run.model_copy(update={"settings": run.settings.model_copy(
        update={"resources": Resources(share="lab_x")})})
    t1 = render_job_script(folder_of(run), run, [], make_settings(euler_share="s_pers"), SCENARIO_DIR)
    t2 = render_job_script(folder_of(run2), run2, [], make_settings(euler_share="s_pers"), SCENARIO_DIR)
    assert "#SBATCH --account=s_pers\n" in t1
    assert "#SBATCH --account=lab_x\n" in t2


def test_script_resources_and_long_run_id():
    long_id = "r" * 80
    run = make_run(run_id=long_id,
                   resources=Resources(cpus=8, mem_per_cpu_mb=4096, java_heap_gb=20, time="1-02:00:00"))
    text = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    assert f"#SBATCH --job-name=zrt-{'r' * 60}\n" in text
    assert "#SBATCH --cpus-per-task=8\n" in text
    assert "#SBATCH --mem-per-cpu=4096M\n" in text
    assert "#SBATCH --time=1-02:00:00\n" in text
    assert "-Xmx20g" in text


def test_script_variant_config_path():
    run = make_run()
    run.scenario.config = "robotaxi_example/zurich_drt_config.xml"
    text = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    assert f'--config-path "{SCENARIO_DIR}/robotaxi_example/zurich_drt_config.xml"' in text


@pytest.mark.parametrize("pattern", ["a b.csv", "x;rm -rf y", "$(id)", "../up/*.csv", "a/../b", "q'x", "a`b`"])
def test_script_rejects_bad_patterns(pattern):
    run = make_run(outputs_to_keep=[pattern])
    with pytest.raises(ValueError, match="outputs_to_keep"):
        render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)


def test_script_rejects_bad_override_key_and_account():
    run = make_run()
    with pytest.raises(ValueError, match="override key"):
        render_job_script(folder_of(run), run, [Override("a b", "1", "t")], make_settings(), SCENARIO_DIR)
    with pytest.raises(ValueError, match="account"):
        render_job_script(folder_of(run), run, [], make_settings(euler_share="x;y"), SCENARIO_DIR)


# ---------------------------------------------------------------- sacct and states

def test_parse_sacct():
    state, start, end = parse_sacct("COMPLETED|2026-12-21T10:00:00|2026-12-21T10:09:30\n")
    assert state == "COMPLETED"
    assert start == datetime(2026, 12, 21, 10, 0, 0) and end == datetime(2026, 12, 21, 10, 9, 30)


def test_parse_sacct_unknown_times_and_first_line_only():
    assert parse_sacct("PENDING|Unknown|Unknown\n") == ("PENDING", None, None)
    assert parse_sacct("RUNNING|2026-12-21T10:00:00|Unknown\nFAILED|x|y\n") == (
        "RUNNING", datetime(2026, 12, 21, 10, 0, 0), None)
    assert parse_sacct("CANCELLED by 123|None|None") == ("CANCELLED by 123", None, None)


def test_parse_sacct_empty():
    assert parse_sacct("") == ("", None, None)
    assert parse_sacct("\n  \n") == ("", None, None)


@pytest.mark.parametrize("slurm, expected", [
    ("COMPLETED", "completed"),
    ("CANCELLED", "cancelled"), ("CANCELLED by 1234", "cancelled"), ("CANCELLED+", "cancelled"),
    ("FAILED", "failed"), ("TIMEOUT", "failed"), ("OUT_OF_MEMORY", "failed"), ("NODE_FAIL", "failed"),
    ("PREEMPTED", "failed"), ("BOOT_FAIL", "failed"), ("DEADLINE", "failed"),
    ("PENDING", "pending"), ("REQUEUED", "pending"), ("CONFIGURING", "pending"), ("", "pending"),
    ("RUNNING", "running"), ("COMPLETING", "running"), ("SUSPENDED", "running"),
])
def test_map_state(slurm, expected):
    assert map_state(slurm) == expected


def test_map_state_unknown():
    with pytest.raises(ValueError, match="unknown Slurm state"):
        map_state("MYSTERY")


# ---------------------------------------------------------------- the executor

def make_executor(host):
    sleeps: list[float] = []
    return RunExecutor(make_settings(), host, poll_seconds=7.0, sleep=sleeps.append), sleeps


def test_submit_writes_script_and_returns_handle():
    host = SlurmFakeHost()
    run = make_run()
    folder = prepare(host, run)
    ex, _ = make_executor(host)
    handle = ex.submit(folder)
    assert handle.job_id == "1001" and handle.run_id == "e1-r0001" and handle.folder == folder
    assert host.files[folder.job_script] == render_job_script(folder, run, OVERRIDES, make_settings(), SCENARIO_DIR)
    command, login = host.commands[-1]
    assert command == f"sbatch --parsable {folder.job_script}" and login is True


def test_submit_failure_raises():
    host = SlurmFakeHost(fail_sbatch={"e1-r0001"})
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    with pytest.raises(ExecutorError, match="invalid account"):
        ex.submit(folder)


def test_submit_bad_job_id_raises():
    host = SlurmFakeHost()
    folder = prepare(host, make_run())
    host_run = host.run
    host.run = lambda c, **k: CommandResult(0, "Submitted\n", "") if c.startswith("sbatch") else host_run(c, **k)
    ex, _ = make_executor(host)
    with pytest.raises(ExecutorError, match="no job id"):
        ex.submit(folder)


def test_state_is_mapped_and_uses_login_shell():
    host = SlurmFakeHost(states={"e1-r0001": ["PENDING", "RUNNING", "COMPLETED"]})
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    handle = ex.submit(folder)
    assert [ex.state(handle) for _ in range(4)] == ["pending", "running", "completed", "completed"]
    assert host.commands[-1] == ("sacct -j 1001 -X -n -P -o State,Start,End", True)


def test_wait_polls_until_the_end_and_finish_writes_completed_record():
    host = SlurmFakeHost(states={"e1-r0001": ["", "PENDING", "RUNNING", "RUNNING", "COMPLETED"]})
    run = make_run()
    folder = prepare(host, run)
    ex, sleeps = make_executor(host)
    record = ex.run(folder)
    assert sleeps == [7.0] * 4
    assert record.status == "completed" and record.message is None
    assert record.outputs == "e1/e1-r0001/outputs"
    assert record.slurm_job_id == "1001"
    assert record.code_version == "abc1234" and record.model_version == "model-test"
    assert record.start_time == datetime(2026, 12, 21, 10, 0, 0)
    assert record.end_time == datetime(2026, 12, 21, 10, 9, 30)
    assert from_yaml_text(host.files[folder.record_file], RunRecord) == record


def test_outputs_are_relative_to_runs_root():
    host = SlurmFakeHost()
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert folder.root == f"{RUNS_ROOT}/{record.outputs[:-len('/outputs')]}"
    assert not record.outputs.startswith("/")


def test_failed_run_message_is_the_end_of_the_err_file():
    host = SlurmFakeHost(states={"e1-r0001": ["RUNNING", "FAILED"]})
    folder = prepare(host, make_run())
    err = "\n".join(f"line {i}" for i in range(1, 31))
    host.files[f"{folder.root}/slurm-1001.err"] = err + "\n"
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert record.status == "failed" and record.outputs is None
    assert record.message.splitlines() == [f"line {i}" for i in range(11, 31)]
    assert from_yaml_text(host.files[folder.record_file], RunRecord).status == "failed"


@pytest.mark.parametrize("err", [None, "", "  \n"])
def test_failed_run_without_err_text_uses_the_slurm_state(err):
    host = SlurmFakeHost(states={"e1-r0001": ["TIMEOUT"]})
    folder = prepare(host, make_run())
    if err is not None:
        host.files[f"{folder.root}/slurm-1001.err"] = err
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert record.status == "failed" and "TIMEOUT" in record.message


def test_cancelled_run():
    host = SlurmFakeHost(states={"e1-r0001": ["PENDING", "CANCELLED by 77"]})
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert record.status == "cancelled" and record.outputs is None
    assert "CANCELLED" in record.message
    assert host.exists(folder.record_file)


def test_finish_before_the_end_raises():
    host = SlurmFakeHost(states={"e1-r0001": ["RUNNING"]})
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    handle = ex.submit(folder)
    with pytest.raises(ExecutorError, match="has not ended"):
        ex.finish(handle)


def test_missing_build_info_gives_no_model_version():
    host = SlurmFakeHost()
    folder = prepare(host, make_run(), build_info=False)
    ex, _ = make_executor(host)
    assert ex.run(folder).model_version is None


def test_failure_record_is_written():
    host = SlurmFakeHost()
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    record = ex.failure_record(folder, "boom")
    assert record.status == "failed" and record.message == "boom" and record.code_version == "abc1234"
    assert "boom" in host.files[folder.record_file]


def test_failure_record_when_run_file_is_missing():
    host = SlurmFakeHost()
    ex, _ = make_executor(host)
    record = ex.failure_record(folder_of(make_run()), "no run file")
    assert record.status == "failed" and record.code_version == "unknown"


def test_no_personal_data_in_the_script():
    run = make_run()
    text = render_job_script(folder_of(run), run, OVERRIDES, make_settings(), SCENARIO_DIR)
    assert "ssh" not in text.lower()
    assert Strategy() is not None  # keeps the import used
