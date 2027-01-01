"""Tests of the container: the image, the channel, the program outside and the check, all without Docker."""
from __future__ import annotations

import json
import logging
import os
import shutil
import signal
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import zrt.container.outside as outside
from zrt import cli
from zrt.cli import main
from zrt.container import image
from zrt.container.image import Apptainer, Docker, Mount, find_engine, image_id, path_inside, path_outside
from zrt.container.relay import RelayHost, answer
from zrt.data import Experiment, KnobDomains, PersonalSettings, dump_yaml, load_yaml
from zrt.game.appliers import GAME_KNOBS, GameKnob
from zrt.game.host import GameHost, prepare_game
from zrt.hosts import CommandResult, ConnectionLost, Host, HostError, LocalHost, files_are_here

from test_game import EXAMPLES, pilot_profile
from test_report import Recorder

SOURCE = Path(__file__).resolve().parents[1] / "src"
TESTS = Path(__file__).resolve().parent

# one applier class per knob of the game, for `--applier test_container:Applier_<knob>` in a run with a relayed host
for _knob in GAME_KNOBS:
    globals()[f"Applier_{_knob}"] = type(f"Applier_{_knob}", (GameKnob,),
                                         {"__init__": lambda self, k=_knob: GameKnob.__init__(self, k)})


# -- the image -----------------------------------------------------------------------------------------

def test_path_inside_and_outside_are_inverse(tmp_path):
    inside = path_inside(tmp_path / "a b")
    assert inside.startswith("/") and "\\" not in inside and ":" not in inside
    assert path_outside(inside) == tmp_path / "a b"


@pytest.mark.skipif(os.name != "nt", reason="drive letters")
def test_path_inside_of_a_drive():
    assert path_inside("C:\\a\\b") == "/c/a/b"
    assert path_outside("/c/a/b") == Path("C:/a/b")


@pytest.mark.parametrize("path, what", [("\\\\server\\share\\x", "network"), ("/a/b,c", "comma"),
                                        ("/a/b:c", "colon")])
def test_path_inside_refuses(path, what):
    with pytest.raises(ValueError, match=what):
        path_inside(path)


def test_image_id_ignores_line_ends_and_sees_a_new_version(tmp_path, monkeypatch):
    monkeypatch.setattr(image, "FOLDER", tmp_path)
    (tmp_path / "Dockerfile").write_bytes(b"FROM x\nRUN y\n")
    (tmp_path / "requirements.lock").write_bytes(b"numpy==1.0\n")
    first = image_id()
    (tmp_path / "Dockerfile").write_bytes(b"FROM x\r\nRUN y\r\n")
    assert image_id() == first and len(first) == 12
    (tmp_path / "requirements.lock").write_bytes(b"numpy==1.1\n")
    assert image_id() != first


@pytest.fixture
def fixed_image(monkeypatch):
    monkeypatch.setattr(image, "image_id", lambda: "abc123abc123")


def test_docker_command(tmp_path, fixed_image):
    mounts = [Mount(tmp_path / "ro"), Mount(tmp_path / "rw", writable=True)]
    command = Docker().command("zrt-x-1", mounts, {"ZRT_COMMIT": "abc", "SLURM_JOB_ID": "7"})
    assert command[:5] == ["docker", "run", "--rm", "-i", "--init"]
    assert command[command.index("--network") + 1] == "none"
    assert command[command.index("--platform") + 1] == "linux/amd64"
    assert command[command.index("--name") + 1] == "zrt-x-1"
    specs = [command[i + 1] for i, a in enumerate(command) if a == "--mount"]
    assert specs == [f"type=bind,source={tmp_path / 'ro'},target={path_inside(tmp_path / 'ro')},readonly",
                     f"type=bind,source={tmp_path / 'rw'},target={path_inside(tmp_path / 'rw')}"]
    assert "ZRT_COMMIT=abc" in command and "SLURM_JOB_ID=7" in command
    assert command[-4:] == ["zrt:abc123abc123", "python", "-m", "zrt.container"]


