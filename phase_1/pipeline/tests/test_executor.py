"""Tests of the Slurm script, the sacct parsing and the run executor. No ssh, sbatch or sacct is called."""
from __future__ import annotations

import os
import posixpath
import re
import shlex
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from zrt.builder.appliers import Override, RunnerOption
from zrt.builder.builder import RunFolder
from zrt.data import (
    PersonalSettings, Resources, RunFile, RunRecord, RunSettings, ScenarioRef, Strategy,
    from_yaml_text, to_yaml_text,
)
from zrt.executor import ExecutorError, RunExecutor, clean_message, map_state, parse_sacct, render_job_script
from zrt.hosts import CommandResult, HostError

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
        self.head = "abc1234deadbeef"  # the jar's repository
        self.tag = "model-test"  # the model clone
        self.sacct_errors: list[Exception] = []  # raised by the next sacct calls, one each
        self.job_errors: dict[str, list[Exception]] = {}  # the same, only for the sacct calls of one job

    def run(self, command, *, login_shell=False, check=True, timeout=None):
        self.commands.append((command, login_shell))
        if "rev-parse HEAD" in command:
            return CommandResult(0, self.head + "\n", "")
        if "describe --tags --exact-match" in command:
            return CommandResult(0, self.tag + "\n", "")
        if command.startswith("TZ=UTC sacct") and self.sacct_errors:
            raise self.sacct_errors.pop(0)
        m_err = re.match(r"TZ=UTC sacct -j (\d+)", command)
        if m_err and self.job_errors.get(m_err.group(1)):
            raise self.job_errors[m_err.group(1)].pop(0)
        if command.startswith("sbatch --parsable "):
            script = command.split(" ", 2)[2].strip("'")
            run_id = posixpath.basename(posixpath.dirname(script))
            if run_id in self.fail_sbatch:
                return CommandResult(1, "", "sbatch: error: invalid account")
            job = str(self.next_id)
            self.next_id += 1
            self.jobs[job] = list(self.states.get(run_id, DEFAULT_STATES))
            return CommandResult(0, f"{job};cluster\n", "")
        m = re.match(r"TZ=UTC sacct -j (\d+) -X -n -P -o State,Start,End$", command)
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

    def get(self, remote, local):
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
        'OUT="$SCRATCH/zrt_runs/e1/e1-r0001/output-$SLURM_JOB_ID"',
        f'mkdir -p "$OUT" "{root}/work" "{root}/outputs"',
        f'cd "{root}/work"',
        "java -Djava.awt.headless=true -Xmx100g -jar $HOME/codesign_zurich/switzerland/target/switzerland.jar \\",
        f'  --config-path "{SCENARIO_DIR}/zurich_config.xml" \\',
        '  --config:controller.outputDirectory "$OUT" \\',
        "  --config:controller.lastIteration 2 \\",
        "  --config:global.randomSeed 1 \\",
        "  --config:eqasim:networkCalibration.calibrate agent,subpopulations \\",
        "  --config:some.text 'it'\"'\"'s a value'",
        f'cd "$OUT" && for f in modestats.csv; do if [ -e "$f" ]; then mkdir -p "{root}/outputs/""$(dirname "$f")"; '
        f'cp -a "$f" "{root}/outputs/""$f"; fi; done',
        f'cd "$OUT" && for f in ITERS/it.2/*.csv; do if [ -e "$f" ]; then mkdir -p "{root}/outputs/""$(dirname "$f")"; '
        f'cp -a "$f" "{root}/outputs/""$f"; fi; done',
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


@pytest.mark.parametrize("pattern", ["a b.csv", "x;rm -rf y", "$(id)", "../up/*.csv", "a/../b", "q'x", "a`b`",
                                     "/etc/passwd", "/*.csv", "..", "a/..", ""])
def test_script_rejects_bad_patterns(pattern):
    run = make_run(outputs_to_keep=[pattern])
    with pytest.raises(ValueError, match="outputs_to_keep") as err:
        render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    assert f"'{pattern}'" in str(err.value)


def test_script_rejects_bad_override_key_and_account():
    run = make_run()
    with pytest.raises(ValueError, match="override key"):
        render_job_script(folder_of(run), run, [Override("a b", "1", "t")], make_settings(), SCENARIO_DIR)
    with pytest.raises(ValueError, match="account"):
        render_job_script(folder_of(run), run, [], make_settings(euler_share="x;y"), SCENARIO_DIR)


