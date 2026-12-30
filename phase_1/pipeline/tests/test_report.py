"""Tests of the report of several experiments: `build_report`, `zrt report` and the end of `zrt experiment`
(illustrative values only)."""
from __future__ import annotations

import logging
from pathlib import Path

import pytest
import yaml

import zrt.cli
from zrt.cli import main
from zrt.report import ReportNotReady, build_report

from test_flow import make_flow, make_host, profile


class Recorder:
    """A report builder that keeps its calls and writes nothing."""

    calls: list = []

    def build(self, report_file, results_dir):
        statuses = {p.parent.name: yaml.safe_load(p.read_text(encoding="utf-8"))["status"]
                    for p in results_dir.glob("*/experiment_entry.yaml")}
        Recorder.calls.append((report_file, results_dir, statuses))
        return results_dir / "report.txt"


class Broken:
    def build(self, report_file, results_dir):
        raise ZeroDivisionError("toy failure")


@pytest.fixture(autouse=True)
def no_calls():
    Recorder.calls = []


def entry(root: Path, experiment: str, status: str) -> None:
    folder = root / experiment
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "experiment_entry.yaml").write_text(
        yaml.safe_dump({"experiment_id": experiment, "status": status}), encoding="utf-8")


def report_file(tmp_path: Path, *experiments: str) -> Path:
    path = tmp_path / "report.yaml"
    path.write_text(yaml.safe_dump({"title": "toy report", "experiments": list(experiments)}), encoding="utf-8")
    return path


def settings_file(tmp_path: Path, **extra) -> Path:
    path = tmp_path / "settings.local.yaml"
    path.write_text(yaml.safe_dump(extra or {"euler_share": "public"}), encoding="utf-8")
    return path


def cli(settings: Path, *args) -> int:
    return main(["--settings", str(settings), *args], host_factory=lambda name, s, **kw: None)


# -- build_report --------------------------------------------------------------------------------------

def test_build_report_calls_the_builder_once_with_the_folder_of_the_results(tmp_path):
    root = tmp_path / "experiments"
    entry(root, "exp-a", "done")
    entry(root, "exp-b", "done")
    path = report_file(tmp_path, "exp-a", "exp-b")
    assert build_report(Recorder(), path, root) == root / "report.txt"
    assert [c[:2] for c in Recorder.calls] == [(path, root)]


def test_build_report_names_every_experiment_that_is_not_done(tmp_path):
    root = tmp_path / "experiments"
    entry(root, "exp-a", "done")
    entry(root, "exp-b", "running")
    (root / "exp-d").mkdir()
    path = report_file(tmp_path, "exp-a", "exp-b", "exp-c", "exp-d")
    with pytest.raises(ReportNotReady) as info:
        build_report(Recorder(), path, root)
    message = str(info.value)
    assert "exp-b (status running)" in message and "exp-c (no results folder)" in message
    assert "exp-d (no experiment entry)" in message and "exp-a" not in message
    assert str(path) in message
    assert list(info.value.missing) == ["exp-b", "exp-c", "exp-d"]
    assert isinstance(info.value, ValueError) and Recorder.calls == []


@pytest.mark.parametrize("text", ["title: toy\n", "experiments: []\n", "experiments: exp-a\n",
                                  "experiments: [1]\n", "- exp-a\n", "", "experiments: [\n"])
def test_build_report_refuses_a_report_file_without_a_list_of_experiments(tmp_path, text):
    path = tmp_path / "report.yaml"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="report.yaml"):
        build_report(Recorder(), path, tmp_path)
    assert Recorder.calls == []


def test_build_report_reports_an_error_of_the_builder_with_the_report_file(tmp_path):
    entry(tmp_path, "exp-a", "done")
    with pytest.raises(RuntimeError, match=r"report\.yaml.*ZeroDivisionError: toy failure"):
        build_report(Broken(), report_file(tmp_path, "exp-a"), tmp_path)


