"""The search on a toy problem: 2 municipality knobs, 2 operator knobs, analytic profit and objectives.

Illustrative values only: nothing here belongs to the model of the study.
"""
from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import yaml

torch = pytest.importorskip("torch")   # the search needs PyTorch and BoTorch: without them these tests are skipped
pytest.importorskip("botorch")

from botorch.posteriors.gpytorch import GPyTorchPosterior
from gpytorch.distributions import MultivariateNormal
from gpytorch.settings import cholesky_jitter
from linear_operator.operators import DiagLinearOperator

from zrt.data import (Evaluation, KnobDomain, KnobDomains, MetricDefinitions, Profile, SearchResult, SearchSettings,
                      Strategy, load_yaml)
from zrt.game import truth as tr
from zrt.reproducibility import run_seed
from zrt.search import (Municipality, Operator, SearchDriver, StrategySpace)
from zrt.search.models import fit_gp
from zrt.search.players import _joint_draws

DTYPE = torch.float64
TOY_RESTARTS, TOY_RAW = 2, 32


# ----- the toy problem -----

def toy_domains() -> KnobDomains:
    return KnobDomains(experiment="toy", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="subsidy_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="fare", type="real", lower=0.0, upper=10.0, form="per_km"),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10),
    ])


def toy_values(profile: Profile) -> tuple[float, float, float, float]:
    """(t, s, u0, u1): the knobs, the operator's ones scaled to [0, 1]."""
    m, o = profile.municipality.knobs, profile.operator.knobs
    return float(m["tax_rates"]), float(m["subsidy_rates"]), float(o["fare"]) / 10.0, float(o["fleet_size"]) / 10.0


def argmax_o(t: float, s: float) -> tuple[float, float]:
    return 0.3 + 0.4 * t, 0.5 + 0.2 * s


def toy_eval(t: float, s: float, u0: float, u1: float) -> tuple[float, list[float], list[float]]:
    a, b = argmax_o(t, s)
    profit = 1.0 - (u0 - a) ** 2 - (u1 - b) ** 2
    f1 = (t - 0.2) ** 2 + (s - 0.3) ** 2 + 0.05 * u0
    f2 = (t - 0.7) ** 2 + (s - 0.6) ** 2 + 0.05 * (1.0 - u1)
    return profit, [f1, f2], [t - 0.95]


def toy_simulator() -> tuple[list[Profile], object]:
    log: list[Profile] = []

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        out = []
        for p in profiles:
            profit, f, g = toy_eval(*toy_values(p))
            out.append(Evaluation(run_id=f"toy-r{len(log):04d}", profile=p, status="completed",
                                  objectives=f, constraints=g, profit=profit))
            log.append(p)
        return out

    return log, simulate


def training_data(n: int, seed: int = 0):
    """n Sobol points of (x_M, x_O) with the true profit and outcomes."""
    dom = toy_domains()
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    Xm, Xo = sm.sample(n, seed), so.sample(n, seed + 1)
    profit, F, G = [], [], []
    for xm, xo in zip(Xm, Xo):
        p, f, g = toy_eval(*toy_values(Profile(municipality=sm.decode(xm), operator=so.decode(xo))))
        profit.append(p)
        F.append(f)
        G.append(g)
    t = lambda v: torch.tensor(v, dtype=DTYPE)  # noqa: E731
    return sm, so, Xm, Xo, t(profit), t(F), t(G)


def make_operator(sm, so, Xm, Xo, profit, epsilon=0.005) -> Operator:
    op = Operator(sm, so, epsilon, n_candidates=256, seed=3, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW)
    op.update(Xm, Xo, profit)
    return op


def profile_at(sm, so, xm, xo) -> Profile:
    return Profile(municipality=sm.decode(torch.tensor(xm, dtype=DTYPE)),
                   operator=so.decode(torch.tensor(xo, dtype=DTYPE)))


def true_profit(p: Profile) -> float:
    return toy_eval(*toy_values(p))[0]


# ----- space -----

def test_space_real_integer_roundtrip():
    dom = toy_domains()
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    assert (sm.dim, so.dim) == (2, 2)
    s = Strategy(knobs={"fare": 2.5, "fleet_size": 7}, forms={"fare": "per_km"})
    x = so.encode(s)
    assert torch.allclose(x, torch.tensor([0.25, 0.7], dtype=DTYPE))
    assert so.decode(x) == s
    assert so.decode(torch.tensor([2.0, -1.0], dtype=DTYPE)).knobs == {"fare": 10.0, "fleet_size": 0}
    assert dom.check_strategy("operator", so.decode(so.sample(1, 0)[0])) == []
    pts = sm.sample(5, seed=1)
    assert pts.shape == (5, 2) and pts.dtype == DTYPE and bool((pts >= 0).all() and (pts <= 1).all())


def test_space_categorical_zones_vector_fixed():
    domains = KnobDomains(experiment="x", knobs=[
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small", "large", "van"]),
        KnobDomain(knob="fare", type="real", dimension=2, lower=[0.0, 1.0], upper=[2.0, 5.0], form="f"),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10, fixed_value=4),
        KnobDomain(knob="start_points", type="placement", fixed_value={"rule": "uniform"}),
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="service_area", type="zones", choices=["z1", "z2", "z3", "z4"]),
    ])
    so = StrategySpace(domains.for_owner("operator"))
    assert so.dim == 1 + 2    # categorical (1) + vector fare (2); the fixed knobs have no coordinate
    s = Strategy(knobs={"vehicle_type": "van", "fare": [1.0, 4.0], "fleet_size": 4,
                        "start_points": {"rule": "uniform"}}, forms={"fare": "f"})
    x = so.encode(s)
    assert x.tolist() == [1.0, 0.5, 0.75]
    assert so.cat_dims() == {0: [0.0, 0.5, 1.0]} and so.discrete_dims() == {}
    assert so.decode(torch.tensor([0.4, 0.5, 0.75], dtype=DTYPE)).knobs["vehicle_type"] == "large"
    assert so.decode(x) == s
    assert domains.check_strategy("operator", so.decode(so.sample(1, 4)[0])) == []
    sm = StrategySpace(domains.for_owner("municipality"))
    assert sm.dim == 1 + 4
    z = Strategy(knobs={"tax_rates": 0.5, "service_area": ["z2", "z4"]})
    xz = sm.encode(z)
    assert xz.tolist() == [0.5, 0.0, 1.0, 0.0, 1.0]
    assert sm.decode(xz) == z
    assert sm.discrete_dims() == {i: [0.0, 1.0] for i in range(1, 5)}
    assert sm.snap(torch.tensor([0.5, 0.4, 0.6, 0.5, 0.0], dtype=DTYPE)).tolist() == [0.5, 0.0, 1.0, 1.0, 0.0]
    assert sm.decode(torch.tensor([0.5, 0.4, 0.6, 0.5, 0.0], dtype=DTYPE)).knobs["service_area"] == ["z2", "z3"]
    assert domains.check_strategy("municipality", sm.decode(sm.sample(1, 2)[0])) == []


def test_space_free_placement_is_refused():
    d = KnobDomain(knob="start_points", type="placement")
    with pytest.raises(NotImplementedError, match="start_points"):
        StrategySpace([d])


# ----- the players -----

@pytest.fixture(scope="module")
def trained():
    sm, so, Xm, Xo, profit, F, G = training_data(60)
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, 2, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW)
    mun.update(Xm, Xo, F, G)
    return sm, so, op, mun


def test_best_responses_near_argmax(trained):
    sm, so, op, _ = trained
    t, s = 0.5, 0.5
    xm = torch.tensor([t, s], dtype=DTYPE)
    br, mu, std = op.best_responses(xm)
    assert br.shape[1] == 2 and len(br) == len(mu) == len(std) >= 1
    a, b = argmax_o(t, s)
    best = br[int(torch.argmax(mu))]
    assert abs(float(best[0]) - a) < 0.1 and abs(float(best[1]) - b) < 0.1
    # every response within epsilon of the best mean
    assert float(mu.max() - mu.min()) <= op.epsilon + 1e-12


def test_operator_propose_shape_and_bounds(trained):
    sm, so, op, _ = trained
    cand = op.propose(torch.tensor([0.5, 0.5], dtype=DTYPE), 2)
    assert cand.shape == (2, 2) and bool((cand >= 0).all() and (cand <= 1).all())


def test_operator_improve_good_and_bad_direction(trained):
    sm, so, op, _ = trained
    xm = [0.5, 0.5]      # argmax at (0.5, 0.6)
    start = profile_at(sm, so, xm, [0.1, 0.1])
    better = op.improve(start, torch.tensor([0.4, 0.5], dtype=DTYPE))
    assert better is not None
    assert true_profit(Profile(municipality=start.municipality, operator=better)) > true_profit(start) + 0.1
    # a direction that leaves the optimum from the corner region: no improvement (the point is clamped)
    far = profile_at(sm, so, xm, [0.9, 0.9])
    assert op.improve(far, torch.tensor([1.0, 1.0], dtype=DTYPE)) is None