def test_apptainer_command_and_missing_file(tmp_path, fixed_image):
    engine = Apptainer(tmp_path)
    assert "zrt-abc123abc123.sif" in engine.missing() and "copy it" in engine.missing()
    (tmp_path / "zrt-abc123abc123.sif").write_bytes(b"")
    assert engine.missing() is None
    mounts = [Mount(tmp_path / "ro"), Mount(tmp_path / "rw", writable=True)]
    command = engine.command("unused", mounts, {"A": "1"})
    assert command[:5] == ["apptainer", "exec", "--containall", "--pwd", "/"]
    binds = [command[i + 1] for i, a in enumerate(command) if a == "--bind"]
    assert binds == [f"{tmp_path / 'ro'}:{path_inside(tmp_path / 'ro')}:ro",
                     f"{tmp_path / 'rw'}:{path_inside(tmp_path / 'rw')}:rw"]
    assert command[command.index("--env") + 1] == "A=1"
    assert command[-4:] == [str(tmp_path / "zrt-abc123abc123.sif"), "python", "-m", "zrt.container"]


def test_find_engine(tmp_path, monkeypatch, fixed_image):
    settings = PersonalSettings(local_cache_dir=str(tmp_path))
    monkeypatch.setattr(image.shutil, "which", lambda name: None)
    with pytest.raises(ValueError, match="neither Docker nor Apptainer"):
        find_engine(settings)
    monkeypatch.setattr(image.shutil, "which", lambda name: "x" if name == "apptainer" else None)
    with pytest.raises(ValueError, match="is missing"):
        find_engine(settings)
    (tmp_path / "container").mkdir()
    (tmp_path / "container" / "zrt-abc123abc123.sif").write_bytes(b"")
    assert isinstance(find_engine(settings), Apptainer)
    monkeypatch.setattr(image.shutil, "which", lambda name: "x")
    monkeypatch.setattr(image.subprocess, "run", lambda args, **kw: subprocess.CompletedProcess(args, 1))
    with pytest.raises(ValueError, match="Docker does not answer"):
        find_engine(settings)


def test_build_runs_docker_build_and_reports_a_failure(tmp_path, monkeypatch, fixed_image):
    calls = []

    def run(args, **kw):
        calls.append(args)
        return subprocess.CompletedProcess(args, len(calls) - 1)

    monkeypatch.setattr(image.subprocess, "run", run)
    assert image.build(tmp_path) == "zrt:abc123abc123"
    assert calls[0][:2] == ["docker", "build"] and calls[0][-1] == str(image.FOLDER)
    assert calls[0][calls[0].index("--build-context") + 1] == f"wheels={tmp_path.resolve()}"
    assert "ID=abc123abc123" in calls[0]
    with pytest.raises(RuntimeError, match="docker build failed"):
        image.build()
    assert "--build-context" not in calls[1]


# -- the channel ---------------------------------------------------------------------------------------

class Loop:
    """The program outside in one object: each line written is answered with `host`."""

    def __init__(self, host: Host, stale: bool = False) -> None:
        self.host, self.lines, self.stale = host, [], stale

    def write(self, line: str) -> None:
        if self.stale:      # the answer of a call that Ctrl-C ended
            self.lines.append(json.dumps({"number": 0, "value": "old"}))
        self.lines.append(answer(self.host, line, Path))

    def flush(self) -> None:
        pass

    def readline(self) -> str:
        return self.lines.pop(0) + "\n" if self.lines else ""


def relay(host: Host, **kw) -> RelayHost:
    loop = Loop(host, **kw)
    return RelayHost(loop, loop, files_are_here=False)


TEXT = 'ä ß € "double" \'single\'\r\nnext line'


