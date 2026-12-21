"""The scheme of scoping.tex, Metrics: filter, time bins, parts, aggregators, comparison, sense."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from ..data import MetricDefinition
from .aggregators import aggregate


def _check_columns(defn: MetricDefinition, df: pd.DataFrame, label: str) -> None:
    needed = ["element", "value", *defn.filter.values]
    if defn.filter.time_window is not None or (defn.time_bins is not None and defn.partition_key == "time_bin"):
        needed.append("time")
    if defn.partition_key not in (None, "time_bin"):
        needed.append(defn.partition_key)
    if defn.weights is not None:
        needed.append(defn.weights)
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
    parts = []
    for g in groups:
        w = g[defn.weights].to_numpy(dtype=float) if defn.weights else None
        parts.append(aggregate(defn.inner_aggregator, g["value"].to_numpy(dtype=float), w))
    return aggregate(defn.outer_aggregator, np.array(parts, dtype=float), None)


def evaluate_metric(
    defn: MetricDefinition,
    elements: pd.DataFrame,
    reference: pd.DataFrame | None,
    sample_size: float,
) -> float:
    """Return F_m for the elements of run r and, when needed, of the reference run r0."""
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
        merged["value"] = merged["value"].astype(float) - merged["_value_ref"].astype(float)
        merged = merged.drop(columns="_value_ref")
        m = _m(defn, _prepare(defn, merged, sample_size))
    else:
        raise ValueError(f"metric '{defn.name}': unknown comparison '{c}'")
    return m if defn.sense == "minimise" else -m
