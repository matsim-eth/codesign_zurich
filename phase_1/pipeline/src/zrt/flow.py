"""The experiment flow: from the experiment file to the search result and the report hook."""
from __future__ import annotations

import logging
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

from .builder import BuildError, RunBuilder, RunFolder
from .data import (Evaluation, Experiment, KnobDomains, MetricDefinitions, PersonalSettings, Profile, RunFile,
                   RunRecord, SearchResult, dump_yaml, load_yaml)
from .executor import Orchestrator, RunExecutor
from .hosts import Host, LocalHost, SshHost
from .metrics import MetricExtractor, RunOutputs
from .report import ReportBuilder

log = logging.getLogger(__name__)


class HostFetcher:
    """Copies a folder from a host to this computer (the method `get` of hosts.py is not used)."""

    def __init__(self, host: Host) -> None:
        self.host = host

    def get(self, remote: str, local: Path) -> None:
        local = Path(local)
        local.mkdir(parents=True, exist_ok=True)
        if isinstance(self.host, LocalHost):
            shutil.copytree(remote, local, dirs_exist_ok=True)
        elif isinstance(self.host, SshHost):
            args = ["scp", "-r", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={self.host.connect_timeout}",
                    f"{self.host.target}:{remote.rstrip('/')}/.", str(local)]
            done = self.host._call(args)
            if done.returncode != 0:
                raise RuntimeError(f"cannot fetch {remote}: {done.stderr.strip()}")
        else:
            raise NotImplementedError(f"cannot fetch files from a host of type {type(self.host).__name__}; "
                                      f"pass outputs_for to ExperimentFlow")


