"""The experiment flow: from the experiment file to the search result and the report hook.

Layout of the results folder (default `<results_store_dir>/experiments/<experiment_id>/`):

    experiment_entry.yaml        the experiment's entry: id, purpose, settings, status, runs so far, input copies
    inputs/experiment.yaml       byte-for-byte copies of the experiment file, the knob domains and the metric
    inputs/knob_domains.yaml     definitions, made before the first run
    inputs/metric_definitions.yaml
    inputs/zones.geojson         the shapes of the zones, when the experiment file names them
    evaluations.yaml             every evaluation so far (the checkpoint of a resume)
    reference_job.yaml           the job of the reference run; a resume polls it while `done` is false
    pending.yaml                 the batch being run: run ids, profiles, job ids and the evaluations of the runs
                                 that have ended; a resume finishes it first
    flow.lock                    exists while a flow runs on this folder: process id and start time (UTC)
    search_result.yaml          the result of a search
    platforms.yaml               of a search: each platform and library versions on which it chose runs, and from
                                 which evaluation on
    runs/<run_id>/run_record.yaml
    runs/<run_id>/metric_record.yaml
    runs/<run_id>/diagnostics/<metric>.csv
                                 the parts of a metric with `keep_parts`
    inputs/metric_definitions.<version>.yaml
                                 the changed definitions of a call of `extract`, byte for byte
    runs/<run_id>/metric_record.<version>.yaml
                                 the metric record that `extract` computes with these definitions
    runs/<run_id>/diagnostics.<version>/<metric>.csv
                                 the tables of the parts that `extract` computes with these definitions

The raw outputs that the providers need are copied to `<local_cache_dir>/outputs/<experiment_id>/<run_id>/`,
outside every git repository. Beside each copy, `<run_id>.source.yaml` names the job that produced it.
"""
from __future__ import annotations

import fnmatch
import importlib.util
import logging
import math
import os
import re
import shlex
import subprocess
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import TypeVar

import yaml
from pydantic import ValidationError

from .builder import ApplierRegistry, BuildError, RunBuilder, RunFolder, ScenarioError
from .data import (ID, MONEY_KNOBS, Evaluation, Experiment, KnobDomains, MetricDefinitions, MetricRecord, Model,
                   PersonalSettings, Profile, RunFile, RunRecord, RunSettings, SearchResult, Strategy, dump_yaml,
                   from_yaml_text, load_yaml, write_text_atomic, zone_problems)
from .executor import ExecutorError, JobHandle, Orchestrator, RunExecutor, clean_message
from .executor.executor import MAX_TRIES
from .hosts import HOST_ERRORS, ConnectionLost, Host, files_are_here
from .metrics import MetricExtractor, RunOutputs, provider_problems
from .report import ReportBuilder, report_after_experiment, report_problems
from .reproducibility import library_versions, platform_changes, platform_record, run_seed

log = logging.getLogger(__name__)

MAX_ERROR_LENGTH = 500  # characters of an unexpected build error in the run record
_T = TypeVar("_T")


def _host_failed(what: str, exc: Exception) -> RuntimeError:
    """The error that ends a call when an error of the host, or of the scenario copy on it, stays; `what` says what is
    kept or not done."""
    if isinstance(exc, ScenarioError):
        return RuntimeError(f"{exc}. Every run of the experiment has this error. {what}: remove the cause, and start "
                            f"the same command again")
    return RuntimeError(f"the host gives an error or no answer ({type(exc).__name__}: {exc}). {what}: start the same "
                        f"command again later")


class EvaluationFile(Model):
    """The content of evaluations.yaml."""

    experiment: str
    evaluations: list[Evaluation] = []


class ReferenceJob(Model):
    """The content of reference_job.yaml: the last job submitted for the reference run.

    `done` is true when the record of the job is in the results folder.
    """

    run_id: str
    job_id: str
    done: bool = False


class PendingRun(Model):
    """One run of the batch in progress: its place in the batch, its profile, its job and its evaluation."""

    run_id: str
    index: int
    profile: Profile
    job_id: str | None = None            # set when the job is submitted
    evaluation: Evaluation | None = None  # set when the run has ended


class PendingBatch(Model):
    """The content of pending.yaml: the batch being run, in the order of its profiles.

    `done` is true, with no runs, when the batch has been appended to evaluations.yaml.
    """

    experiment: str
    done: bool = True
    runs: list[PendingRun] = []


def _reasons(exc: ValidationError) -> str:
    """What is wrong with a run file, in one line and without the web links of pydantic."""
    return "; ".join(e["msg"].removeprefix("Value error, ") for e in exc.errors())


class Extraction(Model):
    """What one call of `ExperimentFlow.extract` did with the completed runs of an experiment."""

    version: str                                   # of the metric definitions, part of the records' file names
    written: list[str] = []                        # the run ids whose record this call wrote
    kept: list[str] = []                           # the run ids that had a record of this version
    left_out: dict[str, str] = {}                  # run id: why it has no record
    missing: dict[str, tuple[int, str]] = {}       # metric or money_flows: number of written records, first reason


class PlatformUse(Model):
    """One platform of a search: from which evaluation on it chose the runs, and what decides its arithmetic."""

    from_evaluation: int                  # the search chose its runs on this platform from this evaluation on
    versions: dict[str, str]
    platform: dict[str, str]


class PlatformFile(Model):
    """The content of platforms.yaml."""

    experiment: str
    platforms: list[PlatformUse] = []


def inside_git_repository(path: Path) -> bool:
    """Whether `path`, or a folder above it, holds a `.git` entry."""
    p = Path(path).expanduser().resolve()
    return any((q / ".git").exists() for q in [p, *p.parents])


def cache_in_repository(cache_dir: Path) -> str | None:
    """The sentence that refuses an outputs cache folder inside a git repository; None when it is outside."""
    if not inside_git_repository(cache_dir):
        return None
    return (f"the outputs cache folder {cache_dir} is inside a git repository; "
            f"set local_cache_dir to a folder outside every repository")


def results_folder(settings: PersonalSettings, experiment_id: str, results_dir: Path | None = None) -> Path:
    """The results folder of an experiment: `results_dir`, otherwise the folder in the results store."""
    if results_dir is not None:
        return Path(results_dir)
    if settings.results_store_dir is not None:
        return Path(settings.results_store_dir).expanduser() / "experiments" / experiment_id
    raise ValueError("no results folder: set results_store_dir in your personal settings "
                     "(phase_1/settings.local.yaml) or pass --results-dir")


def glob_matches(path: str, pattern: str) -> bool:
    """Whether the bash glob `pattern` (no shell options) matches the relative path, as in the job script.

    `*`, `?` and `[...]` never cross `/`, and a leading dot is matched only by a dot.
    """
    names, patterns = path.split("/"), pattern.split("/")
    return len(names) == len(patterns) and all(
        fnmatch.fnmatchcase(n, p) and (not n.startswith(".") or p.startswith("."))
        for n, p in zip(names, patterns))


