"""The experiment entry (spec.tex, Data objects, Experiment entry)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field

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
