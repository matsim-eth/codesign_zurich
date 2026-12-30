"""Extraction of the metric record of one run."""
from __future__ import annotations

import logging
import math
from collections.abc import Callable
from pathlib import Path

from ..data import (MetricDefinition, MetricDefinitions, MetricRecord, MetricValue, MoneyFlows, RunFile,
                    write_text_atomic)
from .providers import RunOutputs, load_object
from .scheme import evaluate_metric, evaluate_parts

log = logging.getLogger(__name__)

_FLOWS = ("tax", "subsidy", "incentives", "revenue", "operating_cost")


def _describe(exc: Exception) -> str:
    """Type and message of an exception, shortened to 300 characters."""
    text = f"{type(exc).__name__}: {exc}"
    return text if len(text) <= 300 else text[:297] + "..."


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

    def extract(self, run: RunFile, outputs: RunOutputs, reference: RunOutputs | None,
                tables_dir: Path | None = None) -> MetricRecord:
        """The metric record of one run.

        The table of the parts of a metric with `keep_parts` is written to `tables_dir`, a folder beside the metric
        record; the record holds its path relative to the folder of the record. A table of such a metric that the record
        does not name is removed from `tables_dir`.
        """
        values: dict[str, MetricValue] = {}
        missing: dict[str, list[str]] = {}
        diagnostics: dict[str, str] = {}
        s = outputs.sample_size
        flows_missing: dict[str, list[str]] = {}
        flows = self._money_flows(run, outputs, flows_missing)
        for defn in self.definitions.metrics:
            if defn.money_flow is not None:
                value = None
                if flows is None:
                    reasons = ", ".join(flows_missing.get("money_flows", []))
                    missing[defn.name] = [f"money flow {defn.money_flow}: {reasons}"]
                else:
                    flow = getattr(flows, defn.money_flow)
                    value = flow + 0.0 if defn.sense == "minimise" else 0.0 - flow  # never -0.0
                values[defn.name] = MetricValue(value=value, unit=defn.unit, role=defn.role, bound=defn.bound)
                continue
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
                if not defn.keep_parts:
                    values[defn.name] = MetricValue(value=None, unit=defn.unit, role=defn.role, bound=defn.bound)
                continue
            if defn.keep_parts:
                try:
                    diagnostics[defn.name] = self._write_parts(defn, provider, outputs, reference, tables_dir)
                except Exception as exc:
                    log.warning("metric %s: %s", defn.name, _describe(exc))
                    missing[defn.name] = [_describe(exc)]
                continue
            value = None
            try:  # one failing metric must not lose the rest of the record
                elems, ref_elems = self._elements(defn, provider, outputs, reference)
                f = float(evaluate_metric(defn, elems, ref_elems, s))
            except Exception as exc:
                log.warning("metric %s: %s", defn.name, _describe(exc))
                missing[defn.name] = [_describe(exc)]
            else:
                if math.isfinite(f):
                    value = f
                else:
                    log.warning("metric %s: not a finite value", defn.name)
                    missing[defn.name] = ["not a finite value"]
            values[defn.name] = MetricValue(value=value, unit=defn.unit, role=defn.role, bound=defn.bound)
        if tables_dir is not None:
            for defn in self.definitions.metrics:
                if defn.keep_parts and defn.name not in diagnostics:
                    self._remove_table(defn.name, Path(tables_dir))
        missing.update(flows_missing)
        return MetricRecord(
            run_id=run.run_id,
            reference_run=run.reference_run,
            definitions_version=self.definitions.version,
            values=values,
            money_flows=flows,
            diagnostics=diagnostics,
            missing=missing,
        )

    def _elements(self, defn: MetricDefinition, provider: object, outputs: RunOutputs,
                  reference: RunOutputs | None) -> tuple:
        """The elements of the run and, for a comparison, of the reference run (otherwise None)."""
        elems = provider.elements(outputs, dict(defn.quantity_params))
        ref_elems = None
        if defn.comparison != "none":
            ref_elems = provider.elements(reference, dict(defn.quantity_params))
        return elems, ref_elems

    def _write_parts(self, defn: MetricDefinition, provider: object, outputs: RunOutputs,
                     reference: RunOutputs | None, tables_dir: Path | None) -> str:
        """Write the table of the parts of one metric; return its path relative to the folder of the record."""
        if tables_dir is None:
            raise ValueError("no folder for the table of the parts: pass tables_dir to extract")
        elems, ref_elems = self._elements(defn, provider, outputs, reference)
        table = evaluate_parts(defn, elems, ref_elems, outputs.sample_size)
        if table["value"].isna().all():
            log.warning("metric %s: every value of the table of its parts is empty", defn.name)
        write_text_atomic(Path(tables_dir) / f"{defn.name}.csv", table.to_csv(index=False, lineterminator="\n"))
        return f"{Path(tables_dir).name}/{defn.name}.csv"

    def _remove_table(self, name: str, tables_dir: Path) -> None:
        """Remove the table of one metric, if there is one."""
        try:
            (tables_dir / f"{name}.csv").unlink(missing_ok=True)
        except OSError as exc:
            log.warning("metric %s: the old table of its parts stays: %s", name, _describe(exc))

    def _money_flows(self, run: RunFile, outputs: RunOutputs, missing: dict[str, list[str]]) -> MoneyFlows | None:
        mf = self.definitions.money_flows
        if mf is None:
            return None
        s = outputs.sample_size
        amounts = {name: 0.0 for name in _FLOWS}
        # a reference run has no flow; without a robotaxi, only the incentives (also paid for public transport) remain
        names = _FLOWS if run.has_robotaxi else () if run.is_reference else ("incentives",)
        flows = {name: fd for name in names if (fd := getattr(mf, name)) is not None}
        absent: list[str] = []
        for fd in flows.values():
            provider = self._provider(fd.provider)
            absent += outputs.missing(list(provider.needed_outputs))
        if absent:
            missing["money_flows"] = sorted(set(absent))
            return None
        failed: list[str] = []
        for name, fd in flows.items():
            try:
                amount = float(self._provider(fd.provider).amount(outputs, run, fd.form, dict(fd.params)))
                if name == "revenue":
                    amount /= 1 + mf.vat_rate
                amounts[name] = amount / s if fd.extensive else amount
            except Exception as exc:
                failed.append(f"{name}: {_describe(exc)}")
                continue
            if not math.isfinite(amounts[name]):
                failed.append(f"{name}: not a finite number")
        if not failed:
            try:  # Pi or B can overflow although every flow is finite
                return MoneyFlows.from_flows(
                    T=amounts["tax"],
                    S=amounts["subsidy"],
                    I=amounts["incentives"],
                    R=amounts["revenue"],
                    C=amounts["operating_cost"],
                )
            except ValueError as exc:
                failed.append(_describe(exc))
        log.warning("money flows: %s", "; ".join(failed))
        missing["money_flows"] = failed
        return None
