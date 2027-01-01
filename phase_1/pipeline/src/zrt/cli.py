"""The command line: `zrt <command>` (or `python -m zrt <command>`)."""
from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import yaml

from .builder import ApplierRegistry, RunBuilder, RunFolder, default_registry
from .data import (Experiment, KnobDomains, MetricDefinitions, PersonalSettings, RunFile, from_yaml_text,
                   load_yaml)
from .executor import Orchestrator, RunExecutor
from .flow import ExperimentFlow
from .hosts import HOST_ERRORS, Host, LocalHost, SshHost
from .metrics import provider_problems
from .report import build_report, load_report_builder

KINDS = {"run": RunFile, "domains": KnobDomains, "metrics": MetricDefinitions, "experiment": Experiment}
SETTING_KEYS = ("euler_user", "ssh_auth_sock", "euler_share", "runs_root", "scenario_dir", "results_store_dir",
                "local_cache_dir", "jar_path")
SHOWN_VALUES = ("euler_share",)                 # the other values are personal and are never printed
DEFAULTS = ("local_cache_dir", "jar_path")      # shown as "default" when the value is the default one

HostFactory = Callable[..., Host]      # (host name, settings), and the game options of `make_host` when given


def make_host(name: str, settings: PersonalSettings, *, state_dir: Path | None = None, **game_options) -> Host:
    """The host of a command: "local" is this computer, "euler" is the cluster over SSH, "game" plays the cluster
    for the test game (spec.tex, Test game).

    `game_options` (`fail_fraction`, `stop_after`, `seed`) go to the game host and are refused for any other host.
    The job table of a game host lies in `state_dir`, so that a resumed process finds it; the default is
    `<local_cache_dir>/game/jobs`. An experiment gives its own folder (`cmd_experiment`: `.../jobs/<experiment id>`).
    """
    if (game_options or state_dir is not None) and name != "game":
        raise ValueError("--fail-fraction and --stop-after need --host game")
    if name == "local":
        return LocalHost()
    if name == "euler":
        return SshHost.from_settings(settings)
    if name == "game":
        from .game.host import GameHost, game_root

        return GameHost(state_dir=state_dir if state_dir is not None else game_root(settings) / "jobs",
                        **game_options)
    raise ValueError(f"unknown host '{name}' (use local, euler or game)")


def _registry(appliers: list[str]) -> ApplierRegistry:
    registry = default_registry()
    for path in appliers:
        registry.register(ApplierRegistry.load(path))
    return registry


def _say(text: str = "") -> None:
    sys.stdout.write(text + "\n")


# -- commands ------------------------------------------------------------------------------------------