def test_every_method_of_the_relayed_host(tmp_path):
    host = relay(LocalHost())
    assert isinstance(host, Host)
    folder = (tmp_path / "d").as_posix()
    assert not host.exists(folder)
    host.mkdir(folder)
    assert host.exists(folder)
    host.write_text(f"{folder}/a.txt", TEXT)
    assert host.read_text(f"{folder}/a.txt") == TEXT
    host.put(tmp_path / "d" / "a.txt", f"{folder}/b.txt")
    host.get(f"{folder}/b.txt", tmp_path / "out" / "c.txt")
    assert (tmp_path / "out" / "c.txt").read_bytes() == (tmp_path / "d" / "a.txt").read_bytes()
    assert host.expand("~/x") == LocalHost().expand("~/x")
    result = host.run("printf 'ä'; printf err >&2; exit 3", check=False)
    assert result == CommandResult(3, "ä", "err")


def test_errors_of_the_host_have_the_same_class(tmp_path):
    host = relay(LocalHost())
    with pytest.raises(FileNotFoundError):
        host.read_text((tmp_path / "none").as_posix())
    with pytest.raises(ValueError, match="cannot be expanded"):
        host.expand("a b")
    with pytest.raises(HostError, match="exit 1"):
        host.run("false")


def test_a_lost_connection_keeps_its_class():
    class Lost(LocalHost):
        def run(self, command, *, login_shell=False, check=True, timeout=None):
            raise ConnectionLost("ssh: connection timed out")

    with pytest.raises(ConnectionLost, match="connection timed out"):
        relay(Lost()).run("ls")


def test_a_time_out_of_the_host_stays_a_time_out():
    class Slow(LocalHost):
        def run(self, command, *, login_shell=False, check=True, timeout=None):
            raise subprocess.TimeoutExpired(command, timeout)

    with pytest.raises(subprocess.TimeoutExpired) as e:
        relay(Slow()).run("sbatch x", timeout=5)
    assert e.value.cmd == "sbatch x" and e.value.timeout == 5


def test_an_old_answer_is_skipped(tmp_path):
    assert relay(LocalHost(), stale=True).exists(tmp_path.as_posix()) is True


def test_a_call_that_is_not_of_a_host_gets_an_error():
    line = json.dumps({"number": 4, "call": "_call", "arguments": {}})
    reply = json.loads(answer(LocalHost(), line, Path))
    assert reply["number"] == 4 and reply["error"] == "ValueError" and "_call" in reply["message"]


def test_a_closed_channel_ends_the_program_and_not_one_run():
    class Closed(Loop):
        def write(self, line):
            raise OSError("broken pipe")

    for channel in (Loop(LocalHost()), Closed(LocalHost())):
        channel.readline = lambda: ""
        with pytest.raises(SystemExit, match="outside the container has ended"):
            RelayHost(channel, channel, files_are_here=False).exists("/x")


def test_files_are_here():
    assert files_are_here(LocalHost()) and files_are_here(GameHost())
    assert not files_are_here(relay(LocalHost()))
    assert files_are_here(RelayHost(None, None, files_are_here=True))
    assert not files_are_here(object())


# -- the program outside, with a second process in place of the container ------------------------------

class SecondProcess:
    """Stands for the engine: the program inside is a second process on this computer, with the same paths."""

    def __init__(self, monkeypatch) -> None:
        self.monkeypatch, self.mounts, self.env = monkeypatch, None, None

    def command(self, name, mounts, env):
        self.mounts, self.env = mounts, env
        self.monkeypatch.setenv("ZRT_COMMIT", env["ZRT_COMMIT"])
        return [sys.executable, "-m", "zrt.container"]


@pytest.fixture
def second_process(monkeypatch):
    """The paths inside are the paths of this computer: a second process on Windows has no /c/ paths."""
    monkeypatch.setattr(outside, "path_inside", str)
    monkeypatch.setattr(outside, "path_outside", Path)
    monkeypatch.setenv("PYTHONPATH", os.pathsep.join([str(SOURCE), str(TESTS)]))
    engine = SecondProcess(monkeypatch)
    monkeypatch.setattr(outside, "find_engine", lambda settings: engine)
    return engine


