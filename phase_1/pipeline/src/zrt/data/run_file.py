"""The run file: the only source of the parameters of one run (spec.tex, Data objects)."""
from __future__ import annotations

import re

from pydantic import Field, field_validator, model_validator

from .common import ID, KnobValue, Model
from .knobs import KNOBS, SERVICE_AREA_FORMS, Owner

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
    iterations: int = Field(41, ge=1)     # the iterations 0 to 40 of the supplier's stored run
    # in a run file: the seed of the run; in an experiment file: the base seed of the experiment, from which
    # `zrt.reproducibility.run_seed` makes the seed of each run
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


def _check_forms(strategy: Strategy, where: str) -> list[str]:
    problems = []
    for name, form in strategy.forms.items():
        info = KNOBS.get(name)
        if info is None or not info.has_form:
            problems.append(f"form given for knob '{name}' in {where}.forms, which has no form")
        elif name not in strategy.knobs:
            problems.append(f"form given for knob '{name}' in {where}.forms, but the knob is not set")
        elif name == "service_area" and form not in SERVICE_AREA_FORMS:
            problems.append(f"knob '{name}' in {where}.forms has the unknown form '{form}': use "
                            f"{' or '.join(SERVICE_AREA_FORMS)}")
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

    @property
    def has_robotaxi(self) -> bool:
        """Whether the run has a robotaxi service: no reference run, no fleet of 0 vehicles, no empty service area."""
        return (not self.is_reference and self.operator.knobs.get("fleet_size") != 0
                and self.municipality.knobs.get("service_area") != [])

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
        problems += _check_forms(self.municipality, "municipality")
        problems += _check_forms(self.operator, "operator")
        fleet = self.operator.knobs.get("fleet_size", 0)
        if self.municipality.knobs.get("service_area") == [] and fleet != 0:
            problems.append(f"the service area is empty, so there is no robotaxi service, but fleet_size is {fleet}: "
                            f"set fleet_size to 0 or give the service area a zone")
        if problems:
            raise ValueError("; ".join(problems))
        return self
