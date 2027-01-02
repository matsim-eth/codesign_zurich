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


def _windows(defn: MetricDefinition, df: pd.DataFrame) -> list[tuple[tuple[float, float], pd.DataFrame]]:
    """Start, end and elements of every time bin of the time window, the bins without an element included."""
    window = defn.filter.time_window
    width = defn.time_bins.width_s
    step = defn.time_bins.step_s or width
    k = np.arange(round((window.end_s - window.start_s - width) / step) + 1)
    times = df["time"].to_numpy(dtype=float)
    order = np.argsort(times, kind="stable")
    times = times[order]
    starts = window.start_s + k * step
    # with step == width, a bin ends exactly where the next one starts
    ends = window.start_s + (k + 1) * step if step == width else starts + width
    first = np.searchsorted(times, starts, side="left")
    end = np.searchsorted(times, ends, side="left")
    return [((float(a), float(b)), df.iloc[np.sort(order[i:j])]) for a, b, i, j in zip(starts, ends, first, end)]


def _parts(defn: MetricDefinition, df: pd.DataFrame) -> list[tuple[object, pd.DataFrame]]:
    """The parts of the prepared elements, each with its key: a time bin gives (start, end)."""
    key = defn.partition_key
    if key is None:
        return [(None, df)]
    if key == "time_bin":
        return _windows(defn, df)
    unkeyed = int(df[key].isna().sum())
    if unkeyed:
        log.warning("metric %s: %d elements have no value of the partition key '%s'; they form one more part",
                    defn.name, unkeyed, key)
    # not list(...): pandas fails on the length of a groupby with a missing key
    return [(k, g) for k, g in df.groupby(key, sort=True, dropna=False, observed=True)]


def _inner(defn: MetricDefinition, part: pd.DataFrame) -> float | None:
    """A_in of one part; None when its weights are all 0 and the inner aggregator divides by their sum."""
    y = part["value"].to_numpy(dtype=float)
    w = part[defn.weights].to_numpy(dtype=float) if defn.weights else None
    if (w is not None and defn.inner_aggregator.name in DIVIDES_BY_WEIGHT
            and y.size and not np.isnan(y).any() and np.all(w == 0)):
        return None
    return aggregate(defn.inner_aggregator, y, w)


def _m(defn: MetricDefinition, df: pd.DataFrame) -> float:
    """m = A_out({A_in(part)}) on prepared elements."""
    parts, part_w = [], []
    left_out = empty = 0
    for _, g in _parts(defn, df):
        if defn.partition_key == "time_bin" and not len(g) and defn.inner_aggregator.name != "sum":
            empty += 1
            continue
        a_in = _inner(defn, g)
        if a_in is None:
            left_out += 1
            continue
        parts.append(a_in)
        if defn.outer_weights == "count":
            part_w.append(float(len(g)))
        elif defn.outer_weights is not None:
            part_w.append(float(np.sort(g[defn.outer_weights].to_numpy(dtype=float)).sum()))
    if empty:
        log.info("metric %s: %d time bins without an element left out", defn.name, empty)
    if left_out:
        log.info("metric %s: %d parts of zero total weight left out", defn.name, left_out)
    if not parts and (empty or left_out or defn.inner_aggregator.name != "sum"):
        return float("nan")      # every part is left out: not the value of an empty set, where a sum would be 0
    outer_w = np.array(part_w, dtype=float) if defn.outer_weights is not None else None
    return aggregate(defn.outer_aggregator, np.array(parts, dtype=float), outer_w)


def _check_inputs(defn: MetricDefinition, elements: pd.DataFrame, reference: pd.DataFrame | None) -> None:
    """The columns of the elements, and the reference elements of a comparison."""
    _check_columns(defn, elements, "run")
    c = defn.comparison
    if c != "none":
        if reference is None:
            raise ValueError(f"metric '{defn.name}': comparison '{c}' needs the reference elements")
        _check_columns(defn, reference, "reference")


