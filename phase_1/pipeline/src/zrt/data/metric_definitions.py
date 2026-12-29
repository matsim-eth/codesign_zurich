"""Metric definitions of one experiment (scoping.tex, Scheme; spec.tex, Metric definitions)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .common import ID, KnobValue, Model
from .records import Role

_PARAM = {
    "quantile": "zeta",
    "share_above": "theta",
    "power_mean": "rho",
    "kolm_pollak": "alpha",
}


class AggregatorSpec(Model):
    name: Literal["sum", "mean", "max", "min", "quantile", "share_above", "power_mean", "kolm_pollak"]
    params: dict[str, float] = {}

    @model_validator(mode="after")
    def _check(self) -> AggregatorSpec:
        need = _PARAM.get(self.name)
        allowed = {need} if need else set()
        extra = set(self.params) - allowed
        if extra:
            raise ValueError(f"aggregator '{self.name}' does not take parameters {sorted(extra)}")
        if need and need not in self.params:
            raise ValueError(f"aggregator '{self.name}' needs the parameter '{need}'")
        if self.name == "quantile" and not 0 < self.params["zeta"] < 1:
            raise ValueError("quantile needs zeta in (0, 1)")
        if self.name == "kolm_pollak" and self.params["alpha"] == 0:
            raise ValueError("kolm_pollak needs alpha != 0")
        return self


class TimeBins(Model):
    width_s: float = Field(gt=0)
    step_s: float | None = None

    @model_validator(mode="after")
    def _check(self) -> TimeBins:
        if self.step_s is not None and not 0 < self.step_s <= self.width_s:
            raise ValueError("step_s must be in (0, width_s]")
        return self


class TimeWindow(Model):
    start_s: float
    end_s: float

    @model_validator(mode="after")
    def _check(self) -> TimeWindow:
        if self.end_s <= self.start_s:
            raise ValueError("end_s must be larger than start_s")
        return self


class MetricFilter(Model):
    values: dict[str, list[KnobValue]] = {}
    time_window: TimeWindow | None = None


class MetricDefinition(Model):
    """One metric.

    `outer_weights` sets the weight of each part in the outer aggregator:
    None: every part weighs 1; "count": a part weighs its number of elements (for example the size of a group);
    any other string: the name of an element column, and a part weighs the sum of that column over its elements.
    It needs a `partition_key`.
    """

    name: str = Field(pattern=ID)
    provider: str
    quantity_params: dict[str, KnobValue] = {}
    filter: MetricFilter = MetricFilter()
    time_bins: TimeBins | None = None
    partition_key: str | None = None
    inner_aggregator: AggregatorSpec
    outer_aggregator: AggregatorSpec
    weights: str | None = None
    outer_weights: str | None = None
    comparison: Literal["none", "difference", "ratio", "element_difference"] = "none"
    sense: Literal["minimise", "maximise"]
    role: Role
    bound: float | None = None
    extensive: bool = False
    unit: str | None = None

    @model_validator(mode="after")
    def _check(self) -> MetricDefinition:
        if self.role == "constraint" and self.bound is None:
            raise ValueError(f"metric '{self.name}' is a constraint and needs a bound")
        if self.role != "constraint" and self.bound is not None:
            raise ValueError(f"metric '{self.name}' is not a constraint and has no bound")
        if self.partition_key == "time_bin" and self.time_bins is None:
            raise ValueError(f"metric '{self.name}': partition_key 'time_bin' needs time_bins")
        if self.time_bins is not None and self.partition_key != "time_bin":
            raise ValueError(f"metric '{self.name}': time_bins needs partition_key 'time_bin' "
                             f"(without it the bins are ignored)")
        if self.outer_weights is not None:
            if not self.outer_weights.strip():
                raise ValueError(f"metric '{self.name}': outer_weights is empty")
            if self.partition_key is None:
                raise ValueError(f"metric '{self.name}': outer_weights needs a partition_key")
        return self


class MoneyFlowDefinition(Model):
    """One money flow. An `extensive` amount is divided by the sample size; a lump sum, such as a fixed fee per
    day, has `extensive: false` and keeps its amount.
    """

    provider: str
    form: str | None = None
    params: dict[str, KnobValue] = {}
    extensive: bool = True


class MoneyFlowsDefinition(Model):
    vat_rate: float = Field(ge=0)
    tax: MoneyFlowDefinition | None = None
    subsidy: MoneyFlowDefinition | None = None
    incentives: MoneyFlowDefinition | None = None
    revenue: MoneyFlowDefinition | None = None
    operating_cost: MoneyFlowDefinition | None = None


class MetricDefinitions(Model):
    experiment: str
    version: str
    metrics: list[MetricDefinition]
    money_flows: MoneyFlowsDefinition | None = None

    @model_validator(mode="after")
    def _unique(self) -> MetricDefinitions:
        seen: set[str] = set()
        for m in self.metrics:
            if m.name in seen:
                raise ValueError(f"metric '{m.name}' appears more than once")
            seen.add(m.name)
        return self

    def objectives(self) -> list[MetricDefinition]:
        return [m for m in self.metrics if m.role == "objective"]

    def constraints(self) -> list[MetricDefinition]:
        return [m for m in self.metrics if m.role == "constraint"]
