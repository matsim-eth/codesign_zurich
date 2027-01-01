"""Tests of the test game: closed form, game host, providers, and one end-to-end experiment (invented values only)."""
from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from zrt.builder import RunBuilder
from zrt.cli import main
from zrt.data import (Experiment, KnobDomains, MetricDefinitions, PersonalSettings, Profile, RunFile, RunRecord,
                      SearchResult, Strategy, dump_yaml, from_yaml_text, load_yaml)
from zrt.executor import Orchestrator, RunExecutor
from zrt.flow import EvaluationFile, ExperimentFlow, PendingBatch
from zrt.game import FLEET_FILE, PERSONS_FILE, GameRun, expected, load_game, sample_counts, simulate, stream_seed, systematic
from zrt.game.appliers import game_registry
from zrt.game.host import GAME_CODE_VERSION, GAME_MODEL_TAG, GameHost, prepare_game
from zrt.hosts import CommandResult, LocalHost
from zrt.executor.slurm import map_state, parse_sacct
from zrt.metrics import MetricExtractor, RunOutputs

EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "game"
GAME = load_game(EXAMPLES / "game.yaml")

POLICY = dict(tax=0.15, d_pt=0.5, d_rt=1.0, zones=frozenset({"centre", "inner"}), fleet=30, vehicle_type="large",
              f1=3.0, f2=0.6)


def game_run(seed: int = 0, s: float = 1.0, **kw) -> GameRun:
    return GameRun(sample_size=s, seed=seed, **{**POLICY, **kw})


def test_a_fleet_of_0_vehicles_has_no_money_flow_of_the_operator_whatever_the_rates():
    run = game_run(fleet=0, tax=5.0, d_pt=2.0, d_rt=2.0, f1=9.0, f2=9.0)
    flows = expected(GAME, run).flows
    assert [flows[k] for k in ("R", "C", "T", "S")] == [0.0, 0.0, 0.0, 0.0]
    fleet = simulate(GAME, run).fleet.iloc[0]
    assert fleet["fleet_size"] == 0
    assert fleet["rides"] == 0 and fleet["ride_km"] == 0.0 and fleet["empty_km"] == 0.0


# -- the game file and the sampling ---------------------------------------------------------------------------

def test_game_file_has_36_classes_and_about_3000_persons():
    assert len(GAME.classes) == 36
    assert 2900 <= GAME.n_persons <= 3100
    assert {(c.origin, c.destination, c.income, c.car) for c in GAME.classes} == {
        (o, d, g, k) for o in GAME.zones for d in GAME.zones for g in ("low", "high") for k in (True, False)}


def test_sample_counts_are_ceilings_and_persons_do_not_depend_on_the_seed():
    assert sample_counts(GAME, 1.0) == [c.persons for c in GAME.classes]
    small = sample_counts(GAME, 0.1)
    assert small == [math.ceil(round(0.1 * c.persons, 9)) for c in GAME.classes]
    ids = [set(simulate(GAME, game_run(seed, s=0.1)).persons["person_id"]) for seed in (1, 2, 3)]
    assert ids[0] == ids[1] == ids[2] and len(ids[0]) == sum(small)
    full = set(simulate(GAME, game_run(1)).persons["person_id"])
    assert ids[0] <= full                      # a smaller sample is a subset of a larger one


def test_reference_run_has_no_robotaxi_and_no_policy():
    ref = simulate(GAME, game_run(reference=True, tax=0.0, d_pt=0.0, d_rt=0.0, zones=frozenset(), fleet=0))
    assert set(ref.persons["mode"]) <= {"car", "pt"}
    assert ref.persons.loc[~ref.persons["car_available"], "mode"].eq("pt").all()
    assert ref.fleet.iloc[0]["rides"] == 0 and ref.fleet.iloc[0]["fleet_size"] == 0
    # the reference ignores a policy that is set on it
    e = expected(GAME, game_run(reference=True))
    assert e.counts["rt"] == 0 and e.flows["I"] == 0 and e.flows["C"] == 0