class ExperimentFlow:
    """Runs one experiment: the reference run, then the profiles (a pilot) or the search."""

    def __init__(self, experiment: Experiment, experiment_file: Path, settings: PersonalSettings, host: Host, *,
                 builder: RunBuilder | None = None, orchestrator: Orchestrator | None = None,
                 extractor: MetricExtractor | None = None,
                 outputs_for: Callable[[RunFolder, RunRecord], RunOutputs] | None = None,
                 report_builder: ReportBuilder | None = None, report_file: Path | None = None,
                 results_dir: Path | None = None, cache_dir: Path | None = None,
                 overwrite_inputs: bool = False, extra_inputs: dict[str, Path] | None = None,
                 accept_platform: bool = False) -> None:
        self.experiment = experiment
        self.extra_inputs = dict(extra_inputs or {})    # further input files by key, kept like the three others
        self.overwrite_inputs = overwrite_inputs
        self.accept_platform = accept_platform          # go on with a search that another platform started
        self._stored_inputs: dict[str, str] | None = None
        self.experiment_file = Path(experiment_file)
        self.settings = settings
        self.host = host
        self.builder = builder if builder is not None else RunBuilder(settings, host)
        self.orchestrator = (orchestrator if orchestrator is not None
                             else Orchestrator(RunExecutor(settings, host), max_parallel=experiment.max_parallel))
        self._extractor = extractor
        self._custom_outputs = outputs_for is not None
        self.outputs_for = outputs_for if outputs_for is not None else self._default_outputs
        self.report_builder = report_builder
        self.report_file = Path(report_file) if report_file is not None else None
        self.report_path: Path | None = None      # the report that this call built
        self.report_waiting: str | None = None    # why the report is left for later
        self.results_dir = results_folder(settings, experiment.experiment_id, results_dir)
        self.cache_dir = (Path(cache_dir) if cache_dir is not None else Path(settings.local_cache_dir)).expanduser()
        self._domains: KnobDomains | None = None
        self._definitions: MetricDefinitions | None = None
        self._ref_outputs: RunOutputs | None = None
        self._runs_root: str | None = None     # the root folder of the runs, as the host expands it
        self._counter: int | None = None
        self.evaluations: list[Evaluation] = []
        self.failed: list[str] = []          # the run ids of a pilot that did not complete
        self._loaded = False
        self._pending: PendingBatch | None = None    # the interrupted batch that a resume finishes first

    # -- files -------------------------------------------------------------------------------------

    @property
    def domains(self) -> KnobDomains:
        if self._domains is None:
            self._domains = load_yaml(self.experiment_file.parent / self.experiment.knob_domains, KnobDomains)
        return self._domains

    @property
    def definitions(self) -> MetricDefinitions:
        if self._definitions is None:
            self._definitions = load_yaml(self.experiment_file.parent / self.experiment.metric_definitions,
                                          MetricDefinitions)
        return self._definitions

    @property
    def extractor(self) -> MetricExtractor:
        if self._extractor is None:
            self._extractor = MetricExtractor(self.definitions,
                                              clean=lambda text: clean_message(text, None, self.settings))
        return self._extractor

    @property
    def reference_id(self) -> str:
        return f"{self.experiment.experiment_id}-ref"

    def _run_dir(self, run_id: str) -> Path:
        return self.results_dir / "runs" / run_id

    def _record_path(self, run_id: str) -> Path:
        return self._run_dir(run_id) / "run_record.yaml"

    def _metric_path(self, run_id: str, version: str | None = None) -> Path:
        name = "metric_record.yaml" if version is None else f"metric_record.{version}.yaml"
        return self._run_dir(run_id) / name

    @property
    def evaluations_path(self) -> Path:
        return self.results_dir / "evaluations.yaml"

    @property
    def pending_path(self) -> Path:
        return self.results_dir / "pending.yaml"

    @property
    def reference_job_path(self) -> Path:
        return self.results_dir / "reference_job.yaml"

    @property
    def entry_path(self) -> Path:
        return self.results_dir / "experiment_entry.yaml"

    @property
    def lock_path(self) -> Path:
        return self.results_dir / "flow.lock"

    @property
    def platforms_path(self) -> Path:
        return self.results_dir / "platforms.yaml"

    def _folder(self, run_id: str) -> RunFolder:
        if self._runs_root is None:    # asked once, so that a connection lost later does not end the command here
            self.settings.require("runs_root")
            self._runs_root = self.host.expand(self.settings.runs_root).rstrip("/")  # type: ignore[arg-type]
        exp = self.experiment.experiment_id
        return RunFolder(root=f"{self._runs_root}/{exp}/{run_id}", experiment=exp, run_id=run_id)

    def _run_index(self, run_id: str) -> int | None:
        """The number of a run in its run id; None for the reference run and for any other name."""
        found = re.fullmatch(rf"{re.escape(self.experiment.experiment_id)}-r(\d+)", run_id)
        return int(found.group(1)) if found else None

    # -- state: checkpoint and resume --------------------------------------------------------------

    def _load_state(self) -> None:
        """Read the evaluations of an earlier call and set the next run index after the highest one recorded."""
        if self._loaded:
            return
        self._loaded = True
        if self.evaluations_path.is_file():
            self.evaluations = load_yaml(self.evaluations_path, EvaluationFile).evaluations
            log.info("resuming with %d earlier evaluations", len(self.evaluations))
        self._pending = None
        if self.pending_path.is_file():
            batch = load_yaml(self.pending_path, PendingBatch)
            if not batch.done:
                if {r.run_id for r in batch.runs} <= {e.run_id for e in self.evaluations}:
                    log.info("the pending batch is already in the evaluations")   # the stop came between two writes
                    self._save_pending(PendingBatch(experiment=self.experiment.experiment_id, done=True))
                else:
                    self._pending = batch
                    log.info("a batch of %d runs was interrupted: it is finished first", len(batch.runs))
        names = [e.run_id for e in self.evaluations]
        if self._pending is not None:
            names += [r.run_id for r in self._pending.runs]
        runs = self.results_dir / "runs"
        if runs.is_dir():
            names += [p.name for p in runs.iterdir() if p.is_dir()]
        indices = [i for n in names if (i := self._run_index(n)) is not None]
        self._counter = max(indices) + 1 if indices else 0

    def _check_platform(self) -> None:
        """Record the platform of a search; stop a resume on another one, unless `accept_platform` is set."""
        versions, system = library_versions(), platform_record()
        chosen = len(self.evaluations) + (len(self._pending.runs) if self._pending is not None else 0)
        record = (load_yaml(self.platforms_path, PlatformFile) if self.platforms_path.is_file()
                  else PlatformFile(experiment=self.experiment.experiment_id))
        if record.platforms:
            last = record.platforms[-1]
            changes = platform_changes(last.versions, versions) + platform_changes(last.platform, system)
            if not changes:
                return
            if not self.accept_platform:
                raise ValueError("the platform or the library versions changed since the search started:\n"
                                 + "\n".join(f"- {c}" for c in changes)
                                 + "\nGo on with the same platform and versions, use a new experiment id, or pass "
                                   "--accept-platform: the later batches may then differ from those of an "
                                   "uninterrupted search")
            log.warning("the search goes on with another platform or other library versions: %s", "; ".join(changes))
        elif chosen:
            log.warning("no platform is recorded for the first %d evaluations of this search", chosen)
        record.platforms.append(PlatformUse(from_evaluation=chosen, versions=versions, platform=system))
        dump_yaml(record, self.platforms_path)

    def _save_evaluations(self) -> None:
        dump_yaml(EvaluationFile(experiment=self.experiment.experiment_id, evaluations=self.evaluations),
                  self.evaluations_path)

    def _input_sources(self) -> dict[str, Path]:
        """The input files by their key: the three files of every experiment and the zones file if the experiment
        names one, resolved as the flow resolves them to load them, and the extra inputs.
        """
        folder = self.experiment_file.parent
        zones = self.experiment.zones
        return {"experiment": self.experiment_file, "knob_domains": folder / self.experiment.knob_domains,
                "metric_definitions": folder / self.experiment.metric_definitions,
                **({"zones": folder / zones.file} if zones is not None else {}), **self.extra_inputs}

    def _input_copy(self, key: str) -> Path:
        """The stored copy of the input file with the key `key`."""
        return self.results_dir / "inputs" / (f"{key}.geojson" if key == "zones" else f"{key}.yaml")

    def _store_inputs(self) -> dict[str, str]:
        """Copy the input files, byte for byte, to `<results_dir>/inputs/`; return their paths relative to it.

        A copy that exists and differs from its source stops the experiment, unless `overwrite_inputs` is set:
        then the copy is replaced.
        """
        if self._stored_inputs is not None:  # checked and copied at the first call only
            return self._stored_inputs
        sources = self._input_sources()
        copies = {key: self._input_copy(key) for key in sources}
        data = {key: path.read_bytes() for key, path in sources.items()}
        if not self.overwrite_inputs:
            for key, copy in copies.items():
                if copy.is_file() and copy.read_bytes() != data[key]:
                    raise ValueError(f"the inputs changed since the experiment started: {sources[key].name} differs "
                                     f"from its stored copy {copy}. Restore the file, use a new experiment id, "
                                     f"or pass --overwrite to replace the copies")
        for key, copy in copies.items():
            if not copy.is_file() or copy.read_bytes() != data[key]:
                if copy.is_file():
                    log.warning("the input %s differs from its stored copy and the copy is replaced; the "
                                "evaluations already stored were computed with the old inputs", sources[key].name)
                write_text_atomic(copy, data[key].decode("utf-8"))
        self._stored_inputs = {key: copy.relative_to(self.results_dir).as_posix() for key, copy in copies.items()}
        return self._stored_inputs

    def _write_entry(self, status: str) -> None:
        exp = self.experiment
        runs = self.results_dir / "runs"
        entry = {
            "experiment_id": exp.experiment_id,
            "purpose": exp.purpose,
            "files": self._store_inputs(),
            **({"zones": {"name_property": exp.zones.name_property}} if exp.zones is not None else {}),
            "run_settings": exp.run_settings.model_dump(mode="json"),
            "epsilon": exp.search.epsilon if exp.search is not None else None,
            "status": status,
            "runs": sorted(p.name for p in runs.iterdir() if p.is_dir()) if runs.is_dir() else [],
        }
        write_text_atomic(self.entry_path, yaml.safe_dump(entry, sort_keys=False, allow_unicode=True))

    # -- pre-flight --------------------------------------------------------------------------------

    def _provider(self, import_path: str) -> object:
        ex = self.extractor
        return (ex.provider if hasattr(ex, "provider") else ex._provider)(import_path)  # type: ignore[attr-defined]

    def _provider_paths(self) -> list[str]:
        """The import paths of every quantity provider and money-flow provider of the metric definitions."""
        defs = self.definitions
        paths = [m.provider for m in defs.metrics if m.provider is not None]
        if defs.money_flows is not None:
            paths += [fd.provider for fd in (defs.money_flows.tax, defs.money_flows.subsidy,
                                             defs.money_flows.incentives, defs.money_flows.revenue,
                                             defs.money_flows.operating_cost) if fd is not None]
        return list(dict.fromkeys(paths))

    def _needed_outputs(self) -> list[str]:
        """The output files that the providers read, each once, as paths relative to the output folder."""
        return sorted({needed for path in self._provider_paths()
                       for needed in self._provider(path).needed_outputs})  # type: ignore[attr-defined]

    def _needed_knobs(self) -> list[str]:
        exp = self.experiment
        names: set[str] = set(exp.scenario.people_knobs) | set(exp.reference_scenario.people_knobs)
        owners = ("municipality", "operator")
        if exp.search is None:
            for p in exp.profiles:
                names |= set(p.municipality.knobs) | set(p.operator.knobs)
            names |= {d.knob for o in owners for d in self.domains.for_owner(o) if d.fixed_value is not None}
        else:
            names |= {d.knob for o in owners for d in self.domains.for_owner(o)}
        return sorted(names)

    def preflight(self) -> list[str]:
        """Every problem that would make the experiment fail after the reference run has used cluster time."""
        exp, problems = self.experiment, []
        registry = getattr(self.builder, "registry", None)
        if registry is not None:
            problems += [f"no applier for knob '{n}'" for n in self._needed_knobs()
                         if n not in MONEY_KNOBS and registry.get(n) is None]
            problems += [f"no applier for setting '{name}'" for name in exp.run_settings.robotaxi_settings()
                         if registry.get(name) is None]
        fields = [f for f in type(exp.scenario).model_fields
                  if getattr(exp.scenario, f) != getattr(exp.reference_scenario, f)]
        if fields:
            problems.append(f"scenario and reference_scenario differ in {', '.join(fields)}: a reference run has "
                            f"the scenario of the runs of its experiment")
        problems += self.domains.check_people(exp.scenario.people_knobs)
        problems += self._service_area_problems()
        problems += self._profile_problems(registry)
        if registry is not None and exp.search is not None:
            problems += self._shared_problems(registry)
        defs = self.definitions
        keep = exp.run_settings.outputs_to_keep
        for path in self._provider_paths():
            try:
                provider = self._provider(path)
            except Exception:  # provider_problems, below, names it
                continue
            for needed in provider.needed_outputs:  # type: ignore[attr-defined]
                if not any(glob_matches(needed, pattern) for pattern in keep):
                    problems.append(f"provider '{path}' needs the output '{needed}', which no pattern of "
                                    f"run_settings.outputs_to_keep matches")
        problems += provider_problems(self.definitions, self.domains, self._provider)
        absent = [] if defs.money_flows is None else [
            n for n in type(defs.money_flows).model_fields
            if n != "vat_rate" and n not in defs.money_flows.model_fields_set]
        if absent and exp.search is None:
            log.warning("money_flows of the metric definitions has no entry for %s: the pilot counts each of them "
                        "as 0", ", ".join(absent))
        if exp.search is not None:
            if not defs.objectives():
                problems.append("a search needs at least one metric with the role objective")
            if defs.money_flows is None:
                problems.append("a search needs money_flows in the metric definitions "
                                "(without them the profit is undefined)")
            elif absent:
                problems.append(f"money_flows of the metric definitions has no entry for {', '.join(absent)}: "
                                f"give the provider of each, or write null for a flow that is always 0")
            problems += [f"knob '{d.knob}' is a free placement rule, which a search cannot choose: give it a "
                         f"fixed_value in the knob domains"
                         for d in self.domains.knobs if d.type == "placement" and d.fixed_value is None]
            if exp.search.reserve >= exp.search.budget_runs:
                problems.append(f"search.reserve of the experiment file is {exp.search.reserve}, and the budget is "
                                f"{exp.search.budget_runs} runs: the reserve is a part of the budget, so it must be "
                                f"smaller")
            delta, count = exp.search.delta, len(defs.objectives())
            if delta is None:
                log.warning("the search has no delta: its front is P_eps, for tests only (the target of the study "
                            "has a delta)")
            elif count and len(delta) != count:
                problems.append(f"search.delta of the experiment file has {len(delta)} numbers for {count} "
                                f"objectives: give one per objective")
            missing = [n for n in ("torch", "botorch") if importlib.util.find_spec(n) is None]
            if missing:
                problems.append(f"a search needs {' and '.join(missing)}, which cannot be imported: run "
                                f"'python -m pip install -c constraints.txt -e \".[search]\"' in phase_1/pipeline")
        if not self._custom_outputs and not files_are_here(self.host) and (cache := cache_in_repository(self.cache_dir)):
            problems.append(cache)
        cpus = exp.run_settings.resources.cpus
        share = exp.run_settings.resources.share or self.settings.euler_share
        if os.environ.get("SLURM_JOB_ID") and files_are_here(self.host) and share == "public" and cpus > 47:
            problems.append(f"a run asks for {cpus} cores, but on the public share one user's running jobs share 48 "
                            f"cores and this flow job uses one: ask for at most 47")
        return problems + report_problems(self.report_builder, self.report_file, self.experiment.experiment_id,
                                          self.results_dir)

    def _service_area_problems(self) -> list[str]:
        """The problems of the service area: its form, the zones file, and a fleet for an empty area."""
        exp, problems = self.experiment, []
        area = self.domains.get("service_area")
        streets = area is not None and area.form == "streets"
        if streets:
            problems.append("knob 'service_area' has the form 'streets': a service area given as a list of streets "
                            "is not implemented, use zones")
        if exp.zones is not None:
            choices = [] if area is None or streets else area.choices or []
            problems += zone_problems(self.experiment_file.parent / exp.zones.file, exp.zones.name_property, choices)
        fleet = self.domains.get("fleet_size")
        if exp.search is None or area is None or fleet is None or area.fixed_value not in (None, []):
            return problems
        allows_zero = fleet.contains(0) if fleet.fixed_value is None else fleet.fixed_value == 0
        if not allows_zero:
            problems.append("the service area can be empty, and then the only fleet is 0, but the domain of "
                            "fleet_size does not contain 0: let fleet_size contain 0, or fix service_area to a "
                            "set with a zone")
        return problems

    def _profile_problems(self, registry: ApplierRegistry | None) -> list[str]:
        """The profiles of a pilot that make no valid run file with the fixed knobs of the domains, with the reasons.

        A valid run file gets the checks that the builder would make after the reference run: the knobs against their
        domains, then the checks of the appliers. Each of their messages is one line.
        """
        problems = []
        refused: dict[str, list[int]] = {}     # message of a check: the numbers of its profiles
        for i, profile in enumerate(self.experiment.profiles):
            try:
                run = self.run_file_for(profile, i)
            except ValidationError as exc:
                problems.append(f"profile {i + 1} of the experiment file makes no valid run: {_reasons(exc)}")
                continue
            messages = (self.domains.check_strategy("municipality", run.municipality)
                        + self.domains.check_strategy("operator", run.operator))
            if registry is not None:
                try:
                    messages += registry.run_checks(run)
                except Exception as exc:  # the code of an owner: its error is a problem of this profile
                    messages.append(f"the checks of the appliers fail: {type(exc).__name__}: {exc}")
            for message in dict.fromkeys(messages):
                refused.setdefault(message, []).append(i + 1)
        return problems + [f"{message} (profile{'s' if len(numbers) > 1 else ''} {', '.join(map(str, numbers))} "
                           f"of the experiment file)" for message, numbers in refused.items()]

    def _shared_problems(self, registry: ApplierRegistry) -> list[str]:
        """The checks of the appliers on what every run of a search has: the scenario, the settings, the fixed knobs."""
        try:
            run = self.run_file_for(Profile(municipality=Strategy(), operator=Strategy()), 0)
        except ValidationError as exc:
            if self._service_area_problems():     # already named
                return []
            return [f"the fixed knobs of the knob domains make no valid run: {_reasons(exc)}"]
        try:
            return registry.run_checks(run)
        except Exception as exc:  # a check that needs a knob of the search, or a fault of a check
            log.warning("the checks of the appliers cannot run before the search (%s: %s); the builder calls them "
                        "for every run. If this error does not come from a free knob, every run of the search fails "
                        "when it is built, after the reference run", type(exc).__name__, exc)
            return []

    def check(self) -> None:
        """Raise ValueError with one message that lists every problem of the pre-flight."""
        problems = self.preflight()
        if problems:
            raise ValueError("pre-flight check failed:\n" + "\n".join(f"- {p}" for p in problems))

    # -- run files ---------------------------------------------------------------------------------

    def _settings_of(self, number: int | str, seed: int | None = None) -> RunSettings:
        """The run settings of one run: the seed is `seed`, or the seed of the run's number and the base seed."""
        settings = self.experiment.run_settings
        return settings.model_copy(update={"seed": run_seed(settings.seed, number) if seed is None else seed})

    def reference_run_file(self) -> RunFile:
        return RunFile(run_id=self.reference_id, experiment=self.experiment.experiment_id,
                       scenario=self.experiment.reference_scenario, is_reference=True,
                       settings=self._settings_of("ref"))     # no run has the number "ref": a seed of its own

    def _complete(self, profile: Profile) -> Profile:
        """The profile with the fixed knobs of the domains; the given profile is not changed."""
        return profile.model_copy(update={
            "municipality": self.domains.complete("municipality", profile.municipality),
            "operator": self.domains.complete("operator", profile.operator)})

    def run_file_for(self, profile: Profile, index: int) -> RunFile:
        exp = self.experiment
        settings = self._settings_of(index, profile.seed)     # a profile of the search's reserve gives its seed
        profile = self._complete(profile)
        return RunFile(run_id=f"{exp.experiment_id}-r{index:04d}", experiment=exp.experiment_id,
                       scenario=exp.scenario, municipality=profile.municipality, operator=profile.operator,
                       reference_run=self.reference_id, settings=settings)

    # -- outputs -----------------------------------------------------------------------------------

    def _cache_path(self, run_id: str) -> Path:
        return self.cache_dir / "outputs" / self.experiment.experiment_id / run_id

    def _default_outputs(self, folder: RunFolder, record: RunRecord) -> RunOutputs:
        sample = self.experiment.run_settings.sample_size
        if files_are_here(self.host):
            return RunOutputs(Path(folder.outputs_dir), folder.run_id, sample)
        if problem := cache_in_repository(self.cache_dir):
            raise ValueError(problem)
        cache = self._cache_path(folder.run_id)
        source = self._source_path(folder.run_id)
        made_by = record.model_dump(mode="json", include={"run_id", "slurm_job_id", "end_time"})
        if cache.exists():
            try:
                found = yaml.safe_load(source.read_text(encoding="utf-8"))
            except (OSError, ValueError, yaml.YAMLError):
                found = None
            if found != made_by:
                log.info("the cache of run %s is not from job %s: it is fetched again", folder.run_id,
                         record.slurm_job_id)
                self._retire_cache(folder.run_id)
        fresh = not cache.exists()
        if fresh and not self.host.exists(folder.outputs_dir):
            raise FileNotFoundError(f"the output folder {folder.outputs_dir} of run {folder.run_id} does not exist")
        if fresh and not self.host.run(f"find {shlex.quote(folder.outputs_dir)}/ -type f -print -quit").stdout.strip():
            raise FileNotFoundError(f"the output folder {folder.outputs_dir} of run {folder.run_id} holds no file")
        cache.mkdir(parents=True, exist_ok=True)
        # only what the providers read is copied; a file of the same job that is needed since then is added
        for needed in self._needed_outputs():
            remote = f"{folder.outputs_dir}/{needed}"
            if not (cache / needed).exists() and self.host.exists(remote):
                self.host.get(remote, cache / needed)
        if fresh:      # written last: a copy that was interrupted has no source and is fetched again
            write_text_atomic(source, yaml.safe_dump(made_by, sort_keys=False))
        return RunOutputs(cache, folder.run_id, sample)

    def _source_path(self, run_id: str) -> Path:
        """The file beside the cache of a run that names the job whose outputs it holds."""
        return self._cache_path(run_id).with_name(f"{run_id}.source.yaml")

    def _retire_cache(self, run_id: str) -> None:
        """Move the cache of a run that is run again out of the way, so that old outputs are never read."""
        cache = self._cache_path(run_id)
        if cache.exists():
            n = 1
            while (cache.with_name(f"{run_id}.old{n}").exists()
                   or cache.with_name(f"{run_id}.old{n}.source.yaml").exists()):
                n += 1
            cache.rename(cache.with_name(f"{run_id}.old{n}"))
            source = self._source_path(run_id)
            if source.exists():
                source.rename(cache.with_name(f"{run_id}.old{n}.source.yaml"))

    # -- the host ----------------------------------------------------------------------------------

    def _retried(self, what: str, action: Callable[[], _T]) -> _T:
        """The result of `action()`; an error of the host is tried again, MAX_TRIES tries in all.

        A missing file goes up at once: it does not come back.
        """
        for attempt in range(1, MAX_TRIES):
            try:
                return action()
            except FileNotFoundError:
                raise
            except HOST_ERRORS as exc:
                log.warning("%s failed (%d of %d): %s: %s", what, attempt, MAX_TRIES, type(exc).__name__, exc)
                self.orchestrator.sleep(self.orchestrator.poll_seconds)
        return action()

    def _build(self, run: RunFile) -> RunFolder:
        return self._retried(f"building run {run.run_id}",
                             lambda: self.builder.build(run, self.domains, overwrite=True))

    def _outputs(self, folder: RunFolder, record: RunRecord) -> RunOutputs:
        """The outputs of a completed run, from `outputs_for`."""
        return self._retried(f"copying the outputs of run {folder.run_id}", lambda: self.outputs_for(folder, record))

    # -- runs --------------------------------------------------------------------------------------

    def _save_record(self, record: RunRecord) -> None:
        dump_yaml(record, self._record_path(record.run_id))

    def _changes(self, folder: RunFolder, run: RunFile) -> list[str]:
        """The fields of the run file that make the stored run another simulation than the one of `run`.

        The resources count only through `cpus`, the number of threads. A file that is missing or not valid gives no
        field, and a warning: the record is then reused. A host that does not answer stops the call with RuntimeError.
        """
        def read() -> str:
            if not self.host.exists(folder.run_file):     # the folder may be gone while its outputs are in the cache
                raise FileNotFoundError(f"{folder.run_file} does not exist")
            return self.host.read_text(folder.run_file)

        try:
            text = self._retried(f"reading the run file of run {run.run_id}", read)
            found = from_yaml_text(text, RunFile).model_dump(mode="json")
        except (ConnectionLost, subprocess.TimeoutExpired) as exc:
            raise _host_failed(f"The stored run {run.run_id} is not compared with the present settings", exc) from exc
        except Exception as exc:
            log.warning("the run file of run %s cannot be read, so its settings cannot be compared with the present "
                        "ones: %s", run.run_id, exc)
            return []
        wanted = run.model_dump(mode="json")
        changed = [f"{part}.{key}" for part in ("scenario", "settings") for key, value in wanted[part].items()
                   if key != "resources" and found[part][key] != value]
        if found["settings"]["resources"]["cpus"] != wanted["settings"]["resources"]["cpus"]:
            changed.append("settings.resources.cpus")
        return changed

    def _reference_outputs(self, folder: RunFolder, record: RunRecord) -> RunOutputs:
        """The outputs of the reference run; FileNotFoundError when they are gone, RuntimeError on any other error."""
        try:
            return self._outputs(folder, record)
        except FileNotFoundError:
            raise
        except Exception as exc:
            raise RuntimeError(f"the outputs of the reference run {self.reference_id} cannot be copied or read "
                               f"({type(exc).__name__}: {exc}): start the same command again") from exc

    def ensure_reference(self) -> RunOutputs:
        """Build and run r0 once; reuse its record when it is completed, its outputs are there (`_with_files`) and its
        run file holds the present settings.
        """
        if self._ref_outputs is not None:
            return self._ref_outputs
        self._store_inputs()  # the inputs are kept before the first run is submitted
        folder = self._folder(self.reference_id)
        path = self._record_path(self.reference_id)
        self._finish_reference_job(folder)
        if path.is_file():
            record = load_yaml(path, RunRecord)
            if record.status != "completed":
                log.warning("the record of the reference run %s says %s; running it again",
                            self.reference_id, record.status)
            elif changed := self._changes(folder, self.reference_run_file()):
                log.warning("the reference run %s was simulated with another %s; running it again",
                            self.reference_id, ", ".join(changed))
            else:
                try:
                    outputs = self._with_files(self._reference_outputs(folder, record))
                except FileNotFoundError as exc:
                    log.warning("the outputs of the reference run %s cannot be read (%s); running it again",
                                self.reference_id, exc)
                else:
                    log.info("reusing the record of the reference run %s", self.reference_id)
                    self._ref_outputs = outputs
                    return outputs
        self._retire_cache(self.reference_id)
        try:
            built = self._build(self.reference_run_file())
        except HOST_ERRORS as exc:
            raise _host_failed(f"The reference run {self.reference_id} is not built", exc) from exc
        submitted: list[str] = []

        def on_submit(_folder: RunFolder, handle: JobHandle) -> None:
            submitted.append(handle.job_id)
            self._save_reference_job(handle.job_id)

        try:
            record = self.orchestrator.run_all([built], on_submit=on_submit)[0]
        except ExecutorError as exc:        # no record: the next call submits it
            raise RuntimeError(f"the reference run {self.reference_id} is not submitted: {exc}. Start the same command "
                               f"again later") from exc
        self._save_record(record)
        if submitted:
            self._save_reference_job(submitted[0], done=True)
        if record.status != "completed":
            raise RuntimeError(f"the reference run {self.reference_id} did not complete: "
                               f"{record.status}, {record.message}")
        self._ref_outputs = self._reference_outputs(folder, record)
        return self._ref_outputs

    def _save_reference_job(self, job_id: str, *, done: bool = False) -> None:
        dump_yaml(ReferenceJob(run_id=self.reference_id, job_id=job_id, done=done), self.reference_job_path)

    def _finish_reference_job(self, folder: RunFolder) -> None:
        """Bring the record of a reference job that an earlier process left into the results folder.

        The job's final record is used when there is one; otherwise the job is polled until it ends.
        """
        if not self.reference_job_path.is_file():
            return
        job = load_yaml(self.reference_job_path, ReferenceJob)
        if job.done or job.run_id != self.reference_id:
            return
        record = self._final_record(folder, job.job_id)
        if record is None:
            log.info("waiting for job %s of the reference run %s", job.job_id, self.reference_id)
            handle = JobHandle(run_id=self.reference_id, job_id=job.job_id, folder=folder)
            record = self.orchestrator.run_all([folder], handles={0: handle})[0]
        self._save_record(record)
        self._save_reference_job(job.job_id, done=True)

    def _failed(self, run: RunFile, message: str, seed: int | None,
                max_length: int | None = None) -> tuple[RunRecord, Evaluation]:
        # cut after the cleaning: a personal path that is cut in its middle is not recognised
        message = clean_message(message, self.host, self.settings)[:max_length]
        record = RunRecord(run_id=run.run_id, status="failed", code_version=run.settings.code_version, message=message)
        self._save_record(record)
        profile = Profile(municipality=run.municipality, operator=run.operator, seed=seed)
        return record, Evaluation(run_id=run.run_id, profile=profile, status="failed")

    def simulate(self, profiles: list[Profile]) -> list[Evaluation]:
        """Run the profiles and return one evaluation each, in the same order (the search driver's simulator)."""
        reference = self.ensure_reference()
        self._load_state()
        self._finish_pending(reference)
        first = self._counter
        runs = [self.run_file_for(p, first + i) for i, p in enumerate(profiles)]  # type: ignore[operator]
        self._counter += len(profiles)  # type: ignore[operator]
        batch = PendingBatch(experiment=self.experiment.experiment_id, done=False,
                             runs=[PendingRun(run_id=r.run_id, index=first + i, profile=p)  # type: ignore[operator]
                                   for i, (r, p) in enumerate(zip(runs, profiles))])
        self._save_pending(batch)       # before the first run is built: a stop from here on is resumable

        results: dict[int, Evaluation] = {}
        folders: dict[int, RunFolder] = {}
        for i, run in enumerate(runs):
            try:
                self._retire_cache(run.run_id)
                folders[i] = self._build(run)
            except (ScenarioError, *HOST_ERRORS) as exc:     # no job of the batch is submitted yet
                raise _host_failed("The batch is kept", exc) from exc
            except BuildError as exc:
                log.warning("run %s cannot be built: %s", run.run_id, exc)
                results[i] = self._failed(run, str(exc), profiles[i].seed)[1]
            except Exception as exc:  # a failure while building one run must not stop the experiment
                log.warning("run %s cannot be built: %s: %s", run.run_id, type(exc).__name__, exc)
                results[i] = self._failed(run, f"{type(exc).__name__} while building: {exc}", profiles[i].seed,
                                          MAX_ERROR_LENGTH)[1]
            if i in results:
                batch.runs[i].evaluation = results[i]
                self._save_pending(batch)
        return self._run_batch(batch, runs, folders, results, reference)

    def _save_pending(self, batch: PendingBatch) -> None:
        dump_yaml(batch, self.pending_path)

    def _run_batch(self, batch: PendingBatch, runs: list[RunFile], folders: dict[int, RunFolder],
                   results: dict[int, Evaluation], reference: RunOutputs,
                   handles: dict[str, JobHandle] | None = None,
                   ended: dict[int, RunRecord] | None = None) -> list[Evaluation]:
        """Run the folders of a batch, record each run as it ends, then append the batch to the evaluations.

        `results` holds the evaluations already known, by position in the batch. `handles` maps the run id of a
        job submitted by an earlier process to its handle: the job is polled, not submitted again. `ended` holds the
        final records that an earlier process left, by position. The batch is appended to evaluations.yaml in the
        order of its profiles, and pending.yaml is marked done after that. When the outputs of a run cannot be read,
        the other runs are settled first; then RuntimeError names the runs, and pending.yaml keeps the batch.

        When the host or Slurm refuses the runs that still wait (`Orchestrator.run_all`), RuntimeError is raised and the
        batch is kept: the evaluations of the ended runs are in pending.yaml, and a later call submits the other runs.
        """
        defs = self.definitions
        objective_names = [m.name for m in defs.objectives()]
        constraints = defs.constraints()
        position = {run.run_id: i for i, run in enumerate(runs)}

        def settle(i: int, record: RunRecord) -> None:
            self._save_record(record)
            results[i] = self._evaluate(runs[i], folders[i], record, reference, objective_names, constraints,
                                        batch.runs[i].profile.seed)
            batch.runs[i].evaluation = results[i]
            self._save_pending(batch)

        def on_record(folder: RunFolder, record: RunRecord) -> None:
            settle(position[folder.run_id], record)

        def on_submit(folder: RunFolder, handle: JobHandle) -> None:
            batch.runs[position[folder.run_id]].job_id = handle.job_id
            self._save_pending(batch)

        errors: dict[str, Exception] = {}

        def settle_or_keep(i: int, record: RunRecord) -> None:
            try:
                settle(i, record)
            except Exception as exc:     # raised after the loop, when every other run is settled
                errors[runs[i].run_id] = exc

        ended = ended or {}
        for i, record in ended.items():
            settle_or_keep(i, record)
        order = sorted(i for i in folders if i not in ended)
        known = handles or {}
        old = {k: known[folders[i].run_id] for k, i in enumerate(order) if folders[i].run_id in known}
        records: list[RunRecord] = []
        kept = None                   # why no job can be submitted: the batch is then kept
        if order:
            try:
                records = self.orchestrator.run_all([folders[i] for i in order], on_record=on_record,
                                                    on_submit=on_submit, handles=old)
            except ExecutorError as exc:
                kept = str(exc)
        for i, record in zip(order, records):
            if i not in results:      # the callback of the orchestrator did not settle this run
                settle_or_keep(i, record)
        problems = []
        if errors:
            reasons = "; ".join(f"{run_id}: {type(exc).__name__}: {exc}" for run_id, exc in errors.items())
            problems.append(f"the outputs of the runs {', '.join(errors)} cannot be copied or read ({reasons}): "
                            f"start the same command again; it evaluates these runs without new jobs")
        if kept is not None:
            problems.append(f"{kept}. The batch is kept: start the same command again later, it submits the runs that "
                            f"wait")
        if problems:
            raise RuntimeError(". ".join(problems))
        new = [results[i] for i in range(len(runs))]
        self.evaluations.extend(new)
        self._save_evaluations()
        self._save_pending(PendingBatch(experiment=self.experiment.experiment_id, done=True))
        self._pending = None
        self._write_entry("running")
        return new

    def _final_record(self, folder: RunFolder, job_id: str) -> RunRecord | None:
        """The final record of job `job_id`, which a stop interrupted, from the results folder or the run folder.

        Only a record of this run and of this job counts: a record of an earlier run with the same id does not.
        """
        path = self._record_path(folder.run_id)
        try:
            if path.is_file():
                record = load_yaml(path, RunRecord)
                if record.run_id == folder.run_id and record.slurm_job_id == job_id:
                    return record
            if self.host.exists(folder.record_file):
                record = from_yaml_text(self.host.read_text(folder.record_file), RunRecord)
                if record.run_id == folder.run_id and record.slurm_job_id == job_id:
                    return record
        except Exception as exc:     # a record cut by the stop: the run is polled or run again
            log.warning("the record of run %s cannot be read: %s", folder.run_id, exc)
        return None

    def _is_built(self, folder: RunFolder, run: RunFile, *, whole: bool) -> bool:
        """Whether the run folder is the whole folder of `run`.

        The builder writes build_info.yaml last, so a folder without it is partial. The run file must have the knobs
        and the seed of `run`: a folder of an earlier run with the same id does not count. With `whole`, the run file
        must equal `run` in every field, so that a run without a job gets the present settings.
        """
        if not (self.host.exists(folder.build_info_file) and self.host.exists(folder.run_file)):
            return False
        text = self.host.read_text(folder.run_file)
        try:
            found = from_yaml_text(text, RunFile)
        except (ValueError, yaml.YAMLError):
            return False
        if whole:
            return found == run
        return ((found.run_id, found.municipality, found.operator, found.scenario.people_knobs, found.settings.seed)
                == (run.run_id, run.municipality, run.operator, run.scenario.people_knobs, run.settings.seed))

    def _finish_pending(self, reference: RunOutputs) -> None:
        """Finish the batch that an earlier process left (pending.yaml not done), then append it to the evaluations.

        A run with an evaluation in the file keeps it. A run with a final record of its job is evaluated from that
        record. A run with a job id is polled until its job ends. A run without a job is submitted now. A run folder
        that is not the whole folder of its run (`_is_built`; without a job, also one with other settings) is moved
        aside and built again; its job, if it has one, is cancelled and the run is submitted again. The run ids of the
        batch are the ones it had, in the order of its profiles. An error of the host while a folder is checked or
        built, or an error of the scenario copy, stops with RuntimeError: pending.yaml keeps the batch, and a later call
        finishes it.
        """
        batch = self._pending
        if batch is None:
            return
        runs = [self.run_file_for(r.profile, r.index) for r in batch.runs]
        results = {i: r.evaluation for i, r in enumerate(batch.runs) if r.evaluation is not None}
        folders: dict[int, RunFolder] = {}
        handles: dict[int, JobHandle] = {}
        ended: dict[int, RunRecord] = {}
        for i, run in enumerate(runs):
            if i in results:
                continue
            folder = self._folder(run.run_id)
            job_id = batch.runs[i].job_id
            record = self._final_record(folder, job_id) if job_id is not None else None
            if record is not None:
                folders[i], ended[i] = folder, record
                continue
            try:
                built = self._retried(f"checking the folder of run {run.run_id}",
                                      lambda: self._is_built(folder, run, whole=job_id is None))
                if not built or job_id is None:                 # built or submitted anew: no old outputs
                    self._retire_cache(run.run_id)
                if not built:                                   # no folder, a partial one or one of another run
                    if job_id is not None:                      # it must not write into the new folder
                        self.orchestrator.executor.cancel_quietly(JobHandle(run.run_id, job_id, folder))
                        batch.runs[i].job_id = None
                        self._save_pending(batch)
                    folder = self._build(run)
            except (ScenarioError, *HOST_ERRORS) as exc:     # its job may run well: record nothing
                raise _host_failed("The batch is kept", exc) from exc
            except Exception as exc:
                log.warning("run %s cannot be built: %s: %s", run.run_id, type(exc).__name__, exc)
                results[i] = self._failed(run, f"{type(exc).__name__} while building: {exc}",
                                          batch.runs[i].profile.seed, MAX_ERROR_LENGTH)[1]
                batch.runs[i].evaluation = results[i]
                continue
            folders[i] = folder
            if batch.runs[i].job_id is not None:
                handles[i] = JobHandle(run_id=run.run_id, job_id=batch.runs[i].job_id, folder=folder)
        todo = {i: f for i, f in folders.items() if i not in results}
        log.info("finishing the interrupted batch: %d runs, %d evaluated, %d to poll, %d to submit",
                 len(runs), len(results) + len(ended), len(handles), len(todo) - len(handles) - len(ended))
        self._run_batch(batch, runs, todo, results, reference, {runs[i].run_id: h for i, h in handles.items()}, ended)

    def _evaluate(self, run: RunFile, folder: RunFolder, record: RunRecord, reference: RunOutputs,
                  objective_names: list[str], constraints: list, seed: int | None) -> Evaluation:
        """The evaluation of an ended run; `seed` is the seed of the profile that the run came from.

        An output folder that does not exist makes the run failed. Any other error of the copy goes up: the run has
        completed, and a later call evaluates it.
        """
        profile = Profile(municipality=run.municipality, operator=run.operator, seed=seed)
        if record.status != "completed":
            return Evaluation(run_id=run.run_id, profile=profile, status=record.status)
        try:
            outputs = self._outputs(folder, record)
        except FileNotFoundError as exc:
            log.warning("run %s has no outputs: %s", run.run_id, exc)
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        try:
            metrics = self.extractor.extract(run, outputs, reference, self._run_dir(run.run_id) / "diagnostics")
        except Exception as exc:  # one bad run must not stop the experiment
            log.warning("metrics of run %s cannot be extracted: %s", run.run_id, exc)
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        self._store_metrics(metrics, self._metric_path(run.run_id), self._run_dir(run.run_id) / "diagnostics")
        F = metrics.vector(objective_names)
        values = metrics.vector([m.name for m in constraints])
        if any(v is None for v in F + values):
            log.warning("run %s: a metric is missing; the run counts as failed for the search", run.run_id)
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        if self.definitions.money_flows is not None and metrics.money_flows is None:
            log.warning("run %s: the money flows cannot be computed, missing %s; the run counts as failed",
                        run.run_id, ", ".join(metrics.missing.get("money_flows", [])) or "unknown")
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        # G_m = F_m - bound_m (scoping.tex, Scheme, Role): G <= 0 means that the constraint holds.
        G = [float(v) - float(m.bound) for v, m in zip(values, constraints)]
        profit = metrics.money_flows.Pi if metrics.money_flows is not None else None
        named = [*zip(objective_names, F), *zip([m.name for m in constraints], G), ("profit", profit)]
        not_finite = [name for name, v in named if v is not None and not math.isfinite(v)]
        if not_finite:
            log.warning("run %s: the value of %s is not finite; the run counts as failed", run.run_id,
                        ", ".join(not_finite))
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        return Evaluation(run_id=run.run_id, profile=profile, status="completed",
                          objectives=[float(v) for v in F], constraints=G, profit=profit)

    def _store_metrics(self, metrics: MetricRecord, path: Path, tables: Path) -> None:
        """Write the metric record, then remove from `tables` the table of every metric that it does not name.

        In this order a stop leaves no record that names a table that is gone.
        """
        dump_yaml(metrics, path)
        for defn in self.definitions.metrics:
            if defn.keep_parts and defn.name not in metrics.diagnostics:
                try:
                    (tables / f"{defn.name}.csv").unlink(missing_ok=True)
                except OSError as exc:
                    log.warning("run %s, metric %s: the old table of its parts stays: %s", metrics.run_id, defn.name,
                                exc)

    # -- a pilot: the profiles that need a run ------------------------------------------------------

    def _evaluate_again(self, old: Evaluation, reference: RunOutputs) -> Evaluation | None:
        """A new evaluation of a completed run, from its kept outputs.

        None when its profile needs a new simulation: the run did not complete, its run file holds other settings,
        or its outputs are gone (`_with_files`). RuntimeError when the outputs cannot be copied or read.
        """
        path = self._record_path(old.run_id)
        if not path.is_file() or (record := load_yaml(path, RunRecord)).status != "completed":
            return None
        run = self.run_file_for(old.profile, self._run_index(old.run_id))  # type: ignore[arg-type]
        folder = self._folder(old.run_id)
        if changed := self._changes(folder, run):
            log.warning("run %s was simulated with another %s; its profile is simulated again",
                        old.run_id, ", ".join(changed))
            return None
        try:
            outputs = self._with_files(self._outputs(folder, record))
        except FileNotFoundError as exc:
            log.warning("the outputs of run %s are gone (%s); its profile is simulated again", old.run_id, exc)
            return None
        except Exception as exc:
            raise RuntimeError(f"the outputs of run {old.run_id} cannot be copied or read ({type(exc).__name__}: "
                               f"{exc}): start the same command again") from exc
        log.info("run %s is evaluated again from its kept outputs", old.run_id)
        return self._evaluate(run, folder, record, reference, [m.name for m in self.definitions.objectives()],
                              self.definitions.constraints(), old.profile.seed)

    def _open_profiles(self, reference: RunOutputs) -> list[Profile]:
        """The profiles of the pilot that need a run, in the order of the experiment file.

        Every entry of the list counts: a profile that it holds twice needs two runs. Completed runs whose evaluation
        failed are evaluated again first; a run that gives an evaluation serves one entry, completed or not.
        """
        left = [(p, self._complete(p)) for p in self.experiment.profiles]

        def entry(profile: Profile) -> int | None:
            wanted = self._complete(profile)
            return next((i for i, (_, complete) in enumerate(left) if complete == wanted), None)

        for evaluation in self.evaluations:
            if evaluation.status == "completed" and (k := entry(evaluation.profile)) is not None:
                del left[k]
        for i, evaluation in enumerate(self.evaluations):
            if evaluation.status == "completed" or (k := entry(evaluation.profile)) is None:
                continue
            new = self._evaluate_again(evaluation, reference)
            if new is None:
                continue
            self.evaluations[i] = new
            self._save_evaluations()      # at once: a stop then loses nothing
            del left[k]
            if new.status != "completed":
                self.failed.append(new.run_id)
        return [p for p, _ in left]

    # -- the experiment ----------------------------------------------------------------------------

    def _lock(self) -> None:
        """Create flow.lock, so that two flows never run on one results folder; ValueError when it exists."""
        self.results_dir.mkdir(parents=True, exist_ok=True)
        try:
            with self.lock_path.open("x", encoding="utf-8", newline="\n") as f:
                f.write(f"pid: {os.getpid()}\nstarted: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n")
        except FileExistsError:
            raise ValueError(f"another flow runs on this experiment: the file {self.lock_path} exists. If no flow "
                             f"runs on this experiment, remove the file") from None

    def run(self) -> SearchResult | None:
        """Run the experiment: a pilot runs its profiles and returns None; a search returns its result.

        The lock of the results folder is held during the whole call.
        """
        self._lock()
        try:
            return self._run()
        finally:
            self.lock_path.unlink(missing_ok=True)

    def _run(self) -> SearchResult | None:
        exp = self.experiment
        self.check()
        self._load_state()
        if exp.search is not None:
            self._check_platform()    # before anything in the folder changes
        self._write_entry("running")
        reference = self.ensure_reference()
        self._finish_pending(reference)
        result: SearchResult | None = None
        self.failed = []
        if exp.search is None:
            todo = self._open_profiles(reference)
            if todo:
                self.failed += [e.run_id for e in self.simulate(todo) if e.status != "completed"]
        else:
            from .search.driver import SearchDriver  # needs torch and botorch: imported only here

            defs = self.definitions
            driver = SearchDriver(self.domains, exp.search, self.simulate,
                                  [m.name for m in defs.objectives()], [m.name for m in defs.constraints()],
                                  exp.experiment_id)
            prior = list(self.evaluations)
            result = driver.run(prior) if prior else driver.run()
            dump_yaml(result, self.results_dir / "search_result.yaml")
        self._write_entry("done")     # before the report: the builder reads finished experiments only
        if self.report_builder is not None:
            self._report()
        return result

    # -- metrics of finished runs ------------------------------------------------------------------

    def extract(self) -> Extraction:
        """Compute the metric records of the completed runs with the present metric definitions, from kept outputs.

        The records get the version of the definitions in their names. No record is replaced and no job is submitted.
        The lock of the results folder is held during the whole call.
        """
        if not self.evaluations_path.is_file():
            raise ValueError(f"the experiment {self.experiment.experiment_id} has no evaluation in "
                             f"{self.results_dir}: run it first with 'zrt experiment'")
        self._lock()
        try:
            return self._extract()
        finally:
            self.lock_path.unlink(missing_ok=True)

    def _extract(self) -> Extraction:
        version = self._check_new_definitions()
        evaluations = load_yaml(self.evaluations_path, EvaluationFile).evaluations
        self._warn_unfinished(evaluations)
        self._needed_outputs()     # loads every provider: a broken definition stops here, before anything is written
        reference = self._stored_reference()
        self._keep_definitions(version)
        done = Extraction(version=version)
        for evaluation in evaluations:
            self._extract_run(evaluation, reference, done)
        return done

    def _definitions_copy(self, version: str) -> Path:
        return self.results_dir / "inputs" / f"metric_definitions.{version}.yaml"

    def _check_new_definitions(self) -> str:
        """The version of the present metric definitions; ValueError when they cannot name new records.

        Every other input file must be the one of the runs, byte for byte its stored copy.
        """
        sources = self._input_sources()
        source = sources.pop("metric_definitions")
        version = self.definitions.version
        if not re.fullmatch(ID, version):
            raise ValueError(f"the version '{version}' of {source.name} cannot be part of a file name: use letters, "
                             f"digits, '_', '.' and '-', with a letter or a digit first")
        for key, path in sources.items():
            copy = self._input_copy(key)
            if not copy.is_file():
                raise ValueError(f"the input {path.name} has no stored copy {copy}: use the input files of the runs")
            if copy.read_bytes() != path.read_bytes():
                raise ValueError(f"the input {path.name} differs from its stored copy {copy}: restore the file; only "
                                 f"the metric definitions may change")
        advice = "give the changed definitions a new version"
        original = load_yaml(self._input_copy("metric_definitions"), MetricDefinitions)
        if original.version == version:
            raise ValueError(f"the records of this experiment already have the version '{version}': {advice}")
        copy = self._definitions_copy(version)
        if copy.is_file() and copy.read_bytes() != source.read_bytes():
            raise ValueError(f"other definitions of the version '{version}' are stored in {copy}: {advice}")
        return version

    def _keep_definitions(self, version: str) -> None:
        copy = self._definitions_copy(version)
        if not copy.is_file():
            write_text_atomic(copy, self._input_sources()["metric_definitions"].read_bytes().decode("utf-8"))

    def _warn_unfinished(self, evaluations: list[Evaluation]) -> None:
        """Warn of the runs of an unfinished batch: they have no evaluation yet, so they get no record."""
        if not self.pending_path.is_file():
            return
        batch = load_yaml(self.pending_path, PendingBatch)
        known = {e.run_id for e in evaluations}
        left = [r.run_id for r in batch.runs if r.run_id not in known]
        if not batch.done and left:
            log.warning("a batch is not finished, its runs are left out: %s", ", ".join(left))

    def _with_files(self, outputs: RunOutputs) -> RunOutputs:
        """`outputs`, when the run has left a file; else FileNotFoundError.

        A cleanup of the scratch storage can remove the files of a run and leave its folders. Any file counts: a run
        without a robotaxi, such as the reference run, may write none of the files that the providers need. A local
        copy is made only from a folder that holds a file (`_default_outputs`), so it counts even when it is empty.
        """
        if not outputs.root.is_dir():
            raise FileNotFoundError(f"{outputs.root} does not exist")
        if outputs.root != self._cache_path(outputs.run_id) and not any(p.is_file() for p in outputs.root.rglob("*")):
            raise FileNotFoundError(f"{outputs.root} holds no file")
        return outputs

    def _stored_reference(self) -> RunOutputs:
        """The outputs of the completed reference run; ValueError when there are none. The run is never started."""
        path = self._record_path(self.reference_id)
        record = load_yaml(path, RunRecord) if path.is_file() else None
        if record is None or record.status != "completed":
            raise ValueError(f"the reference run {self.reference_id} has no completed record in {path.parent}: run "
                             f"the experiment first with 'zrt experiment'")
        try:
            return self._with_files(self._reference_outputs(self._folder(self.reference_id), record))
        except FileNotFoundError as exc:
            raise ValueError(f"the outputs of the reference run {self.reference_id} are gone ({exc}): restore them, "
                             f"or run the experiment again with a new experiment id") from exc

    def _extract_run(self, evaluation: Evaluation, reference: RunOutputs, done: Extraction) -> None:
        """Write the new metric record of one evaluated run, if the run is completed and has none yet."""
        run_id = evaluation.run_id
        path = self._record_path(run_id)
        if not path.is_file() or (record := load_yaml(path, RunRecord)).status != "completed":
            return
        target = self._metric_path(run_id, done.version)
        if target.is_file():
            done.kept.append(run_id)
            return
        try:
            run = self.run_file_for(evaluation.profile, self._run_index(run_id))  # type: ignore[arg-type]
        except ValidationError as exc:     # the rules of the knobs can change after the run
            done.left_out[run_id] = f"its profile makes no valid run: {_reasons(exc)}"
            return
        try:
            outputs = self._with_files(self._outputs(self._folder(run_id), record))
        except FileNotFoundError as exc:
            done.left_out[run_id] = f"no outputs ({exc})"
            return
        except Exception as exc:
            raise RuntimeError(f"the outputs of run {run_id} cannot be copied or read ({type(exc).__name__}: {exc}): "
                               f"start the same command again") from exc
        try:
            tables = self._run_dir(run_id) / f"diagnostics.{done.version}"
            metrics = self.extractor.extract(run, outputs, reference, tables)
        except Exception as exc:  # one bad run must not stop the others
            done.left_out[run_id] = " ".join(f"{type(exc).__name__}: {exc}".split())
            return
        self._store_metrics(metrics, target, tables)
        done.written.append(run_id)
        for name, reasons in metrics.missing.items():
            count, first = done.missing.get(name, (0, "; ".join(reasons)))
            done.missing[name] = (count + 1, first)

    def _report(self) -> None:
        """Build the report, or leave it for later when other experiments of the report are not done."""
        self.report_path = self.report_waiting = None
        self.report_path, self.report_waiting = report_after_experiment(
            self.report_builder, self.report_file, self.experiment.experiment_id, self.results_dir)
