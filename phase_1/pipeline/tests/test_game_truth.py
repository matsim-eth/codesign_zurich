"""The true answer of the test game and its comparison with a search result, on hand-checkable cases.

Illustrative values only: nothing here belongs to the model of the study.
"""
from __future__ import annotations

import copy
import math
import time
from pathlib import Path

import numpy as np
import pytest
import yaml

from zrt.data import (Evaluation, Experiment, KnobDomain, KnobDomains, MetricDefinition, MetricDefinitions,
                      PolicyEstimate, Profile, SearchResult, Strategy, dump_yaml, load_yaml)
from zrt.data.metric_definitions import AggregatorSpec
from zrt.game import compare as cmp
from zrt.game import truth as tr

EXPERIMENT = Path(__file__).resolve().parents[1] / "examples" / "game" / "experiment.yaml"

GAME = {
    "zones": {"centre": 8.0, "inner": 30.0, "outer": 60.0},
    "length_km": {"centre-centre": 2.0, "centre-inner": 5.0, "centre-outer": 10.0, "inner-inner": 4.0,
                  "inner-outer": 7.0, "outer-outer": 6.0},
    "classes": [
        {"origin": "centre", "destination": "centre", "income": "low", "car": True, "persons": 4000},
        {"origin": "centre", "destination": "inner", "income": "low", "car": False, "persons": 3000},
        {"origin": "inner", "destination": "inner", "income": "high", "car": True, "persons": 5000},
        {"origin": "inner", "destination": "outer", "income": "high", "car": False, "persons": 2000},
    ],
    "utility": {
        "alpha_pt": -0.5, "alpha_rt": -0.8, "beta_cost": {"low": 0.25, "high": 0.12}, "beta_time": 2.0,
        "car_cost_per_km": 0.5, "pt_fare": {"base": 2.5, "per_km": 0.2}, "pt_access_h": 0.15,
        "speed_kmh": {"car": 25.0, "pt": 18.0}, "wait_w0_h": 0.1,
    },
    "vehicle_types": {"small": {"alpha": 0.0, "cost_per_vehicle_day": 60.0, "cost_per_km": 0.25},
                      "large": {"alpha": 0.3, "cost_per_vehicle_day": 90.0, "cost_per_km": 0.35}},
    "empty_km_share": 0.4, "vat_rate": 0.081, "scenario_seed": 1,
}


def two_mode_game() -> dict:
    """One class with car and PT of equal systematic utility -1, no time cost: probabilities 1/2."""
    g = copy.deepcopy(GAME)
    g["classes"] = [{"origin": "centre", "destination": "centre", "income": "low", "car": True, "persons": 10}]
    g["utility"].update({"alpha_pt": 0.0, "beta_time": 0.0, "beta_cost": {"low": 1.0, "high": 1.0}})
    g["utility"]["pt_fare"] = {"base": 0.6, "per_km": 0.2}      # fare 1.0 at 2 km; car cost 0.5 * 2 = 1.0
    return g


def domains(real_points_dim: int = 1) -> KnobDomains:
    return KnobDomains(experiment="t", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="subsidy_rates", type="real", lower=0.0, upper=0.0, fixed_value=0.0),
        KnobDomain(knob="incentives", type="real", dimension=2, lower=0.0, upper=2.0, form="flat_per_trip"),
        KnobDomain(knob="service_area", type="zones", choices=["centre", "inner", "outer"]),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=100),
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small", "large"]),
        KnobDomain(knob="fare", type="real", dimension=2, lower=0.0, upper=[5.0, 3.0], form="base_plus_distance"),
        KnobDomain(knob="start_points", type="placement",
                   fixed_value={"rule": "uniform_in_service_area", "params": {}}),
    ])


def defs(bound: float | None = 50.0, sense2: str = "maximise") -> MetricDefinitions:
    agg = AggregatorSpec(name="sum")
    mk = dict(inner_aggregator=agg, outer_aggregator=agg)
    ms = [MetricDefinition(name="car_km", sense="minimise", role="objective", extensive=True,
                           comparison="difference", provider="zrt.game.providers:CarVehicleKm", **mk),
          MetricDefinition(name="util_low", sense=sense2, role="objective", comparison="difference",
                           provider="zrt.game.providers:MoneyUtility", **mk)]
    if bound is not None:
        ms.append(MetricDefinition(name="spending", sense="minimise", role="constraint", bound=bound,
                                   provider="zrt.game.providers:NetSpending", **mk))
    return MetricDefinitions(experiment="t", version="t", metrics=ms)


# ----- the logit expectations -----

