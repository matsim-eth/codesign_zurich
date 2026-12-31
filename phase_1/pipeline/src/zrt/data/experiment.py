"""The experiment entry (spec.tex, Data objects, Experiment entry)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator, model_validator

from .common import ID, Model
from .run_file import RunSettings, ScenarioRef
from .search_result import Profile


class SearchSettings(Model):
    epsilon: float = Field(ge=0)
    budget_runs: int = Field(ge=1)
    initial_policies: int = Field(6, ge=1)
    initial_responses: int = Field(3, ge=1)
    batch_policies: int = Field(2, ge=1)
    batch_responses: int = Field(2, ge=1)
    seed: int = 0
    delta: list[float] | None = None              # tolerances on the objectives; None: the front P_eps
    # the probability with which a policy must respect all the constraints together, at every eps-best response
    feasibility_level: float = Field(0.95, gt=0, lt=1)
    reserve: int = Field(0, ge=0)                 # last runs of the budget: at the worst responses of the front
    hv_approx_min_objectives: int = Field(4, ge=1)   # from this number of objectives, qLogNEHVI is approximate
    hv_alpha: float | None = Field(None, ge=0)       # its approximation level; None: BoTorch's value, at least 1e-3

    @field_validator("delta")
    @classmethod
    def _check_delta(cls, v: list[float] | None) -> list[float] | None:
        if v is not None and (not v or any(not d > 0 for d in v)):
            raise ValueError("delta needs one positive number per objective")
        return v


class ZonesFile(Model):
    """The shapes of the zones: a GeoJSON file, and the property of its features that holds the name of a zone."""

    file: str                                 # resolved like knob_domains, from the folder of the experiment file
    name_property: str = Field(min_length=1)


class Experiment(Model):
    experiment_id: str = Field(pattern=ID)
    purpose: str
    scenario: ScenarioRef
    reference_scenario: ScenarioRef
    knob_domains: str
    metric_definitions: str
    zones: ZonesFile | None = None
    run_settings: RunSettings      # its seed is the base seed: each run has a seed of its own, made from it
    search: SearchSettings | None = None
    profiles: list[Profile] = []
    max_parallel: int = Field(1, ge=1)
    status: Literal["planned", "running", "done"] = "planned"

    @model_validator(mode="after")
    def _check_kind(self) -> Experiment:
        if self.search is not None and self.profiles:
            raise ValueError("the experiment has both 'search' and 'profiles': keep 'search' for a search or "
                             "'profiles' for a pilot, and remove the other")
        if self.search is None and not self.profiles:
            raise ValueError("the experiment has neither 'search' nor 'profiles': add 'search' for a search or a "
                             "list of 'profiles' for a pilot")
        return self