def pilot(tmp_path: Path) -> Path:
    """The test game as a pilot of two profiles, in a folder of its own."""
    folder = tmp_path / "game_pilot"
    shutil.copytree(EXAMPLES, folder)
    data = load_yaml(folder / "experiment.yaml", Experiment).model_dump(mode="json", exclude_none=True)
    data.pop("search")
    data["profiles"] = [p.model_dump(mode="json", exclude_none=True) for p in (pilot_profile(20), pilot_profile(60))]
    dump_yaml(Experiment.model_validate(data), folder / "experiment.yaml")
    return folder / "experiment.yaml"


def settings_file(tmp_path: Path, **values) -> Path:
    path = tmp_path / "settings.yaml"
    path.write_text(yaml.safe_dump({"local_cache_dir": str(tmp_path / "cache"), **values}), encoding="utf-8")
    return path


def without_times(value):
    if isinstance(value, dict):
        return {k: without_times(v) for k, v in value.items()
                if not (k.endswith("time") or k in ("started", "platform", "versions"))}
    return [without_times(v) for v in value] if isinstance(value, list) else value


def contents(folder: Path) -> dict[str, object]:
    return {p.relative_to(folder).as_posix(): without_times(yaml.safe_load(p.read_text(encoding="utf-8")))
            for p in sorted(folder.rglob("*")) if p.is_file()}


RESULTS = Path("game") / "results" / "experiments" / "game-quick"


def test_a_game_pilot_in_the_second_process_gives_the_same_results(tmp_path, second_process):
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    args = ["--settings", str(settings), "experiment", str(experiment), "--host", "game"]
    assert main(args) == 0
    (tmp_path / "cache").rename(tmp_path / "plain")
    before = signal.getsignal(signal.SIGINT)
    assert main(args + ["--container"]) == 0
    assert signal.getsignal(signal.SIGINT) == before
    plain, inside = contents(tmp_path / "plain" / RESULTS), contents(tmp_path / "cache" / RESULTS)
    assert "runs/game-quick-r0001/metric_record.yaml" in plain
    assert inside == plain
    assert tmp_path / "cache" in [m.source for m in second_process.mounts if m.writable]


def test_the_folder_of_the_zones_file_is_mounted(tmp_path, second_process):
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    area = load_yaml(experiment.parent / "knob_domains.yaml", KnobDomains).get("service_area")
    ring = [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 0.0]]
    shapes = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": z}, "geometry": {"type": "Polygon", "coordinates": [ring]}}
        for z in area.choices]}
    (tmp_path / "shapes").mkdir()
    (tmp_path / "shapes" / "zones.geojson").write_text(json.dumps(shapes), encoding="utf-8")
    data = yaml.safe_load(experiment.read_text(encoding="utf-8"))
    data["zones"] = {"file": "../shapes/zones.geojson", "name_property": "name"}
    data["profiles"] = data["profiles"][:1]
    experiment.write_text(yaml.safe_dump(data), encoding="utf-8")
    assert main(["--settings", str(settings), "experiment", str(experiment), "--host", "game", "--container"]) == 0
    assert tmp_path / "shapes" in [m.source for m in second_process.mounts if not m.writable]
    assert (tmp_path / "cache" / RESULTS / "inputs" / "zones.geojson").is_file()


class Cluster:
    """A game host outside that plays the cluster: its files are not on this computer."""

    def __init__(self, game: GameHost) -> None:
        self.game, self.calls = game, []

    def __getattr__(self, name):
        if name not in ("run", "write_text", "read_text", "exists", "mkdir", "put", "get", "expand"):
            raise AttributeError(name)
        self.calls.append(name)
        return getattr(self.game, name)