def test_operator_requires_update():
    dom = toy_domains()
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    op = Operator(sm, so, 0.01)
    with pytest.raises(RuntimeError):
        op.best_responses(torch.zeros(2, dtype=DTYPE))


def test_municipality_worst_outcomes_and_nadir(trained):
    sm, so, op, mun = trained
    xm = torch.tensor([0.5, 0.5], dtype=DTYPE)
    out, std, feasible = mun.worst_outcomes(xm)
    assert out.shape[1] == 2 and std.shape == out.shape and feasible
    assert mun.nadir(xm).shape == (2,)
    a, b = argmax_o(0.5, 0.5)
    f_true = toy_eval(0.5, 0.5, a, b)[1]
    assert abs(float(out[:, 0].max()) - f_true[0]) < 0.1 and abs(float(out[:, 1].max()) - f_true[1]) < 0.1
    # a policy above the bound of the toy constraint is infeasible
    assert not mun.worst_outcomes(torch.tensor([1.0, 0.5], dtype=DTYPE))[2]


def test_municipality_propose(trained):
    sm, so, op, mun = trained
    seen = sm.sample(6, seed=5)
    pol = mun.propose(2, seen)
    assert pol.shape == (2, 2) and bool((pol >= 0).all() and (pol <= 1).all())


def test_municipality_improve_good_and_bad_direction(trained):
    sm, so, op, mun = trained
    # start far from the Pareto segment; the direction points to its middle
    start = profile_at(sm, so, [0.9, 0.0], [0.5, 0.5])
    better = mun.improve(start, torch.tensor([-0.45, 0.45], dtype=DTYPE))
    assert better is not None
    t0, s0 = 0.9, 0.0
    t1, s1 = float(better.knobs["tax_rates"]), float(better.knobs["subsidy_rates"])
    f0 = toy_eval(t0, s0, *argmax_o(t0, s0))[1]
    f1 = toy_eval(t1, s1, *argmax_o(t1, s1))[1]
    assert sum(f1) < sum(f0)
    # from a Pareto-optimal policy, a move that makes objective 1 worse gives no improvement
    mid = profile_at(sm, so, [0.45, 0.45], [0.5, 0.5])
    assert mun.improve(mid, torch.tensor([1.0, 0.0], dtype=DTYPE)) is None


# ----- the driver -----

def test_driver_run_returns_valid_result():
    domains = toy_domains()
    settings = SearchSettings(epsilon=0.02, budget_runs=24, initial_policies=3, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=1)
    log, simulate = toy_simulator()
    driver = SearchDriver(domains, settings, simulate, ["F1", "F2"], ["G1"], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)
    result = driver.run()
    assert isinstance(result, SearchResult)
    assert SearchResult.model_validate(result.model_dump(mode="json")) == result
    assert len(result.evaluations) == len(log) <= 24
    assert len(log) == 24                      # the last batch is cut, the budget is used exactly
    for p in log:
        assert domains.check_strategy("municipality", p.municipality) == []
        assert domains.check_strategy("operator", p.operator) == []
    assert result.objective_names == ["F1", "F2"] and result.constraint_names == ["G1"]
    assert result.policies and result.front
    assert all(0 <= i < len(result.policies) for i in result.front)
    assert all(result.policies[i].feasible for i in result.front)
    for pe in result.policies:
        assert pe.best_responses and pe.worst_responses
        assert len(pe.worst_outcomes) == len(pe.worst_responses) == len(pe.outcome_std)
        assert all(len(o) == 2 for o in pe.worst_outcomes)
    assert result.method["acquisition_policies"] == "qLogNEHVI"


def test_driver_budget_smaller_than_initial_design():
    domains = toy_domains()
    settings = SearchSettings(epsilon=0.02, budget_runs=4, initial_policies=3, initial_responses=2, seed=0)
    log, simulate = toy_simulator()
    result = SearchDriver(domains, settings, simulate, ["F1", "F2"], ["G1"], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW).run()
    assert len(log) == 4 and len(result.evaluations) == 4


# ----- resume, constraints, note -----

def _driver(simulate, budget=24, **kw):
    settings = SearchSettings(epsilon=0.02, budget_runs=budget, initial_policies=3, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=1)
    return SearchDriver(toy_domains(), settings, simulate, ["F1", "F2"], ["G1"], "toy",
                        num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128, **kw)


def test_driver_resume_with_prior_evaluations():
    log, simulate = toy_simulator()
    first = _driver(simulate, budget=6).run()                  # the initial design: 3 policies x 2 responses
    assert len(first.evaluations) == 6 and len(log) == 6
    log2, simulate2 = toy_simulator()
    result = _driver(simulate2, budget=9).run(prior=first.evaluations)
    assert len(log2) == 3                                      # the 6 prior runs count in the budget
    assert len(result.evaluations) == 9
    assert result.evaluations[:6] == first.evaluations         # prior evaluations come first, unchanged
    assert result.policies and result.front
    # the initial design is covered by the prior runs: none of its points is simulated again
    assert not any(p in log for p in log2)


def test_driver_resume_budget_already_used():
    log, simulate = toy_simulator()
    first = _driver(simulate, budget=6).run()
    log2, simulate2 = toy_simulator()
    result = _driver(simulate2, budget=6).run(prior=first.evaluations)
    assert log2 == [] and len(result.evaluations) == 6


def test_result_note_when_no_model_can_be_fitted():
    def failing(profiles):
        return [Evaluation(run_id=f"x{i}", profile=p, status="failed") for i, p in enumerate(profiles)]

    result = _driver(failing, budget=6).run()
    assert result.policies == []
    assert "no model could be fitted" in result.method["note"] and "0 runs completed" in result.method["note"]
    ok = _driver(toy_simulator()[1], budget=8).run()
    assert ok.policies and "note" not in ok.method


def test_municipality_propose_avoids_infeasible_region():
    """The toy constraint t <= 0.95 is replaced by t <= 0.4: proposals must stay near t <= 0.4."""
    sm, so, Xm, Xo, profit, F, _ = training_data(40)
    G = (Xm[:, 0] - 0.4).reshape(-1, 1)                        # G = t - 0.4, feasible when <= 0
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, 2, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=7)
    mun.update(Xm, Xo, F, G)
    seen = sm.sample(6, seed=11)
    prop = mun.propose(2, seen)
    assert prop.shape == (2, 2)
    assert float(prop[:, 0].max()) < 0.55, prop
    # without a constraint nothing changes in the call
    mun0 = Municipality(sm, so, op, 2, 0, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=7)
    mun0.update(Xm, Xo, F, None)
    assert mun0.propose(1, seen).shape == (1, 2)
    assert mun.rule == "hypervolume" and mun0.rule == "hypervolume"


# ----- mixed designs -----

def mixed_domains() -> KnobDomains:
    return KnobDomains(experiment="mixed", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="service_area", type="zones", choices=["z1", "z2", "z3"]),
        KnobDomain(knob="fare", type="real", lower=0.0, upper=10.0, form="per_km"),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10),
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small", "large", "van"]),
    ])


def test_proposals_are_valid_designs():
    dom = mixed_domains()
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    assert (sm.dim, so.dim) == (4, 3)
    Xm, Xo = sm.sample(30, 0), so.sample(30, 1)
    profit = 1.0 - (Xo[:, 0] - 0.4) ** 2 - (Xo[:, 1] - 0.5) ** 2 - 0.1 * Xo[:, 2] + 0.3 * Xm[:, 0]
    F = torch.stack([Xm[:, 0] + Xm[:, 1], 1.0 - Xm[:, 0] + Xm[:, 2] + Xm[:, 3]], dim=1)
    G = (Xm[:, 1] + Xm[:, 2] + Xm[:, 3] - 2.5).reshape(-1, 1)
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, 2, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW)
    mun.update(Xm, Xo, F, G)
    resp = op.propose(Xm[0], 3)
    assert resp.shape == (3, 3) and torch.equal(so.snap(resp), resp)
    pol = mun.propose(2, Xm[:6])
    assert pol.shape == (2, 4) and torch.equal(sm.snap(pol), pol)
    for x in resp:
        assert torch.allclose(so.encode(so.decode(x)), x, atol=1e-12)
        assert dom.check_strategy("operator", so.decode(x)) == []
    for x in pol:
        assert torch.allclose(sm.encode(sm.decode(x)), x, atol=1e-12)
        assert dom.check_strategy("municipality", sm.decode(x)) == []
    # the candidates of the best responses are valid designs, each once
    cand = op._candidates()
    assert torch.equal(so.snap(cand), cand) and len(torch.unique(cand, dim=0)) == len(cand)


# ----- no repeated design -----

