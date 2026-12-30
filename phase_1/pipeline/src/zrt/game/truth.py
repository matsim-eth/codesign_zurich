"""The true answer of the test game (spec.tex, Test game, True answer).

The closed-form expected values of the game, written from the specification only. This module does not import
`zrt.search` or `zrt.game.model`, so that it shares no code with what it tests.

The expectations are over the Gumbel draws, for the persons that a run at sample size s keeps: ceil(s * n_c) of each
class, with the values divided by s, as in a run. All values are per simulated day. Objectives are returned in the
form that the metric extraction core gives: minimised, so a metric with sense `maximise` is negated.
"""
from __future__ import annotations

import argparse
import itertools
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from scipy.special import logsumexp

from zrt.data import KnobDomain, KnobDomains, MetricDefinitions

EULER_GAMMA = 0.5772156649015329
_TOL = 1e-12            # relative tolerance of the comparisons of profits
_MODES = ("car", "pt", "rt")
# the metrics that the closed form knows, by their provider in the metric definitions
_OBJECTIVE_PROVIDERS = {"zrt.game.providers:CarVehicleKm": 0, "zrt.game.providers:MoneyUtility": 1}
_CONSTRAINT_PROVIDER = "zrt.game.providers:NetSpending"


# ----- the game -----

@dataclass
class Game:
    """The game file (spec.tex, Test game), with the classes as arrays."""

    raw: dict
    zone_names: list[str]
    area: np.ndarray                 # (Z,) km^2
    n: np.ndarray                    # (C,) persons that a run at sample size s keeps, divided by s
    origin: np.ndarray               # (C,) zone index
    dest: np.ndarray                 # (C,) zone index
    low: np.ndarray                  # (C,) bool, income group low
    car: np.ndarray                  # (C,) bool, car available
    ell: np.ndarray                  # (C,) km
    beta_c: np.ndarray               # (C,) per CHF
    vehicle_names: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict, sample_size: float = 1.0) -> Game:
        if not 0 < sample_size <= 1:
            raise ValueError(f"the sample size must be in (0, 1], not {sample_size}")
        zones = list(d["zones"])
        index = {z: i for i, z in enumerate(zones)}
        length = {}
        for key, v in d["length_km"].items():
            a, b = key.split("-")
            length[(a, b)] = length[(b, a)] = float(v)
        rows = d["classes"]
        beta = d["utility"]["beta_cost"]
        # ceil(s n_c) persons of each class are kept (the rounding guards against 0.1 * 30 = 3.0000000000000004);
        # a value of the run divided by s is then a value of n = ceil(s n_c) / s persons
        kept = [min(int(r["persons"]), math.ceil(round(sample_size * int(r["persons"]), 9))) for r in rows]
        return cls(
            raw=d, zone_names=zones, area=np.array([float(d["zones"][z]) for z in zones]),
            n=np.array(kept, dtype=float) / sample_size,
            origin=np.array([index[r["origin"]] for r in rows]),
            dest=np.array([index[r["destination"]] for r in rows]),
            low=np.array([r["income"] == "low" for r in rows]),
            car=np.array([bool(r["car"]) for r in rows]),
            ell=np.array([length[(r["origin"], r["destination"])] for r in rows]),
            beta_c=np.array([float(beta[r["income"]]) for r in rows]),
            vehicle_names=list(d["vehicle_types"]),
        )

    @classmethod
    def load(cls, path: str | Path, sample_size: float = 1.0) -> Game:
        return cls.from_dict(yaml.safe_load(Path(path).read_text(encoding="utf-8")), sample_size)


@dataclass(frozen=True)
class Policy:
    """A policy of the municipality: tax per vehicle-km, incentives per trip, service area."""

    gamma: float
    d_pt: float
    d_rt: float
    zones: tuple[str, ...]


@dataclass
class Operators:
    """A batch of strategies of the operator, as arrays of length m."""

    fleet: np.ndarray                # (m,) int
    vtype: list[str]                 # (m,)
    f1: np.ndarray
    f2: np.ndarray

    def take(self, mask: np.ndarray) -> Operators:
        """The strategies where the boolean mask holds."""
        return Operators(self.fleet[mask], [t for t, m in zip(self.vtype, mask) if m], self.f1[mask], self.f2[mask])


