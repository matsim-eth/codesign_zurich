"""Tests of the command line with a fake host (illustrative values only)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
import yaml

from zrt.cli import main, make_host
from zrt.data import RunFile
from zrt.hosts import CommandResult, LocalHost

from fakes import FakeHost
from test_container import pilot

CONFIG = """<?xml version="1.0" ?>
<config>
  <module name="controller"><param name="lastIteration" value="10" /></module>
  <module name="global"><param name="randomSeed" value="1" /></module>
</config>
"""
SECRET = "/tmp/secret-agent.sock"
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ToyTax:
    name = "tax_rates"

    def apply(self, value, draft, context):
        draft.set("toy.tax", value, "tax_rates")


@pytest.fixture
def settings_file(tmp_path) -> Path:
    path = tmp_path / "settings.local.yaml"
    path.write_text(yaml.safe_dump({
        "euler_user": "someone", "ssh_auth_sock": SECRET, "runs_root": "/home/u/zrt_runs",
        "scenario_dir": "/home/u/model/scenario", "euler_share": "public"}))
    return path


@pytest.fixture
def host() -> FakeHost:
    h = FakeHost()
    h.files["/home/u/model/scenario/toy_config.xml"] = CONFIG
    h.respond(r"describe --tags", CommandResult(0, "model-v2\n", ""))
    h.respond(r"sbatch", CommandResult(0, "777\n", ""))
    return h


def run_file_path(tmp_path, knobs=None) -> Path:
    data = {
        "run_id": "r1", "experiment": "exp1", "reference_run": "exp1-ref",
        "scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "municipality": {"knobs": knobs or {}},
        "settings": {"sample_size": 0.01, "iterations": 5, "seed": 1, "code_version": "abcdef1",
                     "resources": {"cpus": 8, "mem_per_cpu_mb": 2560, "java_heap_gb": 10}},
    }
    path = tmp_path / "run.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def cli(settings_file, host, *args) -> int:
    return main(["--settings", str(settings_file), *args], host_factory=lambda name, s: host)


def test_settings_never_prints_personal_values(settings_file, host, capsys):
    assert cli(settings_file, host, "settings") == 0
    out = capsys.readouterr().out
    assert "ssh_auth_sock: set" in out and "euler_user: set" in out and "results_store_dir: not set" in out
    assert SECRET not in out and "someone" not in out and "/home/u" not in out


def test_missing_settings_file_is_an_error(tmp_path, host, capsys):
    assert main(["--settings", str(tmp_path / "none.yaml"), "settings"], host_factory=lambda n, s: host) == 1
    assert "settings.template.yaml" in capsys.readouterr().err


@pytest.mark.parametrize("content", [None, "unknown_key: 1\n", "euler_user: [\n"])
def test_validate_works_without_the_settings_file_and_with_a_broken_one(tmp_path, host, capsys, content):
    settings = tmp_path / "other.yaml"
    if content is not None:
        settings.write_text(content)
    assert cli(settings, host, "validate", "domains", str(EXAMPLES / "knob_domains.yaml")) == 0
    assert "OK" in capsys.readouterr().out


def test_container_build_needs_no_settings_file(tmp_path, host, monkeypatch, capsys):
    monkeypatch.setattr("zrt.container.image.build", lambda wheels: "toy-image")
    assert cli(tmp_path / "none.yaml", host, "container", "build") == 0
    assert "built toy-image" in capsys.readouterr().out


def test_report_with_an_experiments_root_needs_no_settings_file(tmp_path, host, monkeypatch, capsys):
    monkeypatch.setattr("zrt.cli.load_report_builder", lambda path: None)
    monkeypatch.setattr("zrt.cli.build_report", lambda builder, report_file, root: root)
    args = ["report", "report.yaml", "--report-builder", "a:B"]
    assert cli(tmp_path / "none.yaml", host, *args, "--experiments-root", str(tmp_path)) == 0
    assert cli(tmp_path / "none.yaml", host, *args) == 1
    assert "personal settings not found" in capsys.readouterr().err


def test_validate_run_domains_metrics_and_experiment(settings_file, host, capsys):
    assert cli(settings_file, host, "validate", "run", str(EXAMPLES / "run_file_robotaxi.yaml")) == 0
    assert cli(settings_file, host, "validate", "domains", str(EXAMPLES / "knob_domains.yaml")) == 0
    assert cli(settings_file, host, "validate", "metrics", str(EXAMPLES / "metric_definitions.yaml")) == 0
    assert cli(settings_file, host, "validate", "experiment", str(EXAMPLES / "experiment.yaml")) == 0
    assert capsys.readouterr().out.count("OK") == 4


def test_validate_names_the_bad_knob(settings_file, host, tmp_path, capsys):
    data = yaml.safe_load((EXAMPLES / "experiment.yaml").read_text())
    data["profiles"][0]["operator"]["knobs"]["fleet_size"] = 9999
    for name in ("knob_domains.yaml", "metric_definitions.yaml"):
        (tmp_path / name).write_text((EXAMPLES / name).read_text())
    path = tmp_path / "experiment.yaml"
    path.write_text(yaml.safe_dump(data))
    assert cli(settings_file, host, "validate", "experiment", str(path)) == 1
    error = capsys.readouterr().err
    assert "fleet_size" in error and "profile 1:" in error and "profile 0" not in error


def test_build_writes_the_run_folder(settings_file, host, tmp_path, capsys):
    path = run_file_path(tmp_path, {"tax_rates": 0.1})
    assert cli(settings_file, host, "build", str(path), "--applier", "test_cli:ToyTax") == 0
    assert "built /home/u/zrt_runs/exp1/r1" in capsys.readouterr().out
    assert "toy.tax" in host.files["/home/u/zrt_runs/exp1/r1/overrides.yaml"]
    run = yaml.safe_load(host.files["/home/u/zrt_runs/exp1/r1/run_file.yaml"])
    assert RunFile.model_validate(run).run_id == "r1"


def test_build_without_applier_names_the_knob(settings_file, host, tmp_path, capsys):
    path = run_file_path(tmp_path, {"service_area": ["z1"]})
    assert cli(settings_file, host, "build", str(path)) == 1
    assert "service_area" in capsys.readouterr().err


def test_build_twice_needs_overwrite(settings_file, host, tmp_path):
    path = run_file_path(tmp_path)
    assert cli(settings_file, host, "build", str(path)) == 0
    assert cli(settings_file, host, "build", str(path)) == 1
    assert cli(settings_file, host, "build", str(path), "--overwrite") == 0


def test_submit_then_run(settings_file, host, tmp_path, capsys):
    path = run_file_path(tmp_path)
    assert cli(settings_file, host, "build", str(path)) == 0
    assert cli(settings_file, host, "submit", "/home/u/zrt_runs/exp1/r1") == 0
    assert "job 777" in capsys.readouterr().out
    host.respond(r"sacct", CommandResult(0, "COMPLETED|2026-01-01T00:00:00|2026-01-01T01:00:00\n", ""))
    assert cli(settings_file, host, "run", str(path), "--overwrite") == 0
    assert "r1: completed" in capsys.readouterr().out


def test_a_call_that_the_host_does_not_answer_gives_an_error_line(settings_file, host, tmp_path, capsys):
    def no_answer(command):
        raise subprocess.TimeoutExpired(command, 120)

    assert cli(settings_file, host, "build", str(run_file_path(tmp_path))) == 0
    host.respond("squeue", no_answer)
    assert cli(settings_file, host, "submit", "/home/u/zrt_runs/exp1/r1") == 1
    err = capsys.readouterr().err
    assert err.startswith("error: Command 'squeue") and "timed out after 120 seconds" in err


@pytest.mark.parametrize("command", ["run", "submit"])
def test_a_failed_submission_gives_a_failed_record(settings_file, host, tmp_path, capsys, command):
    path = run_file_path(tmp_path)
    if command == "submit":
        assert cli(settings_file, host, "build", str(path)) == 0
    host.responses.clear()
    host.respond(r"describe --tags", CommandResult(0, "model-v2\n", ""))
    host.respond(r"sbatch", CommandResult(1, "", "sbatch: error: invalid account\n"))
    args = ["run", str(path)] if command == "run" else ["submit", "/home/u/zrt_runs/exp1/r1", "--wait"]
    assert cli(settings_file, host, *args) == 1
    out = capsys.readouterr().out
    assert "run r1: failed (" in out and "invalid account" in out
    record = yaml.safe_load(host.files["/home/u/zrt_runs/exp1/r1/run_record.yaml"])
    assert record["status"] == "failed" and "invalid account" in record["message"]


def test_a_failed_submission_keeps_the_record_of_an_earlier_job(settings_file, host, tmp_path, capsys):
    path = run_file_path(tmp_path)
    assert cli(settings_file, host, "build", str(path)) == 0
    record = "/home/u/zrt_runs/exp1/r1/run_record.yaml"
    host.files[record] = "status: completed\n"
    host.responses.clear()
    host.respond(r"describe --tags", CommandResult(0, "model-v2\n", ""))
    host.respond(r"sbatch", CommandResult(1, "", "sbatch: error: invalid account\n"))
    assert cli(settings_file, host, "submit", "/home/u/zrt_runs/exp1/r1", "--wait") != 0
    assert "invalid account" in capsys.readouterr().err
    assert host.files[record] == "status: completed\n"


def test_make_host():
    assert isinstance(make_host("local", None), LocalHost)
    with pytest.raises(ValueError, match="unknown host"):
        make_host("moon", None)
    with pytest.raises(ValueError, match="need --host game"):
        make_host("local", None, stop_after=3)


def _game_experiment_cli(tmp_path, monkeypatch, *options):
    """Run `zrt experiment --host game` with the flow replaced by a stub; return (exit code, the hosts made)."""
    from zrt import cli as cli_module

    class StubFlow:
        failed: list[str] = []
        results_dir = tmp_path / "results"

        def __init__(self, *a, **k):
            pass

        def run(self):
            return None

    monkeypatch.setattr(cli_module, "ExperimentFlow", StubFlow)
    hosts = []

    def factory(name, settings, **opts):
        hosts.append(make_host(name, settings, **opts))
        return hosts[-1]

    settings = tmp_path / "settings.yaml"
    settings.write_text(f"local_cache_dir: {(tmp_path / 'cache').as_posix()}\n", encoding="utf-8")
    code = main(["--settings", str(settings), "experiment", str(EXAMPLES / "game" / "experiment.yaml"), *options],
                host_factory=factory)
    return code, hosts


def test_experiment_game_host_accepts_fail_fraction_and_stop_after(tmp_path, monkeypatch):
    from zrt.game.host import GameHost

    code, hosts = _game_experiment_cli(tmp_path, monkeypatch, "--host", "game", "--fail-fraction", "0.2",
                                       "--stop-after", "5")
    assert code == 0 and isinstance(hosts[0], GameHost)
    assert (hosts[0].fail_fraction, hosts[0].stop_after, hosts[0].seed) == (0.2, 5, 0)    # seed: the search seed
    code, hosts = _game_experiment_cli(tmp_path, monkeypatch, "--host", "game")
    assert code == 0 and (hosts[0].fail_fraction, hosts[0].stop_after) == (0.0, None)


def test_each_game_experiment_has_its_own_job_folder(tmp_path, monkeypatch):
    import shutil

    other = tmp_path / "other"
    shutil.copytree(EXAMPLES / "game", other)
    text = (other / "experiment.yaml").read_text(encoding="utf-8").replace("experiment_id: game-quick",
                                                                           "experiment_id: game-other")
    (other / "experiment.yaml").write_text(text, encoding="utf-8")
    _, first = _game_experiment_cli(tmp_path, monkeypatch, "--host", "game")
    jobs = tmp_path / "cache" / "game" / "jobs"
    assert first[0].state_dir == jobs / "game-quick"
    from zrt import cli as cli_module
    hosts = []
    settings = tmp_path / "settings.yaml"
    code = cli_module.main(["--settings", str(settings), "experiment", str(other / "experiment.yaml"), "--host",
                            "game"], host_factory=lambda n, s, **o: hosts.append(make_host(n, s, **o)) or hosts[-1])
    assert code == 0 and hosts[0].state_dir == jobs / "game-other"


def test_a_resumed_game_host_does_not_see_the_jobs_of_another_folder(tmp_path):
    from zrt.game.host import GameHost
    from datetime import datetime, timezone

    a, b = GameHost(state_dir=tmp_path / "a"), GameHost(state_dir=tmp_path / "b")
    now = datetime.now(timezone.utc)
    a._states["1000"] = ("COMPLETED", now, now)
    a._save_job("1000")
    assert GameHost(state_dir=tmp_path / "a").run("sacct -j 1000 -X -n -P -o State,Start,End").returncode == 0
    assert GameHost(state_dir=tmp_path / "b").run("sacct -j 1000 -X -n -P -o State,Start,End",
                                                  check=False).returncode == 1
    assert next(GameHost(state_dir=tmp_path / "a")._jobs) == 1001 and next(b._jobs) == 1000


@pytest.mark.parametrize("option", [("--stop-after", "5"), ("--fail-fraction", "0.1")])
@pytest.mark.parametrize("host_name", ["local", "euler"])
def test_experiment_game_options_are_refused_with_another_host(tmp_path, monkeypatch, capsys, host_name, option):
    code, hosts = _game_experiment_cli(tmp_path, monkeypatch, "--host", host_name, *option)
    assert code == 1 and hosts == []
    assert "need --host game" in capsys.readouterr().err


# -- examples, results folder, exit codes, run folder ---------------------------------------------------

def test_every_example_file_validates(settings_file, host, capsys):
    for kind, name in (("run", "run_file_robotaxi.yaml"), ("run", "run_file_reference.yaml"),
                       ("domains", "knob_domains.yaml"), ("metrics", "metric_definitions.yaml"),
                       ("experiment", "experiment.yaml")):
        assert cli(settings_file, host, "validate", kind, str(EXAMPLES / name)) == 0, name
    assert capsys.readouterr().out.count("OK") == 5


def test_readme_build_examples_work_without_domains(settings_file, host, capsys):
    host.files["/home/u/model/scenario/robotaxi_example/zurich_drt_config.xml"] = CONFIG
    host.files["/home/u/model/scenario/zurich_config.xml"] = CONFIG
    assert cli(settings_file, host, "build", str(EXAMPLES / "run_file_robotaxi.yaml")) == 0
    assert cli(settings_file, host, "build", str(EXAMPLES / "run_file_reference.yaml")) == 0
    assert "built /home/u/zrt_runs/example-pilot/example-r0001" in capsys.readouterr().out


def test_settings_shows_the_cache_default(settings_file, host, capsys):
    assert cli(settings_file, host, "settings") == 0
    assert "local_cache_dir: default" in capsys.readouterr().out


def test_settings_prints_no_path(settings_file, host, capsys):
    assert cli(settings_file, host, "settings") == 0
    out = capsys.readouterr().out
    assert "jar_path: default" in out and "switzerland.jar" not in out


def test_experiment_without_results_folder_stops_with_a_clear_message(settings_file, host, capsys):
    assert cli(settings_file, host, "experiment", str(EXAMPLES / "experiment.yaml")) == 1
    assert "results_store_dir" in capsys.readouterr().err


def test_experiment_exit_code_and_count_of_failed_runs(settings_file, host, tmp_path, monkeypatch, capsys):
    import zrt.cli as cli_module

    seen = {}

    class FakeFlow:
        failed = ["x-r0001", "x-r0003"]
        results_dir = tmp_path

        def __init__(self, *a, results_dir=None, **kw):
            seen["results_dir"] = results_dir

        def run(self):
            return None

    monkeypatch.setattr(cli_module, "ExperimentFlow", FakeFlow)
    assert cli(settings_file, host, "experiment", str(EXAMPLES / "experiment.yaml"),
               "--results-dir", str(tmp_path)) == 1
    assert "2 run(s) of the pilot failed" in capsys.readouterr().out
    assert seen["results_dir"] == tmp_path
    FakeFlow.failed = []
    assert cli(settings_file, host, "experiment", str(EXAMPLES / "experiment.yaml")) == 0


def test_submit_refuses_a_folder_outside_runs_root(settings_file, host, tmp_path, capsys):
    path = run_file_path(tmp_path)
    assert cli(settings_file, host, "build", str(path)) == 0
    for name in [n for n in host.files if n.startswith("/home/u/zrt_runs/exp1/r1/")]:
        host.files[name.replace("/home/u/zrt_runs/exp1/r1", "/home/u/elsewhere/r1")] = host.files[name]
    assert cli(settings_file, host, "submit", "/home/u/elsewhere/r1") == 1
    assert "/home/u/zrt_runs/exp1/r1" in capsys.readouterr().err


@pytest.mark.parametrize("host_name", ["game", "euler"])
def test_the_game_file_is_an_input_of_a_game_experiment_only(tmp_path, monkeypatch, host_name):
    from zrt import cli as cli_module

    seen = {}

    class StubFlow:
        failed: list[str] = []
        results_dir = tmp_path / "results"

        def __init__(self, *a, **kw):
            seen.update(kw)

        def run(self):
            return None

    monkeypatch.setattr(cli_module, "ExperimentFlow", StubFlow)
    settings = tmp_path / "settings.yaml"
    settings.write_text(f"local_cache_dir: {(tmp_path / 'cache').as_posix()}\n", encoding="utf-8")
    code = main(["--settings", str(settings), "experiment", str(EXAMPLES / "game" / "experiment.yaml"), "--host",
                 host_name], host_factory=lambda n, s, **o: FakeHost())
    assert code == 0
    assert seen["extra_inputs"] == ({"game": EXAMPLES / "game" / "game.yaml"} if host_name == "game" else {})


@pytest.mark.parametrize("options, accepted", [((), False), (("--accept-platform",), True)])
def test_accept_platform_reaches_the_flow(tmp_path, monkeypatch, options, accepted):
    from zrt import cli as cli_module

    seen = {}

    class StubFlow:
        failed: list[str] = []
        results_dir = tmp_path / "results"

        def __init__(self, *a, **kw):
            seen.update(kw)

        def run(self):
            return None

    monkeypatch.setattr(cli_module, "ExperimentFlow", StubFlow)
    settings = tmp_path / "settings.yaml"
    settings.write_text(f"local_cache_dir: {(tmp_path / 'cache').as_posix()}\n", encoding="utf-8")
    code = main(["--settings", str(settings), "experiment", str(EXAMPLES / "game" / "experiment.yaml"), "--host",
                 "game", *options])
    assert code == 0 and seen["accept_platform"] is accepted


# -- extract --------------------------------------------------------------------------------------------

def test_extract_computes_the_metrics_of_a_game_pilot_again(tmp_path, capsys):
    experiment, settings = pilot(tmp_path), tmp_path / "cli_settings.yaml"
    settings.write_text(f"local_cache_dir: {(tmp_path / 'cache').as_posix()}\n", encoding="utf-8")
    common = ["--settings", str(settings)]
    options = [str(experiment), "--host", "game"]
    assert main(common + ["experiment", *options]) == 0
    results = tmp_path / "cache" / "game" / "results" / "experiments" / "game-quick"
    definitions = experiment.parent / "metric_definitions.yaml"
    text = definitions.read_text(encoding="utf-8")
    capsys.readouterr()

    assert main(common + ["extract", *options]) == 1              # the version of the records
    assert "already have the version 'game-1'" in capsys.readouterr().err

    definitions.write_text(text.replace("version: game-1", "version: game-2").replace("800.0", "900.0"),
                           encoding="utf-8")
    assert main(common + ["extract", *options]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"experiment game-quick: 2 metric records of version game-2 written in {results / 'runs'}"]
    new = yaml.safe_load((results / "runs" / "game-quick-r0001" / "metric_record.game-2.yaml").read_text("utf-8"))
    assert new["definitions_version"] == "game-2" and new["values"]["net_spending"]["bound"] == 900.0
    assert main(common + ["extract", *options]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"experiment game-quick: 0 metric records of version game-2 written in {results / 'runs'}",
        "2 runs had one already"]

    definitions.write_text(text.replace("version: game-1", "version: game-3").replace("[low]", "[nobody]"),
                           encoding="utf-8")
    assert main(common + ["extract", *options]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("experiment game-quick: 2 metric records of version game-3 written in ")
    assert len(lines) == 2
    assert lines[1].startswith("metric low_income_money_utility is missing in 2 records: ")