def test_robotaxi_needs_both_ends_in_the_service_area_and_a_fleet():
    for r in (game_run(), game_run(fleet=0), game_run(zones=frozenset())):
        modes = simulate(GAME, r).persons
        rt = modes[modes["mode"] == "rt"]
        if r.fleet == 0 or not r.zones:
            assert rt.empty
        else:
            assert len(rt) > 0 and rt["origin"].isin(r.zones).all() and rt["destination"].isin(r.zones).all()
    cars = simulate(GAME, game_run()).persons
    assert cars.loc[cars["mode"] == "car", "car_available"].all()


def test_same_seed_same_outcome_other_seed_other_outcome():
    a, b, c = (simulate(GAME, game_run(seed)).persons for seed in (5, 5, 6))
    pd.testing.assert_frame_equal(a, b)
    assert not a["mode"].equals(c["mode"])


def test_a_sampled_person_takes_the_mode_of_largest_utility_plus_noise():
    run = game_run(3)
    sim = simulate(GAME, run).persons
    xi = np.random.default_rng(stream_seed(run)).gumbel(0.0, 1.0, size=(len(sim), 3))
    cls = sim["class_id"].to_numpy()
    for i in (0, 100, 500, 1500, len(sim) - 1):
        v = systematic(GAME, run, GAME.classes[cls[i]])
        score = {m: v[m] + xi[i, ("car", "pt", "rt").index(m)] for m in v}
        best = max(score, key=score.get)
        assert sim.iloc[i]["mode"] == best
        beta = GAME.utility.beta_cost[GAME.classes[cls[i]].income]
        assert sim.iloc[i]["money_utility"] == pytest.approx(score[best] / beta)


def test_random_stream_depends_on_seed_and_design_and_is_reproducible():
    mode = lambda r: simulate(GAME, r).persons["mode"].to_numpy()
    base = game_run(4, s=0.5)
    assert stream_seed(base) == stream_seed(game_run(4, s=0.5)) and (mode(base) == mode(game_run(4, s=0.5))).all()
    assert stream_seed(base) != stream_seed(game_run(5, s=0.5))                 # another seed, same design
    assert (mode(base) != mode(game_run(5, s=0.5))).any()
    other = game_run(4, s=0.5, f1=3.1)                                           # same seed, another design
    assert stream_seed(base)[1] != stream_seed(other)[1] and stream_seed(base)[0] == stream_seed(other)[0]
    ra, rb = (np.random.default_rng(stream_seed(r)).gumbel(size=200) for r in (base, other))
    assert abs(np.corrcoef(ra, rb)[0, 1]) < 0.25                                 # unrelated draws, not frozen noise
    assert stream_seed(base) == stream_seed(game_run(4, s=0.5, zones=frozenset(["inner", "centre"])))
    ids = lambda r: set(simulate(GAME, r).persons["person_id"])
    assert ids(base) == ids(other)                                               # the persons stay fixed


# -- the closed form ------------------------------------------------------------------------------------------

def statistics(sim, run: GameRun) -> dict[str, float]:
    """The quantities of one simulated run, from its tables, with the formulas of the spec (no provider)."""
    p, f = sim.persons, sim.fleet.iloc[0]
    rt, eta, vat = p[p["mode"] == "rt"], GAME.empty_km_share, GAME.vat_rate
    vt = GAME.vehicle_types[run.vehicle_type]
    km = (1 + eta) * f["ride_km"]
    T, I = run.tax * km, run.d_pt * (p["mode"] == "pt").sum() + run.d_rt * len(rt)
    R = (run.f1 + run.f2 * rt["length_km"]).sum() / (1 + vat)
    C = vt.cost_per_vehicle_day * run.sample_size * run.fleet + vt.cost_per_km * km
    return {"car_km": p.loc[p["mode"] == "car", "length_km"].sum(), "rides": float(len(rt)),
            "ride_km": f["ride_km"], "utility_low": p.loc[p["income"] == "low", "money_utility"].mean(),
            "T": T, "I": float(I), "R": R, "C": C, "Pi": R - C - T}