def _element_differences(defn: MetricDefinition, elements: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
    """The elements of both runs matched by their id: the columns of the run, the value minus the reference value."""
    rep_r, rep_0 = (int(t["element"][t["element"].duplicated()].nunique(dropna=False))
                    for t in (elements, reference))
    if rep_r or rep_0:
        raise ValueError(f"metric '{defn.name}': element_difference needs unique element ids, but there are "
                         f"{rep_r} repeated element ids in the run and {rep_0} in the reference run")
    ref = reference[["element", "value"]].rename(columns={"value": "_value_ref"})
    merged = elements.merge(ref, on="element", how="inner", validate="one_to_one")
    matched = merged["element"].nunique()
    if not matched and (len(elements) or len(reference)):      # 0 would read as "no change"
        raise ValueError(f"metric '{defn.name}': element_difference found no element of the run "
                         f"({len(elements)} elements) in the reference run ({len(reference)} elements)")
    lost_r = elements["element"].nunique() - matched
    lost_0 = reference["element"].nunique() - matched
    if lost_r or lost_0:
        log.warning("metric %s: element_difference dropped %d elements of the run and %d of the reference "
                    "run that found no match", defn.name, lost_r, lost_0)
    merged["value"] = merged["value"].astype(float) - merged["_value_ref"].astype(float)
    return merged.drop(columns="_value_ref")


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
    - Other partition keys: the scheme knows only the parts that hold an element. With the inner aggregator `sum`
      and no outer weights, the provider gives an element with the value 0 for each empty part (for example a
      district without a trip). In every other case it gives none, because an empty part is left out.
    - No element: without a partition key there is always exactly one part, the whole set, even when it is
      empty. The `sum` of no values is 0, every other aggregator of no values is nan. So a plain sum of no
      element is 0, a mean over the hours of sums of no element is 0, and a mean over the hours of means of no
      element is nan. With another partition key and an inner aggregator other than `sum`, every part is left out
      and the metric is nan; with `sum`, the set has no parts.
    - Missing partition key: the elements without a value of the key form one more part, and a warning gives
      their number. A filter on that column can exclude them.
    - Outer weights: see `MetricDefinition.outer_weights`.
    - Zero weight: a part whose weights are all 0 has no value when the inner aggregator divides by the total
      weight (every aggregator but `sum`, `max` and `min`, which take no weights). It is left out of the outer
      aggregation, with its outer weight. If every part is left out, the metric is nan. A part with a nan value
      still gives nan.
    - `ratio` needs m(r0) > 0 and raises otherwise.
    - `element_difference` compares the elements present in both runs; elements found in one run only are
      dropped, and a warning gives their numbers. An element id repeated within one run is an error, and so is
      a pair of runs without a common element, unless neither run has an element.
    """
    _check_inputs(defn, elements, reference)
    c = defn.comparison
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
        merged = _element_differences(defn, elements, reference)
        m = _m(defn, _prepare(defn, merged, sample_size))
    else:
        raise ValueError(f"metric '{defn.name}': unknown comparison '{c}'")
    return m if defn.sense == "minimise" else -m


def _whole(keys: pd.Series) -> pd.Series:
    """Whole numbers that pandas holds as decimal numbers, as integers; any other keys unchanged.

    So a part has the same name in every run, whatever the other keys are.
    """
    # pandas turns a column of whole numbers into decimal numbers when a value is missing
    if not pd.api.types.is_float_dtype(keys):
        return keys
    values = keys.to_numpy(dtype=float, na_value=np.nan)
    whole = (np.abs(values) < 2**53) & (np.trunc(values) == values)
    if (whole | np.isnan(values)).all():
        return keys.astype("Int64")
    return pd.Series([int(v) if w else v for v, w in zip(values.tolist(), whole)], index=keys.index, dtype=object)


def evaluate_parts(
    defn: MetricDefinition,
    elements: pd.DataFrame,
    reference: pd.DataFrame | None,
    sample_size: float,
) -> pd.DataFrame:
    """Return the table of the parts of a metric with `keep_parts`, one row per part.

    The columns are `start_s` and `end_s` for time bins, otherwise the partition key; then `value`, and
    `elements`, the number of elements of the part in run r (with `element_difference`, of those that both runs
    have). The rows follow the time bins or the sorted key; the elements without a value of the key form the last
    row. The rules of `evaluate_metric` hold, except:
    - `difference` and `ratio` compare each part of run r with the same part of the reference run. The parts are
      those of both runs; a part that one run does not have has no value (nan).
    - `ratio`: a part without a positive value in the reference run has no value.
    - A part that `evaluate_metric` leaves out (an empty time bin, zero weight) has no value.
    The sense applies to every value.
    """
    _check_inputs(defn, elements, reference)
    c = defn.comparison
    if c == "element_difference":
        elements = _element_differences(defn, elements, reference)
    runs = [elements, reference] if c in ("difference", "ratio") else [elements]
    frames = [_prepare(defn, t, sample_size) for t in runs]
    key = defn.partition_key
    if key == "time_bin":
        parts = [dict(_parts(defn, f)) for f in frames]
        labels = list(parts[0])
        columns = {"start_s": [a for a, _ in labels], "end_s": [b for _, b in labels]}
    else:
        # None stands for the missing key: nan is not equal to itself
        parts = [{None if pd.isna(k) else k: g for k, g in _parts(defn, f)} for f in frames]
        keys = pd.concat([f[key] for f in frames]).drop_duplicates().sort_values(na_position="last")
        labels = [None if pd.isna(k) else k for k in keys]
        columns = {key: _whole(keys).array}
    values, counts = [], []
    one_run = not_positive = 0
    for label in labels:
        found = [p.get(label) for p in parts]
        counts.append(0 if found[0] is None else len(found[0]))
        if any(g is None for g in found):
            one_run += 1
            values.append(np.nan)
            continue
        m = [np.nan if (a_in := _inner(defn, g)) is None else a_in for g in found]
        if c == "difference":
            values.append(m[0] - m[1])
        elif c == "ratio":
            if m[1] > 0:
                values.append(m[0] / m[1])
            else:
                not_positive += 1
                values.append(np.nan)
        else:
            values.append(m[0])
    if one_run:
        log.warning("metric %s: %d parts are in one of the two runs only; their value is empty", defn.name, one_run)
    if not_positive:
        log.warning("metric %s: %d parts have no positive value in the reference run; their ratio is empty",
                    defn.name, not_positive)
    v = np.array(values, dtype=float)
    v = v + 0.0 if defn.sense == "minimise" else 0.0 - v  # never -0.0
    return pd.DataFrame({**columns, "value": v, "elements": np.array(counts, dtype=int)})