def test_driver_never_repeats_a_design():
    """10 designs exist (3 zone sets x 3 fleet sizes, and no zone with the fleet 0): a budget of 10 visits each."""
    domains = KnobDomains(experiment="tiny", knobs=[
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=2),
        KnobDomain(knob="service_area", type="zones", choices=["z1", "z2"]),
    ])
    log: list[Profile] = []

    def simulate(profiles):
        out = []
        for p in profiles:
            u = p.operator.knobs["fleet_size"] / 2.0
            zones = len(p.municipality.knobs["service_area"])
            out.append(Evaluation(run_id=f"t{len(log):03d}", profile=p, status="completed",
                                  objectives=[zones + 0.1 * u, 2 - zones + 0.1 * (1 - u)], constraints=[],
                                  profit=1.0 - (u - 0.5 * zones / 2) ** 2))
            log.append(p)
        return out

    settings = SearchSettings(epsilon=0.05, budget_runs=10, initial_policies=2, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=2)
    result = SearchDriver(domains, settings, simulate, ["F1", "F2"], [], "tiny",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=64).run()
    keys = [SearchDriver._key(p) for p in log]
    assert len(keys) == len(set(keys))                 # no design twice
    assert len(log) == 10 and len(result.evaluations) == 10   # all of them
    # a design space smaller than the budget: the run stops when it is used up
    log.clear()
    settings = settings.model_copy(update={"budget_runs": 20})
    SearchDriver(domains, settings, simulate, ["F1", "F2"], [], "tiny",
                 num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=64).run()
    keys = [SearchDriver._key(p) for p in log]
    assert len(keys) == len(set(keys)) == 10


def test_driver_replaces_repeated_proposals():
    log, simulate = toy_simulator()
    driver = _driver(simulate, budget=12)
    driver.run()
    evaluated = {SearchDriver._key(e.profile) for e in driver.evaluations}
    # a proposer that returns only evaluated profiles and a repeated one
    old = driver.evaluations[0].profile
    xm, xo = driver.space_m.encode(old.municipality), driver.space_o.encode(old.operator)
    driver.operator.propose = lambda x_m, q: xo.reshape(1, -1).expand(q, -1)       # type: ignore[method-assign]
    driver.municipality.propose = lambda q, seen: xm.reshape(1, -1).expand(q, -1)  # type: ignore[method-assign]
    new = driver._next_profiles(4)
    keys = [SearchDriver._key(p) for p in new]
    assert len(new) == 4 and len(set(keys)) == 4 and not (set(keys) & evaluated)


# ----- before the first feasible policy -----

def test_municipality_minimises_violation_before_a_feasible_policy():
    sm, so, Xm, Xo, profit, F, _ = training_data(40)
    Xm = 0.5 + 0.5 * Xm                                         # every policy seen has t >= 0.5
    G = (Xm[:, 0] - 0.4).reshape(-1, 1)                         # feasible when t <= 0.4: no point is
    op = make_operator(sm, so, Xm, Xo, profit)
    # the level 0.8: at t = 0.3, the constraint holds in 94 % of the draws
    mun = Municipality(sm, so, op, 2, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=7,
                       feasibility_level=0.8)
    mun.update(Xm, Xo, F, G)
    seen = Xm[:8]
    assert not any(mun.analyse(x).feasible for x in seen)
    prop = mun.propose(2, seen)
    assert mun.rule == "violation"
    assert prop.shape == (2, 2) and torch.equal(sm.snap(prop), prop)
    assert float(prop[:, 0].min()) < float(seen[:, 0].min())      # below every t seen: nearer to the bound
    # once a policy is estimated feasible, the rule is the hypervolume
    mun.propose(1, torch.cat([seen, torch.tensor([[0.3, 0.5]], dtype=DTYPE)]))
    assert mun.rule == "hypervolume"


# ----- approximate hypervolume -----

def test_hypervolume_alpha_rule():
    sm, so, Xm, Xo, profit, F, G = training_data(20)
    op = make_operator(sm, so, Xm, Xo, profit)

    def alpha(k, **kw):
        return Municipality(sm, so, op, k, 0, **kw).alpha()

    assert alpha(2) == alpha(3) == 0.0                           # exact below 4 objectives
    assert alpha(4) == alpha(5) == 1e-3 and alpha(6) == 1e-2     # BoTorch's value, at least 1e-3
    assert alpha(4, hv_alpha=0.05) == 0.05 and alpha(3, hv_alpha=0.05) == 0.0
    assert alpha(3, hv_approx_min_objectives=3) == 1e-3 and alpha(5, hv_approx_min_objectives=6) == 0.0
    s = SearchSettings(epsilon=0.1, budget_runs=5)
    assert (s.hv_approx_min_objectives, s.hv_alpha, s.reserve) == (4, None, 0)


def test_municipality_propose_with_four_objectives():
    sm, so, Xm, Xo, profit, F, _ = training_data(30)
    F4 = torch.cat([F, 1.0 - F], dim=1)
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, 4, 0, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=3)
    mun.update(Xm, Xo, F4, None)
    pol = mun.propose(1, Xm[:6])
    assert mun.alpha() == 1e-3 and pol.shape == (1, 2)


# ----- uncertainty of BR_eps -----

def test_best_response_probabilities(trained):
    sm, so, op, mun = trained
    xm = torch.tensor([0.5, 0.5], dtype=DTYPE)
    br, mu, _ = op.best_responses(xm)
    prob = op.best_response_probabilities(xm)
    assert prob.shape == (len(br),) and bool((prob >= 0).all() and (prob <= 1).all())
    assert float(prob[int(torch.argmax(mu))]) > 0.0
    assert mun.analyse(xm).br_prob is None
    a = mun.analyse(xm, uncertainty=True)
    assert a.br_prob is not None and len(a.br_prob) == len(a.best)
    # a huge epsilon: every candidate is an eps-best response in every draw
    wide = make_operator(sm, so, *training_data(30)[2:5], epsilon=100.0)
    assert bool((wide.best_response_probabilities(xm) == 1.0).all())


def test_result_gives_probabilities_and_old_results_load():
    result = _driver(toy_simulator()[1], budget=10).run()
    for pe in result.policies:
        assert len(pe.best_response_probability) == len(pe.best_responses)
        assert all(0.0 <= p <= 1.0 for p in pe.best_response_probability)
    dump = result.model_dump(mode="json")
    for pe in dump["policies"]:
        del pe["best_response_probability"]
    for e in dump["evaluations"]:
        del e["profile"]["seed"]
    old = SearchResult.model_validate(dump)
    assert all(pe.best_response_probability == [] for pe in old.policies)
    assert all(e.profile.seed is None for e in old.evaluations)


# ----- reserve of runs -----

def test_reserve_repeats_the_worst_responses_of_the_front():
    log, simulate = toy_simulator()
    settings = SearchSettings(epsilon=0.02, budget_runs=14, initial_policies=3, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=1, reserve=4)
    result = SearchDriver(toy_domains(), settings, simulate, ["F1", "F2"], ["G1"], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128).run()
    assert len(log) == len(result.evaluations) == 14           # the budget is respected, reserve included
    assert all(p.seed is None for p in log[:10])
    tail = log[10:]
    seeds = [p.seed for p in tail]
    assert seeds == [run_seed(1, f"reserve{n}") for n in (1, 2, 3, 4)]
    policies = [p.municipality for p in log[:10]]
    assert all(p.municipality in policies for p in tail)       # policies already evaluated
    assert result.method["reserve_runs"] == 4


def test_reserve_larger_than_budget_and_no_reserve():
    log, simulate = toy_simulator()
    settings = SearchSettings(epsilon=0.02, budget_runs=3, initial_policies=3, initial_responses=2, seed=1, reserve=5)
    SearchDriver(toy_domains(), settings, simulate, ["F1", "F2"], ["G1"], "toy",
                 num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW).run()
    assert len(log) == 3
    log, simulate = toy_simulator()
    _driver(simulate, budget=8).run()
    assert len(log) == 8 and all(p.seed is None for p in log)


# ----- the tolerances delta -----

def test_driver_front_with_delta_and_old_settings():
    base = dict(epsilon=0.02, budget_runs=10, initial_policies=3, initial_responses=2,
                batch_policies=2, batch_responses=2, seed=1)
    plain = SearchDriver(toy_domains(), SearchSettings(**base), toy_simulator()[1], ["F1", "F2"], ["G1"], "toy",
                         num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128).run()
    assert plain.delta is None                                  # no delta: the front P_eps, as before
    driver = SearchDriver(toy_domains(), SearchSettings(**base, delta=[0.05, 0.05]), toy_simulator()[1],
                          ["F1", "F2"], ["G1"], "toy", num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW,
                          n_candidates=128)
    result = driver.run()
    assert result.delta == [0.05, 0.05]
    assert SearchResult.model_validate(result.model_dump(mode="json")) == result
    # the front of the result is the one of the delta relation, and contains the front without delta
    from zrt.search import front_indices, front_indices_delta
    ok = [i for i, p in enumerate(result.policies) if p.feasible]
    sets = [result.policies[i].worst_outcomes for i in ok]
    assert result.front == [ok[j] for j in front_indices_delta(sets, [0.05, 0.05])]
    assert {ok[j] for j in front_indices(sets)} <= set(result.front)
    old = result.model_dump(mode="json")
    del old["delta"]
    assert SearchResult.model_validate(old).delta is None