@pytest.mark.parametrize("policy", [{}, {"zones": frozenset({"centre", "inner", "outer"}), "fleet": 12, "tax": 0.0}])
def test_closed_form_is_the_mean_over_2000_seeds(policy):
    s = 0.1
    run = game_run(s=s, **policy)
    seeds = 2000
    stats = pd.DataFrame([statistics(simulate(GAME, game_run(k, s=s, **policy)), run) for k in range(seeds)])
    e = expected(GAME, run)
    want = {"car_km": e.car_km, "rides": e.rides, "ride_km": e.ride_km, "utility_low": e.mean_utility("low"),
            "T": e.flows["T"], "I": e.flows["I"], "R": e.flows["R"], "C": e.flows["C"],
            "Pi": e.flows["R"] - e.flows["C"] - e.flows["T"]}
    for name, value in want.items():
        se = stats[name].std(ddof=1) / math.sqrt(seeds)
        assert abs(stats[name].mean() - value) <= 3 * max(se, 1e-9), (name, stats[name].mean(), value, se)
    assert e.counts["car"] + e.counts["pt"] + e.counts["rt"] == pytest.approx(sum(sample_counts(GAME, s)))
    assert stats["I"].std() > 0 and stats["car_km"].std() > 0         # the seed does change the outcome


def test_closed_form_money_flows_are_divided_by_s():
    e = expected(GAME, game_run(s=0.5))
    flows = e.money_flows()
    assert flows["T"] == pytest.approx(e.flows["T"] / 0.5) and flows["B"] == pytest.approx(flows["T"] - flows["I"])
    assert flows["Pi"] == pytest.approx(flows["R"] - flows["C"] - flows["T"])
    assert e.net_spending() == pytest.approx(-flows["B"])


# -- the providers --------------------------------------------------------------------------------------------

def test_providers_on_the_written_outputs(tmp_path):
    run = game_run(7, s=0.5)
    sim = simulate(GAME, run)
    sim.persons.to_csv(tmp_path / PERSONS_FILE, index=False)
    sim.fleet.to_csv(tmp_path / FLEET_FILE, index=False)
    outputs = RunOutputs(tmp_path, "r", 0.5)
    from zrt.game import providers as P
    from zrt.data import RunSettings

    knobs_m = {"tax_rates": run.tax, "incentives": [run.d_pt, run.d_rt], "service_area": sorted(run.zones)}
    knobs_o = {"fleet_size": run.fleet, "vehicle_type": run.vehicle_type, "fare": [run.f1, run.f2]}
    rf = RunFile(run_id="r", experiment="game", scenario={"model_tag": "game-v1"},
                 municipality=Strategy(knobs=knobs_m, forms={"incentives": "flat_per_trip"}),
                 operator=Strategy(knobs=knobs_o, forms={"fare": "base_plus_distance"}), reference_run="ref",
                 settings=RunSettings(sample_size=0.5, iterations=1, seed=7, code_version="9a3e5c1"))
    st = statistics(sim, run)
    km = P.CarVehicleKm().elements(outputs, {})
    assert km["element"].is_unique and km["value"].sum() == pytest.approx(st["car_km"])
    assert (km.loc[sim.persons["mode"] != "car", "value"] == 0).all()
    mu = P.MoneyUtility().elements(outputs, {})
    assert mu.loc[mu["income"] == "low", "value"].mean() == pytest.approx(st["utility_low"])
    amount = lambda cls: cls().amount(outputs, rf, None, {})
    assert amount(P.Revenue) / (1 + GAME.vat_rate) == pytest.approx(st["R"])
    assert amount(P.OperatingCost) == pytest.approx(st["C"])
    assert amount(P.Tax) == pytest.approx(st["T"])
    assert amount(P.Incentives) == pytest.approx(st["I"])
    assert amount(P.Subsidy) == 0.0
    spend = P.NetSpending().elements(outputs, {})
    assert spend["value"].sum() == pytest.approx(st["I"] - st["T"])


def test_the_budget_of_the_money_flows_equals_the_net_spending_of_the_game(tmp_path):
    run = example_run_file("game-quick-r0000")          # its knobs: the money-flow providers read them
    sim = simulate(GAME, GameRun.from_run_file(run))
    sim.persons.to_csv(tmp_path / PERSONS_FILE, index=False)
    sim.fleet.to_csv(tmp_path / FLEET_FILE, index=False)
    defs = load_yaml(EXAMPLES / "metric_definitions.yaml", MetricDefinitions).model_dump(mode="json")
    defs["metrics"] = [m for m in defs["metrics"] if m["name"] == "net_spending"]
    defs["metrics"].append({"name": "budget", "money_flow": "B", "sense": "maximise", "role": "diagnostic"})
    extractor = MetricExtractor(MetricDefinitions.model_validate(defs))
    rec = extractor.extract(run, RunOutputs(tmp_path, "r", run.settings.sample_size), None)
    assert rec.missing == {} and rec.values["net_spending"].value != 0.0
    assert rec.values["budget"].value == pytest.approx(rec.values["net_spending"].value, rel=1e-12, abs=0.0)