def test_two_mode_class_probabilities_and_utility():
    g = tr.Game.from_dict(two_mode_game())
    ops = tr.Operators(np.zeros(1, dtype=int), ["small"], np.zeros(1), np.zeros(1))
    out = tr.evaluate(g, tr.Policy(0.0, 0.0, 0.0, ()), ops)
    V, _ = tr._utilities(g, tr.Policy(0.0, 0.0, 0.0, ()), ops)
    assert V[0, 0, 0] == pytest.approx(-1.0) and V[0, 0, 1] == pytest.approx(-1.0) and V[0, 0, 2] == -math.inf
    # P = 1/2 each; 10 persons of 2 km by car with probability 1/2
    assert out.car_km[0] == pytest.approx(10 * 2 * 0.5)
    # expected utility ln(2 e^-1) + gamma_E, money utility divided by beta_cost = 1
    assert out.mean_util_low[0] == pytest.approx(math.log(2) - 1 + tr.EULER_GAMMA)
    assert tr.reference_values(g) == pytest.approx((10.0, math.log(2) - 1 + tr.EULER_GAMMA))


def test_logit_probabilities_sum_to_one_and_follow_differences():
    V = np.array([[0.0, math.log(3.0), -math.inf]])
    P, util = tr.choice_expectations(V)
    assert P[0] == pytest.approx([0.25, 0.75, 0.0])
    assert util[0] == pytest.approx(math.log(4.0) + tr.EULER_GAMMA)


def test_robotaxi_flows_by_hand():
    """One class, PT and RT only; the money flows follow the formulas with the logit probability."""
    d = two_mode_game()
    d["classes"][0]["car"] = False
    d["utility"].update({"alpha_pt": 0.0, "alpha_rt": 0.0, "beta_time": 0.0, "wait_w0_h": 0.0})
    g = tr.Game.from_dict(d)
    # V_pt = -(0.6 + 0.4) = -1; V_rt = -(f1 + f2 * 2 - d_rt) = -1 with f = (1, 0) and d_rt = 0: P_rt = 1/2
    ops = tr.Operators(np.array([4]), ["small"], np.array([1.0]), np.array([0.0]))
    out = tr.evaluate(g, tr.Policy(0.5, 0.0, 0.0, ("centre",)), ops)
    rides, L = 5.0, 5.0 * 2.0
    assert out.flows["R"][0] == pytest.approx(rides * 1.0 / 1.081)
    assert out.flows["C"][0] == pytest.approx(60.0 * 4 + 0.25 * 1.4 * L)
    assert out.flows["T"][0] == pytest.approx(0.5 * 1.4 * L)
    assert out.flows["S"][0] == 0.0 and out.flows["I"][0] == 0.0
    f = out.flows
    assert f["Pi"][0] == pytest.approx(f["R"][0] - f["C"][0] - f["T"][0])
    assert f["B"][0] == pytest.approx(f["T"][0])
    # an incentive d_PT = 0.2 per PT trip and d_RT = 0.1 per ride changes the probabilities and I
    out2 = tr.evaluate(g, tr.Policy(0.0, 0.2, 0.1, ("centre",)), ops)
    p_rt = 1.0 / (1.0 + math.exp(-(0.1 - 0.2)))
    assert out2.flows["I"][0] == pytest.approx(0.2 * 10 * (1 - p_rt) + 0.1 * 10 * p_rt)


def test_robotaxi_unavailable_outside_the_area_or_without_fleet():
    g = tr.Game.from_dict(GAME)
    ops = tr.Operators(np.array([0, 50]), ["small", "small"], np.array([1.0, 1.0]), np.array([0.5, 0.5]))
    V, avail = tr._utilities(g, tr.Policy(0.0, 0.0, 0.0, ("centre",)), ops)
    assert not avail[0].any()                                    # no vehicles
    assert avail[1].tolist() == [True, False, False, False]      # only the centre-centre class
    assert np.isneginf(V[1, 1:, 2]).all()


def test_wait_grows_when_the_fleet_shrinks():
    g = tr.Game.from_dict(GAME)
    ops = tr.Operators(np.array([10, 40]), ["small", "small"], np.array([1.0, 1.0]), np.array([0.5, 0.5]))
    V, _ = tr._utilities(g, tr.Policy(0.0, 0.0, 0.0, ("centre", "inner")), ops)
    # wait = 0.1 sqrt(38 / N): the difference of V_rt of class 0 is beta_t times the difference of the waits
    dv = V[1, 0, 2] - V[0, 0, 2]
    assert dv == pytest.approx(2.0 * 0.1 * (math.sqrt(38 / 10) - math.sqrt(38 / 40)))


def test_the_truth_counts_the_persons_that_a_run_at_sample_size_s_keeps():
    d = two_mode_game()
    d["classes"][0]["persons"] = 25
    # at s = 0.1 the run keeps ceil(2.5) = 3 persons, which stand for 30 after the division by s
    g = tr.Game.from_dict(d, 0.1)
    assert g.n.tolist() == pytest.approx([30.0])
    assert tr.reference_values(g)[0] == pytest.approx(30 * 2 * 0.5)
    assert tr.Game.from_dict(d).n.tolist() == [25.0]
    for bad in (0.0, 1.5):
        with pytest.raises(ValueError, match="sample size"):
            tr.Game.from_dict(d, bad)


