"""The eight aggregators of scoping.tex, Metrics: Scheme."""
from __future__ import annotations

import numpy as np
from scipy.special import logsumexp

from ..data import AggregatorSpec

# the aggregators that divide by the total weight; sum, max and min ignore the weights
DIVIDES_BY_WEIGHT = ("mean", "share_above", "quantile", "power_mean", "kolm_pollak")


def _near_zero(a: float, x: np.ndarray, centre: float, w: np.ndarray, total: float) -> float | None:
    """ln(sum w_i exp(a (x_i - centre)) / total) / a, in the form that keeps its precision for `a` near 0.

    None when some |a (x_i - centre)| of positive weight is larger than 1 (or is nan): the caller then uses
    `logsumexp`.
    """
    with np.errstate(invalid="ignore"):     # inf - inf, for an infinite value
        t = a * (x[w > 0] - centre)
    if not np.all(np.abs(t) <= 1):
        return None
    return np.log1p((w[w > 0] * np.expm1(t)).sum() / total) / a


def aggregate(spec: AggregatorSpec, values: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Aggregate values y_i with weights w_i >= 0 (default 1).

    The sum of no values is 0; every other aggregator of no values is nan. A value that is nan gives nan. The result
    does not depend on the order of the values, not even in its last digit: they are sorted first.
    """
    y = np.asarray(values, dtype=float).ravel()
    if y.size == 0:
        return 0.0 if spec.name == "sum" else float("nan")
    if np.isnan(y).any():
        return float("nan")
    if weights is None:
        w = np.ones_like(y)
    else:
        w = np.asarray(weights, dtype=float).ravel()
        if w.shape != y.shape:
            raise ValueError("weights and values must have the same length")
        if np.any(w < 0):
            raise ValueError("weights must be non-negative")
    order = np.lexsort((w, y))
    y, w = y[order], w[order]
    total = float(w.sum())
    name = spec.name
    if name == "sum":
        return float(y.sum())
    if name == "max":
        return float(y.max())
    if name == "min":
        return float(y.min())
    if not total > 0:  # no weight at all, or a weight that is nan
        return float("nan")
    if name == "mean":
        return float((w * y).sum() / total)
    if name == "share_above":
        return float(w[y > spec.params["theta"]].sum() / total)
    if name == "quantile":
        cum = np.cumsum(w) / total
        idx = int(np.searchsorted(cum, spec.params["zeta"] - 1e-12, side="left"))
        return float(y[min(idx, y.size - 1)])
    if name == "power_mean":
        rho = spec.params["rho"]
        if np.any(y <= 0):
            raise ValueError("power_mean needs positive values")
        logy = np.log(y)
        c = (w * logy).sum() / total
        if rho == 0:
            return float(np.exp(c))
        s = _near_zero(rho, logy, c, w, total)
        if s is not None:
            return float(np.exp(c + s))
        return float(np.exp((logsumexp(rho * logy, b=w) - np.log(total)) / rho))
    if name == "kolm_pollak":
        alpha = spec.params["alpha"]
        m = (w * y).sum() / total
        s = _near_zero(-alpha, y, m, w, total)
        if s is not None:
            return float(m + s)
        return float(-(logsumexp(-alpha * y, b=w) - np.log(total)) / alpha)
    raise ValueError(f"unknown aggregator '{name}'")
