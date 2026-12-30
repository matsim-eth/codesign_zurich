"""The strategy space of one player: a map between strategies and the unit cube [0, 1]^dim.

One coordinate per component of a real or integer knob (scaled to its bounds), one coordinate per categorical knob
(the index of the choice divided by the number of choices minus one), one binary coordinate per zone. The valid
points are the ones that `snap` leaves unchanged: `decode` and `encode` are exact inverses on them.

With an empty service area there is no robotaxi service. The space of the municipality says when the area is empty,
the space of the operator gives the one strategy that is then left.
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

    def _knob(self, name: str) -> KnobDomain | None:
        return next((d for d in self.domains if d.knob == name), None)

    # ----- no robotaxi service -----

    @property
    def area_can_be_empty(self) -> bool:
        """Whether some strategy has no zone in `service_area`: the knob is free, or it is fixed and empty."""
        d = self._knob("service_area")
        return d is not None and (d.fixed_value is None or not d.fixed_value)

    def empty_area(self, x: torch.Tensor) -> bool:
        """Whether the point `x` of this space has no zone in `service_area`."""
        if not self.area_can_be_empty:
            return False
        for d, start, n in self._slots:
            if d.knob == "service_area":
                return not bool((self.snap(x.reshape(-1))[start:start + n] > 0.0).any())
        return True      # a fixed knob with no zone

    def no_fleet_point(self) -> torch.Tensor | None:
        """The point with a `fleet_size` of 0 and every other coordinate at 0.

        None without the knob `fleet_size`, or if it is fixed to a fleet of vehicles. Raises ValueError if the
        domain of the free knob does not contain 0.
        """
        d = self._knob("fleet_size")
        if d is None or (d.fixed_value is not None and d.fixed_value != 0):
            return None
        x = torch.zeros(self.dim, dtype=DTYPE)
        for slot, start, n in self._slots:
            if slot is not d:
                continue
            if not d.contains(0 if n == 1 else [0] * n):
                raise ValueError("the domain of fleet_size must contain 0, because the service area can be empty: "
                                 "set its lower bound to 0")
            for i in range(n):
                lo, hi = self._bound(d.lower, i), self._bound(d.upper, i)
                x[start + i] = -lo / (hi - lo) if hi > lo else 0.0
        return self.snap(x)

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