# ---------------------------------------------------------------- runner options

OPTIONS = [
    RunnerOption("drt-vehicles", "/home/u/zrt_runs/e1/e1-r0001/files/fleet.xml", "fleet_size"),
    RunnerOption("mode-parameter:toy.asc", "-1.5", "test"),
    RunnerOption("cost-parameter:toyFare", "it's $HOME; a value", "test"),
]


def test_script_option_lines_follow_the_overrides_and_are_quoted():
    run = make_run(outputs_to_keep=[])
    text = render_job_script(folder_of(run), run, OVERRIDES, make_settings(), SCENARIO_DIR, OPTIONS)
    lines = text.splitlines()
    first = next(i for i, line in enumerate(lines) if line.startswith("  --drt-vehicles "))
    assert lines[first - 1].startswith("  --config:some.text ") and lines[first - 1].endswith(" \\")
    assert lines[first:] == [
        "  --drt-vehicles /home/u/zrt_runs/e1/e1-r0001/files/fleet.xml \\",
        "  --mode-parameter:toy.asc -1.5 \\",
        "  --cost-parameter:toyFare " + shlex.quote("it's $HOME; a value"),
    ]


def test_script_option_lines_come_before_the_copy_of_the_outputs():
    run = make_run()
    lines = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR, OPTIONS[:1]).splitlines()
    at = lines.index("  --drt-vehicles /home/u/zrt_runs/e1/e1-r0001/files/fleet.xml")   # no continuation
    assert lines[at - 1] == '  --config:controller.outputDirectory "$OUT" \\'
    assert lines[at + 1].startswith('cd "$OUT" && for f in ')


@pytest.mark.parametrize("name, value, message", [
    ("config:a.b", "1", "runner option 'config:a.b'"),
    ("mode-parameter:a b", "1", "runner option 'mode-parameter:a b'"),
    ("drt-vehicles", "x\ny", "runner option 'drt-vehicles'"),
    ("drt-vehicles", "x\ry", "line break"),
])
def test_script_rejects_bad_runner_options(name, value, message):
    run = make_run()
    with pytest.raises(ValueError, match=message):
        render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR, [RunnerOption(name, value, "t")])


def test_submit_passes_the_runner_options_of_the_folder():
    host = SlurmFakeHost()
    run = make_run()
    folder = prepare(host, run)
    host.files[folder.runner_options_file] = yaml.safe_dump(
        [{"name": o.name, "value": o.value, "source": o.source} for o in OPTIONS], sort_keys=False)
    make_executor(host)[0].submit(folder)
    assert host.files[folder.job_script] == render_job_script(folder, run, OVERRIDES, make_settings(), SCENARIO_DIR,
                                                              OPTIONS)
    assert "  --mode-parameter:toy.asc -1.5 \\" in host.files[folder.job_script]


def test_submit_of_a_folder_without_runner_options_still_works():
    """A run folder built before the runner options has no runner_options.yaml."""
    host = SlurmFakeHost()
    run = make_run()
    folder = prepare(host, run)
    assert folder.runner_options_file not in host.files
    make_executor(host)[0].submit(folder)
    script = host.files[folder.job_script]
    assert "--config:some.text " in script
    assert "--drt-vehicles" not in script and "-parameter:" not in script


# ---------------------------------------------------------------- sacct and states

def test_parse_sacct():
    state, start, end = parse_sacct("COMPLETED|2026-12-21T10:00:00|2026-12-21T10:09:30\n")
    assert state == "COMPLETED"
    assert start == datetime(2026, 12, 21, 10, 0, 0, tzinfo=timezone.utc)
    assert end == datetime(2026, 12, 21, 10, 9, 30, tzinfo=timezone.utc)
    assert start.utcoffset() == timedelta(0) and end.utcoffset() == timedelta(0)


def test_parse_sacct_converts_an_aware_time_to_utc():
    _, start, _ = parse_sacct("COMPLETED|2026-12-21T12:10:07+01:00|Unknown\n")
    assert start == datetime(2026, 12, 21, 11, 10, 7, tzinfo=timezone.utc) and start.utcoffset() == timedelta(0)


