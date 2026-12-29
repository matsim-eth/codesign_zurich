"""The search on a toy problem: 2 municipality knobs, 2 operator knobs, analytic profit and objectives.

Illustrative values only: nothing here belongs to the model of the study.
"""
from __future__ import annotations

import pytest
import torch

from zrt.data import (Evaluation, KnobDomain, KnobDomains, Profile, SearchResult, SearchSettings, Strategy)
from zrt.search import (Municipality, Operator, SearchDriver, StrategySpace)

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
    assert so.dim == 3 + 2    # categorical (3) + vector fare (2); the fixed knobs have no coordinate
    s = Strategy(knobs={"vehicle_type": "van", "fare": [1.0, 4.0], "fleet_size": 4,
                        "start_points": {"rule": "uniform"}}, forms={"fare": "f"})
    x = so.encode(s)
    assert x.tolist() == [0.0, 0.0, 1.0, 0.5, 0.75]
    assert so.decode(x) == s
    assert domains.check_strategy("operator", so.decode(so.sample(1, 4)[0])) == []
    sm = StrategySpace(domains.for_owner("municipality"))
    assert sm.dim == 1 + 4
    z = Strategy(knobs={"tax_rates": 0.5, "service_area": ["z2", "z4"]})
    xz = sm.encode(z)
    assert xz.tolist() == [0.5, 0.0, 1.0, 0.0, 1.0]
    assert sm.decode(xz) == z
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
