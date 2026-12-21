"""The scheme of scoping.tex, Metrics: filter, time bins, parts, aggregators, comparison, sense."""
from __future__ import annotations

import logging
import math

import numpy as np
import pandas as pd

from ..data import MetricDefinition
from .aggregators import aggregate

log = logging.getLogger(__name__)


def _check_columns(defn: MetricDefinition, df: pd.DataFrame, label: str) -> None:
    needed = ["element", "value", *defn.filter.values]
    if defn.filter.time_window is not None or (defn.time_bins is not None and defn.partition_key == "time_bin"):
        needed.append("time")
    if defn.partition_key not in (None, "time_bin"):
        needed.append(defn.partition_key)
    if defn.weights is not None:
        needed.append(defn.weights)
    if defn.outer_weights not in (None, "count"):
        needed.append(defn.outer_weights)
    absent = [c for c in dict.fromkeys(needed) if c not in df.columns]
    if absent:
        raise ValueError(f"metric '{defn.name}': the {label} elements lack the columns {absent}")


def _prepare(defn: MetricDefinition, df: pd.DataFrame, sample_size: float) -> pd.DataFrame:
    """Extensive values, filter, and sliding time windows (column "time_bin")."""
    df = df.copy()
    if defn.extensive:
        df["value"] = df["value"].astype(float) / sample_size
    for col, allowed in defn.filter.values.items():
        df = df[df[col].isin(allowed)]
    tw = defn.filter.time_window
    if tw is not None:
        df = df[(df["time"] >= tw.start_s) & (df["time"] < tw.end_s)]
    if defn.time_bins is not None and defn.partition_key == "time_bin":
        width = defn.time_bins.width_s
        step = defn.time_bins.step_s or width
        rows = []
        for pos, t in enumerate(df["time"].to_numpy(dtype=float)):
            first = max(0, math.floor((t - width) / step) + 1)
            last = math.floor(t / step)
            rows.extend((pos, k) for k in range(first, last + 1))
        if rows:
            idx, ks = zip(*rows)
            df = df.iloc[list(idx)].copy()
            df["time_bin"] = list(ks)
        else:
            df = df.iloc[0:0].copy()
            df["time_bin"] = pd.Series(dtype=int)
    return df


def _m(defn: MetricDefinition, df: pd.DataFrame) -> float:
    """m = A_out({A_in(part)}) on prepared elements."""
    if len(df) == 0:
        return float("nan")
    if defn.partition_key is None:
        groups = [df]
    else:
        groups = [g for _, g in df.groupby(defn.partition_key, sort=True)]
    parts, part_w = [], []
    for g in groups:
        w = g[defn.weights].to_numpy(dtype=float) if defn.weights else None
        parts.append(aggregate(defn.inner_aggregator, g["value"].to_numpy(dtype=float), w))
        if defn.outer_weights == "count":
            part_w.append(float(len(g)))
        elif defn.outer_weights is not None:
            part_w.append(float(g[defn.outer_weights].astype(float).sum()))
    outer_w = np.array(part_w, dtype=float) if defn.outer_weights is not None else None
    return aggregate(defn.outer_aggregator, np.array(parts, dtype=float), outer_w)


def evaluate_metric(
    defn: MetricDefinition,
    elements: pd.DataFrame,
    reference: pd.DataFrame | None,
    sample_size: float,
) -> float:
    """Return F_m for the elements of run r and, when needed, of the reference run r0.

    Rules:
    - Empty parts: a part with no element is absent. This holds for the time bins too: a bin that no element
      reaches is not created, so an outer `mean` over the bins averages over the non-empty bins only.
    - Outer weights: see `MetricDefinition.outer_weights`.
    - `element_difference` compares the elements present in both runs; elements found in one run only are
      dropped, and a warning gives their numbers.
    """
    _check_columns(defn, elements, "run")
    c = defn.comparison
    if c != "none":
        if reference is None:
            raise ValueError(f"metric '{defn.name}': comparison '{c}' needs the reference elements")
        _check_columns(defn, reference, "reference")
    if c == "none":
        m = _m(defn, _prepare(defn, elements, sample_size))
    elif c in ("difference", "ratio"):
        m_r = _m(defn, _prepare(defn, elements, sample_size))
        m_0 = _m(defn, _prepare(defn, reference, sample_size))
        if c == "difference":
            m = m_r - m_0
        else:
            m = m_r / m_0 if m_0 != 0 else float("nan")
    elif c == "element_difference":
        ref = reference[["element", "value"]].rename(columns={"value": "_value_ref"})
        merged = elements.merge(ref, on="element", how="inner")
        matched = merged["element"].nunique()
        lost_r = elements["element"].nunique() - matched
        lost_0 = reference["element"].nunique() - matched
        if lost_r or lost_0:
            log.warning("metric %s: element_difference dropped %d elements of the run and %d of the reference "
                        "run that found no match", defn.name, lost_r, lost_0)
        merged["value"] = merged["value"].astype(float) - merged["_value_ref"].astype(float)
        merged = merged.drop(columns="_value_ref")
        m = _m(defn, _prepare(defn, merged, sample_size))
    else:
        raise ValueError(f"metric '{defn.name}': unknown comparison '{c}'")
    return m if defn.sense == "minimise" else -m