def test_run_record_times_keep_the_offset_in_yaml_and_old_records_load():
    t = datetime(2026, 12, 21, 11, 10, 7, tzinfo=timezone.utc)
    record = RunRecord(run_id="r", status="completed", code_version="abc1234", start_time=t, end_time=t)
    text = to_yaml_text(record)
    assert re.search(r"start_time: '?2026-12-21T11:10:07(Z|\+00:00)'?", text)
    back = from_yaml_text(text, RunRecord)
    assert back == record and back.start_time.utcoffset() == timedelta(0)
    old = from_yaml_text("run_id: r\nstatus: completed\ncode_version: abc1234\nstart_time: 2026-12-21T12:10:07\n",
                         RunRecord)
    assert old.start_time == datetime(2026, 12, 21, 12, 10, 7) and old.start_time.tzinfo is None


def test_parse_sacct_unknown_times_and_first_line_only():
    assert parse_sacct("PENDING|Unknown|Unknown\n") == ("PENDING", None, None)
    assert parse_sacct("RUNNING|2026-12-21T10:00:00|Unknown\nFAILED|x|y\n") == (
        "RUNNING", datetime(2026, 12, 21, 10, 0, 0, tzinfo=timezone.utc), None)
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
    assert any("git -C /home/u/codesign_zurich rev-parse HEAD" in c for c, _ in host.commands)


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
    assert host.commands[-1] == ("TZ=UTC sacct -j 1001 -X -n -P -o State,Start,End", True)
    assert host.commands[-1][0].startswith("TZ=UTC ")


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
    assert record.start_time == datetime(2026, 12, 21, 10, 0, 0, tzinfo=timezone.utc)
    assert record.end_time == datetime(2026, 12, 21, 10, 9, 30, tzinfo=timezone.utc)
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


def _bash():
    import shutil
    exe = shutil.which("bash") or "C:/Program Files/Git/bin/bash.exe"
    return exe


def _run_copy_lines(tmp_path, patterns):
    """Run the rendered copy lines with bash on the job output folder `out`, into `run/outputs`."""
    import shutil
    import subprocess
    if shutil.which("bash") is None and not Path(_bash()).exists():
        pytest.skip("no bash")
    root = (tmp_path / "run").as_posix()
    (tmp_path / "run" / "outputs").mkdir(parents=True, exist_ok=True)
    run = make_run(outputs_to_keep=patterns)
    folder = RunFolder(root=root, experiment="e1", run_id="e1-r0001")
    text = render_job_script(folder, run, [], make_settings(), SCENARIO_DIR)
    loops = [ln for ln in text.splitlines() if "cp -a" in ln]
    assert len(loops) == len(patterns)
    out = (tmp_path / "out").as_posix()
    script = "set -euo pipefail\nOUT='" + out + "'\n" + "\n".join(loops) + "\necho done\n"
    return subprocess.run([_bash(), "-c", script], capture_output=True, text=True)


def _outputs(tmp_path, files):
    for rel, content in files.items():
        path = tmp_path / "out" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def test_rendered_copy_loop_keeps_nested_folders(tmp_path):
    """Run the rendered loops with bash: ITERS/it.2/x.csv lands in outputs/ITERS/it.2/x.csv."""
    _outputs(tmp_path, {"modestats.csv": "m", "ITERS/it.2/x.csv": "2", "ITERS/it.3/x.csv": "3"})
    done = _run_copy_lines(tmp_path, ["modestats.csv", "ITERS/it.*/x.csv", "absent/*.csv"])
    assert done.returncode == 0 and done.stdout.strip() == "done", done.stderr
    kept = tmp_path / "run" / "outputs"
    assert (kept / "modestats.csv").read_text() == "m"
    assert (kept / "ITERS" / "it.2" / "x.csv").read_text() == "2"
    assert (kept / "ITERS" / "it.3" / "x.csv").read_text() == "3"
    assert not (kept / "absent").exists()


def test_rendered_copy_loop_uses_no_option_of_gnu_cp_only():
    """The cp of macOS has no --parents."""
    run = make_run()
    assert "--parents" not in render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)


def test_rendered_copy_loop_accepts_a_pattern_without_match(tmp_path):
    (tmp_path / "out").mkdir()
    done = _run_copy_lines(tmp_path, ["absent.csv", "absent/*.csv"])
    assert done.returncode == 0 and done.stdout.strip() == "done", done.stderr


