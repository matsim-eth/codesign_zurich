"""Extraction of the metric record of one run."""
from __future__ import annotations

import logging
import math
from collections.abc import Callable

from ..data import MetricDefinitions, MetricRecord, MetricValue, MoneyFlows, RunFile
from .providers import RunOutputs, load_object
from .scheme import evaluate_metric

log = logging.getLogger(__name__)

_FLOWS = ("tax", "subsidy", "incentives", "revenue", "operating_cost")


class MetricExtractor:
    """Calls the providers named in the definitions and applies the scheme."""

    def __init__(self, definitions: MetricDefinitions, loader: Callable[[str], object] = load_object) -> None:
        self.definitions = definitions
        self._loader = loader
        self._cache: dict[str, object] = {}

    def _provider(self, import_path: str) -> object:
        if import_path not in self._cache:
            self._cache[import_path] = self._loader(import_path)
        return self._cache[import_path]

    def extract(self, run: RunFile, outputs: RunOutputs, reference: RunOutputs | None) -> MetricRecord:
        values: dict[str, MetricValue] = {}
        missing: dict[str, list[str]] = {}
        s = outputs.sample_size
        for defn in self.definitions.metrics:
            provider = self._provider(defn.provider)
            needed = list(provider.needed_outputs)
            absent = outputs.missing(needed)
            if defn.comparison != "none":
                if reference is None:
                    absent.append("reference run")
                else:
                    absent += [f"{n} (reference)" for n in reference.missing(needed)]
                    if reference.sample_size != s:
                        absent.append("sample size of the reference run differs")
            if absent:
                log.warning("metric %s: missing outputs %s", defn.name, absent)
                missing[defn.name] = absent
                values[defn.name] = MetricValue(value=None, unit=defn.unit, role=defn.role, bound=defn.bound)
                continue
            elems = provider.elements(outputs, dict(defn.quantity_params))
            ref_elems = None
            if defn.comparison != "none":
                ref_elems = provider.elements(reference, dict(defn.quantity_params))
            f = evaluate_metric(defn, elems, ref_elems, s)
            value = None if math.isnan(f) else float(f)
            values[defn.name] = MetricValue(value=value, unit=defn.unit, role=defn.role, bound=defn.bound)
        flows = self._money_flows(run, outputs, missing)
        return MetricRecord(
            run_id=run.run_id,
            reference_run=run.reference_run,
            definitions_version=self.definitions.version,
            values=values,
            money_flows=flows,
            missing=missing,
        )

    def _money_flows(self, run: RunFile, outputs: RunOutputs, missing: dict[str, list[str]]) -> MoneyFlows | None:
        mf = self.definitions.money_flows
        if mf is None:
            return None
        s = outputs.sample_size
        amounts = {name: 0.0 for name in _FLOWS}
        absent: list[str] = []
        for name in _FLOWS:
            fd = getattr(mf, name)
            if fd is None:
                continue
            provider = self._provider(fd.provider)
            absent += outputs.missing(list(provider.needed_outputs))
        if absent:
            missing["money_flows"] = sorted(set(absent))
            return None
        for name in _FLOWS:
            fd = getattr(mf, name)
            if fd is not None:
                amounts[name] = float(self._provider(fd.provider).amount(outputs, run, fd.form, dict(fd.params)))
        return MoneyFlows.from_flows(
            T=amounts["tax"] / s,
            S=amounts["subsidy"] / s,
            I=amounts["incentives"] / s,
            R=amounts["revenue"] / (1 + mf.vat_rate) / s,
            C=amounts["operating_cost"] / s,
        )
