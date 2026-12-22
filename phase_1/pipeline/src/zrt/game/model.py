"""The test game: a synthetic mode-choice model with a closed-form expected outcome (spec.tex, Test game).

The game file holds invented numbers; no value of the calibrated model is used. One run draws one Gumbel term per
person and mode from a stream that depends on the run's seed and its design, as in MATSim; the persons are the same
in every run. The functions here are plain: `simulate` makes the two output tables, `expected` gives the expected values
over the seed in closed form.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from pydantic import Field, model_validator

from zrt.data import Model, RunFile, load_yaml

EULER_GAMMA = float(np.euler_gamma)
MODES = ("car", "pt", "rt")
PERSONS_FILE = "game_persons.csv"
FLEET_FILE = "game_fleet.csv"


# -- the game file --------------------------------------------------------------------------------------------

class ClassRow(Model):
    """One class c = (i, j, g, kappa): origin, destination, income group, car availability; n_c persons."""

    origin: str
    destination: str
    income: Literal["low", "high"]
    car: bool
    persons: int = Field(ge=1)


class PtFare(Model):
    base: float
    per_km: float


class Speeds(Model):
    car: float = Field(gt=0)
    pt: float = Field(gt=0)


class UtilityParams(Model):
    alpha_pt: float
    alpha_rt: float
    beta_cost: dict[str, float]
    beta_time: float
    car_cost_per_km: float
    pt_fare: PtFare
    pt_access_h: float
    speed_kmh: Speeds
    wait_w0_h: float = Field(ge=0)

    @model_validator(mode="after")
    def _check(self) -> UtilityParams:
        if set(self.beta_cost) != {"low", "high"} or min(self.beta_cost.values()) <= 0:
            raise ValueError("beta_cost needs the positive entries 'low' and 'high'")
        return self


class VehicleType(Model):
    alpha: float
    cost_per_vehicle_day: float = Field(ge=0)
    cost_per_km: float = Field(ge=0)


class GameFile(Model):
    zones: dict[str, float]
    length_km: dict[str, float]
    classes: list[ClassRow]
    utility: UtilityParams
    vehicle_types: dict[str, VehicleType]
    empty_km_share: float = Field(ge=0)
    vat_rate: float = Field(ge=0)
    scenario_seed: int

    @model_validator(mode="after")
    def _check(self) -> GameFile:
        if not self.zones or min(self.zones.values()) <= 0:
            raise ValueError("zones needs at least one zone, each with a positive area")
        for c in self.classes:
            if c.origin not in self.zones or c.destination not in self.zones:
                raise ValueError(f"class {c} names a zone that is not in zones")
        for i in self.zones:
            for j in self.zones:
                if f"{i}-{j}" not in self.length_km and f"{j}-{i}" not in self.length_km:
                    raise ValueError(f"length_km has no entry for the zones {i} and {j}")
        return self

    def length(self, i: str, j: str) -> float:
        """The trip length between two zones (the table is symmetric)."""
        key = f"{i}-{j}" if f"{i}-{j}" in self.length_km else f"{j}-{i}"
        return self.length_km[key]

    def area(self, zones) -> float:
        return sum(self.zones[z] for z in zones)

    @property
    def n_persons(self) -> int:
        return sum(c.persons for c in self.classes)


def load_game(path: str | Path) -> GameFile:
    """Read a game file."""
    return load_yaml(path, GameFile)


# -- the parameters of one run --------------------------------------------------------------------------------

@dataclass(frozen=True)
class GameRun:
    """What one run of the game needs: sample size, seed, policy and operator strategy."""

    sample_size: float
    seed: int = 0
    reference: bool = False
    tax: float = 0.0                      # gamma, CHF per robotaxi vehicle-km
    d_pt: float = 0.0                     # incentive per PT trip
    d_rt: float = 0.0                     # incentive per robotaxi trip
    zones: frozenset[str] = frozenset()   # service area Z
    fleet: int = 0                        # N
    vehicle_type: str = "small"
    f1: float = 0.0                       # fare: base
    f2: float = 0.0                       # fare: per km

    @property
    def rt_offered(self) -> bool:
        return not self.reference and self.fleet > 0 and bool(self.zones)

    @classmethod
    def from_run_file(cls, run: RunFile) -> GameRun:
        """The game parameters of a run file; the reference run has no robotaxi and no policy."""
        s, seed = run.settings.sample_size, run.settings.seed
        if run.is_reference:
            return cls(sample_size=s, seed=seed, reference=True)
        m, o = run.municipality.knobs, run.operator.knobs
        missing = [k for k in ("tax_rates", "incentives", "service_area") if k not in m]
        missing += [k for k in ("fleet_size", "vehicle_type", "fare") if k not in o]
        if missing:
            raise ValueError(f"run '{run.run_id}' does not set the knobs {missing}, which the game needs")
        d, f = m["incentives"], o["fare"]
        return cls(sample_size=s, seed=seed, tax=float(m["tax_rates"]), d_pt=float(d[0]), d_rt=float(d[1]),
                   zones=frozenset(m["service_area"]), fleet=int(o["fleet_size"]),
                   vehicle_type=str(o["vehicle_type"]), f1=float(f[0]), f2=float(f[1]))

    def design(self) -> dict:
        """The canonical values of the design of the run: policy and operator strategy, or the reference marker."""
        if self.reference:
            return {"reference": True}
        return {"tax": self.tax, "d_pt": self.d_pt, "d_rt": self.d_rt, "zones": sorted(self.zones),
                "fleet": self.fleet, "vehicle_type": self.vehicle_type, "f1": self.f1, "f2": self.f2}

    def reference_run(self) -> GameRun:
        return GameRun(sample_size=self.sample_size, seed=self.seed, reference=True)


def stream_seed(run: GameRun) -> list[int]:
    """The seed of the run's random stream: the run's seed and a stable hash (SHA-256) of its design.

    As in MATSim, the same seed with another design gives an unrelated random path; the same seed and the same
    design give the same path, and another seed gives another path.
    """
    key = json.dumps(run.design(), sort_keys=True, separators=(",", ":")).encode("utf-8")
    return [run.seed, int.from_bytes(hashlib.sha256(key).digest()[:8], "big")]


# -- utilities, persons, choices ------------------------------------------------------------------------------

def systematic(game: GameFile, run: GameRun, c: ClassRow) -> dict[str, float]:
    """The systematic utilities V_m of the available modes of a class."""
    u = game.utility
    ell = game.length(c.origin, c.destination)
    bc, bt = u.beta_cost[c.income], u.beta_time
    out: dict[str, float] = {}
    if c.car:
        out["car"] = -bc * u.car_cost_per_km * ell - bt * ell / u.speed_kmh.car
    d_pt = 0.0 if run.reference else run.d_pt
    out["pt"] = (u.alpha_pt - bc * (u.pt_fare.base + u.pt_fare.per_km * ell - d_pt)
                 - bt * (u.pt_access_h + ell / u.speed_kmh.pt))
    if run.rt_offered and c.origin in run.zones and c.destination in run.zones:
        wait = u.wait_w0_h * math.sqrt(game.area(run.zones) / run.fleet)
        out["rt"] = (u.alpha_rt + game.vehicle_types[run.vehicle_type].alpha
                     - bc * (run.f1 + run.f2 * ell - run.d_rt) - bt * (ell / u.speed_kmh.car + wait))
    return out


def sample_counts(game: GameFile, s: float) -> list[int]:
    """ceil(s n_c) persons per class (the rounding guards against 0.1 * 30 = 3.0000000000000004)."""
    return [min(c.persons, math.ceil(round(s * c.persons, 9))) for c in game.classes]


@lru_cache(maxsize=32)
def _sampled(scenario_seed: int, sizes: tuple[int, ...], counts: tuple[int, ...]) -> tuple[np.ndarray, np.ndarray]:
    ids, cls = [], []
    for k, (n, m) in enumerate(zip(sizes, counts)):
        order = np.sort(np.random.default_rng([scenario_seed, k]).permutation(n)[:m])
        ids += [f"c{k:02d}p{int(p):04d}" for p in order]
        cls += [k] * m
    return np.array(ids), np.array(cls, dtype=int)


def sample_persons(game: GameFile, s: float) -> pd.DataFrame:
    """The sampled persons: the same ones for every seed; a smaller sample is a subset of a larger one."""
    ids, cls = _sampled(game.scenario_seed, tuple(c.persons for c in game.classes), tuple(sample_counts(game, s)))
    return pd.DataFrame({"person_id": ids, "class_id": cls})


@dataclass
class Simulated:
    persons: pd.DataFrame
    fleet: pd.DataFrame

    def write(self, folder: str | Path) -> None:
        """Write the two output files into `folder`."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.persons.to_csv(folder / PERSONS_FILE, index=False, lineterminator="\n")
        self.fleet.to_csv(folder / FLEET_FILE, index=False, lineterminator="\n")