def test_truth_command_records_the_sample_size(tmp_path):
    for name, obj in (("game", GAME), ("domains", domains().model_dump(mode="json", exclude_none=True)),
                      ("defs", defs(sense2="minimise").model_dump(mode="json", exclude_none=True))):
        (tmp_path / f"{name}.yaml").write_text(yaml.safe_dump(obj), encoding="utf-8")
    argv = [str(tmp_path / f"{n}.yaml") for n in ("game", "domains", "defs")]
    argv += ["--eps", "0.5", "--delta", "1,0.1", "--points", "2", "--int-step", "100",
             "--sample-size", "0.1", "--out", str(tmp_path / "truth.yaml")]
    assert tr.main(argv) == 0
    t = tr.Truth.load(tmp_path / "truth.yaml")
    assert t.inputs["sample_size"] == 0.1
    assert t.reference[0] == pytest.approx(tr.reference_values(tr.Game.from_dict(GAME, 0.1))[0])


# ----- BR, W, O, Q on a tiny grid -----

def test_best_responses_and_worst_mask():
    assert tr.best_responses(np.array([1.0, 0.9, 0.5]), 0.1).tolist() == [True, True, False]
    assert tr.best_responses(np.array([1.0, 0.9, 0.5]), 0.0).tolist() == [True, False, False]
    F = np.array([[1.0, 1.0], [2.0, 0.0], [0.0, 0.0], [2.0, 2.0], [2.0, 2.0]])
    # the worst for the municipality are the maximal points: only the two copies of (2, 2)
    assert tr.worst_mask(F).tolist() == [False, False, False, True, True]
    F = np.array([[3.0, 0.0], [0.0, 3.0], [1.0, 1.0]])
    assert tr.worst_mask(F).tolist() == [True, True, True]


def test_truth_on_a_tiny_grid_matches_brute_force():
    d = KnobDomains(experiment="t", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="service_area", type="zones", choices=["centre", "inner"]),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=40),
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small", "large"]),
        KnobDomain(knob="fare", type="real", dimension=2, lower=[0.0, 0.0], upper=[3.0, 1.0]),
    ])
    t = tr.compute_truth(GAME, d, defs(bound=1e6), eps=0.0, deltas=[0.1, 0.1], points=2, int_step=20)
    assert len(t.policies) == 2 * 4                     # 2 taxes, 4 subsets
    g = tr.Game.from_dict(GAME)
    ref = tr.reference_values(g)
    mapping = tr.Mapping.from_definitions(defs(bound=1e6))
    o_knobs = tr.knob_grid(d, "operator", {"default": 2}, 20)
    assert len(o_knobs) == 3 * 2 * 4                    # fleet 0, 20, 40; two types; 2 x 2 fares
    for row in t.policies:
        pol = tr.policy_from_knobs(row["knobs"], d, g)
        best, outs = -math.inf, []
        for k in o_knobs:                               # one strategy at a time
            o = tr.evaluate(g, pol, tr.operators_from_knobs([k], d, g))
            best = max(best, float(o.profit[0]))
        for k in o_knobs:
            o = tr.evaluate(g, pol, tr.operators_from_knobs([k], d, g))
            if o.profit[0] >= best - 1e-9:
                outs.append(mapping.objectives(o, ref)[0])
        outs = np.array(outs)
        worst = [p for p in outs if not any((p <= q).all() and (p != q).any() for q in outs)]
        got = np.array(row["outcomes"])
        assert sorted(set(map(tuple, got.round(9) + 0.0))) == sorted(set(map(tuple, np.array(worst).round(9) + 0.0)))
        assert row["feasible"]
    # a reference-run sanity check: the empty service area gives the reference outcome (0, 0)
    empty = [r for r in t.policies if r["knobs"]["service_area"] == []]
    assert all(np.allclose(r["outcomes"], 0.0) for r in empty)


def test_constraint_cuts_q():
    d = KnobDomains(experiment="t", knobs=[
        KnobDomain(knob="incentives", type="real", dimension=2, lower=0.0, upper=2.0, form="flat_per_trip"),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=40),
        KnobDomain(knob="vehicle_type", type="categorical", choices=["small"], fixed_value="small"),
        KnobDomain(knob="fare", type="real", dimension=2, lower=[0.0, 0.0], upper=[3.0, 1.0]),
    ])
    t = tr.compute_truth(GAME, d, defs(bound=0.0), eps=0.0, deltas=[0.1, 0.1], points=3, int_step=20)
    # the policy without incentives has no spending, so it is feasible; the largest incentives are not
    by = {(tuple(r["knobs"]["incentives"])): r["feasible"] for r in t.policies}
    assert by[(0.0, 0.0)] is True
    assert by[(2.0, 2.0)] is False


