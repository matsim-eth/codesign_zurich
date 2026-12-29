"""Appliers: the code that turns one knob or setting value into inputs of a run."""
from __future__ import annotations

import importlib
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


@dataclass
class BuildContext:
    settings: PersonalSettings
    host: Host
    scenario_dir: str
    clone_dir: str
    config: MatsimConfig


class RunFolderDraft:
    """What the builder collects before it writes the run folder."""

    def __init__(self, run: RunFile) -> None:
        self.run = run
        self.overrides: list[Override] = []
        self.files: dict[str, str] = {}

    def set(self, key: str, value: object, source: str) -> None:
        """Set a config override; a later call with the same key replaces the earlier one."""
        self.overrides = [o for o in self.overrides if o.key != key]
        self.overrides.append(Override(key, str(value), source))

    def add_file(self, relative_path: str, text: str) -> None:
        self.files[relative_path] = text


class Applier(Protocol):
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
        problems: list[str] = []
        for c in self._checks:
            problems += c(run)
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
