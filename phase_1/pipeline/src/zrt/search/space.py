"""The strategy space of one player: a map between strategies and the unit cube [0, 1]^dim.

One coordinate per component of a real or integer knob (scaled to its bounds), one coordinate per categorical knob
(the index of the choice divided by the number of choices minus one), one binary coordinate per zone. The valid
points are the ones that `snap` leaves unchanged: `decode` and `encode` are exact inverses on them.
"""
from __future__ import annotations

import math

import torch
from torch.quasirandom import SobolEngine

from zrt.data import KnobDomain, Strategy

DTYPE = torch.float64


class StrategySpace:
    """All knobs of one owner. The free coordinates form the cube [0, 1]^dim."""

    def __init__(self, domains: list[KnobDomain]) -> None:
        self.domains = list(domains)
        self._slots: list[tuple[KnobDomain, int, int]] = []   # (domain, first coordinate, number of coordinates)
        dim = 0
        for d in self.domains:
            if d.fixed_value is not None:
                continue
            if d.type == "placement":
                raise NotImplementedError(f"knob '{d.knob}': a free placement knob is not supported")
            n = d.dimension if d.type in ("real", "integer") else (1 if d.type == "categorical" else len(d.choices or []))
            self._slots.append((d, dim, n))
            dim += n
        self.dim = dim

    @staticmethod
    def _bound(bound: float | list[float] | None, i: int) -> float:
        assert bound is not None
        return float(bound[i]) if isinstance(bound, list) else float(bound)

    def _int_range(self, d: KnobDomain, i: int) -> tuple[float, float, int, int]:
        """(lo, hi, smallest integer, largest integer) of component i of an integer knob."""
        lo, hi = self._bound(d.lower, i), self._bound(d.upper, i)
        return lo, hi, math.ceil(lo), math.floor(hi)

    # ----- valid points -----

    def snap(self, x: torch.Tensor) -> torch.Tensor:
        """The valid point nearest to `x` (last dimension `dim`): integers rounded, one choice, zones 0 or 1."""
        x = x.to(DTYPE).clone()
        for d, start, n in self._slots:
            part = x[..., start:start + n].clamp(0.0, 1.0)
            if d.type == "real":
                pass
            elif d.type == "integer":
                for i in range(n):
                    lo, hi, k_lo, k_hi = self._int_range(d, i)
                    if hi > lo:
                        k = torch.round(lo + part[..., i] * (hi - lo)).clamp(k_lo, k_hi)
                        part[..., i] = (k - lo) / (hi - lo)
                    else:
                        part[..., i] = 0.0
            elif d.type == "categorical":
                m = len(d.choices or [])
                part = torch.round(part * (m - 1)) / (m - 1) if m > 1 else torch.zeros_like(part)
            else:  # zones
                part = (part >= 0.5).to(DTYPE)
            x[..., start:start + n] = part
        return x

    def discrete_dims(self) -> dict[int, list[float]]:
        """The coordinates with finitely many values (integer knobs and zones) and their values."""
        out: dict[int, list[float]] = {}
        for d, start, n in self._slots:
            if d.type == "integer":
                for i in range(n):
                    lo, hi, k_lo, k_hi = self._int_range(d, i)
                    out[start + i] = [(k - lo) / (hi - lo) for k in range(k_lo, k_hi + 1)] if hi > lo else [0.0]
            elif d.type == "zones":
                for i in range(n):
                    out[start + i] = [0.0, 1.0]
        return out

    def cat_dims(self) -> dict[int, list[float]]:
        """The categorical coordinates and their values."""
        out: dict[int, list[float]] = {}
        for d, start, _ in self._slots:
            if d.type == "categorical":
                m = len(d.choices or [])
                out[start] = [j / (m - 1) for j in range(m)] if m > 1 else [0.0]
        return out

    # ----- strategies -----

    def encode(self, strategy: Strategy) -> torch.Tensor:
        """The point of [0, 1]^dim of a strategy; fixed knobs are ignored."""
        x = torch.zeros(self.dim, dtype=DTYPE)
        for d, start, n in self._slots:
            if d.knob not in strategy.knobs:
                raise KeyError(f"knob '{d.knob}' is missing from the strategy")
            v = strategy.knobs[d.knob]
            if d.type in ("real", "integer"):
                comps = [v] if d.dimension == 1 else list(v)  # type: ignore[arg-type]
                for i, c in enumerate(comps):
                    lo, hi = self._bound(d.lower, i), self._bound(d.upper, i)
                    x[start + i] = min(1.0, max(0.0, (float(c) - lo) / (hi - lo))) if hi > lo else 0.0
            elif d.type == "categorical":
                m = len(d.choices or [])
                x[start] = (d.choices or []).index(v) / (m - 1) if m > 1 else 0.0
            else:  # zones
                for z in v:  # type: ignore[union-attr]
                    x[start + (d.choices or []).index(z)] = 1.0
        return x

    def decode(self, x: torch.Tensor) -> Strategy:
        """The strategy of a point of [0, 1]^dim (snapped first), with the fixed knobs and the forms of the domains."""
        x = x.detach().to(DTYPE).flatten()
        if x.numel() != self.dim:
            raise ValueError(f"expected {self.dim} coordinates, got {x.numel()}")
        x = self.snap(x)
        knobs: dict = {}
        forms: dict[str, str] = {}
        slots = {d.knob: (start, n) for d, start, n in self._slots}
        for d in self.domains:
            if d.fixed_value is not None:
                knobs[d.knob] = d.fixed_value
            else:
                start, n = slots[d.knob]
                part = x[start:start + n]
                if d.type in ("real", "integer"):
                    vals: list = []
                    for i in range(n):
                        lo, hi = self._bound(d.lower, i), self._bound(d.upper, i)
                        v = lo + float(part[i]) * (hi - lo)
                        if d.type == "integer":
                            _, _, k_lo, k_hi = self._int_range(d, i)
                            vals.append(int(min(k_hi, max(k_lo, round(v)))))
                        else:
                            vals.append(float(v))
                    knobs[d.knob] = vals[0] if d.dimension == 1 else vals
                elif d.type == "categorical":
                    m = len(d.choices or [])
                    knobs[d.knob] = (d.choices or [])[int(round(float(part[0]) * (m - 1))) if m > 1 else 0]
                else:  # zones
                    knobs[d.knob] = [z for z, p in zip(d.choices or [], part.tolist()) if p >= 0.5]
            if d.form is not None:
                forms[d.knob] = d.form
        return Strategy(knobs=knobs, forms=forms)

    def sample(self, n: int, seed: int) -> torch.Tensor:
        """`n` scrambled Sobol points of [0, 1]^dim, snapped to valid points, shape (n, dim)."""
        if self.dim == 0:
            return torch.zeros((n, 0), dtype=DTYPE)
        return self.snap(SobolEngine(self.dim, scramble=True, seed=seed).draw(n).to(DTYPE))