@pytest.mark.parametrize("files, patterns, blocker", [
    # a file where the folder of the first match must be created; the second match copies fine
    ({"a/x.csv": "1", "b/x.csv": "2"}, ["*/x.csv"], "a"),
    # a folder that cannot be created, for the last pattern of the script
    ({"m.csv": "m", "ITERS/it.2/x.csv": "2"}, ["m.csv", "ITERS/it.2/x.csv"], "ITERS"),
])
def test_rendered_copy_loop_fails_when_a_copy_fails(tmp_path, files, patterns, blocker):
    _outputs(tmp_path, files)
    (tmp_path / "run" / "outputs").mkdir(parents=True)
    (tmp_path / "run" / "outputs" / blocker).write_text("in the way")
    done = _run_copy_lines(tmp_path, patterns)
    assert done.returncode != 0 and "done" not in done.stdout, done.stderr


def test_rendered_copy_loop_fails_when_cp_fails(tmp_path):
    """A folder of the same name as the kept file, with a folder inside in the way: cp cannot write."""
    _outputs(tmp_path, {"m.csv": "m", "n.csv": "n"})
    (tmp_path / "run" / "outputs" / "m.csv" / "m.csv").mkdir(parents=True)
    done = _run_copy_lines(tmp_path, ["*.csv"])
    assert done.returncode != 0 and "done" not in done.stdout, done.stderr


def test_output_folder_is_new_for_each_job():
    run = make_run()
    text = render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    assert 'OUT="$SCRATCH/zrt_runs/e1/e1-r0001/output-$SLURM_JOB_ID"' in text


@pytest.mark.parametrize("jar", ["$HOME/a b/x.jar", "$HOME/../x.jar", "x.jar;rm", "$(id)", "a\nb.jar"])
def test_script_rejects_bad_jar_path(jar):
    run = make_run()
    with pytest.raises(ValueError, match="jar_path"):
        render_job_script(folder_of(run), run, [], make_settings(jar_path=jar), SCENARIO_DIR)


def test_script_rejects_line_breaks_and_unsafe_paths():
    run = make_run()
    with pytest.raises(ValueError, match="line break"):
        render_job_script(folder_of(run), run, [Override("a.b", "x\ny", "t")], make_settings(), SCENARIO_DIR)
    with pytest.raises(ValueError, match="line break"):
        render_job_script(folder_of(run), run, [Override("a.b", "x\ry", "t")], make_settings(), SCENARIO_DIR)
    with pytest.raises(ValueError):
        render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR + "\nx")
    bad = RunFolder(root=f"{RUNS_ROOT}/e 1/r\n#SBATCH --x", experiment="e1", run_id="r")
    with pytest.raises(ValueError, match="run folder"):
        render_job_script(bad, run, [], make_settings(), SCENARIO_DIR)
    run.scenario.config = "../x.xml"
    with pytest.raises(ValueError, match="scenario.config"):
        render_job_script(folder_of(run), run, [], make_settings(), SCENARIO_DIR)
    with pytest.raises(ValueError, match="outputs_to_keep"):
        r2 = make_run(outputs_to_keep=["a.csv\n"])
        render_job_script(folder_of(r2), r2, [], make_settings(), SCENARIO_DIR)


# ---------------------------------------------------------------- jar and model checks

def test_submit_refuses_a_jar_at_another_commit():
    host = SlurmFakeHost()
    host.head = "9999999aaaa"
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    with pytest.raises(ExecutorError, match="9999999aaaa.*abc1234"):
        ex.submit(folder)
    assert not any(c.startswith("sbatch") for c, _ in host.commands)


def test_submit_accepts_a_shorter_head_that_prefixes_the_version():
    host = SlurmFakeHost()
    host.head = "abc1234"
    folder = prepare(host, make_run(code_version="abc1234def"))
    ex, _ = make_executor(host)
    assert ex.submit(folder).job_id == "1001"


def test_submit_refuses_a_model_clone_at_another_tag():
    host = SlurmFakeHost()
    host.tag = "model-other"
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    with pytest.raises(ExecutorError, match="model-other.*model-test"):
        ex.submit(folder)
    assert not any(c.startswith("sbatch") for c, _ in host.commands)


