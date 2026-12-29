"""The run file: the only source of the parameters of one run (spec.tex, Data objects)."""
from __future__ import annotations

import re

from pydantic import Field, field_validator, model_validator

from .common import ID, KnobValue, Model
from .knobs import KNOBS, Owner

_TIME = re.compile(r"^(\d+-)?\d{1,2}:\d{2}:\d{2}$")
_HEX = re.compile(r"^[0-9a-fA-F]{7,40}$")


class ScenarioRef(Model):
    model_tag: str
    config: str = "zurich_config.xml"
    variant: str | None = None
    people_knobs: dict[str, KnobValue] = {}


class Strategy(Model):
    knobs: dict[str, KnobValue] = {}
    forms: dict[str, str] = {}


class Resources(Model):
    cpus: int = Field(48, ge=1)
    mem_per_cpu_mb: int = Field(2560, ge=256)
    java_heap_gb: int = Field(100, ge=1)
    time: str = "04:00:00"
    share: str | None = None

    @field_validator("time")
    @classmethod
    def _check_time(cls, v: str) -> str:
        if not _TIME.match(v):
            raise ValueError(f"time '{v}' is not HH:MM:SS or D-HH:MM:SS")
        return v

    @model_validator(mode="after")
    def _check_heap(self) -> Resources:
        if self.java_heap_gb * 1024 >= self.cpus * self.mem_per_cpu_mb:
            raise ValueError(
                f"java_heap_gb ({self.java_heap_gb} GB) must be below the job memory "
                f"cpus * mem_per_cpu_mb ({self.cpus * self.mem_per_cpu_mb} MB)"
            )
        return self


class RunSettings(Model):
    sample_size: float = Field(gt=0, le=1)
    iterations: int = Field(ge=1)
    seed: int = Field(ge=0)
    resources: Resources = Resources()
    code_version: str
    outputs_to_keep: list[str] = []
    network_calibration: list[str] = []
    robotaxi_predictions: dict[str, float] = {}
    predicted_wait_limit_s: float | None = None

    @field_validator("code_version")
    @classmethod
    def _check_code_version(cls, v: str) -> str:
        if not _HEX.match(v):
            raise ValueError(f"code_version '{v}' is not a git commit (7 to 40 hex characters)")
        return v


def _check_owner(knobs: dict, owner: Owner, where: str) -> list[str]:
    problems = []
    for name in knobs:
        info = KNOBS.get(name)
        if info is None:
            problems.append(f"knob '{name}' in {where} is unknown; known knobs: {', '.join(KNOBS)}")
        elif info.owner != owner:
            problems.append(f"knob '{name}' in {where} has owner '{info.owner}', expected '{owner}'")
    return problems


class RunFile(Model):
    run_id: str = Field(pattern=ID)
    experiment: str = Field(pattern=ID)
    scenario: ScenarioRef
    municipality: Strategy = Strategy()
    operator: Strategy = Strategy()
    is_reference: bool = False
    reference_run: str | None = None
    settings: RunSettings

    @model_validator(mode="after")
    def _check(self) -> RunFile:
        if self.is_reference:
            if self.reference_run is not None:
                raise ValueError("a reference run has no reference_run")
            if self.operator.knobs:
                names = ", ".join(self.operator.knobs)
                raise ValueError(f"a reference run has no robotaxi: operator knobs set ({names})")
            if self.municipality.knobs:
                names = ", ".join(self.municipality.knobs)
                raise ValueError(f"a reference run has no knob of the municipality: municipality knobs set ({names})")
        elif self.reference_run is None:
            raise ValueError("reference_run is required when is_reference is false")
        problems: list[str] = []
        problems += _check_owner(self.municipality.knobs, "municipality", "municipality.knobs")
        problems += _check_owner(self.operator.knobs, "operator", "operator.knobs")
        problems += _check_owner(self.scenario.people_knobs, "people", "scenario.people_knobs")
        for where, strategy in (("municipality", self.municipality), ("operator", self.operator)):
            for name in strategy.forms:
                info = KNOBS.get(name)
                if info is None or not info.has_form:
                    problems.append(f"form given for knob '{name}' in {where}.forms, which has no form")
                elif name not in strategy.knobs:
                    problems.append(f"form given for knob '{name}' in {where}.forms, but the knob is not set")
        if problems:
            raise ValueError("; ".join(problems))
        return self