def test_metric_definitions_and_experiment_files_are_valid():
    defs = load_yaml(EXAMPLES / "metric_definitions.yaml", MetricDefinitions)
    assert [m.name for m in defs.objectives()] == ["car_vehicle_km", "low_income_money_utility"]
    assert [m.name for m in defs.constraints()] == ["net_spending"] and defs.constraints()[0].bound is not None
    assert defs.money_flows is not None and defs.money_flows.vat_rate == GAME.vat_rate
    domains = load_yaml(EXAMPLES / "knob_domains.yaml", KnobDomains)
    assert {d.knob for d in domains.free_knobs("municipality")} == {"tax_rates", "incentives", "service_area"}
    assert {d.knob for d in domains.free_knobs("operator")} == {"fleet_size", "vehicle_type", "fare"}
    exp = load_yaml(EXAMPLES / "experiment.yaml", Experiment)
    assert exp.search is not None and exp.search.budget_runs == 24


# -- the game host --------------------------------------------------------------------------------------------

def game_settings(tmp_path: Path) -> PersonalSettings:
    return prepare_game(PersonalSettings(local_cache_dir=str(tmp_path / "cache")), EXAMPLES / "experiment.yaml")


def example_run_file(run_id: str, *, reference: bool = False, seed: int = 1) -> RunFile:
    exp = load_yaml(EXAMPLES / "experiment.yaml", Experiment)
    settings = exp.run_settings.model_copy(update={"seed": seed})
    if reference:
        return RunFile(run_id=run_id, experiment=exp.experiment_id, scenario=exp.reference_scenario, is_reference=True,
                       settings=settings)
    return RunFile(run_id=run_id, experiment=exp.experiment_id, scenario=exp.scenario, reference_run="game-quick-ref",
                   municipality=Strategy(knobs={"tax_rates": 0.1, "subsidy_rates": 0.0, "incentives": [0.5, 1.0],
                                                "service_area": ["centre", "inner"]},
                                         forms={"incentives": "flat_per_trip"}),
                   operator=Strategy(knobs={"fleet_size": 20, "vehicle_type": "small", "fare": [3.0, 0.5],
                                            "start_points": {"rule": "uniform_in_service_area", "params": {}}},
                                     forms={"fare": "base_plus_distance"}), settings=settings)


def test_game_host_answers_sbatch_sacct_and_the_git_checks(tmp_path):
    settings, host = game_settings(tmp_path), GameHost()
    builder = RunBuilder(settings, host, game_registry())
    folder = builder.build(example_run_file("game-quick-r0000"))
    ex = RunExecutor(settings, host, poll_seconds=0, sleep=lambda s: None)
    handle = ex.submit(folder)                      # the executor's own git checks pass: the host answers them
    assert handle.job_id.isdigit() and host.submitted == ["game-quick-r0000"]
    assert ex.state(handle) == "completed"
    record = ex.finish(handle)
    assert record.status == "completed" and record.start_time is not None and record.end_time is not None
    assert record.end_time >= record.start_time and record.start_time.tzinfo is not None
    assert host.exists(f"{folder.outputs_dir}/{PERSONS_FILE}") and host.exists(f"{folder.outputs_dir}/{FLEET_FILE}")
    persons = pd.read_csv(f"{folder.outputs_dir}/{PERSONS_FILE}")
    assert len(persons) == GAME.n_persons
    # a direct answer, without the executor
    res = host.run(f"sbatch --parsable {folder.job_script}")
    assert int(res.stdout) == int(handle.job_id) + 1
    state, start, end = parse_sacct(host.run(f"TZ=UTC sacct -j {res.stdout.strip()} -X -n -P -o State,Start,End").stdout)
    assert map_state(state) == "completed" and start <= end
    assert host.run("git -C /x rev-parse HEAD").stdout.strip() == GAME_CODE_VERSION
    assert host.run("git -C /x describe --tags --exact-match").stdout.strip() == GAME_MODEL_TAG
    assert host.run("sacct -j 4", check=False).returncode == 1       # an unknown job
    queue = host.run('squeue -h -u "$USER" -n zrt-x -o "%i|%T|%o|%k"', login_shell=True, check=False)
    assert queue == CommandResult(0, "", "")                          # the jobs of the game end at once
    assert host.run("echo hello").stdout.strip() == "hello"          # every other command goes to LocalHost
    assert isinstance(host, LocalHost)