# ---------------------------------------------------------------- messages and polling

def test_message_has_no_home_or_scratch_folder():
    host = SlurmFakeHost(states={"e1-r0001": ["FAILED"]})
    folder = prepare(host, make_run())
    host.files[f"{folder.root}/slurm-1001.err"] = (
        "Exception in /home/u/codesign_zurich/x.java\nwrote /scratch/u/zrt_runs/e1/out\n")
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert "/home/u" not in record.message and "/scratch/u" not in record.message
    assert "$HOME/codesign_zurich/x.java" in record.message and "$SCRATCH/zrt_runs/e1/out" in record.message
    failed = ex.failure_record(folder, "no file /home/u/a")
    assert failed.message == "no file $HOME/a"


def test_message_names_the_runs_root_inside_the_scratch_folder():
    host = SlurmFakeHost()
    settings = make_settings(runs_root="$SCRATCH/zrt_runs")
    message = clean_message("no file /scratch/u/zrt_runs/e1/x, see /scratch/u/y", host, settings)
    assert message == "no file <runs_root>/e1/x, see $SCRATCH/y"


def test_message_names_the_folders_of_the_settings_in_a_group_storage():
    settings = make_settings(runs_root="/work/g/u/runs", scenario_dir="/work/g/u/model/scenario/",
                             jar_path="/work/g/u/code/switzerland/target/x.jar")
    message = clean_message("/work/g/u/model/scenario/a.xml, /work/g/u/model/b, /work/g/u/code/c, /work/g/u/runs/d, "
                            "/home/u/e", SlurmFakeHost(), settings)
    assert message == "<scenario_dir>/a.xml, <model clone>/b, <jar repository>/c, <runs_root>/d, $HOME/e"
    inside = make_settings(scenario_dir="$HOME/model/scenario")      # a folder in the home keeps its place there
    assert clean_message("/home/u/model/x", SlurmFakeHost(), inside) == "$HOME/model/x"


def _as_git_bash(path: Path) -> str:
    """The path as a program of Git Bash writes it on Windows: /c for the drive C."""
    return re.sub("^([A-Za-z]):", lambda m: "/" + m[1].lower(), path.as_posix())


@pytest.mark.parametrize("write", [str, lambda p: repr(str(p))[1:-1], Path.as_posix, _as_git_bash],
                         ids=["as the system writes it", "quoted", "with slashes", "as Git Bash writes it"])
@pytest.mark.parametrize("host", [SlurmFakeHost(), None], ids=["with a host", "without a host"])
def test_message_names_the_folders_of_this_computer(write, host):
    home = Path(os.path.expanduser("~"))
    other = Path(f"{home}x")                      # the home of somebody whose name begins in the same way
    settings = make_settings(results_store_dir=str(home / "store"), local_cache_dir="~/.cache/zrt")
    paths = [home / "a.py", home / "store" / "b", home / ".cache" / "zrt" / "c", other / "d"]
    message = clean_message("; ".join(f"no file '{write(p)}'" for p in paths), host, settings)
    expected = ["~/a.py", "<results_store_dir>/b", "<local_cache_dir>/c", write(other / "d")]
    assert re.sub(r"[\\/]+", "/", message) == re.sub(r"[\\/]+", "/", "; ".join(f"no file '{p}'" for p in expected))


def test_polling_errors_are_retried_then_the_run_completes():
    host = SlurmFakeHost(states={"e1-r0001": ["RUNNING", "COMPLETED"]})
    folder = prepare(host, make_run())
    ex, sleeps = make_executor(host)
    handle = ex.submit(folder)
    host.sacct_errors = [HostError("ssh failed")] * 3
    record = ex.wait(handle)
    assert record.status == "completed"
    assert len(sleeps) >= 4


def test_an_outage_of_an_hour_does_not_cancel_the_run_and_logs_little(caplog):
    host = SlurmFakeHost()
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    handle = ex.submit(folder)
    host.sacct_errors = [HostError("ssh failed")] * 61
    record = ex.wait(handle)
    assert record.status == "completed"
    assert not any(c == "scancel 1001" for c, _ in host.commands)
    logged = [r.getMessage() for r in caplog.records if "polling job" in r.getMessage()]
    assert len(logged) == 2 and "(1 of 1440)" in logged[0] and "(60 of 1440)" in logged[1]