def simulate(game: GameFile, run: GameRun) -> Simulated:
    """One run: each person takes the mode of largest V_m + xi_m, with Gumbel(0, 1) terms from the run's seed and design (`stream_seed`)."""
    persons = sample_persons(game, run.sample_size)
    cls = persons["class_id"].to_numpy()
    n = len(persons)
    V = np.full((n, len(MODES)), -np.inf)
    ell = np.zeros(n)
    beta = np.ones(n)
    for k, c in enumerate(game.classes):
        rows = cls == k
        ell[rows] = game.length(c.origin, c.destination)
        beta[rows] = game.utility.beta_cost[c.income]
        for mode, v in systematic(game, run, c).items():
            V[rows, MODES.index(mode)] = v
    xi = np.random.default_rng(stream_seed(run)).gumbel(0.0, 1.0, size=(n, len(MODES)))  # drawn for every mode: stable
    score = V + xi
    choice = score.argmax(axis=1)
    best = score[np.arange(n), choice]
    mode = np.array(MODES)[choice]
    persons["origin"] = np.array([c.origin for c in game.classes])[cls]
    persons["destination"] = np.array([c.destination for c in game.classes])[cls]
    persons["income"] = np.array([c.income for c in game.classes])[cls]
    persons["car_available"] = np.array([c.car for c in game.classes])[cls]
    persons["mode"] = mode
    persons["length_km"] = ell
    persons["money_utility"] = best / beta
    rt = mode == "rt"
    ride_km = float(ell[rt].sum())
    vt = game.vehicle_types.get(run.vehicle_type) if not run.reference else None
    fleet = pd.DataFrame([{
        "fleet_size": 0 if run.reference else run.fleet,
        "vehicle_type": "none" if run.reference else run.vehicle_type,
        "rides": int(rt.sum()),
        "ride_km": ride_km,
        "empty_km": game.empty_km_share * ride_km,
        "empty_km_share": game.empty_km_share,
        "cost_per_vehicle_day": vt.cost_per_vehicle_day if vt else 0.0,
        "cost_per_km": vt.cost_per_km if vt else 0.0,
        "tax_rate": 0.0 if run.reference else run.tax,
        "incentive_pt": 0.0 if run.reference else run.d_pt,
        "incentive_rt": 0.0 if run.reference else run.d_rt,
    }])
    return Simulated(persons, fleet)