def test_game_host_writes_only_the_kept_outputs(tmp_path):
    settings, host = game_settings(tmp_path), GameHost()
    run = example_run_file("game-quick-r0001")
    run = run.model_copy(update={"settings": run.settings.model_copy(update={"outputs_to_keep": [PERSONS_FILE]})})
    folder = RunBuilder(settings, host, game_registry()).build(run)
    RunExecutor(settings, host).run(folder)
    assert host.exists(f"{folder.outputs_dir}/{PERSONS_FILE}") and not host.exists(f"{folder.outputs_dir}/{FLEET_FILE}")


def test_game_host_is_refused_the_version_it_does_not_have(tmp_path):
    settings, host = game_settings(tmp_path), GameHost(code_version="0123456789abcdef")
    folder = RunBuilder(settings, host, game_registry()).build(example_run_file("game-quick-r0002"))
    from zrt.executor.executor import ExecutorError

    with pytest.raises(ExecutorError, match="code_version"):
        RunExecutor(settings, host).submit(folder)


def test_failure_option_fails_a_fraction_of_the_runs_but_never_the_reference(tmp_path):
    settings = game_settings(tmp_path)
    host = GameHost(fail_fraction=0.5, seed=3)
    builder = RunBuilder(settings, host, game_registry())
    ex = RunExecutor(settings, host)
    ref = ex.run(builder.build(example_run_file("game-quick-ref", reference=True)))
    assert ref.status == "completed"
    records = [ex.run(builder.build(example_run_file(f"game-quick-r{i:04d}"))) for i in range(40)]
    failed = [r for r in records if r.status == "failed"]
    assert 10 <= len(failed) <= 30 and all("fail_fraction" in (r.message or "") for r in failed)
    assert all(r.outputs is not None for r in records if r.status == "completed")
    assert GameHost(fail_fraction=1.0, fail_reference=True).fail_fraction == 1.0
    with pytest.raises(ValueError):
        GameHost(fail_fraction=1.5)


def test_a_run_that_cannot_play_ends_failed_with_its_error(tmp_path):
    settings, host = game_settings(tmp_path), GameHost()
    run = example_run_file("game-quick-r0003")
    bad = run.model_copy(update={"operator": Strategy(knobs={"fleet_size": 5}, forms={})})
    folder = RunBuilder(settings, host, game_registry()).build(bad)
    record = RunExecutor(settings, host).run(folder)
    assert record.status == "failed" and "vehicle_type" in (record.message or "")


# -- the flow and the search ----------------------------------------------------------------------------------

def pilot_profile(fleet: int, d: float = 0.5) -> Profile:
    return Profile(
        municipality=Strategy(knobs={"tax_rates": 0.1, "subsidy_rates": 0.0, "incentives": [d, d],
                                     "service_area": ["centre", "inner"]}, forms={"incentives": "flat_per_trip"}),
        operator=Strategy(knobs={"fleet_size": fleet, "vehicle_type": "small", "fare": [3.0, 0.5],
                                 "start_points": {"rule": "uniform_in_service_area", "params": {}}},
                          forms={"fare": "base_plus_distance"}))


def make_flow(tmp_path: Path, host: GameHost, **kw) -> ExperimentFlow:
    settings = game_settings(tmp_path)
    exp = load_yaml(EXAMPLES / "experiment.yaml", Experiment)
    executor = RunExecutor(settings, host, poll_seconds=0, sleep=lambda s: None)
    return ExperimentFlow(exp, EXAMPLES / "experiment.yaml", settings, host,
                          builder=RunBuilder(settings, host, game_registry()),
                          orchestrator=Orchestrator(executor, max_parallel=1, poll_seconds=0, sleep=lambda s: None),
                          results_dir=tmp_path / "results", **kw)


