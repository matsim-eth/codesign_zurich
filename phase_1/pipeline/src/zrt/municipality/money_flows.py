"""Money-flow providers of the municipality: the tax T and the subsidy S (spec.tex, Money flows).

Both read the robotaxi analysis files of a run, which the model writes when `eqasim.analysisInterval` > 0, and
the rates of the run file: `tax_rates` (gamma) and `subsidy_rates` (psi). They return the amount of the simulated
run, and the metric core divides it by the sample size s: both flows keep `extensive: true`, the default. The two
lump sums of the tax, the fixed fee and the fee per vehicle of the real fleet, are therefore multiplied by s here.
The core calls neither provider for a run without a robotaxi: then T = S = 0. The sums are taken with `math.fsum`,
so the order of the lines of a file does not change an amount.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from zrt.data import KnobDomains, MetricDefinitions, RunFile
from zrt.metrics import RunOutputs, load_object

MOVEMENTS_FILE = "eqasim_drt_vehicle_movements.csv"
ACTIVITIES_FILE = "eqasim_drt_vehicle_activities.csv"
RIDES_FILE = "eqasim_drt_passenger_rides.csv"

# component of the linear tax: (unit of its rate, what it charges)
TAX_COMPONENTS: dict[str, tuple[str, str]] = {
    "fixed": ("CHF per day", "public_ground"),
    "per_vehicle": ("CHF per vehicle and day", "public_ground"),
    "per_waiting_hour": ("CHF per vehicle-hour", "public_ground"),
    "per_stop": ("CHF per stop", "public_ground"),
    "per_vehicle_km": ("CHF per vehicle-km", "driving"),
    "per_empty_vehicle_km": ("CHF per vehicle-km", "driving"),
}

_TAX_PARAMS = {"components", "waiting_types", "stop_types", "other_types", "private_links", "day_start_s",
               "day_end_s"}
_CLASS_KEYS = {"name", "time_window", "origin_polygon", "destination_polygon"}


def _is_number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _rates(run: RunFile, knob: str, n: int) -> list[float]:
    """The `n` rates of a knob of the municipality; a reference run has no policy, so its rates are 0."""
    if run.is_reference:
        return [0.0] * n
    if knob not in run.municipality.knobs:
        raise ValueError(f"run '{run.run_id}' does not set the knob '{knob}'")
    value = run.municipality.knobs[knob]
    rates = value if isinstance(value, list) else [value]
    if not all(_is_number(r) and r >= 0 for r in rates):
        raise ValueError(f"knob '{knob}' of run '{run.run_id}' must hold numbers that are not negative")
    if len(rates) != n:
        raise ValueError(f"knob '{knob}' of run '{run.run_id}' has {len(rates)} rates, the form needs {n}")
    return [float(r) for r in rates]


def _read(outputs: RunOutputs, name: str, ids: list[str], complete: list[str]) -> pd.DataFrame:
    """A robotaxi analysis file. Only `NaN`, which the model writes for a missing value, is read as missing, so
    that an identifier such as `NA` stays a name. The columns `complete` must have a value in every row: a name
    for a column of `ids`, a finite number for any other.
    """
    table = pd.read_csv(outputs.path(name), sep=";", dtype={c: str for c in ids}, keep_default_na=False,
                        na_values=["NaN"])
    holes = []
    for c in complete:
        if c in ids:
            bad = table[c].isna() | (table[c] == "")
        else:
            bad = ~np.isfinite(pd.to_numeric(table[c], errors="coerce"))
        if bad.any():
            holes.append(c)
    if holes:
        raise ValueError(f"{name}: missing values in the columns {holes}")
    return table


# -- tax ------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class _TaxForm:
    components: list[str]
    waiting: list[str]
    stops: list[str]
    other: list[str]
    private_links: list[str]
    day_start_s: float | None
    day_end_s: float | None


def _strings(params: dict, key: str, default: list[str]) -> list[str]:
    value = params.get(key, default)
    if not isinstance(value, list) or not all(isinstance(v, (str, int)) and not isinstance(v, bool) for v in value):
        raise ValueError(f"tax: '{key}' must be a list of names")
    return [str(v) for v in value]


def _tax_form(form: str | None, params: dict) -> _TaxForm:
    """The form of the tax, checked; the components are in the order of the rates."""
    if form != "linear":
        raise ValueError(f"tax: unknown form {form!r}; the form is 'linear'")
    unknown = set(params) - _TAX_PARAMS
    if unknown:
        raise ValueError(f"tax: unknown parameters {sorted(unknown)}; known: {sorted(_TAX_PARAMS)}")
    components = params.get("components")
    if not isinstance(components, list) or not components:
        raise ValueError("tax: 'components' must list the components of the tax, in the order of the rates")
    if not all(isinstance(c, str) and c in TAX_COMPONENTS for c in components) \
            or len(set(components)) != len(components):
        raise ValueError(f"tax: components {components} must be distinct names of {list(TAX_COMPONENTS)}")
    waiting = _strings(params, "waiting_types", ["DrtStay"])
    stops = _strings(params, "stop_types", ["DrtBusStop"])
    other = _strings(params, "other_types", [])
    if len(set(waiting) | set(stops) | set(other)) != len(waiting) + len(stops) + len(other):
        raise ValueError("tax: an activity type may be in one of waiting_types, stop_types and other_types only")
    for key in ("day_start_s", "day_end_s"):
        if params.get(key) is not None and not _is_number(params[key]):
            raise ValueError(f"tax: '{key}' must be a number of seconds")
    day_start, day_end = params.get("day_start_s"), params.get("day_end_s")
    if day_start is not None and day_end is not None and day_start > day_end:
        raise ValueError("tax: 'day_start_s' must not be after 'day_end_s'")
    return _TaxForm(components, waiting, stops, other, _strings(params, "private_links", []), day_start, day_end)


def _fleet_size(run: RunFile) -> float:
    n = run.operator.knobs.get("fleet_size")
    if not _is_number(n) or n < 0 or n != int(n):
        raise ValueError(f"tax: the fee per vehicle needs the knob 'fleet_size' of run '{run.run_id}', a whole "
                         f"number of vehicles")
    return float(n)


def _vehicle_km(outputs: RunOutputs) -> tuple[float, float]:
    """Vehicle-km of the run, and those without a passenger. A movement that the run does not finish has no
    count of passengers: it is not counted as empty.
    """
    moves = _read(outputs, MOVEMENTS_FILE, ["vehicle_id"], ["distance", "number_of_passengers"])
    metres = moves["distance"].astype(float)
    if (metres < 0).any():
        raise ValueError(f"{MOVEMENTS_FILE}: a distance is negative")
    empty = moves["arrival_time"].notna() & (moves["number_of_passengers"].astype(float) == 0)
    return math.fsum(metres) / 1000.0, math.fsum(metres[empty]) / 1000.0


def _public_ground_use(outputs: RunOutputs, f: _TaxForm, hours: bool) -> tuple[float, int]:
    """Vehicle-hours of waiting (when `hours`) and number of stops on public ground, from the vehicle activities."""
    acts = _read(outputs, ACTIVITIES_FILE, ["vehicle_id", "link_id", "type"], ["link_id", "type"])
    unknown = sorted(set(acts["type"]) - set(f.waiting) - set(f.stops) - set(f.other))
    if unknown:
        raise ValueError(f"tax: vehicle activities of types {unknown} are in none of waiting_types, stop_types "
                         f"and other_types")
    acts = acts[~acts["link_id"].isin(f.private_links)]
    n_stops = int(acts["type"].isin(f.stops).sum())
    if not hours:
        return 0.0, n_stops
    wait = acts[acts["type"].isin(f.waiting)]
    start, end = wait["start_time"].astype(float), wait["end_time"].astype(float)
    for series, key, value, what in ((start, "day_start_s", f.day_start_s, "start"),
                                     (end, "day_end_s", f.day_end_s, "end")):
        open_ = series.isna()
        if open_.any():
            if value is None:
                raise ValueError(f"tax: {int(open_.sum())} waiting activities have no {what} time; give '{key}'")
            series[open_] = float(value)
    if (end < start).any():
        raise ValueError("tax: a waiting activity ends before it starts")
    return math.fsum(end - start) / 3600.0, n_stops


class Tax:
    """The linear tax: the sum over its components of rate times quantity of the run.

    Parameters of the form `linear`: `components`, names of `TAX_COMPONENTS` in the order of the rates of the knob
    `tax_rates`; `waiting_types`, `stop_types` and `other_types`, the activity types of the vehicles that wait,
    that stop for passengers, and that are neither; `private_links`, the links off public ground, where waiting
    and stops are free; `day_start_s` and `day_end_s`, the times of a waiting activity without a start or an end.
    Every vehicle of every robotaxi service of the run counts, at any time of the run. A component with rate 0
    reads no output.
    """

    needed_outputs = [MOVEMENTS_FILE, ACTIVITIES_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        f = _tax_form(form, params)
        rates = {c: r for c, r in zip(f.components, _rates(run, "tax_rates", len(f.components))) if r != 0.0}
        s = outputs.sample_size
        total = rates.get("fixed", 0.0) * s
        if "per_vehicle" in rates:
            total += rates["per_vehicle"] * _fleet_size(run) * s
        if "per_vehicle_km" in rates or "per_empty_vehicle_km" in rates:
            km, empty_km = _vehicle_km(outputs)
            total += rates.get("per_vehicle_km", 0.0) * km + rates.get("per_empty_vehicle_km", 0.0) * empty_km
        if "per_waiting_hour" in rates or "per_stop" in rates:
            hours, stops = _public_ground_use(outputs, f, "per_waiting_hour" in rates)
            total += rates.get("per_waiting_hour", 0.0) * hours + rates.get("per_stop", 0.0) * stops
        return total


# -- subsidy --------------------------------------------------------------------------------------------------

def _inside(x: np.ndarray, y: np.ndarray, polygon: list) -> np.ndarray:
    """Whether each point lies inside the polygon (even-odd rule); a point without coordinates lies outside."""
    px, py = np.asarray(polygon, dtype=float).T
    inside = np.zeros(len(x), dtype=bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        for i in range(len(px)):
            j = i - 1
            crosses = (py[i] > y) != (py[j] > y)
            inside ^= crosses & (x < (px[j] - px[i]) * (y - py[i]) / (py[j] - py[i]) + px[i])
    return inside


def _polygon(cls: dict, key: str) -> list | None:
    if key not in cls:
        return None
    polygon = cls[key]
    if not (isinstance(polygon, list) and len(polygon) >= 3
            and all(isinstance(p, list) and len(p) == 2 and all(_is_number(c) for c in p) for p in polygon)):
        raise ValueError(f"subsidy: '{key}' must be a list of at least three points [x, y]")
    return polygon


def _ride_classes(form: str | None, params: dict) -> list[dict]:
    """The classes of rides, checked, in the order of the rates; without `classes`, one class holds every ride."""
    if form != "per_ride":
        raise ValueError(f"subsidy: unknown form {form!r}; the form is 'per_ride'")
    unknown = set(params) - {"classes"}
    if unknown:
        raise ValueError(f"subsidy: unknown parameters {sorted(unknown)}; known: ['classes']")
    classes = params.get("classes", [{}])
    if not isinstance(classes, list) or not classes or not all(isinstance(c, dict) for c in classes):
        raise ValueError("subsidy: 'classes' must be a list of classes of rides, in the order of the rates")
    for cls in classes:
        if set(cls) - _CLASS_KEYS:
            raise ValueError(f"subsidy: unknown keys {sorted(set(cls) - _CLASS_KEYS)} in a class; "
                             f"known: {sorted(_CLASS_KEYS)}")
        window = cls.get("time_window")
        if "time_window" in cls and not (isinstance(window, dict) and set(window) == {"start_s", "end_s"}
                                       and all(_is_number(v) for v in window.values())
                                       and window["start_s"] < window["end_s"]):
            raise ValueError("subsidy: 'time_window' needs start_s < end_s")
        _polygon(cls, "origin_polygon")
        _polygon(cls, "destination_polygon")
    return classes


class Subsidy:
    """The subsidy per ride served: for each class of rides, its rate times its rides.

    Parameters of the form `per_ride`: `classes`, in the order of the rates of the knob `subsidy_rates`. A class
    may have a `time_window` (`start_s` <= departure < `end_s`, the departure being the time at which the person
    starts to wait for the vehicle), an `origin_polygon` and a `destination_polygon` (points [x, y] in the
    coordinates of the scenario); a ride is in the class when it meets all of them. A ride in several classes gets
    the rate of each. A ride is served when a vehicle picked the person up, in any robotaxi service of the run; a
    ride that the run does not finish has no destination and is in no class with a `destination_polygon`.
    """

    needed_outputs = [RIDES_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        classes = _ride_classes(form, params)
        rates = _rates(run, "subsidy_rates", len(classes))
        if not any(rates):
            return 0.0
        rides = _read(outputs, RIDES_FILE, ["person_id", "vehicle_id", "origin_link_id", "destination_link_id"],
                      ["departure_time", "origin_x", "origin_y"])
        rides = rides[rides["vehicle_id"].notna() & (rides["vehicle_id"] != "")]
        total = 0.0
        for cls, rate in zip(classes, rates):
            keep = np.ones(len(rides), dtype=bool)
            if cls.get("time_window") is not None:
                t = rides["departure_time"].astype(float).to_numpy()
                keep &= (t >= cls["time_window"]["start_s"]) & (t < cls["time_window"]["end_s"])
            for end in ("origin", "destination"):
                if cls.get(f"{end}_polygon") is not None:
                    x, y = (pd.to_numeric(rides[f"{end}_{axis}"], errors="coerce").to_numpy() for axis in "xy")
                    if end == "destination" and (rides["arrival_time"].notna().to_numpy()
                                                 & ~(np.isfinite(x) & np.isfinite(y))).any():
                        raise ValueError(f"{RIDES_FILE}: a ride that arrived has no destination")
                    keep &= _inside(x, y, cls[f"{end}_polygon"])
            total += rate * int(keep.sum())
        return total


# -- check before the runs ------------------------------------------------------------------------------------

def _is_bound(bound) -> bool:
    """Whether a lower bound, a number or a list of numbers, holds numbers only (the domains refuse a negative
    one themselves, but take one that is not a number).
    """
    return all(_is_number(v) and v >= 0 for v in (bound if isinstance(bound, list) else [bound]))


def check_definitions(definitions: MetricDefinitions, domains: KnobDomains) -> list[str]:
    """One message per problem of the tax and the subsidy of the definitions, against the knob domains.

    A provider sees the rates only after a run, so a wrong number of rates would cost the runs of a batch. A
    money flow with another provider is not checked.
    """
    problems: list[str] = []
    money = definitions.money_flows
    ours = {"tax": (Tax, "tax_rates", lambda f, p: _tax_form(f, p).components),
            "subsidy": (Subsidy, "subsidy_rates", _ride_classes)}
    for flow in ("tax", "subsidy", "incentives", "revenue", "operating_cost"):
        fd = getattr(money, flow) if money is not None else None
        if fd is None:
            continue
        try:
            provider = load_object(fd.provider)
        except Exception:      # not importable here: the core reports it
            continue
        for name, (cls, _, _) in ours.items():
            if isinstance(provider, cls) and name != flow:
                problems.append(f"{flow}: its provider is the provider of the {name}")
        if flow not in ours or not isinstance(provider, ours[flow][0]):
            continue
        _, knob, parts = ours[flow]
        if not fd.extensive:
            problems.append(f"{flow}: the provider returns the amount of the simulated run: set extensive to true")
        try:
            n = len(parts(fd.form, dict(fd.params)))
        except ValueError as exc:
            problems.append(str(exc))
            continue
        domain = domains.get(knob)
        if domain is None:
            problems.append(f"{flow}: the knob domains have no knob '{knob}'")
        else:
            if domain.dimension != n:
                problems.append(f"{flow}: the form needs {n} rates, the knob '{knob}' has dimension "
                                f"{domain.dimension}")
            if not _is_bound(domain.lower):
                problems.append(f"{flow}: the lower bounds of the knob '{knob}' must be numbers")
        if flow == "tax" and "per_vehicle" in fd.params["components"]:
            fleet = domains.get("fleet_size")
            if fleet is None or fleet.dimension != 1:
                problems.append("tax: the fee per vehicle needs the knob 'fleet_size', of dimension 1, in the knob "
                                "domains")
    return problems
