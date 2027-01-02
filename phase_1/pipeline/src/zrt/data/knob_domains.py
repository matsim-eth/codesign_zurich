"""The knob domains of one experiment (spec.tex, Data objects, Knob domains)."""
from __future__ import annotations

import copy
import math
from typing import Any

from pydantic import Field, model_validator

from .common import KnobValue, Model
from .knobs import KNOBS, SERVICE_AREA_FORMS, KnobKind, Owner, normal_form
from .run_file import Strategy


def _is_number(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _is_int(x: Any) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


class KnobDomain(Model):
    knob: str
    type: KnobKind
    dimension: int = Field(1, ge=1)
    lower: float | list[float] | None = None
    upper: float | list[float] | None = None
    choices: list[str] | None = None
    unit: str | None = None
    fixed_value: KnobValue | None = None
    form: str | None = None

    @property
    def owner(self) -> Owner:
        return KNOBS[self.knob].owner

    def _bound(self, bound: float | list[float], i: int) -> float:
        return bound[i] if isinstance(bound, list) else bound

    def contains(self, value: Any) -> bool:
        """Whether `value` lies in the domain."""
        t = self.type
        if t in ("real", "integer"):
            ok = _is_number if t == "real" else _is_int
            if self.dimension == 1:
                comps = [value]
            elif isinstance(value, list) and len(value) == self.dimension:
                comps = value
            else:
                return False
            for i, c in enumerate(comps):
                if not ok(c):
                    return False
                if self._bound(self.lower, i) > c or c > self._bound(self.upper, i):
                    return False
            return True
        if t == "categorical":
            return isinstance(value, str) and value in (self.choices or [])
        if t == "zones":
            return (
                isinstance(value, list)
                and all(isinstance(z, str) for z in value)
                and len(set(value)) == len(value)
                and set(value) <= set(self.choices or [])
            )
        if t == "placement":
            return (
                isinstance(value, dict)
                and set(value) <= {"rule", "params"}
                and isinstance(value.get("rule"), str)
                and (self.choices is None or value["rule"] in self.choices)
                and isinstance(value.get("params", {}), dict)
            )
        return False

    @model_validator(mode="after")
    def _check(self) -> KnobDomain:
        name = self.knob
        info = KNOBS.get(name)
        if info is None:
            raise ValueError(f"knob '{name}' is unknown; known knobs: {', '.join(KNOBS)}")
        if self.type != info.kind:
            raise ValueError(f"knob '{name}' has type '{self.type}', but its type is '{info.kind}'")
        if name == "fleet_size" and self.dimension != 1:
            raise ValueError(f"knob '{name}' is one number (phase_1/scoping.tex, Knobs), but its dimension is "
                             f"{self.dimension}: leave dimension out")
        if self.type in ("real", "integer"):
            if self.lower is None or self.upper is None:
                raise ValueError(f"knob '{name}' needs lower and upper")
            for label, b in (("lower", self.lower), ("upper", self.upper)):
                if isinstance(b, list) and len(b) != self.dimension:
                    raise ValueError(f"knob '{name}': {label} has {len(b)} entries, dimension is {self.dimension}")
            for i in range(self.dimension):
                if info.nonnegative and self._bound(self.lower, i) < 0:
                    raise ValueError(f"knob '{name}': lower {self._bound(self.lower, i)} is negative, but the knob is "
                                     f">= 0 (phase_1/scoping.tex, Knobs): give a lower bound of 0 or more")
                if self._bound(self.lower, i) > self._bound(self.upper, i):
                    raise ValueError(f"knob '{name}' needs lower <= upper")
                if self.type == "integer" and not all(float(self._bound(b, i)).is_integer()
                                                      for b in (self.lower, self.upper)):
                    raise ValueError(f"knob '{name}' is an integer knob: lower and upper must be integers")
        if self.type in ("categorical", "zones") and not self.choices:
            raise ValueError(f"knob '{name}' needs choices")
        if self.fixed_value is not None and not self.contains(self.fixed_value):
            raise ValueError(f"knob '{name}': fixed_value {self.fixed_value!r} is outside the domain")
        if self.form is not None and not info.has_form:
            raise ValueError(f"knob '{name}' has no form")
        if name == "service_area" and self.form not in (None, *SERVICE_AREA_FORMS):
            raise ValueError(f"knob '{name}' has the unknown form '{self.form}': use "
                             f"{' or '.join(SERVICE_AREA_FORMS)}")
        self.form = normal_form(name, self.form)
        if self.fixed_value is None:
            self._check_free()
        return self

    def _check_free(self) -> None:
        """A free knob has at least two values, and so has each component of a free integer knob (BoTorch needs
        two values on each discrete coordinate).
        """
        one: list[bool] = []
        if self.type in ("real", "integer"):
            one = [self._bound(self.lower, i) == self._bound(self.upper, i) for i in range(self.dimension)]
        if (one and all(one)) or (self.type == "categorical" and len(set(self.choices or [])) < 2):
            raise ValueError(f"knob '{self.knob}': a knob with one value is a fixed knob: give it fixed_value")
        if self.type == "integer" and any(one):
            raise ValueError(f"knob '{self.knob}': component {one.index(True)} has one value; each component of a "
                             f"free integer knob needs two values (or give the whole knob a fixed_value)")


class KnobDomains(Model):
    experiment: str
    knobs: list[KnobDomain]

    @model_validator(mode="after")
    def _unique(self) -> KnobDomains:
        seen: set[str] = set()
        for d in self.knobs:
            if d.knob in seen:
                raise ValueError(f"knob '{d.knob}' appears more than once")
            seen.add(d.knob)
        return self

    def get(self, knob: str) -> KnobDomain | None:
        for d in self.knobs:
            if d.knob == knob:
                return d
        return None

    def for_owner(self, owner: Owner) -> list[KnobDomain]:
        return [d for d in self.knobs if d.owner == owner]

    def free_knobs(self, owner: Owner) -> list[KnobDomain]:
        return [d for d in self.for_owner(owner) if d.fixed_value is None]

    def complete(self, owner: Owner, strategy: Strategy) -> Strategy:
        """A copy of the strategy with every fixed knob of the owner that it leaves out, at its fixed value."""
        knobs, forms = dict(strategy.knobs), dict(strategy.forms)
        for d in self.for_owner(owner):
            if d.fixed_value is not None and d.knob not in knobs:
                knobs[d.knob] = copy.deepcopy(d.fixed_value)
                if d.form is not None:
                    forms[d.knob] = d.form
        return Strategy(knobs=knobs, forms=forms)

    def _check(self, owner: Owner, knobs: dict, forms: dict) -> list[str]:
        problems: list[str] = []
        domains = {d.knob: d for d in self.for_owner(owner)}
        for name in knobs:
            if name not in domains:
                problems.append(f"knob '{name}' is unknown to the domains of owner '{owner}'")
        for name, d in domains.items():
            if name not in knobs:
                if d.fixed_value is None:
                    problems.append(f"knob '{name}' is free but missing from the strategy")
                continue
            value = knobs[name]
            if d.fixed_value is not None:
                if value != d.fixed_value:
                    problems.append(f"knob '{name}' is fixed to {d.fixed_value!r}, but the strategy has {value!r}")
            elif not d.contains(value):
                problems.append(f"knob '{name}': value {value!r} is outside the domain")
            if normal_form(name, forms.get(name)) != d.form:
                problems.append(f"knob '{name}': form {forms.get(name)!r} differs from the domain's form {d.form!r}")
        return problems

    def check_strategy(self, owner: Owner, strategy: Strategy) -> list[str]:
        """One message per problem of a strategy; each names the knob."""
        return self._check(owner, strategy.knobs, strategy.forms)

    def check_people(self, people_knobs: dict) -> list[str]:
        """The same checks for the people's knobs of a scenario, which must also name every fixed knob."""
        problems = self._check("people", people_knobs, {})
        # no one completes these knobs: a run without one would keep the supplied value
        problems += [f"knob '{d.knob}' is fixed to {d.fixed_value!r} in the knob domains, but the scenario leaves it "
                     f"out: add it to people_knobs of the scenario"
                     for d in self.for_owner("people") if d.fixed_value is not None and d.knob not in people_knobs]
        return problems