def test_delta_is_checked():
    with pytest.raises(ValueError):
        SearchSettings(epsilon=0.1, budget_runs=5, delta=[0.1, 0.0])
    with pytest.raises(ValueError):
        SearchSettings(epsilon=0.1, budget_runs=5, delta=[])
    s = SearchSettings(epsilon=0.1, budget_runs=5, delta=[0.1])
    with pytest.raises(ValueError, match="delta has 1 entries"):
        SearchDriver(toy_domains(), s, toy_simulator()[1], ["F1", "F2"], [], "toy")


# ----- the first design runs once, whatever its runs gave -----

def _failing_simulator(fail_runs: set[int], batches: list[list[Profile]]):
    """A toy simulator: the runs with these numbers (from 0) fail; the sizes and profiles of the batches are kept."""
    count = [0]

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        batches.append(list(profiles))
        out = []
        for p in profiles:
            n, count[0] = count[0], count[0] + 1
            if n in fail_runs:
                out.append(Evaluation(run_id=f"toy-r{n:04d}", profile=p, status="failed"))
            else:
                profit, f, g = toy_eval(*toy_values(p))
                out.append(Evaluation(run_id=f"toy-r{n:04d}", profile=p, status="completed", objectives=f,
                                      constraints=g, profit=profit))
        return out

    return simulate


def test_failed_runs_of_the_first_design_are_not_run_again():
    batches: list[list[Profile]] = []
    result = _driver(_failing_simulator({1, 4}, batches), budget=14).run()
    assert [len(b) for b in batches] == [6, 4, 4]               # the design once, then regular batches
    assert len(result.evaluations) == 14
    keys = [SearchDriver._key(p) for b in batches for p in b]
    assert len(set(keys)) == 14                                 # no point twice
    assert result.policies


def test_all_runs_of_the_first_design_fail():
    batches: list[list[Profile]] = []
    result = _driver(_failing_simulator(set(range(6)), batches), budget=14).run()
    assert [len(b) for b in batches] == [6, 4, 4]               # no model after the design: space-filling batches
    assert len(result.evaluations) == 14 and [e.status for e in result.evaluations[:6]] == ["failed"] * 6
    assert len({SearchDriver._key(e.profile) for e in result.evaluations}) == 14


def test_a_prior_with_part_of_the_design_gets_the_remaining_points_only():
    batches: list[list[Profile]] = []
    _driver(_failing_simulator(set(), batches), budget=6).run()
    design = batches[0]
    prior = [Evaluation(run_id=f"toy-r{i:04d}", profile=p, status="completed", objectives=toy_eval(*toy_values(p))[1],
                        constraints=toy_eval(*toy_values(p))[2], profit=true_profit(p)) for i, p in enumerate(design[:4])]
    rest: list[list[Profile]] = []
    _driver(_failing_simulator(set(), rest), budget=6).run(prior=prior)
    assert rest == [design[4:]]                                 # the two missing points, and nothing else


# ----- a stop and a resume equal one uninterrupted search -----

def _recording_simulator(store: list[Evaluation], stop_at_call: int | None = None, offset: int = 0):
    """A toy simulator that records every evaluation in `store` and raises KeyboardInterrupt after a batch.

    The stop comes on call number `stop_at_call` (from 1), after the whole batch is recorded, as a crash between
    two batches would come. The run ids count from `offset`, the number of runs made before.
    """
    calls = [0]

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        calls[0] += 1
        out = []
        for p in profiles:
            profit, f, g = toy_eval(*toy_values(p))
            out.append(Evaluation(run_id=f"toy-r{offset + len(store) + len(out):04d}", profile=p, status="completed",
                                  objectives=f, constraints=g, profit=profit))
        store.extend(out)
        if calls[0] == stop_at_call:
            raise KeyboardInterrupt
        return out

    return simulate


def _resume_driver(simulate, budget: int, reserve: int):
    settings = SearchSettings(epsilon=0.02, budget_runs=budget, initial_policies=3, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=1, reserve=reserve)
    return SearchDriver(toy_domains(), settings, simulate, ["F1", "F2"], ["G1"], "toy",
                        num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)


@pytest.mark.parametrize("stop_call", [1, 2, 3])
def test_stop_and_resume_equal_one_search(stop_call):
    """Budget 14, reserve 4: the batches are the design (6), one of 4 and the reserve (4); stop after each."""
    whole: list[Evaluation] = []
    expected = _resume_driver(_recording_simulator(whole), 14, 4).run()
    assert len(whole) == 14
    first: list[Evaluation] = []
    with pytest.raises(KeyboardInterrupt):
        _resume_driver(_recording_simulator(first, stop_call), 14, 4).run()
    assert len(first) == [6, 10, 14][stop_call - 1]
    second: list[Evaluation] = []
    resumed = _resume_driver(_recording_simulator(second, offset=len(first)), 14, 4).run(prior=list(first))
    assert len(first) + len(second) == 14
    assert resumed.evaluations == expected.evaluations
    assert [(e.profile, e.objectives, e.profit) for e in resumed.evaluations] == \
        [(e.profile, e.objectives, e.profit) for e in expected.evaluations]
    assert resumed.policies == expected.policies and resumed.front == expected.front
    assert resumed.method == expected.method


def test_stop_and_resume_twice_equal_one_search():
    whole: list[Evaluation] = []
    expected = _resume_driver(_recording_simulator(whole), 14, 4).run()
    store: list[Evaluation] = []
    for stop in (1, 1, None):
        prior = list(store)
        sim = _recording_simulator(store, stop)                    # one store: the run ids go on from its length
        driver = _resume_driver(sim, 14, 4)
        if stop is None:
            result = driver.run(prior=prior)
        else:
            with pytest.raises(KeyboardInterrupt):
                driver.run(prior=prior)
    assert result.evaluations == expected.evaluations and result.policies == expected.policies
    assert result.front == expected.front


# ----- runs with values that are not finite -----

@pytest.mark.parametrize("field, value", [("objectives", math.inf), ("constraints", -math.inf), ("profit", math.nan)])
def test_a_run_with_a_value_that_is_not_finite_is_left_out_of_the_models(field, value, caplog):
    batches: list[list[Profile]] = []
    good = _failing_simulator(set(), batches)

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        out = good(profiles)
        for i, e in enumerate(out):
            if e.run_id == "toy-r0001":
                bad = value if field == "profit" else [value] * len(getattr(e, field))
                out[i] = e.model_copy(update={field: bad})
        return out

    driver = _driver(simulate, budget=14)
    with caplog.at_level("WARNING"):
        result = driver.run()
    messages = [r.getMessage() for r in caplog.records]
    assert not any("failed" in m for m in messages), messages          # no fit and no proposal failed
    assert sum("toy-r0001" in m for m in messages) == 1, messages      # one warning, not one per round
    assert result.policies and result.front and "note" not in result.method
    assert len(result.evaluations) == 14
    assert "toy-r0001" not in [e.run_id for e in driver._completed()]


# ----- the target: the worst outcome over BR_eps, and every eps-best response feasible -----

# Three fleet sizes 0, 1, 2 with the profits below: with eps = 0.2, BR_eps is {0, 1} at every policy.
TWO_EPS = 0.2
TWO_PROFIT = {0: 1.0, 1: 0.95, 2: 0.0}


def two_response_domains() -> KnobDomains:
    return KnobDomains(experiment="two", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=2),
    ])


def two_response_evaluations(table: dict[float, dict[int, tuple[float, float]]]) -> list[Evaluation]:
    """Five equal runs of every point of `table`: tax rate -> fleet size -> (objective, G)."""
    out = []
    for rep in range(5):
        for t, rows in table.items():
            for n, (f, g) in rows.items():
                profile = Profile(municipality=Strategy(knobs={"tax_rates": t}),
                                  operator=Strategy(knobs={"fleet_size": n}), seed=rep)
                out.append(Evaluation(run_id=f"two-r{len(out):03d}", profile=profile, status="completed",
                                      objectives=[f, f], constraints=[g], profit=TWO_PROFIT[n]))
    return out


def two_response_driver(table) -> tuple[SearchDriver, SearchResult]:
    """The result of a search whose budget the runs of `table` have already used: no new run is made."""
    prior = two_response_evaluations(table)
    settings = SearchSettings(epsilon=TWO_EPS, budget_runs=len(prior), seed=1)

    def no_runs(profiles):
        raise AssertionError("the budget is used up")

    driver = SearchDriver(two_response_domains(), settings, no_runs, ["F1", "F2"], ["G1"], "two",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=64)
    return driver, driver.run(prior=prior)


