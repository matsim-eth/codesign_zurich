"""The run builder: turn a run file into a run folder on a host."""
from __future__ import annotations

import fnmatch
import logging
import math
import posixpath
import re
import shlex
import subprocess
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

import yaml

from ..data import MONEY_KNOBS, KnobDomains, PersonalSettings, RunFile, to_yaml_text
from ..hosts import HOST_ERRORS, ConnectionLost, Host, check_safe_path
from .appliers import (RUNNER_OPTION_NAME, Applier, ApplierRegistry, BuildContext, Override,  # noqa: F401
                       RunFolderDraft, default_registry, load_overrides)
from .matsim_config import MatsimConfig

log = logging.getLogger(__name__)

_REL_PATH = re.compile(r"[A-Za-z0-9][A-Za-z0-9_./-]*")

# the logsum of each person: the model writes this file only on demand, because it evaluates every person once more
LOGSUMS_FILE = "dmc_logsums.csv"


@dataclass(frozen=True)
class RunFolder:
    root: str
    experiment: str
    run_id: str

    @property
    def run_file(self) -> str:
        return f"{self.root}/run_file.yaml"

    @property
    def overrides_file(self) -> str:
        return f"{self.root}/overrides.yaml"

    @property
    def runner_options_file(self) -> str:
        return f"{self.root}/runner_options.yaml"

    @property
    def build_info_file(self) -> str:
        return f"{self.root}/build_info.yaml"

    @property
    def job_script(self) -> str:
        return f"{self.root}/job.sbatch"

    @property
    def outputs_dir(self) -> str:
        return f"{self.root}/outputs"

    @property
    def record_file(self) -> str:
        return f"{self.root}/run_record.yaml"

    def relative_outputs(self) -> str:
        return f"{self.experiment}/{self.run_id}/outputs"


class BuildError(ValueError):
    """The run file cannot be built; the message names the knob or setting."""


class ScenarioError(BuildError):
    """The scenario copy or the personal settings do not fit the run file.

    All runs of an experiment share the scenario and the settings, so every one of them has this error.
    """


@contextmanager
def _error_of_run(what: str) -> Iterator[None]:
    """An error of the host that the code inside raises belongs to this run: it becomes a BuildError that starts with
    `what`.

    A lost connection and a time-out go up as they are: the host was not reached.
    """
    try:
        yield
    except (ConnectionLost, subprocess.TimeoutExpired):
        raise
    except HOST_ERRORS as exc:
        raise BuildError(f"{what}: {type(exc).__name__}: {exc}") from exc


