"""The experiment entry (spec.tex, Data objects, Experiment entry)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, field_validator

from .common import ID, Model
from .run_file import RunSettings, ScenarioRef
from .search_result import Profile


class SearchSettings(Model):
    epsilon: float = Field(ge=0)
    budget_runs: int = Field(ge=1)
    initial_policies: int = 6
    initial_responses: int = 3
    batch_policies: int = 2
    batch_responses: int = 2
    seed: int = 0
    delta: list[float] | None = None              # tolerances on the objectives; None: the front P_eps
    # the probability with which a policy must respect each constraint at every eps-best response
    feasibility_level: float = Field(0.95, gt=0, lt=1)
    reserve: int = Field(0, ge=0)                 # last runs of the budget: repeats of the worst responses of the front
    hv_approx_min_objectives: int = Field(4, ge=1)   # from this number of objectives, qLogNEHVI is approximate
    hv_alpha: float | None = Field(None, ge=0)       # its approximation level; None: BoTorch's value, at least 1e-3

    @field_validator("delta")
    @classmethod
    def _check_delta(cls, v: list[float] | None) -> list[float] | None:
        if v is not None and (not v or any(not d > 0 for d in v)):
            raise ValueError("delta needs one positive number per objective")
        return v


class Experiment(Model):
    experiment_id: str = Field(pattern=ID)
    purpose: str
    scenario: ScenarioRef
    reference_scenario: ScenarioRef
    knob_domains: str
    metric_definitions: str
    run_settings: RunSettings
    search: SearchSettings | None = None
    profiles: list[Profile] = []
    max_parallel: int = Field(1, ge=1)
    status: Literal["planned", "running", "done"] = "planned"