def cmd_settings(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    for key in SETTING_KEYS:
        value = getattr(settings, key)
        if key in SHOWN_VALUES:
            _say(f"{key}: {value}")
        elif key in DEFAULTS and value == type(settings).model_fields[key].default:
            _say(f"{key}: default")
        else:
            _say(f"{key}: {'set' if value is not None else 'not set'}")
    return 0


def cmd_validate(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    path = Path(args.file)
    obj = load_yaml(path, KINDS[args.kind])
    if args.kind == "experiment":
        domains = load_yaml(path.parent / obj.knob_domains, KnobDomains)
        definitions = load_yaml(path.parent / obj.metric_definitions, MetricDefinitions)
        problems: list[str] = []
        for i, p in enumerate(obj.profiles, start=1):      # as the pre-flight check counts them
            problems += [f"profile {i}: {m}" for m in domains.check_strategy("municipality", p.municipality)]
            problems += [f"profile {i}: {m}" for m in domains.check_strategy("operator", p.operator)]
        problems += domains.check_people(obj.scenario.people_knobs)
        problems += provider_problems(definitions, domains)
        if problems:
            raise ValueError("; ".join(problems))
    _say(f"OK: {path} is a valid {args.kind} file")
    return 0


def _domains(args: argparse.Namespace) -> KnobDomains | None:
    return load_yaml(args.domains, KnobDomains) if args.domains else None


def cmd_build(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    host = factory(args.host, settings)
    run = load_yaml(args.run_file, RunFile)
    folder = RunBuilder(settings, host, _registry(args.applier)).build(run, _domains(args), overwrite=args.overwrite)
    _say(f"built {folder.root}")
    return 0


def _folder_of(host: Host, root: str, settings: PersonalSettings) -> RunFolder:
    """The run folder at `root`; it must be `<runs_root>/<experiment>/<run_id>`, as the builder makes it."""
    settings.require("runs_root")
    root = host.expand(root).rstrip("/")
    run = from_yaml_text(host.read_text(f"{root}/run_file.yaml"), RunFile)
    runs_root = host.expand(settings.runs_root).rstrip("/")  # type: ignore[arg-type]
    expected = f"{runs_root}/{run.experiment}/{run.run_id}"
    if root != expected:
        raise ValueError(f"the run folder {root} is not {expected}: a run folder lies at "
                         f"<runs_root>/<experiment>/<run_id>; build it again with 'zrt build'")
    return RunFolder(root=root, experiment=run.experiment, run_id=run.run_id)


def _say_record(record) -> int:
    _say(f"run {record.run_id}: {record.status}" + (f" ({record.message})" if record.message else ""))
    return 0 if record.status == "completed" else 1


def cmd_submit(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    host = factory(args.host, settings)
    executor = RunExecutor(settings, host)
    folder = _folder_of(host, args.run_folder, settings)
    if args.wait:
        return _say_record(executor.run(folder))
    handle = executor.submit(folder)
    _say(f"submitted run {handle.run_id} as job {handle.job_id}")
    return 0


def cmd_run(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    host = factory(args.host, settings)
    run = load_yaml(args.run_file, RunFile)
    folder = RunBuilder(settings, host, _registry(args.applier)).build(run, _domains(args), overwrite=args.overwrite)
    return _say_record(RunExecutor(settings, host).run(folder))


def _game_setup(settings: PersonalSettings, path: Path,
                experiment: Experiment) -> tuple[PersonalSettings, dict[str, Path], Path]:
    """For the experiment of the test game: its settings, its extra input file and the folder of its job table.

    The runs, the model stand-in and the results go under `<local_cache_dir>/game`, outside every repository.
    """
    from .game.host import GAME_FILE, game_root, prepare_game

    settings = prepare_game(settings, path)
    extra_inputs = {"game": path.parent / GAME_FILE}                  # kept with the inputs: a change is noticed
    return settings, extra_inputs, game_root(settings) / "jobs" / experiment.experiment_id  # one table per experiment


def cmd_experiment(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    if args.container:
        from .container.outside import run_in_container

        return run_in_container(args, settings, factory)
    path = Path(args.experiment_file)
    registry = _registry(args.applier)
    options = {k: v for k, v in (("fail_fraction", args.fail_fraction), ("stop_after", args.stop_after))
               if v is not None}
    if options and args.host != "game":
        raise ValueError("--fail-fraction and --stop-after need --host game")
    experiment = load_yaml(path, Experiment)
    extra_inputs: dict[str, Path] = {}
    if options:
        options["seed"] = experiment.search.seed if experiment.search is not None else 0
    if args.host == "game":
        from .game.appliers import GAME_KNOBS, GameKnob

        settings, extra_inputs, options["state_dir"] = _game_setup(settings, path, experiment)
        for knob in GAME_KNOBS:
            if registry.get(knob) is None:
                registry.register(GameKnob(knob))
    host = factory(args.host, settings, **options)
    report = load_report_builder(args.report_builder) if args.report_builder else None
    builder = RunBuilder(settings, host, registry)
    orchestrator = Orchestrator(RunExecutor(settings, host), max_parallel=experiment.max_parallel)
    flow = ExperimentFlow(experiment, path, settings, host, builder=builder, orchestrator=orchestrator,
                          report_builder=report, report_file=Path(args.report_file) if args.report_file else None,
                          results_dir=Path(args.results_dir) if args.results_dir else None,
                          overwrite_inputs=args.overwrite, extra_inputs=extra_inputs,
                          accept_platform=args.accept_platform)
    result = flow.run()
    _say(f"experiment {experiment.experiment_id} done; results in {flow.results_dir}")
    if result is not None:
        _say(f"policies: {len(result.policies)}, in the front: {len(result.front)}")
    if report is not None:
        _say(flow.report_waiting if flow.report_waiting is not None else f"report built: {flow.report_path}")
    if flow.failed:
        _say(f"{len(flow.failed)} run(s) of the pilot failed: {', '.join(flow.failed)}")
        return 1
    return 0


def cmd_extract(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    if args.container:
        from .container.outside import run_in_container

        return run_in_container(args, settings, factory)
    path = Path(args.experiment_file)
    experiment = load_yaml(path, Experiment)
    extra_inputs: dict[str, Path] = {}
    options: dict[str, Path] = {}
    if args.host == "game":
        settings, extra_inputs, options["state_dir"] = _game_setup(settings, path, experiment)
    flow = ExperimentFlow(experiment, path, settings, factory(args.host, settings, **options),
                          results_dir=Path(args.results_dir) if args.results_dir else None, extra_inputs=extra_inputs)
    done = flow.extract()
    _say(f"experiment {experiment.experiment_id}: {len(done.written)} metric records of version {done.version} "
         f"written in {flow.results_dir / 'runs'}")
    if done.kept:
        _say(f"{len(done.kept)} runs had one already")
    for run_id, reason in done.left_out.items():
        _say(f"left out: {run_id}: {reason}")
    for name, (count, reason) in done.missing.items():
        _say(f"metric {name} is missing in {count} records: {reason}")
    return 1 if done.left_out or done.missing else 0


def cmd_container(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    from .container import image, outside

    if args.action == "check":
        return outside.check(settings, store=args.store)
    name = image.build(Path(args.wheels) if args.wheels else None)
    _say(f"built {name}")
    if args.sif:
        _say(str(image.write_sif(Path(args.sif))))
    return 0


def cmd_report(args: argparse.Namespace, settings: PersonalSettings, factory: HostFactory) -> int:
    if args.experiments_root:
        root = Path(args.experiments_root)
    elif settings.results_store_dir is not None:
        root = Path(settings.results_store_dir).expanduser() / "experiments"
    else:
        raise ValueError("no folder of results folders: set results_store_dir in your personal settings "
                         "(phase_1/settings.local.yaml) or pass --experiments-root")
    builder = load_report_builder(args.report_builder)
    _say(f"report built: {build_report(builder, Path(args.report_file), root)}")
    return 0


# -- parser --------------------------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="zrt", description="Pipeline of the Zurich robotaxi study.")
    p.add_argument("--settings", help="the personal settings file (default: phase_1/settings.local.yaml)")
    p.add_argument("-v", "--verbose", action="store_true", help="show progress messages")
    sub = p.add_subparsers(dest="command", required=True)

    def host_arg(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--host", choices=["local", "euler"], default="euler", help="where the run lives")

    def applier_arg(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--applier", action="append", default=[], metavar="PACKAGE.MODULE:NAME",
                        help="a knob applier to register (repeat the option for several)")

    sub.add_parser("settings", help="show which personal settings are set")

    sp = sub.add_parser("validate", help="check a data file")
    sp.add_argument("kind", choices=sorted(KINDS))
    sp.add_argument("file")

    sp = sub.add_parser("build", help="build the run folder of a run file")
    sp.add_argument("run_file")
    sp.add_argument("--domains", help="knob domains file: check the strategies against it")
    sp.add_argument("--overwrite", action="store_true", help="move an existing run folder aside and build a new one")
    host_arg(sp)
    applier_arg(sp)

    sp = sub.add_parser("submit", help="submit the job of a built run folder")
    sp.add_argument("run_folder", help="the run folder on the host")
    sp.add_argument("--wait", action="store_true", help="wait for the job and write its record")
    host_arg(sp)

    sp = sub.add_parser("run", help="build, submit and wait for one run file")
    sp.add_argument("run_file")
    sp.add_argument("--domains")
    sp.add_argument("--overwrite", action="store_true", help="move an existing run folder aside and build a new one")
    host_arg(sp)
    applier_arg(sp)

    sp = sub.add_parser("experiment", help="run an experiment: its reference run, then its profiles or its search")
    sp.add_argument("experiment_file")
    sp.add_argument("--report-builder", metavar="PACKAGE.MODULE:NAME", help="report builder to call at the end")
    sp.add_argument("--report-file", help="the report file given to the report builder")
    sp.add_argument("--results-dir", help="the results folder (default: <results_store_dir>/experiments/<id>)")
    sp.add_argument("--overwrite", action="store_true",
                    help="replace the stored copies of the input files when they differ from the current files")
    sp.add_argument("--accept-platform", action="store_true",
                    help="go on with a search that started on another platform or with other library versions; the "
                         "later batches may differ from those of an uninterrupted search")
    sp.add_argument("--host", choices=["local", "euler", "game"], default="euler",
                    help="where the runs live; game plays the cluster for the test game (README, Test game)")
    sp.add_argument("--fail-fraction", type=float, metavar="F",
                    help="with --host game: that fraction of the jobs fails, as a test of the failure handling")
    sp.add_argument("--stop-after", type=int, metavar="N",
                    help="with --host game: the host raises KeyboardInterrupt at the submission after N jobs "
                         "(the reference run counts as one), as a test of the stop and resume")
    sp.add_argument("--container", action="store_true",
                    help="run the experiment in the container image, for a result that every computer repeats "
                         "(README, The container)")
    applier_arg(sp)

    sp = sub.add_parser("extract", help="compute the metrics of the finished runs of an experiment again, with "
                                       "changed metric definitions")
    sp.add_argument("experiment_file")
    sp.add_argument("--results-dir", help="the results folder (default: <results_store_dir>/experiments/<id>)")
    sp.add_argument("--host", choices=["local", "euler", "game"], default="euler",
                    help="where the runs live; game is the test game")
    sp.add_argument("--container", action="store_true", help="compute the metrics in the container image")
    sp.set_defaults(report_builder=None, report_file=None)     # read by the program that starts the container

    sp = sub.add_parser("container", help="the container image: build it, and check this computer with it")
    actions = sp.add_subparsers(dest="action", required=True)
    build = actions.add_parser("build", help="build the image with Docker")
    build.add_argument("--wheels", metavar="FOLDER",
                       help="a folder with the packages, downloaded before with pip")
    build.add_argument("--sif", metavar="FOLDER",
                       help="also write the image as one file for Apptainer into this folder (for Euler)")
    check_parser = actions.add_parser("check", help="run the test game in the container and compare its result")
    check_parser.add_argument("--store", action="store_true", help="store the result instead of comparing it")

    sp = sub.add_parser("report", help="build the report of experiments that are done")
    sp.add_argument("report_file", help="the report file; its key 'experiments' lists the experiment ids")
    sp.add_argument("--report-builder", required=True, metavar="PACKAGE.MODULE:NAME", help="the report builder")
    sp.add_argument("--experiments-root", metavar="FOLDER",
                    help="the folder of the results folders (default: <results_store_dir>/experiments)")
    return p


_HANDLERS = {"settings": cmd_settings, "validate": cmd_validate, "build": cmd_build, "submit": cmd_submit,
             "run": cmd_run, "experiment": cmd_experiment,
             "extract": cmd_extract,
             "report": cmd_report, "container": cmd_container}

_ERRORS = (*HOST_ERRORS, ValueError, RuntimeError, KeyError, ImportError, AttributeError, TypeError, yaml.YAMLError)


def _failure(exc: Exception) -> int:
    sys.stderr.write(f"error: {exc}\n")
    return 1


def run_command(args: argparse.Namespace, settings: PersonalSettings, host_factory: HostFactory) -> int:
    """Run the command of the parsed arguments; return 0 on success and 1 on an error that is reported on stderr."""
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(message)s")
    try:
        return _HANDLERS[args.command](args, settings, host_factory)
    except _ERRORS as exc:
        return _failure(exc)


def _uses_settings(args: argparse.Namespace) -> bool:
    """False for the commands that read no personal setting: they work without the settings file."""
    if args.command == "validate" or (args.command == "container" and args.action == "build"):
        return False
    return not (args.command == "report" and args.experiments_root)


def main(argv: Sequence[str] | None = None, *, host_factory: HostFactory = make_host) -> int:
    """Run one command; return 0 on success and 1 on an error that is reported on stderr."""
    args = build_parser().parse_args(argv)
    try:
        if _uses_settings(args):
            settings = PersonalSettings.load(Path(args.settings) if args.settings else None)
        else:
            settings = PersonalSettings()
    except _ERRORS as exc:
        return _failure(exc)
    return run_command(args, settings, host_factory)