def simulated_car_km(run: GameRun) -> float:
    """The car vehicle-km of one run, divided by the sample size."""
    persons = simulate(GAME, run).persons
    return float(persons.loc[persons["mode"] == "car", "length_km"].sum()) / run.sample_size


def test_flow_metrics_are_close_to_the_closed_form(tmp_path):
    pytest.importorskip("botorch")      # the check of a search experiment needs it
    flow = make_flow(tmp_path, GameHost())
    flow.check()
    profiles = [pilot_profile(20), pilot_profile(60, 1.0)]
    evs = flow.simulate(profiles)
    ref = expected(GAME, GameRun(sample_size=1.0, reference=True))
    # each run, the reference run too, has noise of its own: the metric is exactly the difference of the two runs,
    # and the mean difference over 50 seeds is close to the closed form
    ref_run = GameRun.from_run_file(flow.reference_run_file())
    for number, (ev, p) in enumerate(zip(evs, profiles)):
        assert ev.status == "completed"
        run = GameRun.from_run_file(flow.run_file_for(p, number))
        e = expected(GAME, run)
        assert ev.objectives[0] == pytest.approx(simulated_car_km(run) - simulated_car_km(ref_run))
        differences = [simulated_car_km(replace(run, seed=s)) - simulated_car_km(replace(ref_run, seed=s))
                       for s in range(50)]
        assert np.mean(differences) == pytest.approx(e.car_km_total - ref.car_km_total, abs=0.01 * ref.car_km_total)
        assert ev.objectives[1] == pytest.approx(-(e.mean_utility("low") - ref.mean_utility("low")), abs=0.4)
        assert ev.profit == pytest.approx(e.money_flows()["Pi"], abs=0.15 * abs(e.money_flows()["Pi"]) + 50)
        bound = flow.definitions.constraints()[0].bound
        assert ev.constraints[0] == pytest.approx(e.net_spending() - bound, abs=0.1 * abs(e.net_spending()) + 50)


def test_flow_with_failing_runs_records_them_as_failed(tmp_path):
    flow = make_flow(tmp_path, GameHost(fail_fraction=0.5, seed=1))
    evs = flow.simulate([pilot_profile(10 + 5 * i) for i in range(12)])
    statuses = [e.status for e in evs]
    assert "failed" in statuses and "completed" in statuses
    assert all(e.objectives == [] for e in evs if e.status == "failed")
    assert load_yaml(flow.evaluations_path, EvaluationFile).evaluations == evs


def test_experiment_of_24_runs_through_the_command_line(tmp_path):
    """The whole path: command line, game host, flow, metric core and search driver, 24 runs."""
    pytest.importorskip("botorch")
    settings_file = tmp_path / "settings.yaml"
    settings_file.write_text(f"local_cache_dir: {(tmp_path / 'cache').as_posix()}\n", encoding="utf-8")
    code = main(["--settings", str(settings_file), "experiment", str(EXAMPLES / "experiment.yaml"), "--host", "game"])
    assert code == 0
    results = tmp_path / "cache" / "game" / "results" / "experiments" / "game-quick"
    result = load_yaml(results / "search_result.yaml", SearchResult)
    evals = load_yaml(results / "evaluations.yaml", EvaluationFile).evaluations
    assert len(evals) == 24 and all(e.status == "completed" for e in evals)
    assert {e.run_id for e in evals} == {f"game-quick-r{i:04d}" for i in range(24)}
    assert len(result.policies) >= 1 and len(result.front) >= 1
    records = sorted((results / "runs").glob("*/run_record.yaml"))
    assert len(records) == 25                                        # the reference run and 24 runs
    assert all(load_yaml(r, RunRecord).status == "completed" for r in records)
    assert len(list((results / "runs").glob("*/metric_record.yaml"))) == 24
    assert not any((tmp_path / "cache" / "game").rglob(".git"))


# -- cross-check with the independent closed form of zrt.game.truth ------------------------------------------