def test_ten_polling_errors_in_a_row_fail_the_run_and_try_to_cancel(monkeypatch):
    monkeypatch.setattr("zrt.executor.executor.MAX_POLL_ERRORS", 10)
    host = SlurmFakeHost()
    folder = prepare(host, make_run())
    ex, sleeps = make_executor(host)
    handle = ex.submit(folder)
    host.sacct_errors = [HostError("ssh failed")] * 10
    record = ex.wait(handle)
    assert record.status == "failed" and "ssh failed" in record.message
    assert len(sleeps) == 9
    assert any(c == "scancel 1001" for c, _ in host.commands)
    assert record.slurm_job_id == "1001"
    assert from_yaml_text(host.files[folder.record_file], RunRecord).slurm_job_id == "1001"


def test_an_error_that_is_not_of_the_host_fails_the_run_after_ten_polls(caplog):
    host = SlurmFakeHost(states={"e1-r0001": ["COMPLETED"]})
    folder = prepare(host, make_run())
    ex, sleeps = make_executor(host)
    handle = ex.submit(folder)
    host.sacct_errors = [HostError("ssh failed")] * 20        # an outage first: its errors count apart
    host.files[folder.build_info_file] = "model_version: [not closed"
    record = ex.wait(handle)
    assert record.status == "failed" and record.message.startswith("polling failed 10 times")
    assert len(sleeps) == 29
    logged = [r.getMessage() for r in caplog.records if "polling job" in r.getMessage()]
    assert len(logged) == 2 and "(1 of 1440)" in logged[0] and "(1 of 10)" in logged[1]


def test_unknown_slurm_state_counts_as_running():
    host = SlurmFakeHost(states={"e1-r0001": ["REVOKED", "REVOKED", "COMPLETED"]})
    folder = prepare(host, make_run())
    ex, sleeps = make_executor(host)
    handle = ex.submit(folder)
    assert ex.state(handle) == "running"
    record = ex.wait(handle)
    assert record.status == "completed"


def test_no_personal_data_in_the_script():
    """The script holds no personal value of the settings.

    It does hold the paths that the job needs: the run folder under runs_root, scenario_dir and the jar (as `$HOME/...`,
    not expanded). They lie outside the personal folder here, so that every other value can be looked for.
    """
    home = "/cluster/home/zz-person"
    personal = dict(euler_user="zz-person", ssh_auth_sock=f"{home}/.ssh/zz-agent.sock",
                    results_store_dir=f"{home}/zz-store", local_cache_dir=f"{home}/zz-cache")
    host = SlurmFakeHost()
    host.expand = lambda path: path.replace("$HOME", home)
    folder = prepare(host, make_run())
    RunExecutor(make_settings(**personal), host).submit(folder)
    text = host.files[folder.job_script]
    assert "$HOME/codesign_zurich" in text and SCENARIO_DIR in text and folder.root in text
    for value in (home, *personal.values()):
        assert value not in text, value
    assert Strategy() is not None  # keeps the import used


# ---------------------------------------------------------------- polling without an answer

class TimedHost(SlurmFakeHost):
    """Records the time-out of each Slurm command; sbatch can stay without an answer."""

    def __init__(self, sbatch_error: Exception | None = None, **kwargs):
        super().__init__(**kwargs)
        self.sbatch_error = sbatch_error
        self.timeouts: dict[str, list[float | None]] = {"sbatch": [], "sacct": []}

    def run(self, command, *, login_shell=False, check=True, timeout=None):
        for name in self.timeouts:
            if f"{name} " in command:
                self.timeouts[name].append(timeout)
        if command.startswith("sbatch") and self.sbatch_error is not None:
            self.commands.append((command, login_shell))
            raise self.sbatch_error
        return super().run(command, login_shell=login_shell, check=check, timeout=timeout)


def test_sbatch_and_sacct_have_a_time_out():
    host = TimedHost(states={"e1-r0001": ["COMPLETED"]})
    ex, _ = make_executor(host)
    assert ex.run(prepare(host, make_run())).status == "completed"
    assert host.timeouts["sbatch"] == [300] and set(host.timeouts["sacct"]) == {120}