def test_a_pilot_with_a_relayed_host(tmp_path, second_process, monkeypatch):
    experiment = pilot(tmp_path)
    settings = prepare_game(PersonalSettings(local_cache_dir=str(tmp_path / "cache")), experiment)
    path = settings_file(tmp_path, **settings.model_dump(exclude={"local_cache_dir"}, exclude_none=True))
    appliers = [a for knob in GAME_KNOBS for a in ("--applier", f"test_container:Applier_{knob}")]
    args = ["--settings", str(path), "experiment", str(experiment), *appliers]
    plain_host = Cluster(GameHost(state_dir=tmp_path / "jobs"))
    assert main(args, host_factory=lambda name, s: plain_host) == 0
    (tmp_path / "cache" / "game" / "results").rename(tmp_path / "plain_results")
    (tmp_path / "cache" / "game" / "runs").rename(tmp_path / "plain_runs")
    (tmp_path / "cache" / "outputs").rename(tmp_path / "plain_outputs")
    host = Cluster(GameHost(state_dir=tmp_path / "jobs2"))
    assert main(args + ["--container"], host_factory=lambda name, s: host) == 0
    assert contents(tmp_path / "cache" / RESULTS) == contents(tmp_path / "plain_results" / "experiments" / "game-quick")
    assert {"run", "get", "exists", "read_text", "write_text"} <= set(host.calls)
    assert (tmp_path / "cache" / "outputs" / "game-quick" / "game-quick-r0000").is_dir()


def test_the_report_is_built_once_outside_after_the_experiment(tmp_path, second_process, capsys):
    Recorder.calls = []
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    report = tmp_path / "report.yaml"
    report.write_text("experiments: [game-quick]\n", encoding="utf-8")
    assert main(["--settings", str(settings), "experiment", str(experiment), "--host", "game", "--container",
                 "--report-builder", "test_report:Recorder", "--report-file", str(report)]) == 0
    assert [c[2] for c in Recorder.calls] == [{"game-quick": "done"}]
    assert "report built: " in capsys.readouterr().out


def test_a_wrong_report_file_stops_before_the_start(tmp_path, second_process, capsys):
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    assert main(["--settings", str(settings), "experiment", str(experiment), "--host", "game", "--container",
                 "--report-builder", "test_report:Recorder", "--report-file", str(tmp_path / "none.yaml")]) == 1
    assert "pre-flight check failed" in capsys.readouterr().err and second_process.mounts is None


def test_a_cache_folder_inside_a_git_repository_stops_before_the_start(tmp_path, second_process, capsys):
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    settings = settings_file(tmp_path, local_cache_dir=str(tmp_path / "repo" / "cache"),
                             results_store_dir=str(tmp_path / "store"), runs_root="/r", scenario_dir="/s")
    experiment = pilot(tmp_path)
    for host, factory in (("euler", lambda name, s: relay(LocalHost())), ("game", None)):
        kwargs = {} if factory is None else {"host_factory": factory}
        assert main(["--settings", str(settings), "experiment", str(experiment), "--host", host, "--container"],
                    **kwargs) == 1
        assert "inside a git repository" in capsys.readouterr().err
    assert second_process.mounts is None


def test_the_mounts(tmp_path):
    read_only = [tmp_path / "a", tmp_path / "a", tmp_path / "w" / "below", tmp_path / "w"]
    mounts = outside._mounts(read_only, [tmp_path / "w", tmp_path / "w"])
    assert mounts == [Mount(tmp_path / "a"), Mount(tmp_path / "w", writable=True)]
    assert (tmp_path / "w").is_dir()
    # a writable folder inside a read-only one comes after it: a later parent would hide it
    mounts = outside._mounts([tmp_path / "a-b", tmp_path / "a"], [tmp_path / "a" / "res"])
    assert [m.source for m in mounts] == [tmp_path / "a", tmp_path / "a" / "res", tmp_path / "a-b"]