class RunBuilder:
    def __init__(self, settings: PersonalSettings, host: Host, registry: ApplierRegistry | None = None) -> None:
        self.settings = settings
        self.host = host
        self.registry = registry if registry is not None else default_registry()

    # -- steps -------------------------------------------------------------------------------------

    def _check_knobs(self, run: RunFile, domains: KnobDomains | None) -> None:
        problems = []
        if domains is not None:
            if not run.is_reference:  # a reference run has no knob of the municipality or of the operator
                for owner, strategy in (("municipality", run.municipality), ("operator", run.operator)):
                    problems += domains.check_strategy(owner, strategy)
                    # the run file is the only source of the parameters: nothing completes a fixed knob here
                    problems += [
                        f"knob '{d.knob}' is fixed to {d.fixed_value!r} in the knob domains, but the run file leaves "
                        f"it out: add it to {owner}.knobs of the run file"
                        + (f" and its form {d.form!r} to {owner}.forms" if d.form is not None else "")
                        for d in domains.for_owner(owner)
                        if d.fixed_value is not None and d.knob not in strategy.knobs
                    ]
            problems += domains.check_people(run.scenario.people_knobs)
        with _error_of_run("a check of the run failed"):
            problems += self.registry.run_checks(run)
        if problems:
            raise BuildError("; ".join(problems))

    def _check_model_version(self, run: RunFile, clone_dir: str) -> str:
        tag = run.scenario.model_tag
        result = self.host.run(f"git -C {shlex.quote(clone_dir)} describe --tags --exact-match", check=False)
        found = result.stdout.strip()
        if result.returncode != 0 or found != tag:
            raise ScenarioError(
                f"scenario.model_tag '{tag}' does not match the model clone {clone_dir}: "
                f"found '{found or result.stderr.strip() or 'no tag'}'"
            )
        return tag

    def _check_sample_size(self, run: RunFile, config: MatsimConfig) -> None:
        """The population and the road capacities of a scenario fix its sample size; the run file must agree."""
        value = config.get("eqasim", "sampleSize")
        if value is None:  # a config without the parameter, as in the test game
            return
        try:
            of_scenario = float(value)
        except ValueError as e:
            raise ScenarioError(f"the parameter eqasim.sampleSize of scenario.config '{run.scenario.config}' is not a "
                                f"number: {value!r}") from e
        if not math.isclose(of_scenario, run.settings.sample_size):
            raise ScenarioError(f"settings.sample_size is {run.settings.sample_size}, but eqasim.sampleSize of "
                                f"scenario.config '{run.scenario.config}' is {value}: the sample size belongs to the "
                                f"scenario; set settings.sample_size to {value}")

    def _builtin_settings(self, run: RunFile, draft: RunFolderDraft, context: BuildContext) -> None:
        s = run.settings
        draft.set("controller.lastIteration", s.iterations - 1, "iterations")
        draft.set("global.randomSeed", s.seed, "seed")
        draft.set("global.numberOfThreads", s.resources.cpus, "resources.cpus")
        # a config without the module, as in the test game, belongs to a program that does not know the parameter
        if ("eqasim" in context.config.modules()
                and any(fnmatch.fnmatchcase(LOGSUMS_FILE, pattern) for pattern in s.outputs_to_keep)):
            draft.set("eqasim.writeLogsums", "true", "outputs_to_keep")
        if s.network_calibration:
            draft.set("eqasim:networkCalibration.calibrate", ",".join(s.network_calibration),
                      "network_calibration")
        if run.is_reference:  # a reference run has no robotaxi: its settings do not apply
            return
        for name, value in s.robotaxi_settings().items():
            applier = self.registry.get(name)
            if applier is None:
                raise BuildError(f"no applier for setting '{name}'")
            with _error_of_run(f"setting '{name}' cannot be applied"):
                applier.apply(value, draft, context)

    def _variant(self, run: RunFile, draft: RunFolderDraft, context: BuildContext) -> None:
        variant = run.scenario.variant
        if variant is None:
            return
        folder = f"{context.clone_dir}/variants/{variant}"
        result = self.host.run(f"ls -1 {shlex.quote(folder)}/", check=False)
        if result.returncode != 0:
            raise ScenarioError(f"scenario.variant '{variant}' not found: {folder} cannot be listed")
        files = {f.strip() for f in result.stdout.splitlines() if f.strip()}
        for nested in context.config.nested_file_params():
            base = posixpath.basename(nested.value)
            if base in files:
                raise ScenarioError(
                    f"scenario.variant '{variant}' holds the file '{base}' of the parameter '{nested.param}' in "
                    f"the parameter set '{'/'.join(nested.sets)}' of module '{nested.module}': an override cannot "
                    f"reach a parameter inside a parameter set"
                )
        replaced: set[str] = set()
        for module, param, value in context.config.file_params():
            base = posixpath.basename(value)
            if base in files:
                draft.set(f"{module}.{param}", f"{folder}/{base}", f"variant:{variant}")
                replaced.add(base)
        if not replaced:
            raise ScenarioError(f"scenario.variant '{variant}' changes nothing: no file of {folder} "
                                f"({', '.join(sorted(files)) or 'empty'}) has the name of a file parameter of "
                                f"'{run.scenario.config}'; give the files the names that the config uses")
        unused = sorted(f for f in files - replaced if not f.lower().startswith("readme"))
        if unused:
            log.warning("scenario.variant '%s': no parameter of '%s' names these files, so they change nothing: %s",
                        variant, run.scenario.config, ", ".join(unused))

    def _knobs(self, run: RunFile, draft: RunFolderDraft, context: BuildContext) -> None:
        groups = (run.scenario.people_knobs, run.municipality.knobs, run.operator.knobs)
        for knobs in groups:
            for name in sorted(knobs):
                applier: Applier | None = self.registry.get(name)
                if applier is None:
                    if name in MONEY_KNOBS:  # it changes no input of the simulation
                        continue
                    raise BuildError(f"no applier for knob '{name}'")
                with _error_of_run(f"knob '{name}' cannot be applied"):
                    applier.apply(knobs[name], draft, context)

    def _write(self, run: RunFile, draft: RunFolderDraft, root: str, folder: RunFolder, model_version: str,
               context: BuildContext, overwrite: bool) -> None:
        if self.host.exists(root):
            if not overwrite:
                raise BuildError(f"run folder {root} exists already; use overwrite to move it aside and build a new one")
            # keep the old folder (nothing is deleted) so that old and new files never mix
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            prev, n = f"{root}.prev-{stamp}", 0
            while self.host.exists(prev):
                n += 1
                prev = f"{root}.prev-{stamp}-{n}"
            self.host.run(f"mv {shlex.quote(root)} {shlex.quote(prev)}")
            log.info("moved the old run folder to %s", prev)
        self.host.mkdir(root)
        self.host.write_text(folder.run_file, to_yaml_text(run))
        self.host.write_text(folder.overrides_file,
                             yaml.safe_dump([asdict(o) for o in draft.overrides], sort_keys=False))
        self.host.write_text(folder.runner_options_file,
                             yaml.safe_dump([asdict(o) for o in draft.options], sort_keys=False))
        for rel, text in draft.files.items():
            self.host.write_text(f"{root}/files/{rel}", text)
        info = {
            "model_version": model_version,
            "scenario_dir": context.scenario_dir,
            "config": f"{context.scenario_dir}/{run.scenario.config}",
            "code_version": run.settings.code_version,
            "built_at": datetime.now(timezone.utc).isoformat(timespec="microseconds"),  # two builds differ
        }
        self.host.write_text(folder.build_info_file, yaml.safe_dump(info, sort_keys=False))

    # -- entry point -------------------------------------------------------------------------------

    def build(self, run: RunFile, knob_domains: KnobDomains | None = None, *,
              overwrite: bool = False) -> RunFolder:
        """Build the run folder of a run file; raise BuildError, naming the knob or setting, on a problem."""
        try:
            self.settings.require("runs_root", "scenario_dir")
        except ValueError as e:
            raise ScenarioError(str(e)) from e
        runs_root = self.host.expand(self.settings.runs_root)  # type: ignore[arg-type]
        scenario_dir = self.host.expand(self.settings.scenario_dir).rstrip("/")  # type: ignore[arg-type]
        clone_dir = posixpath.dirname(scenario_dir)
        try:
            check_safe_path(runs_root, "runs_root")  # it enters the #SBATCH lines of the job script
            check_safe_path(scenario_dir, "scenario_dir")
        except ValueError as e:
            raise ScenarioError(str(e)) from e
        for what, value in (("scenario.config", run.scenario.config), ("scenario.variant", run.scenario.variant)):
            if value is None:
                continue
            if not _REL_PATH.fullmatch(value) or ".." in value.split("/"):
                raise ScenarioError(f"{what} {value!r} is not allowed: use only A-Z a-z 0-9 _ . / - and no '..'")

        self._check_knobs(run, knob_domains)
        model_version = self._check_model_version(run, clone_dir)

        config_path = f"{scenario_dir}/{run.scenario.config}"
        if not self.host.exists(config_path):
            raise ScenarioError(f"scenario.config '{run.scenario.config}' is missing: {config_path} does not exist")
        text = self.host.read_text(config_path)  # an error of the host goes up
        try:
            config = MatsimConfig.from_text(text)
        except ValueError as e:
            raise ScenarioError(f"scenario.config '{run.scenario.config}' cannot be read ({config_path}): {e}") from e
        self._check_sample_size(run, config)

        context = BuildContext(self.settings, self.host, scenario_dir, clone_dir, config)
        folder = RunFolder(root=f"{runs_root.rstrip('/')}/{run.experiment}/{run.run_id}",
                           experiment=run.experiment, run_id=run.run_id)
        draft = RunFolderDraft(run, folder.root)
        self._builtin_settings(run, draft, context)
        self._variant(run, draft, context)
        self._knobs(run, draft, context)
        for o in draft.overrides:
            if "\n" in str(o.value) or "\r" in str(o.value):
                raise BuildError(f"the value of override '{o.key}' (source {o.source}) holds a line break")
        for p in draft.options:
            if not RUNNER_OPTION_NAME.fullmatch(p.name):
                raise BuildError(f"runner option {p.name!r} (source {p.source}) is not allowed: use drt-vehicles, "
                                 f"mode-parameter:<p> or cost-parameter:<p>, with <p> of A-Z a-z 0-9 _ .")
            if "\n" in p.value or "\r" in p.value:
                raise BuildError(f"the value of runner option '{p.name}' (source {p.source}) holds a line break")

        self._write(run, draft, folder.root, folder, model_version, context, overwrite)
        log.info("built run folder %s", folder.root)
        return folder