# ----- the empty service area -----

def test_an_empty_service_area_has_only_the_fleet_of_0_vehicles():
    g = tr.Game.from_dict(GAME)
    ops = tr.Operators(np.array([0, 0, 50]), ["small", "large", "small"], np.array([1.0, 2.0, 1.0]),
                       np.array([0.5, 0.5, 0.5]))
    mapping = tr.Mapping.from_definitions(defs(bound=1e6))
    ref = tr.reference_values(g)
    empty = tr.analyse_policy(g, mapping, ref, tr.Policy(0.5, 0.0, 0.0, ()), ops, eps=1e12)
    assert empty.n_br == 2 and empty.best_profit == 0.0 and empty.outcomes.tolist() == [[0.0, 0.0]]
    assert tr.strategies_at(tr.Policy(0.0, 0.0, 0.0, ()), ops).fleet.tolist() == [0, 0]
    with_area = tr.analyse_policy(g, mapping, ref, tr.Policy(0.5, 0.0, 0.0, ("centre",)), ops, eps=1e12)
    assert with_area.n_br == 3


def test_the_truth_uses_only_the_fleet_of_0_at_an_empty_area():
    d = domains()
    t = tr.compute_truth(GAME, d, defs(bound=1e9), eps=1e12, deltas=[1.0, 0.1], points=2, int_step=50)
    n_empty = len(tr.knob_grid(d, "operator", {"default": 2}, 50)) // 3           # fleet 0, 50, 100
    empty = [r for r in t.policies if r["knobs"]["service_area"] == []]
    assert empty and all(r["n_br"] == n_empty for r in empty)


def test_an_empty_area_needs_a_fleet_of_0_in_the_domain():
    d = domains()
    d.knobs[4] = KnobDomain(knob="fleet_size", type="integer", lower=10, upper=100)
    with pytest.raises(ValueError, match="domain of fleet_size must contain 0"):
        tr.compute_truth(GAME, d, defs(bound=1e9), eps=0.5, deltas=[1.0, 0.1], points=2, int_step=50)
    g = tr.Game.from_dict(GAME)
    ops = tr.Operators(np.array([10]), ["small"], np.zeros(1), np.zeros(1))
    with pytest.raises(ValueError, match="domain of fleet_size must contain 0"):
        tr.analyse_policy(g, tr.Mapping.from_definitions(defs()), tr.reference_values(g),
                          tr.Policy(0.0, 0.0, 0.0, ()), ops, eps=0.5)


# ----- the metrics by their provider -----

def test_swapped_objectives_keep_their_values_under_their_names():
    d = domains()
    straight = defs(bound=1500.0)
    swapped = straight.model_copy(update={"metrics": [straight.metrics[i] for i in (1, 0, 2)]})
    a, b = (tr.compute_truth(GAME, d, x, eps=0.5, deltas=[1.0, 0.1], points=2, int_step=50)
            for x in (straight, swapped))
    assert b.objective_names == ["util_low", "car_km"] and b.objective_sign == [-1.0, 1.0]
    assert any(r["n_br"] and np.any(r["outcomes"]) for r in a.policies)
    for x, y in zip(a.policies, b.policies):
        assert sorted(map(tuple, np.array(y["outcomes"])[:, ::-1])) == sorted(map(tuple, x["outcomes"]))
        assert x["feasible"] == y["feasible"]


@pytest.mark.parametrize("index, role", [(0, "objective"), (2, "constraint")])
def test_the_true_answer_refuses_a_money_flow_metric(index, role):
    d = defs()
    d.metrics[index] = MetricDefinition(name="budget", money_flow="B", sense="maximise", role=role,
                                        bound=1.0 if role == "constraint" else None)
    with pytest.raises(ValueError, match="metric 'budget' has money_flow: B, which the true answer does not support"):
        tr.Mapping.from_definitions(d)


def test_one_objective_alone_is_the_one_of_its_provider():
    one = defs()
    one.metrics = one.metrics[1:]                              # the utility of low income and the constraint
    mapping = tr.Mapping.from_definitions(one)
    assert mapping.objective_names == ["util_low"] and mapping.objective_index == [1]