def strategies_at(policy: Policy, ops: Operators) -> Operators:
    """The rows of `ops` that are strategies at the policy: with an empty service area, only a fleet of 0 vehicles."""
    if policy.zones:
        return ops
    empty = ops.fleet == 0
    if not empty.any():
        raise ValueError("a policy with an empty service area has no robotaxi service, but no operator strategy has "
                         "a fleet of 0 vehicles: the domain of fleet_size must contain 0")
    return ops.take(empty)


def _utilities(game: Game, policy: Policy, ops: Operators) -> tuple[np.ndarray, np.ndarray]:
    """Systematic utilities V of shape (m, C, 3) for car, PT, RT (-inf where unavailable), and the RT availability."""
    u = game.raw["utility"]
    c, m = len(game.n), len(ops.fleet)
    ell, bc, bt = game.ell, game.beta_c, float(u["beta_time"])
    v_car = -bc * float(u["car_cost_per_km"]) * ell - bt * ell / float(u["speed_kmh"]["car"])
    v_car = np.where(game.car, v_car, -np.inf)
    fare = u["pt_fare"]
    v_pt = (float(u["alpha_pt"]) - bc * (float(fare["base"]) + float(fare["per_km"]) * ell - policy.d_pt)
            - bt * (float(u["pt_access_h"]) + ell / float(u["speed_kmh"]["pt"])))
    in_z = np.array([z in policy.zones for z in game.zone_names])
    inside = in_z[game.origin] & in_z[game.dest]                      # (C,)
    n_veh = ops.fleet.astype(float)
    area = float(game.area[in_z].sum())
    with np.errstate(divide="ignore", invalid="ignore"):
        wait = float(u["wait_w0_h"]) * np.sqrt(area / n_veh)          # (m,)
    alpha_type = np.array([float(game.raw["vehicle_types"][t]["alpha"]) for t in ops.vtype])
    v_rt = (float(u["alpha_rt"]) + alpha_type[:, None]
            - bc[None, :] * (ops.f1[:, None] + ops.f2[:, None] * ell[None, :] - policy.d_rt)
            - bt * (ell[None, :] / float(u["speed_kmh"]["car"]) + wait[:, None]))
    avail = inside[None, :] & (ops.fleet[:, None] > 0)
    v_rt = np.where(avail, v_rt, -np.inf)
    V = np.empty((m, c, 3))
    V[:, :, 0] = v_car[None, :]
    V[:, :, 1] = v_pt[None, :]
    V[:, :, 2] = v_rt
    return V, avail