def test_build_report_logs_the_traceback_of_the_builder(tmp_path, caplog):
    entry(tmp_path, "exp-a", "done")
    with caplog.at_level(logging.INFO), pytest.raises(RuntimeError):
        build_report(Broken(), report_file(tmp_path, "exp-a"), tmp_path)
    assert [r.exc_info[0] for r in caplog.records if r.name == "zrt.report" and r.exc_info] == [ZeroDivisionError]


# -- zrt report ----------------------------------------------------------------------------------------

def finish(tmp_path: Path, host, experiment: str) -> Path:
    """Run a pilot of one profile with the flow; return the folder of the results folders."""
    root = tmp_path / "store" / "experiments"
    make_flow(tmp_path, host, {"experiment_id": experiment, "profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
              results_dir=root / experiment).run()
    return root


def test_report_command_after_the_experiments(tmp_path, capsys):
    host, _ = make_host(tmp_path)
    root = finish(tmp_path, host, "exp-a")
    path = report_file(tmp_path, "exp-a", "exp-b")
    settings = settings_file(tmp_path, results_store_dir=str(tmp_path / "store"))
    args = ("report", str(path), "--report-builder", "test_report:Recorder")
    assert cli(settings, *args) == 1
    assert "exp-b (no results folder)" in capsys.readouterr().err and Recorder.calls == []
    finish(tmp_path, host, "exp-b")
    assert cli(settings, *args) == 0
    assert str(root / "report.txt") in capsys.readouterr().out
    assert Recorder.calls == [(path, root, {"exp-a": "done", "exp-b": "done"})]


def test_report_command_takes_the_experiments_root_from_the_option(tmp_path, capsys):
    root = tmp_path / "elsewhere"
    entry(root, "exp-a", "done")
    args = ("report", str(report_file(tmp_path, "exp-a")), "--report-builder", "test_report:Recorder")
    assert cli(settings_file(tmp_path), *args, "--experiments-root", str(root)) == 0
    assert Recorder.calls[0][1] == root


def test_report_command_without_a_folder_of_results_stops_with_a_clear_message(tmp_path, capsys):
    args = ("report", str(report_file(tmp_path, "exp-a")), "--report-builder", "test_report:Recorder")
    assert cli(settings_file(tmp_path), *args) == 1
    err = capsys.readouterr().err
    assert "results_store_dir" in err and "--experiments-root" in err and Recorder.calls == []


def test_report_command_reports_an_error_of_the_builder(tmp_path, capsys):
    entry(tmp_path, "exp-a", "done")
    args = ("report", str(report_file(tmp_path, "exp-a")), "--report-builder", "test_report:Broken")
    assert cli(settings_file(tmp_path), *args, "--experiments-root", str(tmp_path)) == 1
    assert "toy failure" in capsys.readouterr().err


# -- zrt experiment ------------------------------------------------------------------------------------

def experiment_cli(tmp_path: Path, monkeypatch, report: Path, builder: str) -> tuple[int, Path]:
    """`zrt experiment` for the experiment exp-a, with the flow on the fake host; return the exit code and the
    folder of the results folders."""
    host, _ = make_host(tmp_path)
    root = tmp_path / "store" / "experiments"
    make_flow(tmp_path, host, {"experiment_id": "exp-a", "profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})

    def flow(experiment, path, settings, _host, *, report_builder, report_file, results_dir, **kw):
        return make_flow(tmp_path, host, {"experiment_id": "exp-a", "profiles": experiment.profiles},
                         results_dir=results_dir, report_builder=report_builder, report_file=report_file)

    monkeypatch.setattr(zrt.cli, "ExperimentFlow", flow)
    code = cli(settings_file(tmp_path), "experiment", str(tmp_path / "exp" / "experiment.yaml"),
               "--results-dir", str(root / "exp-a"), "--report-builder", builder, "--report-file", str(report))
    return code, root


def status(root: Path, experiment: str) -> str:
    return yaml.safe_load((root / experiment / "experiment_entry.yaml").read_text(encoding="utf-8"))["status"]


def test_experiment_builds_the_report_when_its_experiments_are_done(tmp_path, monkeypatch, capsys):
    entry(tmp_path / "store" / "experiments", "exp-b", "done")
    path = report_file(tmp_path, "exp-a", "exp-b")
    code, root = experiment_cli(tmp_path, monkeypatch, path, "test_report:Recorder")
    assert code == 0
    assert Recorder.calls == [(path, root, {"exp-a": "done", "exp-b": "done"})]      # done before the builder
    assert str(root / "report.txt") in capsys.readouterr().out


def test_experiment_leaves_the_report_for_later_when_another_experiment_is_not_done(tmp_path, monkeypatch, capsys):
    path = report_file(tmp_path, "exp-a", "exp-b")
    code, root = experiment_cli(tmp_path, monkeypatch, path, "test_report:Recorder")
    assert code == 0 and Recorder.calls == []
    out = capsys.readouterr().out
    assert "exp-b (no results folder)" in out and "zrt report" in out
    assert status(root, "exp-a") == "done"


def test_experiment_stays_done_when_the_builder_fails(tmp_path, monkeypatch, capsys):
    path = report_file(tmp_path, "exp-a")
    code, root = experiment_cli(tmp_path, monkeypatch, path, "test_report:Broken")
    err = capsys.readouterr().err
    assert code == 1 and "toy failure" in err and "zrt report" in err
    assert status(root, "exp-a") == "done"


def stopped_at_the_preflight(flow, submitted, match: str) -> None:
    """The flow stops at the pre-flight check: no job, no experiment entry, no call of the builder."""
    with pytest.raises(ValueError, match=match) as info:
        flow.run()
    assert "pre-flight" in str(info.value)
    assert submitted == [] and not flow.entry_path.exists() and Recorder.calls == []


def test_experiment_report_needs_the_results_folder_to_have_the_experiment_id(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Recorder(), report_file=report_file(tmp_path, "toy"))
    # the results folder of make_flow is tmp_path/results, not .../toy
    stopped_at_the_preflight(flow, submitted, r"(?s)toy.*--results-dir")


@pytest.mark.parametrize("text", [None, "title: toy\n"])
def test_experiment_with_a_wrong_report_file_stops_before_the_reference_run(tmp_path, text):
    host, submitted = make_host(tmp_path)
    path = tmp_path / "report.yaml"
    if text is not None:
        path.write_text(text, encoding="utf-8")
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Recorder(), report_file=path, results_dir=tmp_path / "toy")
    stopped_at_the_preflight(flow, submitted, "report.yaml")


# -- searches outside the container --------------------------------------------------------------------

def searched(root: Path, experiment: str, containers: list[str | None] | None, first: int = 0) -> None:
    """A finished search whose platform file has one entry per item of `containers`; None: no platform file.

    The first entry starts at the evaluation `first`.
    """
    entry(root, experiment, "done")
    (root / experiment / "search_result.yaml").write_text("experiment: x\n", encoding="utf-8")
    if containers is not None:
        entries = [{"from_evaluation": first + i, "platform": {} if c is None else {"container": c}}
                   for i, c in enumerate(containers)]
        (root / experiment / "platforms.yaml").write_text(yaml.safe_dump({"platforms": entries}), encoding="utf-8")


def test_build_report_warns_for_each_search_that_did_not_stay_in_one_container(tmp_path, caplog):
    root = tmp_path / "experiments"
    searched(root, "exp-in", ["zrt:a", "zrt:a"])
    searched(root, "exp-out", [None])
    searched(root, "exp-mixed", ["zrt:a", None])
    searched(root, "exp-changed", ["zrt:a", "zrt:b"])
    searched(root, "exp-no-file", None)
    searched(root, "exp-late", ["zrt:a"], first=3)      # nothing is known of the evaluations before the third
    entry(root, "exp-pilot", "done")
    names = ["exp-in", "exp-out", "exp-mixed", "exp-changed", "exp-no-file", "exp-late", "exp-pilot"]
    assert build_report(Recorder(), report_file(tmp_path, *names), root) == root / "report.txt"
    messages = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert [m.split("experiment ")[1].split()[0] for m in messages] == ["exp-out", "exp-mixed", "exp-changed",
                                                                       "exp-no-file", "exp-late"]
    assert "did not run in the container from start to end" in messages[0]