@pytest.mark.parametrize("index, update, message", [
    (0, {"provider": "x:Y"}, "objective 'car_km' has an unknown provider"),
    (1, {"provider": "zrt.game.providers:CarVehicleKm"}, "objective 'util_low' has the provider of another"),
    (2, {"provider": "x:Y"}, "constraint 'spending' has an unknown provider"),
    (None, {"name": "spending_2"}, "constraint 'spending_2' is a second constraint"),
])
def test_the_truth_refuses_a_metric_that_it_does_not_know(index, update, message):
    d = defs()
    if index is None:
        d.metrics.append(d.metrics[2].model_copy(update=update))
    else:
        d.metrics[index] = d.metrics[index].model_copy(update=update)
    with pytest.raises(ValueError, match=message) as error:
        tr.Mapping.from_definitions(d)
    for name in ("CarVehicleKm", "MoneyUtility", "NetSpending"):
        assert name in str(error.value)


# ----- P_eps and P_{eps,delta} -----

A = np.array([[0.0, 0.0]])
B = np.array([[1.0, 1.0]])
C = np.array([[2.0, 0.0], [0.0, 2.0]])


def test_set_order_matrix():
    M = tr.set_order_matrix([A, B, C])
    assert M[0].tolist() == [True, True, True]          # A is below everything
    assert M[1].tolist() == [False, True, False]        # (1, 1) is not below (2, 0) or (0, 2)
    assert M[2].tolist() == [False, False, True]


def test_pareto_sets():
    assert tr.pareto_sets([A, B, C]) == [0]
    assert tr.pareto_sets([B, C]) == [0, 1]             # incomparable
    assert tr.pareto_sets([B, B.copy()]) == [0, 1]      # equal sets do not beat each other
    assert tr.pareto_sets([]) == []


def test_tolerance_front_contains_the_front():
    X = np.array([[1.0, 1.0]])
    Y = np.array([[1.05, 1.0]])
    assert tr.pareto_sets([X, Y]) == [0]                # X is strictly below Y
    both = tr.pareto_sets([X, Y], np.array([0.1, 0.1]))
    assert both == [0, 1]                               # a shift of 0.1 leaves X no longer below Y
    assert set(tr.pareto_sets([X, Y])) <= set(both)
    # a finite set never beats itself
    S = np.array([[0.0, 0.0], [1.0, 0.0]])
    assert tr.pareto_sets([S], np.array([0.1, 0.1])) == [0]
    assert not tr.set_order_matrix([S + np.array([0.1, 0.0]), S])[0, 1]
    # a clear gap is still beaten
    far = np.array([[5.0, 5.0]])
    assert tr.pareto_sets([X, far], np.array([0.1, 0.1])) == [0]


def test_tolerance_boundary_and_no_self_beating():
    A = np.array([[0.0, 0.0]])
    B = np.array([[0.5, 0.0]])
    assert tr.pareto_sets([A, B], np.array([0.5, 0.5])) == [0]          # A is below B and max A_1 + 0.5 <= max B_1
    assert tr.pareto_sets([A, B], np.array([0.51, 0.51])) == [0, 1]     # just beyond the boundary
    rng = np.random.default_rng(1)
    for _ in range(20):
        S = rng.random((rng.integers(1, 5), 2))
        assert tr.pareto_sets([S], np.array([0.01, 0.01])) == [0]


def test_tolerance_front_contains_the_front_on_random_sets():
    rng = np.random.default_rng(0)
    sets = [rng.random((rng.integers(1, 4), 2)) for _ in range(30)]
    p = set(tr.pareto_sets(sets))
    for dlt in ([0.05, 0.05], [0.2, 0.01]):
        assert p <= set(tr.pareto_sets(sets, np.array(dlt)))


# ----- the hypervolume -----

def test_hypervolume_of_known_sets():
    pytest.importorskip("botorch")      # the hypervolume of zrt.game.compare is BoTorch's
    assert cmp.hypervolume([[1, 1]], [3, 3]) == pytest.approx(4.0)
    assert cmp.hypervolume([[1, 2], [2, 1]], [3, 3]) == pytest.approx(3.0)
    assert cmp.hypervolume([[1, 2], [2, 1], [2.5, 2.5]], [3, 3]) == pytest.approx(3.0)   # dominated point
    assert cmp.hypervolume([[4, 1]], [3, 3]) == 0.0                                      # outside the reference
    assert cmp.hypervolume([[0, 0, 0]], [1, 2, 3]) == pytest.approx(6.0)


# ----- the comparison -----