@pytest.mark.parametrize("s", [1.0, 0.1])
def test_expected_agrees_with_truth_module(s):
    from zrt.game import truth as T

    tg = T.Game.load(EXAMPLES / "game.yaml", s)
    designs = [
        dict(reference=True),
        dict(),
        dict(tax=0.0, d_pt=0.0, d_rt=0.0, zones=frozenset({"centre", "inner", "outer"}), fleet=40,
             vehicle_type="small", f1=6.0, f2=0.6),
        dict(tax=0.4, d_pt=1.5, d_rt=0.5, zones=frozenset({"inner", "outer"}), fleet=15, vehicle_type="large",
             f1=2.0, f2=1.4),
        dict(tax=0.2, d_pt=2.0, d_rt=2.0, zones=frozenset({"centre"}), fleet=5, vehicle_type="small", f1=7.5, f2=0.1),
    ]
    for d in designs:
        run = GameRun(sample_size=s, **({**POLICY, **d} if not d.get("reference") else d))
        e = expected(GAME, run)
        if run.reference:
            out = T.evaluate(tg, T.Policy(0.0, 0.0, 0.0, ()), T.Operators(
                np.zeros(1, dtype=int), ["small"], np.zeros(1), np.zeros(1)))
        else:
            out = T.evaluate(tg, T.Policy(run.tax, run.d_pt, run.d_rt, tuple(sorted(run.zones))), T.Operators(
                np.array([run.fleet]), [run.vehicle_type], np.array([run.f1]), np.array([run.f2])))
        mine = {"car_km": e.car_km_total, "util": e.mean_utility("low"), **e.money_flows()}
        theirs = {"car_km": float(out.car_km[0]), "util": float(out.mean_util_low[0]),
                  **{k: float(out.flows[k][0]) for k in ("R", "C", "T", "I")}}
        for k, v in theirs.items():
            assert mine[k] == pytest.approx(v, rel=1e-9, abs=1e-12), (d, k)


# -- a stop and a resume of the experiment ----------------------------------------------------------------------

def small_game_experiment(base: Path, max_parallel: int) -> Path:
    """A copy of the example game with a budget of 10 runs (a design of 6, then a batch of 4), in `base`."""
    folder = base / "files"
    folder.mkdir(parents=True)
    for name in ("game.yaml", "knob_domains.yaml", "metric_definitions.yaml"):
        (folder / name).write_bytes((EXAMPLES / name).read_bytes())
    text = (EXAMPLES / "experiment.yaml").read_text(encoding="utf-8")
    for old, new in (("budget_runs: 24", "budget_runs: 10"), ("initial_policies: 6", "initial_policies: 3"),
                     ("initial_responses: 3", "initial_responses: 2"), ("batch_policies: 3", "batch_policies: 2"),
                     ("max_parallel: 1", f"max_parallel: {max_parallel}")):
        assert old in text
        text = text.replace(old, new)
    (folder / "experiment.yaml").write_text(text, encoding="utf-8")
    return folder / "experiment.yaml"


def game_experiment(base: Path, experiment_file: Path, **host_options) -> tuple[ExperimentFlow, GameHost]:
    """A flow with a new game host (a new process) on the folders of `base`."""
    pytest.importorskip("botorch")
    settings = prepare_game(PersonalSettings(local_cache_dir=str(base / "cache")), experiment_file)
    host = GameHost(state_dir=Path(settings.runs_root).parent / "jobs", **host_options)
    exp = load_yaml(experiment_file, Experiment)
    executor = RunExecutor(settings, host, poll_seconds=0, sleep=lambda s: None)
    flow = ExperimentFlow(exp, experiment_file, settings, host,
                          builder=RunBuilder(settings, host, game_registry()),
                          orchestrator=Orchestrator(executor, max_parallel=exp.max_parallel, poll_seconds=0,
                                                    sleep=lambda s: None),
                          results_dir=base / "results")
    return flow, host


