"""The search result of one experiment (spec.tex, Data objects, Search result)."""
from __future__ import annotations

from pydantic import Field

from .common import KnobValue, Model
from .records import RunStatus
from .run_file import Strategy


class Profile(Model):
    municipality: Strategy
    operator: Strategy
    seed: int | None = None   # the random seed of a repeated run; None: the seed of the run settings


class Evaluation(Model):
    run_id: str
    profile: Profile
    status: RunStatus
    objectives: list[float] = []
    constraints: list[float] = []
    profit: float | None = None


class PolicyEstimate(Model):
    policy: Strategy
    best_responses: list[Strategy]
    worst_responses: list[Strategy]
    worst_outcomes: list[list[float]]
    outcome_std: list[list[float]] = []
    feasible: bool
    best_response_probability: list[float] = []   # per best response: P(it is an eps-best response)
    feasible_probability: float | None = None     # P(every constraint holds at every eps-best response)


class SearchResult(Model):
    experiment: str
    epsilon: float = Field(ge=0)
    delta: list[float] | None = None   # the tolerances of the front; None: the front P_eps
    objective_names: list[str]
    constraint_names: list[str] = []
    evaluations: list[Evaluation]
    policies: list[PolicyEstimate]
    front: list[int]
    method: dict[str, KnobValue] = {}
    versions: dict[str, str] = {}   # of python, zrt and the libraries: a seeded search repeats only with the same ones
    platform: dict[str, str] = {}   # the computer and its numerical settings (zrt.reproducibility)