# -- the closed form ------------------------------------------------------------------------------------------

@dataclass
class Expected:
    """Expected values over the seed of one run, for the persons of its sample.

    `flows` and the quantities are those of the simulated run, before the division by the sample size `s`;
    the methods divide by `s` as the metric core does.
    """

    sample_size: float
    counts: dict[str, float]               # expected number of persons choosing each mode
    car_km: float
    ride_km: float
    pt_trips: float
    rides: float
    utility_sum: dict[str, float]          # expected sum of the money utilities, by income group
    persons: dict[str, int]                # sampled persons, by income group
    fares: float                           # fares charged on the rides, with VAT
    flows: dict[str, float]                # R (net of VAT), C, T, S, I

    @property
    def car_km_total(self) -> float:
        """The car vehicle-km of the whole population (the sample's value divided by s)."""
        return self.car_km / self.sample_size

    def mean_utility(self, income: str = "low") -> float:
        return self.utility_sum[income] / self.persons[income]

    def money_flows(self) -> dict[str, float]:
        """T, S, I, R, C, Pi and B per the whole population, as in the metric record."""
        s, f = self.sample_size, self.flows
        out = {k: f[k] / s for k in ("T", "S", "I", "R", "C")}
        out["Pi"] = out["R"] - out["C"] - out["T"] + out["S"]
        out["B"] = out["T"] - out["S"] - out["I"]
        return out

    def net_spending(self) -> float:
        """-B per the whole population."""
        return -self.money_flows()["B"]


def expected(game: GameFile, run: GameRun) -> Expected:
    """The expected outcome of a run over the seed: logit probabilities and E[max(V + xi)] = ln sum e^V + gamma_E."""
    s = run.sample_size
    counts = dict.fromkeys(MODES, 0.0)
    car_km = ride_km = fares = 0.0
    util = {"low": 0.0, "high": 0.0}
    persons = {"low": 0, "high": 0}
    for c, m in zip(game.classes, sample_counts(game, s)):
        v = systematic(game, run, c)
        top = max(v.values())
        z = sum(math.exp(x - top) for x in v.values())
        lse = top + math.log(z)
        p = {mode: math.exp(x - lse) for mode, x in v.items()}
        ell = game.length(c.origin, c.destination)
        for mode, q in p.items():
            counts[mode] += m * q
        car_km += m * p.get("car", 0.0) * ell
        ride_km += m * p.get("rt", 0.0) * ell
        fares += m * p.get("rt", 0.0) * (run.f1 + run.f2 * ell)
        util[c.income] += m * (lse + EULER_GAMMA) / game.utility.beta_cost[c.income]
        persons[c.income] += m
    eta, vat = game.empty_km_share, game.vat_rate
    vt = None if run.reference else game.vehicle_types[run.vehicle_type]
    km = (1.0 + eta) * ride_km
    flows = {
        "R": fares / (1.0 + vat),
        "C": 0.0 if vt is None else vt.cost_per_vehicle_day * s * run.fleet + vt.cost_per_km * km,
        "T": 0.0 if run.reference else run.tax * km,
        "S": 0.0,
        "I": 0.0 if run.reference else run.d_pt * counts["pt"] + run.d_rt * counts["rt"],
    }
    return Expected(sample_size=s, counts=counts, car_km=car_km, ride_km=ride_km, pt_trips=counts["pt"],
                    rides=counts["rt"], utility_sum=util, persons=persons, fares=fares, flows=flows)