@pytest.mark.parametrize("max_parallel, fail_fraction, stop_after", [
    (1, 0.0, 3),      # inside the first design: the reference and two runs are done
    (3, 0.25, 9),     # inside the second batch, with failing jobs; two jobs of the batch have ended, unrecorded
    (3, 0.0, 1),      # right after the reference run, before the first run is submitted
])
def test_a_stopped_and_resumed_experiment_gives_the_result_of_an_uninterrupted_one(
        tmp_path, max_parallel, fail_fraction, stop_after):
    options = {"fail_fraction": fail_fraction, "seed": 0}
    whole_file = small_game_experiment(tmp_path / "whole", max_parallel)
    flow, host = game_experiment(tmp_path / "whole", whole_file, **options)
    expected = flow.run()
    assert expected is not None and len(expected.evaluations) == 10

    cut_file = small_game_experiment(tmp_path / "cut", max_parallel)
    flow1, host1 = game_experiment(tmp_path / "cut", cut_file, stop_after=stop_after, **options)
    with pytest.raises(KeyboardInterrupt):
        flow1.run()
    assert len(host1.submitted) == stop_after
    pending = load_yaml(flow1.pending_path, PendingBatch)
    assert not pending.done and pending.runs                     # the batch in progress is on disk
    done_before = [r.run_id for r in pending.runs if r.evaluation is not None]
    flow2, host2 = game_experiment(tmp_path / "cut", cut_file, **options)
    result = flow2.run()

    assert result == expected
    assert load_yaml(flow2.results_dir / "search_result.yaml", SearchResult) == \
        load_yaml(flow.results_dir / "search_result.yaml", SearchResult)
    evals = load_yaml(flow2.evaluations_path, EvaluationFile).evaluations
    assert evals == load_yaml(flow.evaluations_path, EvaluationFile).evaluations
    ids = [e.run_id for e in evals]
    assert ids == [f"game-quick-r{i:04d}" for i in range(10)]    # no index used twice, none skipped
    assert load_yaml(flow2.pending_path, PendingBatch).done
    # a job that was submitted before the stop is not submitted again, and the reference is not run again
    assert not set(host1.submitted) & set(host2.submitted)
    assert len(host1.submitted) + len(host2.submitted) == len(host.submitted)
    assert all(i in ids for i in done_before)


def test_a_resumed_flow_polls_a_job_that_the_first_process_submitted(tmp_path):
    """Three jobs in parallel: the stop comes at the third run, two jobs of the batch are submitted and unrecorded."""
    cut_file = small_game_experiment(tmp_path, 3)
    flow1, host1 = game_experiment(tmp_path, cut_file, stop_after=3)      # the reference, then two runs
    with pytest.raises(KeyboardInterrupt):
        flow1.run()
    pending = load_yaml(flow1.pending_path, PendingBatch)
    assert [r.job_id is not None for r in pending.runs][:3] == [True, True, False]
    assert all(r.evaluation is None for r in pending.runs)                # none was recorded before the stop
    flow2, host2 = game_experiment(tmp_path, cut_file)
    flow2.run()
    assert not set(host1.submitted) & set(host2.submitted)
    assert set(host1.submitted) | set(host2.submitted) == {f"game-quick-r{i:04d}" for i in range(10)} | {"game-quick-ref"}


@pytest.mark.parametrize("accepted", [7, 8])        # the reference run, the 6 runs of the design, a run of the next batch
def test_a_search_with_refused_runs_goes_on_as_an_uninterrupted_one(tmp_path, accepted):
    whole_file = small_game_experiment(tmp_path / "whole", 3)
    flow, host = game_experiment(tmp_path / "whole", whole_file)
    expected = flow.run()

    cut_file = small_game_experiment(tmp_path / "cut", 3)
    flow1, host1 = game_experiment(tmp_path / "cut", cut_file)
    submit = host1._sbatch

    def refuse(script):
        if len(host1.submitted) >= accepted:
            return CommandResult(1, "", "sbatch: error: refused")
        return submit(script)

    host1._sbatch = refuse
    with pytest.raises(RuntimeError, match=r"(?s)no job could be submitted.*The batch is kept"):
        flow1.run()
    assert len(load_yaml(flow1.evaluations_path, EvaluationFile).evaluations) == 6
    kept = load_yaml(flow1.pending_path, PendingBatch).runs
    assert len([r for r in kept if r.evaluation is not None]) == accepted - 7
    flow2, host2 = game_experiment(tmp_path / "cut", cut_file)
    assert flow2.run() == expected
    assert load_yaml(flow2.evaluations_path, EvaluationFile).evaluations == \
        load_yaml(flow.evaluations_path, EvaluationFile).evaluations
    assert len(host1.submitted) + len(host2.submitted) == len(host.submitted)
