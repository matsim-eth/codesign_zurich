"""Metric definitions of one experiment (scoping.tex, Scheme; spec.tex, Metric definitions)."""
from __future__ import annotations

import math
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

# the keys of the scheme: they do not apply to a money flow, which is one number per run
_SCHEME_KEYS = ("quantity_params", "filter", "time_bins", "partition_key", "inner_aggregator", "outer_aggregator",
                "weights", "outer_weights", "keep_parts")


_IGNORES_WEIGHTS = ("sum", "max", "min")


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

    Its value comes from a quantity provider (`provider`, with the two aggregators), or from one money flow of the run
    (`money_flow`: the operator's profit Pi or the municipality's net budget B, as in the metric record, where each
    flow is divided by the sample size if its definition is `extensive`). A money flow takes no key of the scheme,
    and no `extensive: true` or `comparison`.

    `outer_weights` sets the weight of each part in the outer aggregator:
    None: every part weighs 1; "count": a part weighs its number of elements (for example the size of a group);
    any other string: the name of an element column, and a part weighs the sum of that column over its elements.
    It needs a `partition_key`.

    The parts of `partition_key: time_bin` are the windows [a + k step, a + k step + width), k = 0, ..., K, where
    [a, b) is `filter.time_window` and a + K step + width = b. `time_bins` gives width and step (default: width).

    A diagnostic with `keep_parts: true` keeps its parts: a table with one value per part replaces the outer
    aggregator. It needs a `partition_key` and the inner aggregator, and takes no `outer_aggregator` and no
    `outer_weights`.
    """

    name: str = Field(pattern=ID)
    provider: str | None = None
    money_flow: Literal["Pi", "B"] | None = None
    quantity_params: dict[str, KnobValue] = {}
    filter: MetricFilter = MetricFilter()
    time_bins: TimeBins | None = None
    partition_key: str | None = None
    inner_aggregator: AggregatorSpec | None = None
    outer_aggregator: AggregatorSpec | None = None
    weights: str | None = None
    outer_weights: str | None = None
    keep_parts: bool = False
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
        if (self.provider is None) == (self.money_flow is None):
            given = "neither" if self.provider is None else "both"
            raise ValueError(f"metric '{self.name}' has {given} of the keys provider and money_flow: give exactly one")
        if self.money_flow is not None:
            self._check_money_flow()
            return self
        needed = ("inner_aggregator",) if self.keep_parts else ("inner_aggregator", "outer_aggregator")
        absent = [k for k in needed if getattr(self, k) is None]
        if absent:
            raise ValueError(f"metric '{self.name}' has a provider and needs {' and '.join(absent)}")
        if self.keep_parts:
            self._check_keep_parts()
        if self.partition_key == "time_bin" and self.time_bins is None:
            raise ValueError(f"metric '{self.name}': partition_key 'time_bin' needs time_bins")
        if self.time_bins is not None and self.partition_key != "time_bin":
            raise ValueError(f"metric '{self.name}': time_bins needs partition_key 'time_bin' "
                             f"(without it the bins are ignored)")
        if self.time_bins is not None:
            self._check_windows()
        if self.outer_weights is not None:
            if not self.outer_weights.strip():
                raise ValueError(f"metric '{self.name}': outer_weights is empty")
            if self.partition_key is None:
                raise ValueError(f"metric '{self.name}': outer_weights needs a partition_key")
        for key, column, place, spec in (
                ("weights", self.weights, "inner_aggregator", self.inner_aggregator),
                ("outer_weights", self.outer_weights, "outer_aggregator", self.outer_aggregator)):
            if column is not None and spec.name in _IGNORES_WEIGHTS:
                raise ValueError(f"metric '{self.name}': {key} '{column}' has no effect with {place} '{spec.name}'; "
                                 f"leave {key} out, or exclude elements with the filter")
        return self

    def _check_keep_parts(self) -> None:
        """A diagnostic with a partition key, and no key of the outer aggregation."""
        if self.role != "diagnostic":
            raise ValueError(f"metric '{self.name}' has keep_parts: true and the role {self.role}: only a diagnostic "
                             f"keeps its parts; set role: diagnostic or leave keep_parts out")
        if self.partition_key is None:
            raise ValueError(f"metric '{self.name}' has keep_parts: true and needs a partition_key: add the key "
                             f"whose values are the parts")
        if self.partition_key in ("value", "elements"):
            raise ValueError(f"metric '{self.name}': partition_key '{self.partition_key}' is the name of another "
                             f"column of the table of the parts; give the element column of the key another name")
        given = [k for k in ("outer_aggregator", "outer_weights") if getattr(self, k) is not None]
        if given:
            raise ValueError(f"metric '{self.name}' has keep_parts: true, and the table of the parts replaces the "
                             f"outer aggregator: leave out {', '.join(given)}")

    def _check_money_flow(self) -> None:
        """No key of the scheme, no `extensive: true` and no comparison."""
        fields = type(self).model_fields
        wrong = [k for k in _SCHEME_KEYS if getattr(self, k) != fields[k].get_default(call_default_factory=True)]
        if self.extensive:
            wrong.append("extensive")          # each money flow has its own key 'extensive'
        if self.comparison != "none":
            wrong.append("comparison")         # every money flow of a reference run is 0
        if wrong:
            raise ValueError(f"metric '{self.name}' takes its value from the money flow {self.money_flow}, to which "
                             f"these keys do not apply: {', '.join(wrong)}; leave them out")

    def _check_windows(self) -> None:
        """The time window holds a whole number of steps after its first time bin."""
        window = self.filter.time_window
        if window is None:
            raise ValueError(f"metric '{self.name}': time_bins needs filter.time_window; "
                             f"add its start_s and end_s")
        width = self.time_bins.width_s
        step = self.time_bins.step_s or width
        k = (window.end_s - window.start_s - width) / step
        if not (math.isfinite(k) and k > -1e-9 and abs(k - round(k)) <= 1e-9 * max(1.0, k)):
            raise ValueError(f"metric '{self.name}': the time window [{window.start_s}, {window.end_s}) does not "
                             f"end with a time bin of width {width} and step {step}; set end_s to "
                             f"start_s + width_s + K * step_s with a whole number K >= 0")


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

    @model_validator(mode="after")
    def _tables_have_their_own_files(self) -> MetricDefinitions:
        """The name of a metric with `keep_parts` is a file name, and Windows ignores the case of a file name."""
        seen: dict[str, str] = {}
        for m in self.metrics:
            if m.keep_parts and seen.setdefault(m.name.lower(), m.name) != m.name:
                raise ValueError(f"the metrics '{seen[m.name.lower()]}' and '{m.name}' have keep_parts: true and names "
                                 f"that differ only in case, so their tables would be one file on Windows: rename one")
        return self

    @model_validator(mode="after")
    def _money_flows_defined(self) -> MetricDefinitions:
        for m in self.metrics:
            if m.money_flow is not None and self.money_flows is None:
                raise ValueError(f"metric '{m.name}' has money_flow: {m.money_flow}, but the file has no money_flows: "
                                 f"add the key money_flows")
        return self

    def objectives(self) -> list[MetricDefinition]:
        return [m for m in self.metrics if m.role == "objective"]

    def constraints(self) -> list[MetricDefinition]:
        return [m for m in self.metrics if m.role == "constraint"]
