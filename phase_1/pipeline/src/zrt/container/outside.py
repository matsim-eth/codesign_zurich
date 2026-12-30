"""The program outside the container: it starts the image, answers its calls, and builds the report."""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import tempfile
from collections.abc import Callable
from itertools import zip_longest
from pathlib import Path, PurePosixPath

import yaml

from ..data import Experiment, PersonalSettings, load_yaml
from ..flow import cache_in_repository, results_folder
from ..hosts import Host, files_are_here
from ..report import load_report_builder, report_after_experiment, report_problems
from ..reproducibility import code_commit
from . import image
from .image import Apptainer, Docker, Mount, find_engine, path_inside, path_outside
from .relay import answer

SOURCE = Path(os.path.abspath(__file__)).parents[2]          # the folder that holds the package zrt
EXAMPLE = SOURCE.parent / "examples" / "game" / "experiment.yaml"
CHECK_FILE = "check_result.yaml"


def _absolute(path: str | Path) -> Path:
    """An absolute path as it is written: symbolic links are not resolved."""
    return Path(os.path.abspath(os.path.expanduser(path)))


def _mounts(read_only: list[Path], writable: list[Path]) -> list[Mount]:
    """Each folder once; a writable folder wins, and a read-only folder inside it is left out.

    A folder comes before the folders inside it: Apptainer binds in this order, and a later parent hides its child.
    """
    writable = list(dict.fromkeys(writable))
    for folder in writable:
        folder.mkdir(parents=True, exist_ok=True)
    mounts = ([Mount(f, writable=True) for f in writable]
              + [Mount(f) for f in dict.fromkeys(read_only) if not any(f.is_relative_to(w) for w in writable)])
    return sorted(mounts, key=lambda m: PurePosixPath(m.target).parts)


def serve(process: subprocess.Popen, host: Host | None, start: dict) -> int:
    """Send the start line, answer the calls of the program inside until it ends, and return its exit code."""
    # Ctrl-C reaches the program inside, which removes its lock; this program must still answer it
    previous = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        def send(text: str) -> None:
            process.stdin.write((text + "\n").encode("utf-8"))
            process.stdin.flush()

        try:
            send(json.dumps(start))
            for line in process.stdout:
                send(answer(host, line.decode("utf-8"), path_outside))
        except OSError:
            pass  # the program inside has ended early
        return process.wait()
    finally:
        signal.signal(signal.SIGINT, previous)


def run_in_container(args: argparse.Namespace, settings: PersonalSettings,
                     factory: Callable[..., Host], *, engine: Docker | Apptainer | None = None) -> int:
    """Run `zrt experiment` or `zrt extract` in the container and return its exit code.

    `engine` runs the image; the default is the one of this computer.
    """
    path = _absolute(args.experiment_file)
    cache = _absolute(settings.local_cache_dir)
    store = None if settings.results_store_dir is None else _absolute(settings.results_store_dir)
    results_dir = None if args.results_dir is None else _absolute(args.results_dir)
    report_file = None if args.report_file is None else _absolute(args.report_file)
    settings = settings.model_copy(update={"local_cache_dir": str(cache),
                                           "results_store_dir": None if store is None else str(store)})
    engine = engine if engine is not None else find_engine(settings)
    experiment = load_yaml(path, Experiment)
    host = None
    here = False
    if args.host == "game":
        from ..game.host import prepare_game

        settings = prepare_game(settings, path)
    else:
        host = factory(args.host, settings)
        here = files_are_here(host)
        if not here and (problem := cache_in_repository(cache)):
            raise ValueError(problem)

    results = results_folder(settings, experiment.experiment_id, results_dir)
    builder = load_report_builder(args.report_builder) if args.report_builder else None
    problems = report_problems(builder, report_file, experiment.experiment_id, results)
    if problems:
        raise ValueError("pre-flight check failed:\n" + "\n".join(f"- {p}" for p in problems))

    extra = [_absolute(p) for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p and Path(p).is_dir()]
    folder = path.parent
    read_only = [SOURCE, *extra, folder, _absolute(folder / experiment.knob_domains).parent,
                 _absolute(folder / experiment.metric_definitions).parent]
    if experiment.zones is not None:
        read_only.append(_absolute(folder / experiment.zones.file).parent)
    if here and settings.runs_root is not None:
        runs_root = _absolute(host.expand(settings.runs_root))
        runs_root.mkdir(parents=True, exist_ok=True)        # a mount needs an existing folder
        read_only.append(runs_root)
    writable = [cache]
    if results_dir is not None:
        writable.append(results_dir)
    elif settings.results_store_dir is not None:
        writable.append(_absolute(settings.results_store_dir) / "experiments")
    mounts = _mounts(read_only, writable)

    env = {"PYTHONPATH": ":".join(dict.fromkeys(path_inside(p) for p in [SOURCE, *extra])),
           "ZRT_COMMIT": code_commit()}
    if "SLURM_JOB_ID" in os.environ:
        env["SLURM_JOB_ID"] = os.environ["SLURM_JOB_ID"]

    arguments = dict(vars(args), experiment_file=path_inside(path), container=False, report_builder=None,
                     report_file=None, settings=None,
                     results_dir=None if results_dir is None else path_inside(results_dir))
    inside = settings.model_copy(update={
        "local_cache_dir": path_inside(_absolute(settings.local_cache_dir)),
        "results_store_dir": (None if settings.results_store_dir is None
                              else path_inside(_absolute(settings.results_store_dir))),
        "euler_user": None, "ssh_auth_sock": None})
    start = {"arguments": arguments, "settings": inside.model_dump(), "files_are_here": here}

    name = f"zrt-{experiment.experiment_id}-{os.getpid()}"
    before = _entry_time(results)
    process = subprocess.Popen(engine.command(name, mounts, env), stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    code = serve(process, host, start)

    if builder is not None and _done(results, before):
        report, waiting = report_after_experiment(builder, report_file, experiment.experiment_id, results)
        print(waiting if waiting is not None else f"report built: {report}")
    return code


def _entry_time(results: Path) -> int | None:
    """When the experiment entry was written last; None when there is none."""
    entry = results / "experiment_entry.yaml"
    return entry.stat().st_mtime_ns if entry.is_file() else None


def _done(results: Path, before: int | None) -> bool:
    """Whether the entry says `done` and was written after the time `before`, so by this call."""
    if _entry_time(results) in (None, before):
        return False
    return yaml.safe_load((results / "experiment_entry.yaml").read_text(encoding="utf-8")).get("status") == "done"


def _result_text(data: dict) -> str:
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)