def test_an_old_done_entry_gives_no_report_after_a_call_that_failed(tmp_path, second_process, capsys):
    Recorder.calls = []
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    report = tmp_path / "report.yaml"
    report.write_text("experiments: [game-quick]\n", encoding="utf-8")
    args = ["--settings", str(settings), "experiment", str(experiment), "--host", "game", "--container",
            "--report-builder", "test_report:Recorder", "--report-file", str(report)]
    assert main(args) == 0 and len(Recorder.calls) == 1
    capsys.readouterr()
    experiment.write_text(experiment.read_text(encoding="utf-8") + "# changed\n", encoding="utf-8")
    assert main(args) == 1
    assert len(Recorder.calls) == 1 and "report built" not in capsys.readouterr().out


def test_the_start_line_holds_no_key(tmp_path, monkeypatch):
    seen = {}

    def serve(process, host, start):
        seen.update(start)
        return 0

    monkeypatch.setattr(outside, "serve", serve)
    monkeypatch.setattr(outside, "code_commit", lambda: "abc")
    monkeypatch.setattr(outside.subprocess, "Popen", lambda *a, **k: None)
    engine = SecondProcess(monkeypatch)
    settings = PersonalSettings(local_cache_dir=str(tmp_path / "cache"), results_store_dir=str(tmp_path / "store"),
                                euler_user="someone", ssh_auth_sock="~/sock", runs_root="/r")
    args = cli.build_parser().parse_args(["--settings", "s.yaml", "experiment", str(EXAMPLES / "experiment.yaml"),
                                          "--container", "--results-dir", str(tmp_path / "res")])
    monkeypatch.setenv("SLURM_JOB_ID", "42")
    assert outside.run_in_container(args, settings, lambda name, s: relay(LocalHost()), engine=engine) == 0
    arguments, inside = seen["arguments"], seen["settings"]
    assert inside["euler_user"] is None and inside["ssh_auth_sock"] is None and seen["files_are_here"] is False
    assert inside["local_cache_dir"] == path_inside(tmp_path / "cache")
    assert arguments["experiment_file"] == path_inside(EXAMPLES / "experiment.yaml")
    assert arguments["results_dir"] == path_inside(tmp_path / "res")
    assert arguments["container"] is False and arguments["settings"] is None
    assert engine.env["SLURM_JOB_ID"] == "42" and engine.env["PYTHONPATH"].split(":")[0].endswith("src")


# -- the check of a computer ---------------------------------------------------------------------------

def fake_result(objective: float = 1.0) -> dict:
    return {"experiment": "game-quick", "versions": {"zrt": "x"}, "platform": {"processor": "toy cpu"},
            "evaluations": [{"run_id": "game-quick-r0000", "objectives": [0.5]},
                            {"run_id": "game-quick-r0001", "objectives": [objective]}]}


@pytest.fixture
def stored_check(tmp_path, monkeypatch):
    """`check` with a container that writes `result` in place of a run; returns (result, the stored file)."""
    result = {"data": fake_result()}

    def run(args, settings, factory, *, engine=None):
        assert args.container and args.host == "game"
        folder = Path(settings.local_cache_dir) / RESULTS
        folder.mkdir(parents=True)
        (folder / "search_result.yaml").write_text(yaml.safe_dump(result["data"], sort_keys=False), encoding="utf-8")
        return 0

    monkeypatch.setattr(outside, "run_in_container", run)
    monkeypatch.setattr(outside, "find_engine", lambda settings: None)
    monkeypatch.setattr(image, "FOLDER", tmp_path)
    return result, tmp_path / "check_result.yaml"