def _result_from_truth(t: tr.Truth, eps: float, bad_responses: bool = False, which: str = "in_P") -> SearchResult:
    """An exact estimate of the rows of the truth for which `which` holds; all of them form the front."""
    d = KnobDomains.model_validate(t.inputs["domains"])
    g = tr.Game.from_dict(t.inputs["game"])
    ops, o_knobs = tr.operator_grid_from_truth(t)
    policies, evals = [], []
    for row in t.policies:
        if not (not row["feasible"] if which == "infeasible" else row[which]):
            continue
        out = tr.evaluate(g, tr.policy_from_knobs(row["knobs"], d, g), ops)
        idx = int(np.argmin(out.profit)) if bad_responses else int(np.argmax(out.profit))
        resp = Strategy(knobs=o_knobs[idx], forms={"fare": "base_plus_distance"})
        pol = Strategy(knobs=row["knobs"], forms={"incentives": "flat_per_trip"})
        policies.append(PolicyEstimate(policy=pol, best_responses=[resp], worst_responses=[resp],
                                       worst_outcomes=row["outcomes"], feasible=row["feasible"]))
        evals.append(Evaluation(run_id=f"r{len(evals)}", profile=Profile(municipality=pol, operator=resp),
                                status="completed", objectives=row["outcomes"][0], constraints=[0.0], profit=0.0))
    return SearchResult(experiment="t", epsilon=eps, delta=t.inputs["deltas"], objective_names=t.objective_names,
                        constraint_names=["spending"], evaluations=evals, policies=policies,
                        front=list(range(len(policies))))


@pytest.fixture(scope="module")
def small_truth() -> tr.Truth:
    return tr.compute_truth(GAME, domains(), defs(bound=1500.0, sense2="minimise"), eps=0.5, deltas=[1.0, 0.1],
                            points={"default": 3}, int_step=50)


def test_truth_sets_are_nested(small_truth):
    rows = small_truth.policies
    assert any(r["in_P"] for r in rows)
    assert all(r["feasible"] for r in rows if r["in_P"])
    assert all(r["in_P_delta"] for r in rows if r["in_P"])
    assert sum(r["in_P_delta"] for r in rows) <= sum(r["feasible"] for r in rows)


def test_truth_file_round_trip(small_truth, tmp_path):
    small_truth.save(tmp_path / "truth.yaml")
    back = tr.Truth.load(tmp_path / "truth.yaml")
    assert back.policies == small_truth.policies and back.profit_range == small_truth.profit_range


def test_compare_exact_estimate_passes(small_truth, tmp_path):
    pytest.importorskip("botorch")
    res = _result_from_truth(small_truth, 0.5, which="in_P_delta")
    rep = cmp.compare(res, small_truth, 1.0)
    assert rep["best_response_share"] == 1.0 and rep["front_in_true_Q"]
    assert rep["hypervolume_ratio"] == pytest.approx(1.0)
    assert rep["hypervolume_pass"] and rep["best_response_pass"]
    # command line: report and figure; the sample size comes from the experiment file beside the search result
    dump_yaml(res, tmp_path / "result.yaml")
    small_truth.save(tmp_path / "truth.yaml")
    args = [str(tmp_path / "result.yaml"), str(tmp_path / "truth.yaml"), str(tmp_path / "out")]
    with pytest.raises(ValueError, match="sample size of the search is unknown"):
        cmp.main(args)
    experiment = load_yaml(EXPERIMENT, Experiment)
    (tmp_path / "inputs").mkdir()
    dump_yaml(experiment, tmp_path / "inputs" / "experiment.yaml")
    assert cmp.main(args) == 0
    assert (tmp_path / "out" / "report.yaml").exists()
    experiment.run_settings.sample_size = 0.1
    dump_yaml(experiment, tmp_path / "other.yaml")
    with pytest.raises(ValueError, match="sample size"):
        cmp.main(args + ["--experiment", str(tmp_path / "other.yaml")])


def test_compare_flags_bad_responses(small_truth):
    pytest.importorskip("botorch")
    bad = cmp.compare(_result_from_truth(small_truth, 0.5, bad_responses=True), small_truth, 1.0)
    assert bad["best_response_share"] < 0.9 and not bad["best_response_pass"]
    # an estimated front of one policy has a hypervolume at most that of the true front
    res = _result_from_truth(small_truth, 0.5)
    res.front = res.front[:1]
    assert cmp.compare(res, small_truth, 1.0)["hypervolume_ratio"] <= 1.0 + 1e-9


def test_compare_flags_an_infeasible_policy_in_the_front(small_truth):
    pytest.importorskip("botorch")
    res = _result_from_truth(small_truth, 0.5)
    assert cmp.compare(res, small_truth, 1.0)["front_in_true_Q"]
    bad = _result_from_truth(small_truth, 0.5, which="infeasible")
    assert bad.policies, "the grid needs a policy outside Q_eps"
    res.front = res.front + [len(res.policies)]
    res.policies = res.policies + bad.policies[:1]
    assert not cmp.compare(res, small_truth, 1.0)["front_in_true_Q"]


def test_an_infeasible_front_policy_adds_no_hypervolume(small_truth):
    pytest.importorskip("botorch")
    bad = _result_from_truth(small_truth, 0.5, which="infeasible")
    rep = cmp.compare(bad, small_truth, 1.0)
    # the case is sharp only if the infeasible outcomes would add hypervolume
    assert cmp.hypervolume(cmp._largest(rep["_sets"]["est"], 2), rep["hypervolume_reference_point"]) > 0
    assert rep["hypervolume_estimated_front"] == 0.0 and rep["hypervolume_ratio"] == 0.0