def _difference(stored: str, new: str) -> str:
    """The first line that differs with its place in the result, the number of such lines, and the runs that differ."""
    pairs = list(zip_longest(stored.splitlines(), new.splitlines(), fillvalue="(no line)"))
    lines = [i for i, (a, b) in enumerate(pairs) if a != b]
    n = lines[0]
    before = [b for _, b in pairs[:n + 1]]
    section = next((line.partition(":")[0] for line in reversed(before) if line[:1].isalpha()), "the first line")
    if section == "evaluations":
        section += next((f", run {line.partition('run_id:')[2].strip()}" for line in reversed(before)
                         if "run_id:" in line), "")
    old, now = (yaml.safe_load(text)["evaluations"] for text in (stored, new))
    runs = [e["run_id"] for a, e in zip_longest(old, now) if e is not None and a != e]
    return (f"{len(lines)} of {len(pairs)} lines differ, first in {section}, line {n + 1}\n"
            f"  stored: {pairs[n][0]}\n  new:    {pairs[n][1]}\n"
            + (f"  runs that differ: {', '.join(runs)}" if runs else f"  the {len(now)} runs are equal"))


def check(settings: PersonalSettings, store: bool = False) -> int:
    """Run the test game in the container and compare it with the stored result; `store` writes the new one."""
    from ..cli import build_parser, make_host

    stored = image.FOLDER / CHECK_FILE
    if not store and not stored.is_file():
        raise ValueError(f"there is no stored result {stored}: make it with 'zrt container check --store'")
    engine = find_engine(settings)          # with the person's settings: the Apptainer image lies in the cache folder
    args = build_parser().parse_args(["experiment", str(EXAMPLE), "--host", "game", "--container"])
    with tempfile.TemporaryDirectory() as folder:
        own = settings.model_copy(update={"local_cache_dir": folder})
        code = run_in_container(args, own, make_host, engine=engine)
        result = Path(folder) / "game" / "results" / "experiments" / "game-quick" / "search_result.yaml"
        if code != 0 or not result.is_file():
            raise RuntimeError(f"the test game failed in the container (exit {code}): the messages above tell the "
                               f"reason")
        data = yaml.safe_load(result.read_text(encoding="utf-8"))
    del data["versions"]
    processor = data.pop("platform")["processor"]
    text = _result_text(data)
    if store:
        with stored.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"stored the result in {stored}")
        return 0
    expected = stored.read_text(encoding="utf-8")
    if expected != text:
        print(f"the container does not give the stored result (processor: {processor}): {_difference(expected, text)}")
        return 1
    print(f"the container gives the stored result ({len(data['evaluations'])} runs, processor: {processor})")
    return 0