def test_sbatch_without_an_answer_gives_a_failed_record_and_no_second_submission():
    host = TimedHost(sbatch_error=subprocess.TimeoutExpired("ssh", 300))
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert record.status == "failed" and record.slurm_job_id is None
    assert "did not come" in record.message and "job may run" in record.message
    assert "squeue -u $USER -n zrt-e1-r0001" in record.message
    assert "the next submission of this run looks for it and uses it" in record.message
    assert len([c for c, _ in host.commands if c.startswith("sbatch")]) == 1


def test_sbatch_with_an_error_of_the_host_names_it_in_the_failed_record():
    host = TimedHost(sbatch_error=HostError("the connection was closed"))
    folder = prepare(host, make_run())
    ex, _ = make_executor(host)
    record = ex.run(folder)
    assert record.status == "failed" and record.slurm_job_id is None
    assert "failed on the host: the connection was closed." in record.message and "job may run" in record.message
    assert "time-out" not in record.message and "did not come" not in record.message
    assert "squeue -u $USER -n zrt-e1-r0001" in record.message
    assert "the next submission of this run looks for it and uses it" in record.message
    assert len([c for c, _ in host.commands if c.startswith("sbatch")]) == 1


# ---------------------------------------------------------------- a job that is in the queue already

BUILT_AT = "2026-12-31T10:00:00+00:00"


class QueueHost(SlurmFakeHost):
    """Answers squeue with the lines of `queued`; `lose_answer` makes sbatch accept the job and stay silent."""

    def __init__(self) -> None:
        super().__init__()
        self.queued: list[tuple[str, str, str, str]] = []     # job id, state, job script, comment
        self.failing: set[str] = set()                        # the commands that end with an error
        self.lose_answer = False

    def run(self, command, *, login_shell=False, check=True, timeout=None):
        name = command.split(" ", 1)[0]
        if name in self.failing:
            self.commands.append((command, login_shell))
            return CommandResult(1, "", f"{name}: error: not now")
        if name == "squeue":
            self.commands.append((command, login_shell))
            return CommandResult(0, "".join("|".join(job) + "\n" for job in self.queued), "")
        if name == "sbatch" and self.lose_answer:
            self.commands.append((command, login_shell))
            self.queued.append(("900", "PENDING", command.split(" ", 2)[2].strip("'"), BUILT_AT))
            raise subprocess.TimeoutExpired(command, 300)
        return super().run(command, login_shell=login_shell, check=check, timeout=timeout)

    def sent(self, name: str) -> list[str]:
        return [c for c, _ in self.commands if c.startswith(f"{name} ")]


def queue_setup() -> tuple[QueueHost, RunFolder, RunExecutor]:
    host = QueueHost()
    folder = prepare(host, make_run())
    host.files[folder.build_info_file] = yaml.safe_dump({"model_version": "model-test", "built_at": BUILT_AT})
    return host, folder, make_executor(host)[0]


def test_squeue_is_asked_before_sbatch_and_the_job_carries_the_build_time():
    host, folder, ex = queue_setup()
    ex.submit(folder)
    assert host.sent("squeue") == ['squeue -h -u "$USER" -n zrt-e1-r0001 -o "%i|%T|%o|%k"']
    names = [c.split(" ", 1)[0] for c, _ in host.commands]
    assert names.index("squeue") < names.index("sbatch")
    assert f"#SBATCH --comment={BUILT_AT}\n" in host.files[folder.job_script]


def test_a_job_of_the_same_build_is_used():
    host, folder, ex = queue_setup()
    host.queued = [("77", "RUNNING", folder.job_script, BUILT_AT)]
    handle = ex.submit(folder)
    assert handle.job_id == "77" and handle.folder == folder
    assert not host.sent("sbatch") and not host.sent("scancel") and folder.job_script not in host.files


def test_a_job_that_is_starting_is_used():
    host, folder, ex = queue_setup()
    host.queued = [("77", "CONFIGURING", folder.job_script, BUILT_AT)]
    assert ex.submit(folder).job_id == "77"
    assert not host.sent("sbatch")


def test_a_job_that_is_ending_is_neither_used_nor_cancelled():
    host, folder, ex = queue_setup()
    host.queued = [("77", "COMPLETING", folder.job_script, BUILT_AT)]
    assert ex.submit(folder).job_id == "1001"
    assert not host.sent("scancel") and len(host.sent("sbatch")) == 1