def test_the_hypervolume_share_is_over_the_tolerance_front(small_truth):
    pytest.importorskip("botorch")
    # P_eps cut to one of its policies, so that its hypervolume is smaller than that of P_{eps,delta}
    t = copy.deepcopy(small_truth)
    keep = next(r for r in t.policies if r["in_P"])
    for row in t.policies:
        row["in_P"] = row is keep
    rep = cmp.compare(_result_from_truth(t, 0.5, which="in_P_delta"), t, 1.0)
    assert rep["hypervolume_true_P"] < rep["hypervolume_true_P_delta"]
    assert rep["hypervolume_ratio"] == pytest.approx(1.0)


@pytest.mark.parametrize("change, name", [
    ({"epsilon": 0.6}, "epsilon"), ({"delta": [1.0, 0.2]}, "delta"), ({"delta": None}, "delta"), ({}, "sample size"),
])
def test_compare_refuses_another_epsilon_delta_or_sample_size(small_truth, change, name):
    res = _result_from_truth(small_truth, 0.5).model_copy(update=change)
    with pytest.raises(ValueError, match=f"the {name} of the search result"):
        cmp.compare(res, small_truth, 1.0 if change else 0.1)


def test_compare_refuses_a_truth_without_sample_size(small_truth):
    t = copy.deepcopy(small_truth)
    del t.inputs["sample_size"]
    with pytest.raises(ValueError, match="records no sample size"):
        cmp.compare(_result_from_truth(small_truth, 0.5), t, 1.0)


def test_compare_refuses_other_names_of_the_metrics(small_truth):
    res = _result_from_truth(small_truth, 0.5)
    for change, name in (({"objective_names": ["util_low", "car_km"]}, "objectives"),
                         ({"constraint_names": ["other"]}, "constraints")):
        with pytest.raises(ValueError, match=f"the {name} of the search result"):
            cmp.compare(res.model_copy(update=change), small_truth, 1.0)


def test_compare_refuses_a_truth_without_the_bound(small_truth):
    t = copy.deepcopy(small_truth)
    assert t.inputs["constraint_bound"] == [1500.0]
    del t.inputs["constraint_bound"]
    with pytest.raises(ValueError, match="records no bound.*compute it again"):
        cmp.compare(_result_from_truth(small_truth, 0.5), t, 1.0)


def _copies(folder: Path, game: dict, metrics: MetricDefinitions) -> Path:
    """The folder `inputs/` of a results folder, with the two files that the comparison checks."""
    folder.mkdir(exist_ok=True)
    (folder / "game.yaml").write_text(yaml.safe_dump(game), encoding="utf-8")
    dump_yaml(metrics, folder / "metric_definitions.yaml")
    return folder


def test_compare_checks_the_copies_of_the_inputs(small_truth, tmp_path):
    pytest.importorskip("botorch")
    res = _result_from_truth(small_truth, 0.5)
    right = defs(bound=1500.0, sense2="minimise")
    folder = _copies(tmp_path / "inputs", GAME, right)
    assert cmp.compare(res, small_truth, 1.0, folder)["unchecked_inputs"] == []
    assert cmp.compare(res, small_truth, 1.0)["unchecked_inputs"] == ["game.yaml", "metric_definitions.yaml"]
    other_game = copy.deepcopy(GAME)
    other_game["vat_rate"] = 0.2
    swapped = right.model_copy(deep=True)
    swapped.metrics[0].provider, swapped.metrics[1].provider = right.metrics[1].provider, right.metrics[0].provider
    for game, metrics, message in (
            (other_game, right, "differs from that of the truth in: vat_rate"),
            (GAME, defs(bound=1400.0, sense2="minimise"), "bound of the constraint.*1400.*1500"),
            (GAME, defs(bound=1500.0, sense2="maximise"), "objective senses"),
            (GAME, swapped, "objective providers")):
        with pytest.raises(ValueError, match=message):
            cmp.compare(res, small_truth, 1.0, _copies(folder, game, metrics))


def test_compare_command_says_what_it_did_not_check(small_truth, tmp_path, capsys):
    pytest.importorskip("botorch")
    dump_yaml(_result_from_truth(small_truth, 0.5), tmp_path / "result.yaml")
    small_truth.save(tmp_path / "truth.yaml")
    dump_yaml(load_yaml(EXPERIMENT, Experiment), tmp_path / "experiment.yaml")
    args = [str(tmp_path / "result.yaml"), str(tmp_path / "truth.yaml"), str(tmp_path / "out"),
            "--experiment", str(tmp_path / "experiment.yaml")]
    assert cmp.main(args) == 0                                  # no folder inputs/ beside the result
    out = capsys.readouterr().out
    assert "not checked against the truth" in out
    assert "worst case found" in out and "missed break of the bound" in out
    _copies(tmp_path / "inputs", GAME, defs(bound=1500.0, sense2="minimise"))
    assert cmp.main(args) == 0
    assert "not checked" not in capsys.readouterr().out
    _copies(tmp_path / "inputs", GAME, defs(bound=10.0, sense2="minimise"))
    with pytest.raises(ValueError, match="bound of the constraint"):
        cmp.main(args)