def choice_expectations(V: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Logit probabilities (last axis: the modes) and expected utility ln sum exp V + Euler constant."""
    lse = logsumexp(V, axis=-1)
    return np.exp(V - lse[..., None]), lse + EULER_GAMMA


@dataclass
class Outcomes:
    """Expected values at one policy for a batch of operator strategies (arrays of length m)."""

    car_km: np.ndarray
    mean_util_low: np.ndarray
    flows: dict[str, np.ndarray]     # R, C, T, S, I, Pi, B

    @property
    def profit(self) -> np.ndarray:
        return self.flows["Pi"]


def evaluate(game: Game, policy: Policy, ops: Operators) -> Outcomes:
    """The expected metrics and money flows of the game, per simulated day, after the division by s."""
    V, _ = _utilities(game, policy, ops)
    P, util = choice_expectations(V)
    n, ell = game.n[None, :], game.ell[None, :]
    car_km = (n * ell * P[:, :, 0]).sum(axis=1)
    money = util / game.beta_c[None, :]
    mean_util = (n * money * game.low[None, :]).sum(axis=1) / float((game.n * game.low).sum())
    eta, vat = float(game.raw["empty_km_share"]), float(game.raw["vat_rate"])
    rides = (n * P[:, :, 2]).sum(axis=1)
    L = (n * ell * P[:, :, 2]).sum(axis=1)
    c_veh = np.array([float(game.raw["vehicle_types"][t]["cost_per_vehicle_day"]) for t in ops.vtype])
    c_km = np.array([float(game.raw["vehicle_types"][t]["cost_per_km"]) for t in ops.vtype])
    R = (n * P[:, :, 2] * (ops.f1[:, None] + ops.f2[:, None] * ell)).sum(axis=1) / (1.0 + vat)
    Cc = c_veh * ops.fleet + c_km * (1.0 + eta) * L
    T = policy.gamma * (1.0 + eta) * L
    S = np.zeros_like(T)
    n_pt = (n * P[:, :, 1]).sum(axis=1)
    I = policy.d_pt * n_pt + policy.d_rt * rides                      # noqa: E741
    flows = {"R": R, "C": Cc, "T": T, "S": S, "I": I, "Pi": R - Cc - T + S, "B": T - S - I}
    return Outcomes(car_km=car_km, mean_util_low=mean_util, flows=flows)


def reference_values(game: Game) -> tuple[float, float]:
    """(car vehicle-km, mean money utility of the low-income persons) of the reference run: no robotaxi, d = 0."""
    ops = Operators(np.zeros(1, dtype=int), [game.vehicle_names[0]], np.zeros(1), np.zeros(1))
    out = evaluate(game, Policy(0.0, 0.0, 0.0, ()), ops)
    return float(out.car_km[0]), float(out.mean_util_low[0])


# ----- the metric mapping -----

@dataclass
class Mapping:
    """Which game quantities the objectives and the constraint of an experiment are (set by their providers)."""

    objective_names: list[str]
    objective_index: list[int]       # 0: car vehicle-km, 1: mean money utility of the low-income persons
    objective_sign: list[float]      # +1 minimise, -1 maximise
    constraint_names: list[str]
    constraint_bound: list[float]    # constraint: -B - bound <= 0

    @classmethod
    def from_definitions(cls, defs: MetricDefinitions) -> Mapping:
        objs, cons = defs.objectives(), defs.constraints()
        known = (f"the true answer knows the objective providers {', '.join(_OBJECTIVE_PROVIDERS)} "
                 f"and the constraint provider {_CONSTRAINT_PROVIDER}, each once")
        if not objs:
            raise ValueError(f"the metric definitions have no objective; {known}")
        for m in [*objs, *cons]:
            if m.money_flow is not None:
                raise ValueError(f"metric '{m.name}' has money_flow: {m.money_flow}, which the true answer does not "
                                 f"support; {known}")
        index: list[int] = []
        for m in objs:
            i = _OBJECTIVE_PROVIDERS.get(m.provider)
            if i is None or i in index:
                why = "an unknown provider" if i is None else "the provider of another objective"
                raise ValueError(f"objective '{m.name}' has {why}, {m.provider}; {known}")
            index.append(i)
        for n, m in enumerate(cons):
            if n or m.provider != _CONSTRAINT_PROVIDER:
                why = "is a second constraint" if n else f"has an unknown provider, {m.provider}"
                raise ValueError(f"constraint '{m.name}' {why}; {known}")
        return cls(
            objective_names=[m.name for m in objs], objective_index=index,
            objective_sign=[1.0 if m.sense == "minimise" else -1.0 for m in objs],
            constraint_names=[m.name for m in cons], constraint_bound=[float(m.bound) for m in cons],
        )

    def objectives(self, out: Outcomes, ref: tuple[float, float]) -> np.ndarray:
        """(m, k) objectives in minimised form, each minus its value in the reference run."""
        raw = np.stack([out.car_km - ref[0], out.mean_util_low - ref[1]], axis=1)
        return raw[:, self.objective_index] * np.array(self.objective_sign)[None, :]

    def constraints(self, out: Outcomes) -> np.ndarray:
        """(m, h): the net spending -B minus its bound."""
        return np.stack([-out.flows["B"] - b for b in self.constraint_bound], axis=1) \
            if self.constraint_bound else np.zeros((len(out.car_km), 0))


# ----- the grids of the knob domains -----

def _axis(d: KnobDomain, points: int, int_step: int) -> list[Any]:
    """The values of one knob: a fixed value alone, real knobs on a regular grid, integers on a step."""
    if d.fixed_value is not None:
        return [d.fixed_value]
    if d.type == "categorical":
        return list(d.choices or [])
    if d.type == "zones":
        ch = list(d.choices or [])
        return [list(s) for r in range(len(ch) + 1) for s in itertools.combinations(ch, r)]
    if d.type == "integer":
        lo, hi = int(d.lower), int(d.upper)
        vals = list(range(lo, hi + 1, int_step))
        return vals + ([hi] if vals[-1] != hi else [])
    if d.type == "real":
        comps = []
        for i in range(d.dimension):
            lo = d.lower[i] if isinstance(d.lower, list) else d.lower
            hi = d.upper[i] if isinstance(d.upper, list) else d.upper
            comps.append([float(x) for x in np.linspace(lo, hi, points)] if hi > lo else [float(lo)])
        if d.dimension == 1:
            return comps[0]
        return [list(t) for t in itertools.product(*comps)]
    raise ValueError(f"knob '{d.knob}' of type '{d.type}' has no grid")


def knob_grid(domains: KnobDomains, owner: str, points: dict[str, int], int_step: int) -> list[dict[str, Any]]:
    """Every combination of the grid values of the free and fixed knobs of the owner (list of knob dicts)."""
    ds = [d for d in domains.for_owner(owner) if d.type != "placement"]       # type: ignore[arg-type]
    axes = [_axis(d, points.get(d.knob, points["default"]), int_step) for d in ds]
    return [{d.knob: v for d, v in zip(ds, combo)} for combo in itertools.product(*axes)]


def _scalar(v: Any) -> float:
    return float(v[0] if isinstance(v, list) else v)


def policy_from_knobs(knobs: dict, domains: KnobDomains, game: Game) -> Policy:
    """The game policy of a municipality strategy; a knob that the strategy lacks takes its fixed value."""
    def get(name: str, default: Any) -> Any:
        if name in knobs:
            return knobs[name]
        d = domains.get(name)
        return d.fixed_value if d is not None and d.fixed_value is not None else default
    inc = get("incentives", [0.0, 0.0])
    return Policy(gamma=_scalar(get("tax_rates", 0.0)), d_pt=float(inc[0]), d_rt=float(inc[1]),
                  zones=tuple(get("service_area", list(game.zone_names))))


def operators_from_knobs(knob_list: list[dict], domains: KnobDomains, game: Game) -> Operators:
    """A batch of operator strategies as arrays."""
    def get(k: dict, name: str, default: Any = None) -> Any:
        if name in k:
            return k[name]
        d = domains.get(name)
        if d is not None and d.fixed_value is not None:
            return d.fixed_value
        if default is None:
            raise KeyError(f"operator strategy lacks the knob '{name}'")
        return default
    fares = [get(k, "fare") for k in knob_list]
    return Operators(
        fleet=np.array([int(get(k, "fleet_size")) for k in knob_list]),
        vtype=[str(get(k, "vehicle_type", game.vehicle_names[0])) for k in knob_list],
        f1=np.array([float(f[0]) for f in fares]), f2=np.array([float(f[1]) for f in fares]),
    )


# ----- the set order and the fronts -----

def _stack(sets: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    starts = np.cumsum([0] + [len(s) for s in sets[:-1]])
    return np.concatenate(sets, axis=0), starts


def set_order_matrix(sets: list[np.ndarray]) -> np.ndarray:
    """M[i, j] = sets[i] below sets[j] (scoping.tex, Target: for all a in i there is b in j with a <= b)."""
    P, st = _stack(sets)                                 # the sets are non-empty
    le = (P[:, None, :] <= P[None, :, :]).all(axis=2)
    any_j = np.logical_or.reduceat(le, st, axis=1)       # point i <= some point of set j
    return np.logical_and.reduceat(any_j, st, axis=0)


def pareto_sets(sets: list[np.ndarray], deltas: np.ndarray | None = None) -> list[int]:
    """Indices of the sets that no other set beats.

    Without `deltas`: A beats B if A is strictly below B (A below B and B not below A), the rule of P_eps.
    With `deltas` (one number > 0 per objective): A beats B if A is below B and, for some i, the largest i-th value
    in A plus delta_i is at most the largest i-th value in B, the rule of P_{eps,delta}. This is a strict partial
    order. No set beats itself, because delta_i > 0. It is transitive, because the set order is transitive and A below
    B gives max A <= max B in every coordinate. P_eps lies in P_{eps,delta}: a set that beats another with the
    tolerances is strictly below it, because B below A would give max B <= max A.
    """
    if not sets:
        return []
    M = set_order_matrix(sets)
    if deltas is None:
        beats = M & ~M.T                                  # beats[i, j]: set i strictly below set j
    else:
        P, st = _stack(sets)
        mx = np.maximum.reduceat(P, st, axis=0)           # (n, k): the largest value of each set per objective
        beats = M & (mx[:, None, :] + deltas <= mx[None, :, :]).any(axis=2)
    np.fill_diagonal(beats, False)
    return [j for j in range(len(sets)) if not beats[:, j].any()]


def best_responses(profit: np.ndarray, eps: float) -> np.ndarray:
    """Boolean mask of BR_eps: profit at least the maximum minus eps (the maximum is over the grid)."""
    top = profit.max()
    return profit >= top - eps - _TOL * max(1.0, abs(top))


def worst_mask(F: np.ndarray) -> np.ndarray:
    """Mask of W_eps among the rows of F: no other row is strictly above (F strictly below the other)."""
    le = (F[:, None, :] <= F[None, :, :]).all(axis=2)
    ne = (F[:, None, :] != F[None, :, :]).any(axis=2)
    return ~(le & ne).any(axis=1)                         # row i is dominated if F_i prec F_j for some j


@dataclass
class PolicyOutcome:
    """The eps-rule at one policy, on a given operator grid."""

    n_br: int
    outcomes: np.ndarray             # O_eps(x_M): (|W|, k)
    feasible: bool                   # x_M in Q_eps
    best_profit: float


def analyse_policy(game: Game, mapping: Mapping, ref: tuple[float, float], policy: Policy, ops: Operators,
                   eps: float) -> PolicyOutcome:
    """BR_eps, W_eps, O_eps and membership of Q_eps of one policy on the operator grid.

    Only the strategies at the policy count (`strategies_at`).
    """
    out = evaluate(game, policy, strategies_at(policy, ops))
    br = best_responses(out.profit, eps)
    F = mapping.objectives(out, ref)[br]
    G = mapping.constraints(out)[br]
    w = worst_mask(F)
    return PolicyOutcome(n_br=int(br.sum()), outcomes=np.unique(F[w] + 0.0, axis=0), feasible=bool((G <= 0).all()),
                         best_profit=float(out.profit.max()))


# ----- the true front on a grid -----

@dataclass
class Truth:
    """The true answer on a grid of the knob domains."""

    inputs: dict                     # game, domains, metric definitions, grid, eps, deltas, sample size
    policies: list[dict]             # knobs, n_br, outcomes, feasible, in_P, in_P_delta
    profit_range: float
    reference: tuple[float, float]
    objective_names: list[str]
    objective_sign: list[float]
    seconds: float = 0.0

    def to_dict(self) -> dict:
        return {"inputs": self.inputs, "objective_names": self.objective_names,
                "objective_sign": self.objective_sign, "reference_run": list(self.reference),
                "profit_range": self.profit_range, "seconds": self.seconds,
                "n_policies": len(self.policies), "n_Q": sum(p["feasible"] for p in self.policies),
                "n_P": sum(p["in_P"] for p in self.policies),
                "n_P_delta": sum(p["in_P_delta"] for p in self.policies), "policies": self.policies}

    def save(self, path: str | Path) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(self.to_dict(), f, sort_keys=False)

    @classmethod
    def load(cls, path: str | Path) -> Truth:
        d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        return cls(inputs=d["inputs"], policies=d["policies"], profit_range=d["profit_range"],
                   reference=tuple(d["reference_run"]), objective_names=d["objective_names"],
                   objective_sign=d["objective_sign"], seconds=d.get("seconds", 0.0))


def compute_truth(game_dict: dict, domains: KnobDomains, defs: MetricDefinitions, eps: float,
                  deltas: list[float], points: dict[str, int] | int = 5, int_step: int = 10,
                  mapping: Mapping | None = None, sample_size: float = 1.0) -> Truth:
    """BR_eps, W_eps, O_eps, Q_eps, P_eps and P_{eps,delta} by enumeration over the grid, at the sample size s."""
    import time
    t0 = time.time()
    game = Game.from_dict(game_dict, sample_size)
    mapping = mapping or Mapping.from_definitions(defs)
    pts = {"default": points} if isinstance(points, int) else {"default": 5, **points}
    ref = reference_values(game)
    m_knobs = knob_grid(domains, "municipality", pts, int_step)
    o_knobs = knob_grid(domains, "operator", pts, int_step)
    ops = operators_from_knobs(o_knobs, domains, game)
    rows, lo, hi = [], math.inf, -math.inf
    for knobs in m_knobs:
        pol = policy_from_knobs(knobs, domains, game)
        out = evaluate(game, pol, strategies_at(pol, ops))
        lo, hi = min(lo, float(out.profit.min())), max(hi, float(out.profit.max()))
        a = analyse_policy(game, mapping, ref, pol, ops, eps)
        rows.append({"knobs": knobs, "n_br": a.n_br, "outcomes": a.outcomes.tolist(), "feasible": a.feasible,
                     "in_P": False, "in_P_delta": False})
    q = [i for i, r in enumerate(rows) if r["feasible"]]
    sets = [np.array(rows[i]["outcomes"]) for i in q]
    for j in pareto_sets(sets):
        rows[q[j]]["in_P"] = True
    if len(deltas) != len(mapping.objective_index):
        raise ValueError(f"delta has {len(deltas)} entries, the objectives are {len(mapping.objective_index)}")
    for j in pareto_sets(sets, np.asarray(deltas, dtype=float)):
        rows[q[j]]["in_P_delta"] = True
    inputs = {"game": game_dict, "domains": domains.model_dump(mode="json"),
              "metric_definitions": defs.model_dump(mode="json"), "epsilon": eps, "deltas": list(deltas),
              "sample_size": float(sample_size), "constraint_bound": list(mapping.constraint_bound),
              "grid": {"points": pts, "int_step": int_step, "n_municipality": len(m_knobs),
                       "n_operator": len(o_knobs)}}
    return Truth(inputs=inputs, policies=rows, profit_range=hi - lo, reference=ref,
                 objective_names=mapping.objective_names, objective_sign=mapping.objective_sign,
                 seconds=time.time() - t0)


def operator_grid_from_truth(truth: Truth) -> tuple[Operators, list[dict]]:
    """The operator grid that the truth was computed on."""
    domains = KnobDomains.model_validate(truth.inputs["domains"])
    g = truth.inputs["grid"]
    game = Game.from_dict(truth.inputs["game"])
    o_knobs = knob_grid(domains, "operator", g["points"], g["int_step"])
    return operators_from_knobs(o_knobs, domains, game), o_knobs


# ----- command line -----

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m zrt.game.truth",
                                 description="The true front of the test game on a grid of the knob domains.")
    ap.add_argument("game_file")
    ap.add_argument("knob_domains")
    ap.add_argument("metric_definitions")
    ap.add_argument("--eps", type=float, required=True)
    ap.add_argument("--delta", required=True, help="comma-separated, one per objective, each > 0")
    ap.add_argument("--points", type=int, default=5, help="points per real knob component (default 5)")
    ap.add_argument("--point", action="append", default=[], metavar="KNOB=N", help="points for one real knob")
    ap.add_argument("--int-step", type=int, default=10, help="step of the integer knobs (default 10)")
    ap.add_argument("--sample-size", type=float, default=1.0,
                    help="run_settings.sample_size of the experiment that the truth is compared with (default 1)")
    ap.add_argument("--out", default="truth.yaml")
    a = ap.parse_args(argv)
    from zrt.data import load_yaml
    game = yaml.safe_load(Path(a.game_file).read_text(encoding="utf-8"))
    domains = load_yaml(a.knob_domains, KnobDomains)
    defs = load_yaml(a.metric_definitions, MetricDefinitions)
    pts: dict[str, int] = {"default": a.points}
    pts.update({k: int(v) for k, v in (s.split("=") for s in a.point)})
    truth = compute_truth(game, domains, defs, a.eps, [float(x) for x in a.delta.split(",")], pts, a.int_step,
                          sample_size=a.sample_size)
    truth.save(a.out)
    d = truth.to_dict()
    print(f"policies {d['n_policies']}, Q {d['n_Q']}, P {d['n_P']}, P_delta {d['n_P_delta']}, "
          f"sample size {a.sample_size:g}, "
          f"{truth.seconds:.1f} s; written to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