@pytest.mark.parametrize("comment", ["2026-12-30T08:00:00+00:00", "(null)"])
def test_a_job_of_another_build_is_cancelled_and_a_new_one_is_submitted(comment):
    host, folder, ex = queue_setup()
    host.queued = [("77", "PENDING", folder.job_script, comment)]
    assert ex.submit(folder).job_id == "1001"
    assert host.sent("scancel") == ["scancel 77"] and len(host.sent("sbatch")) == 1


def test_a_second_job_of_the_same_build_is_cancelled():
    host, folder, ex = queue_setup()
    host.queued = [("77", "RUNNING", folder.job_script, BUILT_AT), ("78", "PENDING", folder.job_script, BUILT_AT)]
    assert ex.submit(folder).job_id == "77"
    assert host.sent("scancel") == ["scancel 78"] and not host.sent("sbatch")


def test_a_job_of_the_same_name_in_another_folder_stays():
    host, folder, ex = queue_setup()
    host.queued = [("77", "RUNNING", "/home/u/other/e1/e1-r0001/job.sbatch", BUILT_AT)]
    assert ex.submit(folder).job_id == "1001"
    assert not host.sent("scancel")


@pytest.mark.parametrize("command", ["squeue", "scancel"])
def test_a_failing_squeue_or_scancel_submits_nothing(command):
    host, folder, ex = queue_setup()
    host.queued = [("77", "PENDING", folder.job_script, "(null)")]
    host.failing = {command}
    with pytest.raises(ExecutorError, match=f"{command}.*not now"):
        ex.submit(folder)
    assert not host.sent("sbatch") and folder.job_script not in host.files


@pytest.mark.parametrize("comment", [BUILT_AT, "(null)"])
@pytest.mark.parametrize("job_id", ["", "77_[1-5]", "77; echo x"])
def test_a_job_id_of_squeue_that_is_no_number_is_neither_used_nor_cancelled(job_id, comment):
    host, folder, ex = queue_setup()
    host.queued = [(job_id, "PENDING", folder.job_script, comment)]
    with pytest.raises(ExecutorError, match="squeue gave no job id for run 'e1-r0001'"):
        ex.submit(folder)
    assert not host.sent("scancel") and not host.sent("sbatch") and folder.job_script not in host.files


def test_after_a_lost_answer_of_sbatch_the_next_submission_uses_the_job():
    host, folder, ex = queue_setup()
    host.lose_answer = True
    with pytest.raises(ExecutorError, match="job may run"):
        ex.submit(folder)
    assert ex.submit(folder).job_id == "900"
    assert len(host.sent("sbatch")) == 1 and not host.sent("scancel")


def test_script_comment_is_the_build_time_and_other_text_is_refused():
    run = make_run()
    folder = folder_of(run)
    lines = render_job_script(folder, run, [], make_settings(), SCENARIO_DIR, built_at=BUILT_AT).splitlines()
    assert lines[2] == f"#SBATCH --comment={BUILT_AT}"
    assert lines[:2] + lines[3:] == render_job_script(folder, run, [], make_settings(), SCENARIO_DIR).splitlines()
    for bad in ("2026-12-31 10:00", "x\n#SBATCH --x", ""):
        with pytest.raises(ValueError, match="built_at"):
            render_job_script(folder, run, [], make_settings(), SCENARIO_DIR, built_at=bad)


def test_empty_answers_of_sacct_end_after_the_limit_of_the_host_errors(monkeypatch):
    monkeypatch.setattr("zrt.executor.executor.MAX_POLL_ERRORS", 30)
    host = SlurmFakeHost(states={"e1-r0001": [""]})
    folder = prepare(host, make_run())
    ex, sleeps = make_executor(host)
    record = ex.run(folder)
    assert record.status == "failed" and len(sleeps) == 29
    assert "polling failed 30 times: sacct does not know job 1001" in record.message
    assert ("scancel 1001", True) in host.commands


def test_a_few_empty_answers_after_the_submission_are_not_logged(caplog):
    host = SlurmFakeHost(states={"e1-r0001": ["", "", "", "COMPLETED"]})
    ex, _ = make_executor(host)
    assert ex.run(prepare(host, make_run())).status == "completed"
    assert "polling" not in caplog.text