def test_check_stores_and_compares(stored_check, capsys):
    result, stored = stored_check
    settings = PersonalSettings()
    with pytest.raises(ValueError, match="zrt container check --store"):
        outside.check(settings)
    assert outside.check(settings, store=True) == 0
    assert set(yaml.safe_load(stored.read_text(encoding="utf-8"))) == {"experiment", "evaluations"}
    capsys.readouterr()
    assert outside.check(settings) == 0
    assert "gives the stored result (2 runs, processor: toy cpu)" in capsys.readouterr().out
    result["data"] = fake_result(objective=2.0)
    assert outside.check(settings) == 1
    out = capsys.readouterr().out
    assert "processor: toy cpu" in out and "evaluations, run game-quick-r0001" in out
    assert "- 1.0" in out and "- 2.0" in out and "runs that differ: game-quick-r0001" in out


def test_the_message_of_the_check_names_the_section_and_says_when_the_runs_are_equal():
    stored = "evaluations:\n- run_id: a\n  profit: 1.0\npolicies:\n- std: 2.0\n- std: 3.0\nfront: []\n"
    text = outside._difference(stored, stored.replace("3.0", "3.1"))
    assert "1 of 7 lines differ, first in policies, line 6" in text and "the 1 runs are equal" in text
    text = outside._difference(stored, stored.replace("front: []\n", ""))
    assert "first in policies, line 7" in text and "(no line)" in text
    text = outside._difference(stored, stored.replace("policies:", "- run_id: b\npolicies:"))
    assert "evaluations, run b, line 4" in text and "runs that differ: b" in text


def test_check_says_where_the_reason_of_a_failure_is(stored_check, monkeypatch):
    monkeypatch.setattr(outside, "run_in_container", lambda args, settings, factory, *, engine=None: 1)
    with pytest.raises(RuntimeError, match=r"exit 1\): the messages above tell the reason"):
        outside.check(PersonalSettings(), store=True)


def test_the_command_line(monkeypatch, tmp_path, capsys):
    seen = []
    monkeypatch.setattr(outside, "run_in_container", lambda args, s, f: seen.append(args.experiment_file) or 5)
    monkeypatch.setattr(outside, "check", lambda s, store=False: seen.append(store) or 0)
    monkeypatch.setattr(image, "build", lambda wheels: seen.append(wheels) or "zrt:id")
    monkeypatch.setattr(image, "write_sif", lambda folder: folder / "zrt-id.sif")
    settings = str(settings_file(tmp_path))
    assert main(["--settings", settings, "experiment", "x.yaml", "--container"]) == 5
    assert main(["--settings", settings, "container", "check", "--store"]) == 0
    assert main(["--settings", settings, "container", "build", "--wheels", "w", "--sif", "s"]) == 0
    assert seen == ["x.yaml", True, Path("w")]
    out = capsys.readouterr().out
    assert "built zrt:id" in out and "zrt-id.sif" in out


def test_extract_in_the_second_process_gives_the_same_records(tmp_path, second_process, capsys):
    experiment, settings = pilot(tmp_path), settings_file(tmp_path)
    common = ["--settings", str(settings)]
    assert main(common + ["experiment", str(experiment), "--host", "game"]) == 0
    definitions = experiment.parent / "metric_definitions.yaml"
    definitions.write_text(definitions.read_text(encoding="utf-8").replace("version: game-1", "version: game-2"),
                           encoding="utf-8")
    shutil.copytree(tmp_path / "cache", tmp_path / "kept")
    args = common + ["extract", str(experiment), "--host", "game"]
    assert main(args) == 0
    (tmp_path / "cache").rename(tmp_path / "plain")
    (tmp_path / "kept").rename(tmp_path / "cache")
    capsys.readouterr()
    assert main(args + ["--container"]) == 0
    plain, inside = contents(tmp_path / "plain" / RESULTS), contents(tmp_path / "cache" / RESULTS)
    assert "runs/game-quick-r0001/metric_record.game-2.yaml" in plain
    assert inside == plain
    assert tmp_path / "cache" in [m.source for m in second_process.mounts if m.writable]
