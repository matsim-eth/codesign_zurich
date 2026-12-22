"""The orders of scoping.tex, Target, for minimisation: a strictly below b, and the set order."""
from __future__ import annotations

from typing import Any

import numpy as np


def _points(p: Any) -> np.ndarray:
    """A 2D float array (n points, k coordinates) from a list, an array or a tensor."""
    if hasattr(p, "detach"):
        p = p.detach().cpu().numpy()
    a = np.asarray(p, dtype=float)
    if a.ndim == 1:
        a = a.reshape(1, -1) if a.size else a.reshape(0, 0)
    return a


def strictly_less(a: Any, b: Any) -> bool:
    """a <= b componentwise and a != b."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return bool(np.all(a <= b) and np.any(a != b))


def worst_indices(points: Any) -> list[int]:
    """Indices i such that no j has points[i] strictly below points[j]: these define W_eps."""
    p = _points(points)
    return [i for i in range(len(p)) if not any(strictly_less(p[i], p[j]) for j in range(len(p)))]


def set_leq(A: Any, B: Any) -> bool:
    """For all a in A there is b in B with a <= b."""
    a, b = _points(A), _points(B)
    if len(a) == 0:
        return True
    if len(b) == 0:
        return False
    le = (a[:, None, :] <= b[None, :, :]).all(axis=2)
    return bool(le.any(axis=1).all())


def set_lt(A: Any, B: Any) -> bool:
    """set_leq(A, B) and not set_leq(B, A)."""
    return set_leq(A, B) and not set_leq(B, A)


def beats_delta(A: Any, B: Any, delta: Any) -> bool:
    """A beats B with the tolerances delta: for some i, A + delta_i e_i is below B in the set order.

    `delta` has one positive entry per objective; the set order is `set_leq`.
    """
    a, d = _points(A), np.asarray(delta, dtype=float).reshape(-1)
    if len(a) == 0:
        return False
    if a.shape[1] != len(d):
        raise ValueError(f"delta has {len(d)} entries, the outcomes have {a.shape[1]}")
    for i in range(len(d)):
        shifted = a.copy()
        shifted[:, i] += d[i]
        if set_leq(shifted, B):
            return True
    return False


def front_indices_delta(sets: list[Any], delta: Any) -> list[int]:
    """Indices i such that no j has sets[j] beating sets[i] with the tolerances delta."""
    return [i for i in range(len(sets)) if not any(beats_delta(sets[j], sets[i], delta)
                                                   for j in range(len(sets)) if j != i)]


def front_indices(sets: list[Any]) -> list[int]:
    """Indices i such that no j has set_lt(sets[j], sets[i])."""
    return [i for i in range(len(sets)) if not any(set_lt(sets[j], sets[i]) for j in range(len(sets)) if j != i)]