def test_the_outcome_of_a_policy_is_the_worst_over_the_eps_best_responses():
    driver, result = two_response_driver({0.0: {0: (1.0, -1.0), 1: (2.0, -1.0), 2: (5.0, -1.0)},
                                          1.0: {0: (1.0, -1.0), 1: (2.0, -1.0), 2: (5.0, -1.0)}})
    x = driver.space_m.encode(Strategy(knobs={"tax_rates": 0.0}))
    a = driver.municipality.analyse(x)
    assert sorted(driver.space_o.decode(b).knobs["fleet_size"] for b in a.best) == [0, 1]
    assert [driver.space_o.decode(a.best[i]).knobs["fleet_size"] for i in a.worst] == [1]
    assert a.outcomes.tolist() == [pytest.approx([2.0, 2.0], abs=0.1)]
    assert driver.municipality.nadir(x).tolist() == pytest.approx([2.0, 2.0], abs=0.1)
    for pe in result.policies:
        assert [r.knobs["fleet_size"] for r in pe.worst_responses] == [1]


@pytest.mark.parametrize("violator, feasible", [(0, False), (1, False), (2, True)])
def test_a_policy_is_feasible_only_if_every_eps_best_response_is(violator, feasible):
    """Response 0 has the best outcome, response 1 the worst one; response 2 is not eps-best."""
    rows = {n: (f, 1.0 if n == violator else -1.0) for n, f in ((0, 1.0), (1, 2.0), (2, 5.0))}
    driver, result = two_response_driver({0.0: rows, 1.0: rows})
    assert [pe.feasible for pe in result.policies] == [feasible, feasible]
    assert driver.municipality.worst_outcomes(driver.space_m.encode(result.policies[0].policy))[2] is feasible
    assert bool(result.front) is feasible


def test_the_front_is_the_one_of_the_pessimistic_rule():
    """Tax 0: outcomes 1 and 2. Tax 1: outcomes 0 and 3. Tax 0.5: the best outcomes, but one response violates."""
    driver, result = two_response_driver({0.0: {0: (1.0, -1.0), 1: (2.0, -1.0), 2: (5.0, -1.0)},
                                          0.5: {0: (0.5, -1.0), 1: (0.5, 1.0), 2: (5.0, -1.0)},
                                          1.0: {0: (0.0, -1.0), 1: (3.0, -1.0), 2: (5.0, -1.0)}})
    assert [result.policies[i].policy.knobs["tax_rates"] for i in result.front] == [0.0]


# ----- one objective -----

def one_objective_simulator(constrained: bool):
    log: list[Profile] = []

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        out = []
        for p in profiles:
            profit, f, g = toy_eval(*toy_values(p))
            out.append(Evaluation(run_id=f"one-r{len(log):04d}", profile=p, status="completed", objectives=f[:1],
                                  constraints=g if constrained else [], profit=profit))
            log.append(p)
        return out

    return log, simulate


@pytest.mark.parametrize("constrained, delta", [(False, None), (True, None), (True, [0.05])])
def test_search_with_one_objective(constrained, delta, caplog):
    settings = SearchSettings(epsilon=0.02, budget_runs=18, initial_policies=3, initial_responses=2,
                              batch_policies=2, batch_responses=2, seed=1, delta=delta)
    log, simulate = one_objective_simulator(constrained)
    driver = SearchDriver(toy_domains(), settings, simulate, ["F1"], ["G1"] if constrained else [], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)
    rules: list[str] = []
    propose = driver.municipality.propose

    def recording(q, seen):
        out = propose(q, seen)
        rules.append(driver.municipality.rule)
        return out

    driver.municipality.propose = recording  # type: ignore[method-assign]
    with caplog.at_level("WARNING"):
        result = driver.run()
    assert not any("proposal failed" in r.getMessage() for r in caplog.records), caplog.text
    assert len(log) == 18
    assert rules == ["expected improvement"] * 3              # the 3 batches after the first design
    assert result.method["acquisition_policies"] == "qLogNEI"
    assert result.method["policy_rule"] == "expected improvement"
    ok = [i for i, pe in enumerate(result.policies) if pe.feasible]
    worst = {i: max(o[0] for o in result.policies[i].worst_outcomes) for i in ok}
    low = min(worst.values())
    assert result.front == [i for i in ok if (worst[i] < low + delta[0] if delta else worst[i] == low)]
    assert SearchResult.model_validate(result.model_dump(mode="json")) == result


def test_municipality_with_one_objective_avoids_the_infeasible_region():
    sm, so, Xm, Xo, profit, F, _ = training_data(40)
    G = (Xm[:, 0] - 0.4).reshape(-1, 1)                        # G = t - 0.4, feasible when <= 0
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, 1, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=7)
    mun.update(Xm, Xo, F[:, :1], G)
    prop = mun.propose(2, sm.sample(6, seed=11))
    assert mun.rule == "expected improvement" and prop.shape == (2, 2)
    assert float(prop[:, 0].max()) < 0.55, prop
    assert mun.alpha() == 0.0


# ----- the estimate of the search against the true answer of the test game -----

GAME_DIR = Path(__file__).resolve().parents[1] / "examples" / "game"
# many best responses per policy, a binding bound and wide tolerances: each part of the rule changes the true front
GAME_EPS, GAME_BOUND, GAME_DELTA = 700.0, 1.0, [1000.0, 0.5]


class _Exact:
    """A model with a given posterior, independent over the points: without `std`, the exact values, no noise."""

    # as in a fitted model: the scale of the outcome, and standardised outcomes that are not all the same
    outcome_transform = SimpleNamespace(means=torch.zeros(1, 1, dtype=DTYPE), stdvs=torch.ones(1, 1, dtype=DTYPE))
    train_targets = torch.ones(1, dtype=DTYPE)

    def __init__(self, values, std=None):
        self.values, self.std = values, std              # row of [x_M, x_O] -> list of floats

    def posterior(self, X):
        mean = torch.tensor([self.values(x) for x in X], dtype=DTYPE)
        std = torch.zeros_like(mean) if self.std is None else torch.tensor([self.std(x) for x in X], dtype=DTYPE)
        if mean.shape[1] == 1:                           # one outcome: the posterior can also be drawn from
            return GPyTorchPosterior(MultivariateNormal(mean[:, 0], DiagLinearOperator(std[:, 0] ** 2)))
        return SimpleNamespace(mean=mean, variance=std ** 2)

    @property
    def models(self):
        """One model per outcome, as in a ModelListGP."""
        def column(i):
            std = None if self.std is None else lambda x: [self.std(x)[i]]
            return _Exact(lambda x: [self.values(x)[i]], std)

        class Columns:
            def __getitem__(self, i):
                return column(i)

        return Columns()


def _game_domains() -> KnobDomains:
    return KnobDomains(experiment="game", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=0.4),
        KnobDomain(knob="incentives", type="real", dimension=2, lower=0.0, upper=2.0, form="flat_per_trip"),
        KnobDomain(knob="service_area", type="zones", choices=["centre", "inner"]),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=40),
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small", "large"]),
        KnobDomain(knob="fare", type="real", dimension=2, lower=[1.0, 0.2], upper=[5.0, 1.0],
                   form="base_plus_distance"),
    ])


def test_the_estimate_of_exact_values_is_the_true_front_of_the_game():
    """The search's own estimation step, on the exact values of every policy and response of a tiny grid."""
    game_dict = yaml.safe_load((GAME_DIR / "game.yaml").read_text(encoding="utf-8"))
    defs = load_yaml(GAME_DIR / "metric_definitions.yaml", MetricDefinitions)
    for m in defs.metrics:
        if m.role == "constraint":
            m.bound = GAME_BOUND
    domains = _game_domains()
    truth = tr.compute_truth(game_dict, domains, defs, GAME_EPS, GAME_DELTA,
                             points={"default": 3, "incentives": 2}, int_step=20)
    # the case is sharp only if the tolerances change the front
    assert [r["in_P_delta"] for r in truth.policies] != [r["in_P"] for r in truth.policies]

    game = tr.Game.from_dict(game_dict)
    mapping = tr.Mapping.from_definitions(defs)
    ref = tr.reference_values(game)
    _, o_knobs = tr.operator_grid_from_truth(truth)
    settings = SearchSettings(epsilon=GAME_EPS, delta=GAME_DELTA, budget_runs=len(truth.policies))
    driver = SearchDriver(domains, settings, lambda profiles: [], truth.objective_names, mapping.constraint_names,
                          "game")
    space_m, space_o = driver.space_m, driver.space_o

    def outcome(x):
        policy = tr.policy_from_knobs(space_m.decode(x[:space_m.dim]).knobs, domains, game)
        ops = tr.operators_from_knobs([space_o.decode(x[space_m.dim:]).knobs], domains, game)
        return tr.evaluate(game, policy, ops)

    def values(x):
        out = outcome(x)
        return [*mapping.objectives(out, ref)[0].tolist(), *mapping.constraints(out)[0].tolist()]

    driver.operator.model = _Exact(lambda x: [float(outcome(x).profit[0])])
    driver.municipality.model = _Exact(values)
    grid = torch.stack([space_o.encode(Strategy(knobs=k)) for k in o_knobs])
    driver.operator._candidates = lambda: grid                    # the responses of the truth, and no other
    zero = [0.0] * len(truth.objective_names)
    driver.evaluations = [
        Evaluation(run_id=f"g{i:03d}", status="completed", objectives=zero, constraints=[0.0], profit=0.0,
                   profile=Profile(municipality=Strategy(knobs=row["knobs"]), operator=Strategy(knobs=o_knobs[0])))
        for i, row in enumerate(truth.policies)]
    driver._ready = True
    result = driver._result(uncertainty=False)

    def key(knobs):
        return tuple(round(v, 6) for v in space_m.encode(Strategy(knobs=knobs)).tolist())

    true_rows = {key(r["knobs"]): r for r in truth.policies}
    assert len(result.policies) == len(true_rows) == len(truth.policies)
    for estimate in result.policies:
        row = true_rows[key(estimate.policy.knobs)]
        assert estimate.feasible == row["feasible"]
        got = np.unique(np.array(estimate.worst_outcomes).round(6), axis=0)
        assert got == pytest.approx(np.unique(np.array(row["outcomes"]).round(6), axis=0), abs=1e-5)
    front = {key(result.policies[i].policy.knobs) for i in result.front}
    assert front == {k for k, r in true_rows.items() if r["in_P_delta"]}


