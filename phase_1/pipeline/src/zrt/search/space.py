"""The strategy space of one player: a map between strategies and the unit cube [0, 1]^dim."""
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
            n = d.dimension if d.type in ("real", "integer") else len(d.choices or [])
            self._slots.append((d, dim, n))
            dim += n
        self.dim = dim

    @staticmethod
    def _bound(bound: float | list[float] | None, i: int) -> float:
        assert bound is not None
        return float(bound[i]) if isinstance(bound, list) else float(bound)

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
                x[start + (d.choices or []).index(v)] = 1.0
            else:  # zones
                for z in v:  # type: ignore[union-attr]
                    x[start + (d.choices or []).index(z)] = 1.0
        return x

    def decode(self, x: torch.Tensor) -> Strategy:
        """The strategy of a point of [0, 1]^dim, with the fixed knobs and the forms of the domains."""
        x = x.detach().to(DTYPE).flatten()
        if x.numel() != self.dim:
            raise ValueError(f"expected {self.dim} coordinates, got {x.numel()}")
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
                        v = lo + min(1.0, max(0.0, float(part[i]))) * (hi - lo)
                        if d.type == "integer":
                            v = min(math.floor(hi), max(math.ceil(lo), int(round(v))))
                            vals.append(int(v))
                        else:
                            vals.append(float(v))
                    knobs[d.knob] = vals[0] if d.dimension == 1 else vals
                elif d.type == "categorical":
                    knobs[d.knob] = (d.choices or [])[int(torch.argmax(part))]
                else:  # zones
                    knobs[d.knob] = [z for z, p in zip(d.choices or [], part.tolist()) if p >= 0.5]
            if d.form is not None:
                forms[d.knob] = d.form
        return Strategy(knobs=knobs, forms=forms)

    def sample(self, n: int, seed: int) -> torch.Tensor:
        """`n` scrambled Sobol points of [0, 1]^dim, shape (n, dim)."""
        if self.dim == 0:
            return torch.zeros((n, 0), dtype=DTYPE)
        return SobolEngine(self.dim, scramble=True, seed=seed).draw(n).to(DTYPE)
