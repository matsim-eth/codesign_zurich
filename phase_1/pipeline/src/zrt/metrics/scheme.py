"""The scheme of scoping.tex, Metrics: filter, time bins, parts, aggregators, comparison, sense."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from ..data import MetricDefinition
from .aggregators import DIVIDES_BY_WEIGHT, aggregate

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
    """Extensive values and filter."""
    df = df.copy()
    if defn.extensive:
        df["value"] = df["value"].astype(float) / sample_size
    for col, allowed in defn.filter.values.items():
        df = df[df[col].isin(allowed)]
    tw = defn.filter.time_window
    if tw is not None:
        df = df[(df["time"] >= tw.start_s) & (df["time"] < tw.end_s)]
    return df


def _windows(defn: MetricDefinition, df: pd.DataFrame) -> list[pd.DataFrame]:
    """The elements of every time bin of the time window, the bins without an element included."""
    window = defn.filter.time_window
    width = defn.time_bins.width_s
    step = defn.time_bins.step_s or width
    k = np.arange(round((window.end_s - window.start_s - width) / step) + 1)
    times = df["time"].to_numpy(dtype=float)
    order = np.argsort(times, kind="stable")
    times = times[order]
    # with step == width, a bin ends exactly where the next one starts
    first = np.searchsorted(times, window.start_s + k * step, side="left")
    end = np.searchsorted(times, window.start_s + (k + width / step) * step, side="left")
    return [df.iloc[np.sort(order[i:j])] for i, j in zip(first, end)]


def _parts(defn: MetricDefinition, df: pd.DataFrame) -> list[pd.DataFrame]:
    """The parts of the prepared elements."""
    key = defn.partition_key
    if key is None:
        return [df]
    if key == "time_bin":
        return _windows(defn, df)
    unkeyed = int(df[key].isna().sum())
    if unkeyed:
        log.warning("metric %s: %d elements have no value of the partition key '%s'; they form one more part",
                    defn.name, unkeyed, key)
    return [g for _, g in df.groupby(key, sort=True, dropna=False, observed=True)]


def _m(defn: MetricDefinition, df: pd.DataFrame) -> float:
    """m = A_out({A_in(part)}) on prepared elements."""
    parts, part_w = [], []
    left_out = empty = 0
    for g in _parts(defn, df):
        if defn.partition_key == "time_bin" and not len(g) and defn.inner_aggregator.name != "sum":
            empty += 1
            continue
        y = g["value"].to_numpy(dtype=float)
        w = g[defn.weights].to_numpy(dtype=float) if defn.weights else None
        if (w is not None and defn.inner_aggregator.name in DIVIDES_BY_WEIGHT
                and y.size and not np.isnan(y).any() and np.all(w == 0)):
            left_out += 1
            continue
        parts.append(aggregate(defn.inner_aggregator, y, w))
        if defn.outer_weights == "count":
            part_w.append(float(len(g)))
        elif defn.outer_weights is not None:
            part_w.append(float(np.sort(g[defn.outer_weights].to_numpy(dtype=float)).sum()))
    if empty:
        log.info("metric %s: %d time bins without an element left out", defn.name, empty)
    if left_out:
        log.info("metric %s: %d parts of zero total weight left out", defn.name, left_out)
    if (empty or left_out) and not parts:  # not the value of an empty set: the sum of no part would be 0
        return float("nan")
    outer_w = np.array(part_w, dtype=float) if defn.outer_weights is not None else None
    return aggregate(defn.outer_aggregator, np.array(parts, dtype=float), outer_w)


def evaluate_metric(
    defn: MetricDefinition,
    elements: pd.DataFrame,
    reference: pd.DataFrame | None,
    sample_size: float,
) -> float:
    """Return F_m for the elements of run r and, when needed, of the reference run r0.

    The order of the elements does not matter. Rules:
    - Time bins (`partition_key: time_bin`): the parts are the windows of `MetricDefinition`, whatever the
      run holds. An element belongs to every window that contains its time. A window without an element has
      the value 0 with the inner aggregator `sum`; with any other one it has no value and is left out of the
      outer aggregation, with its outer weight. If every window is left out, the metric is nan. The outer
      weight of an empty window is 0.
    - Other partition keys: the scheme cannot know the parts that no element has. The provider gives at least
      one element for every part that the metric needs, with the value 0 if nothing happens there (for
      example a link without a passage).
    - No element: without a partition key there is always exactly one part, the whole set, even when it is
      empty. The `sum` of no values is 0, every other aggregator of no values is nan. So a plain sum of no
      element is 0, a mean over the hours of sums of no element is 0, and a mean over the hours of means of no
      element is nan. With another partition key, an empty set has no parts.
    - Missing partition key: the elements without a value of the key form one more part, and a warning gives
      their number. A filter on that column can exclude them.
    - Outer weights: see `MetricDefinition.outer_weights`.
    - Zero weight: a part whose weights are all 0 has no value when the inner aggregator divides by the total
      weight (every aggregator but `sum`, `max` and `min`). It is left out of the outer aggregation, with its
      outer weight. If every part is left out, the metric is nan. A part with a nan value still gives nan.
    - `ratio` needs m(r0) > 0 and raises otherwise.
    - `element_difference` compares the elements present in both runs; elements found in one run only are
      dropped, and a warning gives their numbers. An element id repeated within one run is an error.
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
            if not m_0 > 0:
                raise ValueError(f"metric '{defn.name}': the ratio to the reference needs m(r_0) > 0, "
                                 f"but m(r_0) = {m_0}")
            m = m_r / m_0
    elif c == "element_difference":
        rep_r, rep_0 = (int(t["element"][t["element"].duplicated()].nunique(dropna=False))
                        for t in (elements, reference))
        if rep_r or rep_0:
            raise ValueError(f"metric '{defn.name}': element_difference needs unique element ids, but there are "
                             f"{rep_r} repeated element ids in the run and {rep_0} in the reference run")
        ref = reference[["element", "value"]].rename(columns={"value": "_value_ref"})
        merged = elements.merge(ref, on="element", how="inner", validate="one_to_one")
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