# ----- the margin on the constraints: every eps-best response of a joint posterior draw -----

# Two responses with eps = 0.2: (mean, std) of the profit and of G. By the means, response 1 is not eps-best.
NEAR_PROFIT = ((1.0, 0.0), (0.7, 0.5))
NEAR_G = ((-1.0, 0.0), (1.0, 0.0))


def two_point_players(profit=NEAR_PROFIT, g=NEAR_G, level=0.8):
    """An operator and a municipality with a given independent Gaussian posterior at two responses."""
    dom = two_response_domains()
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    op = Operator(sm, so, TWO_EPS, seed=3)
    grid = torch.stack([so.encode(Strategy(knobs={"fleet_size": n})) for n in (0, 1)])
    op._candidates = lambda: grid

    def row(x, table, column):
        return table[int(so.decode(x[sm.dim:]).knobs["fleet_size"])][column]

    op.model = _Exact(lambda x: [row(x, profit, 0)], lambda x: [row(x, profit, 1)])
    mun = Municipality(sm, so, op, 1, 1)
    mun.model = _Exact(lambda x: [0.0, row(x, g, 0)], lambda x: [0.0, row(x, g, 1)])
    mun.feasibility_level = level
    return mun, torch.tensor([0.5], dtype=DTYPE)


def test_a_response_just_outside_epsilon_by_its_mean_makes_the_policy_infeasible():
    mun, x = two_point_players()
    a = mun.analyse(x)
    assert len(a.best) == 1                  # by the means, only response 0, which respects the constraint
    assert not a.feasible and float(a.g_worst[0]) == pytest.approx(1.0, abs=0.01)
    # response 1 is eps-best when its profit is at least 0.8: probability P(N(0.7, 0.5) >= 0.8) = 0.42
    assert a.p_feasible == pytest.approx(0.58, abs=0.02)
    # without uncertainty on its profit, the response is never eps-best
    sure, x = two_point_players(profit=((1.0, 0.0), (0.7, 0.0)))
    assert sure.analyse(x).feasible and sure.analyse(x).p_feasible == 1.0


def test_the_draws_of_the_profit_and_of_the_constraint_are_independent():
    # response 1 is eps-best with probability 0.5 and breaks the constraint with probability 0.5
    mun, x = two_point_players(profit=((1.0, 0.0), (0.8, 0.5)), g=((-1.0, 0.0), (0.0, 1.0)))
    assert mun.analyse(x).p_feasible == pytest.approx(0.75, abs=0.03)


def test_g_worst_is_at_most_zero_exactly_from_the_share_of_feasible_draws():
    mun, x = two_point_players(g=((-0.5, 0.3), (0.2, 0.3)))
    g_max = mun._g_max_draws(x)[:, 0]
    n, count = len(g_max), int((g_max <= 0.0).sum())
    assert n == 1024 and 0 < count < n
    for level in (0.1, 0.5, count / n, (count + 0.5) / n, (count + 1) / n, 0.999):    # p n integer at 0.5 and count / n
        mun.feasibility_level = level
        a = mun.analyse(x)
        assert a.p_feasible == count / n
        assert float(a.g_worst[0]) == float(g_max.sort().values[math.ceil(level * n) - 1])
        assert a.feasible == (float(a.g_worst[0]) <= 0.0) == (count / n >= level)


def test_a_higher_level_never_makes_a_refused_policy_feasible(trained):
    sm, so, op, mun = trained
    points = [torch.tensor([t, 0.5], dtype=DTYPE) for t in (0.3, 0.9, 0.95, 1.0)]
    old = mun.feasibility_level
    try:
        analyses = []
        for level in (0.05, 0.5, 0.8, 0.95, 0.999):
            mun.feasibility_level = level
            analyses.append([mun.analyse(x) for x in points])
    finally:
        mun.feasibility_level = old
    for low, high in zip(analyses, analyses[1:]):
        for a, b in zip(low, high):
            assert bool((a.g_worst <= b.g_worst).all()) and (a.feasible or not b.feasible)


@pytest.mark.parametrize("level", [0.8, 0.99])
def test_the_verdict_on_dense_data_is_the_true_one(level):
    """eps = 0.02: the eps-best fleet sizes are 4, 5 and 6, so every one respects G = t + n / 10 - 1 iff t <= 0.4."""
    dom = two_response_domains().model_copy(update={"knobs": [
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10)]})
    sm, so = StrategySpace(dom.for_owner("municipality")), StrategySpace(dom.for_owner("operator"))
    grid = torch.tensor([[t / 10, n / 10] for t in range(11) for n in range(11)], dtype=DTYPE)
    Xm, Xo = grid[:, :1], grid[:, 1:]
    op = make_operator(sm, so, Xm, Xo, -(Xo[:, 0] - 0.5) ** 2, epsilon=0.02)
    mun = Municipality(sm, so, op, 1, 1, feasibility_level=level)
    mun.update(Xm, Xo, Xm, Xm + Xo - 1.0)
    for t in (0.05, 0.2, 0.3, 0.5, 0.6, 0.95):
        assert mun.analyse(torch.tensor([t], dtype=DTYPE)).feasible is (t <= 0.4), t


def test_the_verdict_depends_on_the_evaluations_and_the_seed_only():
    sm, so, Xm, Xo, profit, F, G = training_data(40)
    x = torch.tensor([0.9, 0.5], dtype=DTYPE)

    def players():
        op = Operator(sm, so, 0.02, n_candidates=256, seed=3, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW)
        op.update(Xm, Xo, profit)
        mun = Municipality(sm, so, op, 2, 1, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=5)
        mun.update(Xm, Xo, F, G)
        return mun

    torch.manual_seed(1)
    mun = players()
    first = mun.analyse(x)
    torch.manual_seed(2)
    mun.begin_round(17)
    mun.operator.begin_round(17)
    mun.operator.propose(x, 1)
    mun.analyse(x * 0.5, uncertainty=True)
    for a in (mun.analyse(x), players().analyse(x, uncertainty=True)):
        assert torch.equal(a.g_worst, first.g_worst) and a.p_feasible == first.p_feasible


def test_the_search_result_holds_the_level_and_the_probability_of_each_policy():
    settings = SearchSettings(epsilon=0.02, budget_runs=8, initial_policies=3, initial_responses=2, seed=1,
                              feasibility_level=0.6)
    driver = SearchDriver(toy_domains(), settings, toy_simulator()[1], ["F1", "F2"], ["G1"], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)
    result = driver.run()
    assert driver.municipality.feasibility_level == 0.6 and result.method["feasibility_level"] == 0.6
    for pe in result.policies:
        assert pe.feasible_probability is not None and 0.0 <= pe.feasible_probability <= 1.0
        assert pe.feasible == (pe.feasible_probability >= 0.6)               # one constraint: the same draws
    assert SearchResult.model_validate(result.model_dump(mode="json")) == result
    old = result.model_dump(mode="json")
    for pe in old["policies"]:
        del pe["feasible_probability"]
    assert all(pe.feasible_probability is None for pe in SearchResult.model_validate(old).policies)
    free = SearchDriver(toy_domains(), settings, toy_simulator()[1], ["F1", "F2"], [], "toy",
                        num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)
    free.evaluations = [e.model_copy(update={"constraints": []}) for e in result.evaluations]
    free._refit()
    assert all(pe.feasible and pe.feasible_probability is None for pe in free._result().policies)


