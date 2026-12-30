"""Appliers: the code that turns one knob or setting value into inputs of a run."""
from __future__ import annotations

import importlib
import re
from dataclasses import dataclass, field
from typing import Protocol

import yaml

from ..data import KnobValue, PersonalSettings, RunFile
from ..hosts import Host
from .matsim_config import MatsimConfig


@dataclass
class Override:
    key: str       # as in --config:<key>, for example "controller.lastIteration"
    value: str
    source: str    # the knob, setting or variant that set it


def load_overrides(text: str) -> list[Override]:
    """Read the text of overrides.yaml."""
    data = yaml.safe_load(text) or []
    return [Override(key=str(d["key"]), value=str(d["value"]), source=str(d["source"])) for d in data]


# the options of the Java runner that an applier may pass (SimulationRunner.parseCommandLine)
RUNNER_OPTION_NAME = re.compile(r"drt-vehicles|(mode|cost)-parameter:[A-Za-z0-9_.]+")


@dataclass
class RunnerOption:
    name: str      # as in --<name>, for example "drt-vehicles" or "mode-parameter:<p>"
    value: str
    source: str    # the knob or setting that set it


def load_runner_options(text: str) -> list[RunnerOption]:
    """Read the text of runner_options.yaml."""
    data = yaml.safe_load(text) or []
    return [RunnerOption(name=str(d["name"]), value=str(d["value"]), source=str(d["source"])) for d in data]


@dataclass
class BuildContext:
    settings: PersonalSettings
    host: Host
    scenario_dir: str
    clone_dir: str
    config: MatsimConfig


class RunFolderDraft:
    """What the builder collects before it writes the run folder."""

    def __init__(self, run: RunFile, root: str | None = None) -> None:
        self.run = run
        self.root = root      # the run folder on the host
        self.overrides: list[Override] = []
        self.options: list[RunnerOption] = []
        self.files: dict[str, str] = {}

    def set(self, key: str, value: object, source: str) -> None:
        """Set a config override; a later call with the same key replaces the earlier one."""
        self.overrides = [o for o in self.overrides if o.key != key]
        self.overrides.append(Override(key, str(value), source))

    def add_option(self, name: str, value: object, source: str) -> None:
        """Pass an option to the Java runner; a later call with the same name replaces the earlier one."""
        self.options = [o for o in self.options if o.name != name]
        self.options.append(RunnerOption(name, str(value), source))

    def add_file(self, relative_path: str, text: str) -> None:
        self.files[relative_path] = text

    def file_path(self, relative_path: str) -> str:
        """The absolute path on the host of a file added with `add_file`."""
        if self.root is None:
            raise ValueError(f"file_path('{relative_path}'): the draft has no run folder")
        return f"{self.root}/files/{relative_path}"


class Applier(Protocol):
    """Turns the value of one knob or setting into inputs of a run.

    An applier may also have a method `check(run) -> list[str]`: the problems of the run across knobs, one message
    each, naming the knob or setting. The builder calls it for every run that has the knob of the applier's name,
    and for every run, other than a reference run, that sets the robotaxi setting of that name
    (`RunSettings.robotaxi_settings`).

    The pre-flight check of an experiment calls it too, before the first run: for each profile of a pilot, and for a
    search with a run that has only the settings and the fixed knobs. So a rule on a knob that the run does not have
    must give no message.
    """

    name: str

    def apply(self, value: KnobValue, draft: RunFolderDraft, context: BuildContext) -> None: ...


class Check(Protocol):
    def __call__(self, run: RunFile) -> list[str]: ...


@dataclass
class ApplierRegistry:
    appliers: list[Applier] | None = None
    checks: list[Check] | None = None
    _by_name: dict[str, Applier] = field(init=False, default_factory=dict)
    _checks: list[Check] = field(init=False, default_factory=list)

    def __post_init__(self) -> None:
        for a in self.appliers or []:
            self.register(a)
        for c in self.checks or []:
            self.add_check(c)

    def register(self, applier: Applier) -> None:
        self._by_name[applier.name] = applier

    def add_check(self, check: Check) -> None:
        self._checks.append(check)

    def get(self, name: str) -> Applier | None:
        return self._by_name.get(name)

    def names(self) -> list[str]:
        return list(self._by_name)

    def run_checks(self, run: RunFile) -> list[str]:
        """The problems of the added checks, then of the `check` of every applier whose knob or setting the run has."""
        problems: list[str] = []
        for c in self._checks:
            problems += c(run)
        names = {*run.scenario.people_knobs, *run.municipality.knobs, *run.operator.knobs}
        if not run.is_reference:  # the builder applies no robotaxi setting to a reference run
            names |= set(run.settings.robotaxi_settings())
        for name in sorted(names & set(self._by_name)):
            check = getattr(self._by_name[name], "check", None)
            if check is not None:
                problems += check(run)
        return problems

    @staticmethod
    def load(import_path: str) -> Applier:
        """Import "package.module:Name"; a class is instantiated without arguments."""
        module_name, sep, attr = import_path.partition(":")
        if not sep or not module_name or not attr:
            raise ValueError(f"import path '{import_path}' is not of the form 'package.module:Name'")
        obj = getattr(importlib.import_module(module_name), attr)
        return obj() if isinstance(obj, type) else obj


def default_registry() -> ApplierRegistry:
    """No knob appliers yet: the owners add them with their code changes."""
    return ApplierRegistry()