class ExperimentFlow:
    """Runs one experiment: the reference run, then the profiles (a pilot) or the search."""

    def __init__(self, experiment: Experiment, experiment_file: Path, settings: PersonalSettings, host: Host, *,
                 builder: RunBuilder | None = None, orchestrator: Orchestrator | None = None,
                 extractor: MetricExtractor | None = None,
                 outputs_for: Callable[[RunFolder, RunRecord], RunOutputs] | None = None,
                 report_builder: ReportBuilder | None = None, report_file: Path | None = None,
                 results_dir: Path | None = None) -> None:
        self.experiment = experiment
        self.experiment_file = Path(experiment_file)
        self.settings = settings
        self.host = host
        self.builder = builder if builder is not None else RunBuilder(settings, host)
        self.orchestrator = (orchestrator if orchestrator is not None
                             else Orchestrator(RunExecutor(settings, host), max_parallel=experiment.max_parallel))
        self._extractor = extractor
        self.outputs_for = outputs_for if outputs_for is not None else self._default_outputs
        self.report_builder = report_builder
        self.report_file = Path(report_file) if report_file is not None else None
        self.results_dir = (Path(results_dir) if results_dir is not None
                            else self.experiment_file.parent / "results" / experiment.experiment_id)
        self._domains: KnobDomains | None = None
        self._definitions: MetricDefinitions | None = None
        self._ref_outputs: RunOutputs | None = None
        self._counter = 0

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
            self._extractor = MetricExtractor(self.definitions)
        return self._extractor

    @property
    def reference_id(self) -> str:
        return f"{self.experiment.experiment_id}-ref"

    def _record_path(self, run_id: str) -> Path:
        return self.results_dir / "run_records" / f"{run_id}.yaml"

    def _folder(self, run_id: str) -> RunFolder:
        self.settings.require("runs_root")
        root = self.host.expand(self.settings.runs_root).rstrip("/")  # type: ignore[arg-type]
        exp = self.experiment.experiment_id
        return RunFolder(root=f"{root}/{exp}/{run_id}", experiment=exp, run_id=run_id)

    # -- run files ---------------------------------------------------------------------------------

    def reference_run_file(self) -> RunFile:
        return RunFile(run_id=self.reference_id, experiment=self.experiment.experiment_id,
                       scenario=self.experiment.reference_scenario, is_reference=True,
                       settings=self.experiment.run_settings)

    def run_file_for(self, profile: Profile, index: int) -> RunFile:
        exp = self.experiment
        return RunFile(run_id=f"{exp.experiment_id}-r{index:04d}", experiment=exp.experiment_id,
                       scenario=exp.scenario, municipality=profile.municipality, operator=profile.operator,
                       reference_run=self.reference_id, settings=exp.run_settings)

    # -- outputs -----------------------------------------------------------------------------------

    def _default_outputs(self, folder: RunFolder, record: RunRecord) -> RunOutputs:
        sample = self.experiment.run_settings.sample_size
        if isinstance(self.host, LocalHost):
            return RunOutputs(Path(folder.outputs_dir), folder.run_id, sample)
        cache = self.results_dir / "outputs_cache" / folder.run_id
        if not cache.exists():
            HostFetcher(self.host).get(folder.outputs_dir, cache)
        return RunOutputs(cache, folder.run_id, sample)

    # -- runs --------------------------------------------------------------------------------------

    def _save_record(self, record: RunRecord) -> None:
        dump_yaml(record, self._record_path(record.run_id))

    def ensure_reference(self) -> RunOutputs:
        """Build and run r0 once; reuse its record when it is already in the results folder."""
        if self._ref_outputs is not None:
            return self._ref_outputs
        folder = self._folder(self.reference_id)
        path = self._record_path(self.reference_id)
        if path.is_file():
            record = load_yaml(path, RunRecord)
            log.info("reusing the record of the reference run %s", self.reference_id)
        else:
            built = self.builder.build(self.reference_run_file(), overwrite=True)
            record = self.orchestrator.run_all([built])[0]
            self._save_record(record)
        if record.status != "completed":
            raise RuntimeError(f"the reference run {self.reference_id} did not complete: "
                               f"{record.status}, {record.message}")
        self._ref_outputs = self.outputs_for(folder, record)
        return self._ref_outputs

    def _failed(self, run: RunFile, message: str) -> tuple[RunRecord, Evaluation]:
        record = RunRecord(run_id=run.run_id, status="failed", code_version=run.settings.code_version,
                           message=message)
        self._save_record(record)
        profile = Profile(municipality=run.municipality, operator=run.operator)
        return record, Evaluation(run_id=run.run_id, profile=profile, status="failed")

    def simulate(self, profiles: list[Profile]) -> list[Evaluation]:
        """Run the profiles and return one evaluation each, in the same order (the search driver's simulator)."""
        reference = self.ensure_reference()
        defs = self.definitions
        objective_names = [m.name for m in defs.objectives()]
        constraint_names = [m.name for m in defs.constraints()]
        runs = [self.run_file_for(p, self._counter + i) for i, p in enumerate(profiles)]
        self._counter += len(profiles)

        results: dict[int, Evaluation] = {}
        folders: dict[int, RunFolder] = {}
        for i, run in enumerate(runs):
            try:
                folders[i] = self.builder.build(run, self.domains, overwrite=True)
            except BuildError as exc:
                log.warning("run %s cannot be built: %s", run.run_id, exc)
                results[i] = self._failed(run, str(exc))[1]
        order = sorted(folders)
        records = self.orchestrator.run_all([folders[i] for i in order]) if order else []
        for i, record in zip(order, records):
            self._save_record(record)
            results[i] = self._evaluate(runs[i], folders[i], record, reference, objective_names, constraint_names)
        return [results[i] for i in range(len(runs))]

    def _evaluate(self, run: RunFile, folder: RunFolder, record: RunRecord, reference: RunOutputs,
                  objective_names: list[str], constraint_names: list[str]) -> Evaluation:
        profile = Profile(municipality=run.municipality, operator=run.operator)
        if record.status != "completed":
            return Evaluation(run_id=run.run_id, profile=profile, status=record.status)
        try:
            metrics = self.extractor.extract(run, self.outputs_for(folder, record), reference)
        except Exception as exc:  # one bad run must not stop the experiment
            log.warning("metrics of run %s cannot be extracted: %s", run.run_id, exc)
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        dump_yaml(metrics, self.results_dir / "metric_records" / f"{run.run_id}.yaml")
        F = metrics.vector(objective_names)
        G = metrics.vector(constraint_names)
        if any(v is None for v in F + G):
            log.warning("run %s: a metric is missing; the run counts as failed for the search", run.run_id)
            return Evaluation(run_id=run.run_id, profile=profile, status="failed")
        profit = metrics.money_flows.Pi if metrics.money_flows is not None else None
        return Evaluation(run_id=run.run_id, profile=profile, status="completed",
                          objectives=[float(v) for v in F], constraints=[float(v) for v in G], profit=profit)

    # -- the experiment ----------------------------------------------------------------------------

    def run(self) -> SearchResult | None:
        """Run the experiment: a pilot runs its profiles and returns None; a search returns its result."""
        exp = self.experiment
        self.ensure_reference()
        result: SearchResult | None = None
        if exp.search is None:
            if exp.profiles:
                self.simulate(list(exp.profiles))
        else:
            from .search.driver import SearchDriver  # needs torch and botorch: imported only here

            defs = self.definitions
            driver = SearchDriver(self.domains, exp.search, self.simulate,
                                  [m.name for m in defs.objectives()], [m.name for m in defs.constraints()],
                                  exp.experiment_id)
            result = driver.run()
            dump_yaml(result, self.results_dir / "search_result.yaml")
        if self.report_builder is not None:
            if self.report_file is None:
                raise ValueError("report_file is needed when a report builder is given")
            self.report_builder.build(self.report_file, self.results_dir)
        return result