def test_the_search_result_holds_the_sizes_and_the_seed():
    settings = SearchSettings(epsilon=0.02, budget_runs=6, initial_policies=3, initial_responses=2, batch_policies=4,
                              batch_responses=5, seed=11, hv_approx_min_objectives=3)
    driver = SearchDriver(toy_domains(), settings, toy_simulator()[1], ["F1", "F2"], ["G1"], "toy",
                          num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=128)
    method = driver.run().method
    keys = ["initial_policies", "initial_responses", "batch_policies", "batch_responses", "seed",
            "hv_approx_min_objectives"]
    assert list(method)[list(method).index("feasibility_level") + 1:][:6] == keys
    assert [method[k] for k in keys] == [3, 2, 4, 5, 11, 3]


# ----- the unit of an outcome -----

# Powers of two: a change of the unit makes no rounding error, so the results must be equal to the last digit.
UNITS = [2.0 ** -40, 2.0 ** -14, 2.0 ** 20]


def noisy_data(n: int = 60):
    """The toy data with noise on the profit and on a constraint: the width of the posteriors matters."""
    sm, so, Xm, Xo, profit, F, _ = training_data(n)
    noise = torch.randn(n, 2, dtype=DTYPE, generator=torch.Generator().manual_seed(4))
    return sm, so, Xm, Xo, profit + 0.02 * noise[:, 0], F, F[:, :1] - 0.25 + 0.05 * noise[:, 1:]


def test_the_draws_have_the_width_of_the_posterior():
    """The candidates are many and near each other, so the covariance matrix is almost singular."""
    sm, so, Xm, Xo, _, _, G = noisy_data()
    model = fit_gp(torch.cat([Xm, Xo], dim=-1), G)
    inputs = torch.cat([Xm[:1].expand(300, -1), so.sample(300, seed=1)], dim=-1)
    before = cholesky_jitter.value(DTYPE)
    mean, draws = _joint_draws(model, inputs, 1024, seed=1)
    assert cholesky_jitter.value(DTYPE) == before             # the setting of the library is the old one again
    with torch.no_grad():
        post = model.posterior(inputs)
        assert torch.equal(mean, post.mean.reshape(-1))
        assert (draws.std(dim=0) / post.variance.sqrt().reshape(-1)).tolist() == pytest.approx([1.0] * 300, abs=0.05)


@pytest.mark.parametrize("unit", UNITS)
def test_the_verdict_does_not_depend_on_the_unit_of_a_constraint(unit):
    sm, so, Xm, Xo, profit, F, G = noisy_data()
    op = make_operator(sm, so, Xm, Xo, profit, epsilon=0.05)
    one, other = (Municipality(sm, so, op, 1, 1, seed=5) for _ in range(2))
    one.update(Xm, Xo, F[:, :1], G)
    other.update(Xm, Xo, F[:, :1], unit * G)
    for t in (0.6, 0.64):                                     # near the bound, where the width of the draws counts
        x = torch.tensor([t, 0.3], dtype=DTYPE)
        a, b = one.analyse(x), other.analyse(x)
        assert torch.equal(unit * a.g_worst, b.g_worst)
        assert (a.p_feasible, a.feasible) == (b.p_feasible, b.feasible)
        assert 0.02 < a.p_feasible < 0.98


@pytest.mark.parametrize("unit", UNITS)
def test_the_drawn_best_responses_do_not_depend_on_the_unit_of_the_profit(unit):
    sm, so, Xm, Xo, profit, _, _ = noisy_data()
    one = make_operator(sm, so, Xm, Xo, profit, epsilon=0.02)
    other = make_operator(sm, so, Xm, Xo, unit * profit, epsilon=unit * 0.02)
    _, mean, best = one.best_response_draws(Xm[0], 256, seed=1)
    _, other_mean, other_best = other.best_response_draws(Xm[0], 256, seed=1)
    assert torch.equal(unit * mean, other_mean) and torch.equal(best, other_best)
    assert 0.0 < float(best.to(DTYPE).mean()) < 1.0


@pytest.mark.parametrize("value, feasible", [(-0.001, True), (0.0, True), (0.001, False)])
def test_a_constraint_with_the_same_value_in_every_run_has_a_certain_verdict(value, feasible):
    sm, so, Xm, Xo, profit, F, _ = training_data(20)
    mun = Municipality(sm, so, make_operator(sm, so, Xm, Xo, profit), 2, 1)
    mun.update(Xm, Xo, F, torch.full((20, 1), value, dtype=DTYPE))
    a = mun.analyse(Xm[0])
    assert a.feasible is feasible and a.p_feasible == float(feasible)
    assert float(a.g_worst[0]) == pytest.approx(value, abs=1e-12)


def proposals(k: int, G: torch.Tensor, q: int = 2) -> tuple[str, torch.Tensor]:
    """The rule and the q policies that it proposes, with k objectives and the constraints G of 30 runs."""
    sm, so, Xm, Xo, profit, F, _ = training_data(30)
    mun = Municipality(sm, so, make_operator(sm, so, Xm, Xo, profit), k, G.shape[1], num_restarts=TOY_RESTARTS,
                       raw_samples=TOY_RAW, seed=7)
    mun.update(Xm, Xo, F[:, :k], G)
    torch.manual_seed(1)                                      # the driver seeds the generators before each step
    chosen = mun.propose(q, Xm[:8])
    assert chosen.shape == (q, 2) and torch.equal(sm.snap(chosen), chosen)
    return mun.rule, chosen


@pytest.mark.parametrize("k, bounds, rule", [(2, (0.6, 0.7), "hypervolume"), (1, (0.6, 0.7), "expected improvement"),
                                             (2, (-0.2, -0.1), "violation")])
def test_the_next_policies_do_not_depend_on_the_unit_of_a_constraint(k, bounds, rule):
    """Two constraints, one of them in another unit; the bounds (-0.2, -0.1) allow no policy."""
    G = training_data(30)[2] - torch.tensor(bounds, dtype=DTYPE)         # each knob is at most its bound
    first, chosen = proposals(k, G)
    assert first == rule
    for unit in UNITS:
        other = proposals(k, G * torch.tensor([1.0, unit], dtype=DTYPE))
        assert other[0] == rule and torch.equal(other[1], chosen), unit


@pytest.mark.parametrize("bound, values, rule", [(0.6, (-1000.0, -0.001), "hypervolume"),
                                                 (0.6, (-1000.0, 0.0), "hypervolume"),
                                                 (-0.2, (1000.0, 0.001), "violation")])
def test_a_constraint_with_the_same_value_in_every_run_does_not_guide_the_next_policies(bound, values, rule):
    """The second constraint has one value in every run: its size does not count, only its verdict does."""
    G = training_data(30)[2][:, :1] - bound
    one, other = (proposals(2, torch.cat([G, torch.full_like(G, v)], dim=1)) for v in values)
    assert one[0] == other[0] == rule and torch.equal(one[1], other[1])


@pytest.mark.parametrize("value, rule", [(-0.001, "hypervolume"), (0.001, "violation")])
def test_the_next_policies_if_every_constraint_has_the_same_value_in_every_run(value, rule):
    done, chosen = proposals(2, torch.full((30, 1), value, dtype=DTYPE), q=4)
    assert done == rule and len(torch.unique(chosen, dim=0)) == 4


def test_a_search_does_not_depend_on_the_unit_of_a_constraint():
    def search(unit: float) -> SearchResult:
        _, simulate = toy_simulator()                             # its constraint is t <= 0.95; here t <= 0.4
        return _driver(lambda profiles: [e.model_copy(update={"constraints": [unit * (e.constraints[0] + 0.55)]})
                                         for e in simulate(profiles)], budget=18).run()

    one = search(1.0)
    assert {pe.feasible for pe in one.policies} == {True, False}
    for unit in UNITS:
        other = search(unit)
        assert [e.profile for e in other.evaluations] == [e.profile for e in one.evaluations]
        assert other.policies == one.policies and other.front == one.front


# ----- all constraints together -----

def draws_players(k: int, h: int, level: float, g_max: torch.Tensor) -> tuple[Municipality, torch.Tensor]:
    """A municipality whose draws of G_max are the rows of `g_max`, shape (n, h)."""
    mun, x = two_point_players(level=level)
    mun.k, mun.h = k, h
    mun.model = _Exact(lambda z: [0.0] * (k + h))
    mun._g_max_draws = lambda x_m: g_max      # type: ignore[method-assign]
    return mun, x


def test_the_constraints_must_hold_together():
    g_max = -torch.ones((100, 2), dtype=DTYPE)
    g_max[0:4, 0] = 1.0                             # each constraint holds in 96 % of the draws,
    g_max[4:8, 1] = 1.0                             # both together in 92 %
    mun, x = draws_players(1, 2, 0.95, g_max)
    a = mun.analyse(x)
    assert not a.feasible and a.p_feasible == 0.92
    assert bool((a.g_worst > 0.0).any())
    mun, x = draws_players(1, 2, 0.92, g_max)
    a = mun.analyse(x)
    assert a.feasible and a.p_feasible == 0.92
    assert bool((a.g_worst <= 0.0).all())           # 4 failures each are within the share (1 - 0.92) / 2