def test_the_hypervolume_uses_the_largest_values_of_each_policy(small_truth):
    pytest.importorskip("botorch")
    two_points = np.array([[0.0, 2.0], [2.0, 0.0]])
    assert cmp._largest([two_points, np.array([[1.0, 1.0]])], 2).tolist() == [[2.0, 2.0], [1.0, 1.0]]
    rep = cmp.compare(_result_from_truth(small_truth, 0.5), small_truth, 1.0)
    ref = rep["hypervolume_reference_point"]
    for key, flag in (("hypervolume_true_P", "in_P"), ("hypervolume_true_P_delta", "in_P_delta")):
        corners = [np.max(r["outcomes"], axis=0) for r in small_truth.policies if r[flag]]
        assert rep[key] == pytest.approx(cmp.hypervolume(corners, ref))


def test_the_worst_case_needs_every_worst_outcome_and_the_break_of_the_bound():
    true = tr.PolicyOutcome(n_br=2, outcomes=np.array([[1.0, 0.0], [0.0, 1.0]]), feasible=False, best_profit=0.0)
    F = np.array([[1.0, 0.0], [0.0, 0.5]])
    ok, broken = np.array([[-1.0], [-1.0]]), np.array([[-1.0], [1.0]])
    assert cmp._worst_case(true, F, broken, np.array([0.0, 0.5])) == (True, True)
    assert cmp._worst_case(true, F, ok, np.array([0.0, 0.5])) == (True, False)
    assert cmp._worst_case(true, F, broken, np.zeros(2)) == (False, True)
    assert cmp._worst_case(true, true.outcomes - 1e-13, broken, np.zeros(2)) == (True, True)
    assert cmp._worst_case(true, np.zeros((0, 2)), np.zeros((0, 1)), np.zeros(2)) == (False, False)
    true.feasible = True
    assert cmp._worst_case(true, F, ok, np.array([0.0, 0.5])) == (True, True)


def test_compare_counts_the_worst_cases_found(small_truth):
    pytest.importorskip("botorch")
    g = tr.Game.from_dict(small_truth.inputs["game"])
    d = KnobDomains.model_validate(small_truth.inputs["domains"])
    ops, o_knobs = tr.operator_grid_from_truth(small_truth)
    res = _result_from_truth(small_truth, 0.5, which="infeasible")
    res.policies, res.front = res.policies[:3], []
    for est in res.policies:                                  # all true eps-best responses of each policy
        pol = tr.policy_from_knobs(est.policy.knobs, d, g)
        strategies = tr.strategies_at(pol, ops)
        mask = tr.best_responses(tr.evaluate(g, pol, strategies).profit, 0.5)
        rows = [k for k in o_knobs if pol.zones or k["fleet_size"] == 0]
        est.best_responses = [Strategy(knobs=rows[i], forms={"fare": "base_plus_distance"}) for i in mask.nonzero()[0]]
    rep = cmp.compare(res, small_truth, 1.0)
    assert rep["worst_case_share"] == 1.0 and rep["n_policies_worst_case_found"] == 3
    assert rep["n_policies_missed_break_of_bound"] == 0 and rep["best_response_share"] == 1.0
    res.policies[0].best_responses = []
    rep = cmp.compare(res, small_truth, 1.0)
    assert rep["n_policies_worst_case_found"] == 2 and rep["n_policies_missed_break_of_bound"] == 1
    assert rep["worst_case_share"] == pytest.approx(2 / 3)
    assert rep["policies"][0]["missed_break_of_bound"] and not rep["policies"][0]["worst_case_found"]


def test_figure_is_written(small_truth, tmp_path):
    pytest.importorskip("matplotlib")
    pytest.importorskip("botorch")
    rep = cmp.compare(_result_from_truth(small_truth, 0.5), small_truth, 1.0)
    assert cmp.plot_fronts(rep, small_truth, tmp_path / "f.png")
    assert (tmp_path / "f.png").stat().st_size > 0


def test_example_sized_grid_runs_fast():
    t0 = time.time()
    t = tr.compute_truth(GAME, domains(), defs(bound=1500.0, sense2="minimise"), eps=0.5, deltas=[1.0, 0.1],
                         points={"default": 5, "incentives": 3}, int_step=10)
    assert len(t.policies) == 5 * 9 * 8
    assert time.time() - t0 < 120