@pytest.mark.parametrize("h", [1, 2, 3])
def test_g_worst_at_most_zero_implies_feasible(h):
    gen = torch.Generator().manual_seed(h)
    met = 0
    for n in (1, 7, 10, 64, 100, 1024):
        for level in (0.05, 0.5, 0.7, 0.9, 0.95, 0.999):
            for _ in range(20):
                share = 2.0 * (1.0 - level) / h * torch.rand(1, generator=gen, dtype=DTYPE)
                g_max = torch.where(torch.rand((n, h), generator=gen) < share, 1.0, -1.0).to(DTYPE)
                mun, x = draws_players(1, h, level, g_max)
                a = mun.analyse(x)
                together = int((g_max <= 0.0).all(dim=1).sum())
                assert a.p_feasible == together / n
                assert a.feasible == (together >= math.ceil(level * n - 1e-9))
                if bool((a.g_worst <= 0.0).all()):
                    met += 1
                    assert a.feasible, (n, level, g_max)
                if h == 1:
                    quantile = g_max.kthvalue(math.ceil(level * n - 1e-9), dim=0).values
                    assert torch.equal(a.g_worst, quantile) and a.feasible == bool(quantile[0] <= 0.0)
    assert met > 50


@pytest.mark.parametrize("k", [1, 2])
def test_propose_with_a_feasible_policy_whose_g_worst_is_positive(k):
    """With two constraints a policy can be feasible although one of its g_worst is positive."""
    sm, so, Xm, Xo, profit, F, G = training_data(20)
    op = make_operator(sm, so, Xm, Xo, profit)
    mun = Municipality(sm, so, op, k, 2, num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, seed=3)
    mun.update(Xm, Xo, F[:, :k], torch.cat([G, G], dim=1))
    analyse = mun.analyse

    def positive(x, uncertainty=False):
        a = analyse(x, uncertainty)
        a.feasible, a.g_worst = True, torch.tensor([0.1, -0.1], dtype=DTYPE)
        return a

    mun.analyse = positive      # type: ignore[method-assign]
    pol = mun.propose(2, Xm[:6])
    assert pol.shape == (2, 2) and mun.rule == mun.objective_rule


# ----- an empty service area -----

def area_domains(fleet_lower: int = 0, area=None, max_fleet: int = 10) -> KnobDomains:
    return KnobDomains(experiment="area", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="service_area", type="zones", choices=["z1", "z2"], fixed_value=area),
        KnobDomain(knob="fare", type="real", lower=1.0, upper=9.0, form="per_km"),
        KnobDomain(knob="fleet_size", type="integer", lower=fleet_lower, upper=max_fleet),
    ])


def area_simulator():
    log: list[Profile] = []

    def simulate(profiles: list[Profile]) -> list[Evaluation]:
        out = []
        for p in profiles:
            zones = len(p.municipality.knobs["service_area"])
            u = p.operator.knobs["fleet_size"] / 10.0
            t = float(p.municipality.knobs["tax_rates"])
            out.append(Evaluation(run_id=f"area-r{len(log):04d}", profile=p, status="completed",
                                  objectives=[t + 0.2 * zones + 0.1 * u, 1.0 - t + 0.3 * (2 - zones)],
                                  constraints=[t - 0.95], profit=-(u - 0.3 * zones) ** 2))
            log.append(p)
        return out

    return log, simulate


def area_driver(domains: KnobDomains, simulate, budget: int = 20, reserve: int = 0) -> SearchDriver:
    settings = SearchSettings(epsilon=0.02, budget_runs=budget, initial_policies=4, initial_responses=3,
                              batch_policies=2, batch_responses=2, seed=1, reserve=reserve)
    return SearchDriver(domains, settings, simulate, ["F1", "F2"], ["G1"], "area",
                        num_restarts=TOY_RESTARTS, raw_samples=TOY_RAW, n_candidates=64)


def assert_no_service_runs_once(log: list[Profile]) -> list[Profile]:
    """The runs with no zone: a fleet of 0, the lowest fare, and one run per policy."""
    empty = [p for p in log if not p.municipality.knobs["service_area"]]
    assert all(p.operator.knobs == {"fare": 1.0, "fleet_size": 0} for p in empty)
    policies = [str(p.municipality.knobs) for p in empty if p.seed is None]
    assert len(policies) == len(set(policies))
    return empty


def test_every_response_at_an_empty_area_is_the_fleet_of_zero():
    log, simulate = area_simulator()
    driver = area_driver(area_domains(), simulate, budget=12)
    driver.run()
    op, sm, so = driver.operator, driver.space_m, driver.space_o
    empty = sm.encode(Strategy(knobs={"tax_rates": 0.4, "service_area": []}))
    served = sm.encode(Strategy(knobs={"tax_rates": 0.4, "service_area": ["z2"]}))
    zero = torch.zeros((1, so.dim), dtype=DTYPE)
    assert so.decode(zero[0]).knobs == {"fare": 1.0, "fleet_size": 0}
    br, mu, std = op.best_responses(empty)
    assert torch.equal(br, zero) and len(mu) == len(std) == 1
    cand, _, within = op.best_response_draws(empty, 16, 0)
    assert torch.equal(cand, zero) and bool(within.all())
    assert op.best_response_probabilities(empty).tolist() == [1.0]
    assert torch.equal(op.propose(empty, 3), zero.repeat(3, 1))
    start = Profile(municipality=sm.decode(empty), operator=Strategy(knobs={"fare": 5.0, "fleet_size": 5}))
    assert op.improve(start, torch.ones(so.dim, dtype=DTYPE)) is None
    a = driver.municipality.analyse(empty, uncertainty=True)
    assert torch.equal(a.best, zero) and a.worst == [0]
    # a served area has all the strategies
    assert op.only_response(served) is None
    assert torch.equal(op._candidates_at(served), op._candidates()) and len(op._candidates()) > 1
    assert op.propose(served, 2).shape == (2, so.dim)


def test_driver_runs_an_empty_area_once_and_uses_the_whole_budget(caplog):
    log, simulate = area_simulator()
    with caplog.at_level("WARNING"):
        result = area_driver(area_domains(), simulate, budget=24, reserve=4).run()
    assert len(log) == len(result.evaluations) == 24
    assert assert_no_service_runs_once(log)                    # the design has policies with an empty area
    assert not any("new designs found" in r.getMessage() for r in caplog.records), caplog.text
    keys = [SearchDriver._key(p) for p in log]
    assert len(keys) == len(set(keys))
    for pe in result.policies:
        if not pe.policy.knobs["service_area"]:
            assert [r.knobs["fleet_size"] for r in pe.best_responses] == [0]


def test_driver_fills_a_batch_of_empty_areas_with_other_designs(caplog):
    log, simulate = area_simulator()
    driver = area_driver(area_domains(), simulate, budget=12)
    driver.run()
    empty = driver.space_m.encode(Strategy(knobs={"tax_rates": 0.123, "service_area": []}))
    driver.municipality.propose = lambda q, seen: empty.reshape(1, -1).repeat(q, 1)  # type: ignore[method-assign]
    with caplog.at_level("WARNING"):
        new = driver._next_profiles(4)
    assert len(new) == 4 and len({SearchDriver._key(p) for p in new}) == 4
    assert sum(p.municipality == driver.space_m.decode(empty) for p in new) == 1
    assert_no_service_runs_once(log + new)
    assert not any("new designs found" in r.getMessage() for r in caplog.records), caplog.text


def test_driver_stops_when_the_designs_with_an_area_are_used_up():
    """1 design without a zone, and 3 zone sets x 3 fleet sizes x the fares of a fixed fare."""
    domains = area_domains(max_fleet=2)
    domains.knobs[0].fixed_value, domains.knobs[2].fixed_value = 0.5, 2.0
    log, simulate = area_simulator()
    area_driver(domains, simulate, budget=20).run()
    keys = [SearchDriver._key(p) for p in log]
    assert len(keys) == len(set(keys)) == 10
    assert sum(not p.municipality.knobs["service_area"] for p in log) == 1


def test_driver_with_a_fixed_empty_area_makes_one_run_per_policy():
    log, simulate = area_simulator()
    driver = area_driver(area_domains(area=[]), simulate, budget=12)
    assert driver.space_m.dim == 1
    driver.run()
    assert len(assert_no_service_runs_once(log)) == len(log) == 12


def test_fleet_size_must_allow_zero_if_the_area_can_be_empty():
    simulate = area_simulator()[1]
    for area in (None, []):
        with pytest.raises(ValueError, match="domain of fleet_size must contain 0"):
            area_driver(area_domains(fleet_lower=1, area=area), simulate)
    served = area_driver(area_domains(fleet_lower=1, area=["z1"]), simulate)      # the area is never empty
    assert served.operator.only_response(served.space_m.encode(Strategy(knobs={"tax_rates": 0.5}))) is None
    no_fleet = area_domains().model_copy(update={"knobs": area_domains().knobs[:3]})
    driver = area_driver(no_fleet, simulate)
    assert driver.operator.only_response(torch.zeros(3, dtype=DTYPE)) is None
