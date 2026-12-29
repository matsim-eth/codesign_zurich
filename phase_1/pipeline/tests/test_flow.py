"""End-to-end tests of the experiment flow with a fake host and toy providers (illustrative values only)."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pytest
import yaml

from zrt.builder import ApplierRegistry, RunBuilder
from zrt.data import (Experiment, KnobDomains, MetricDefinitions, MetricRecord, Profile, RunFile, RunRecord,
                      SearchResult, Strategy, dump_yaml, from_yaml_text, load_yaml)
from zrt.executor import Orchestrator, RunExecutor
from zrt.flow import EvaluationFile, ExperimentFlow
from zrt.hosts import CommandResult, LocalHost
from zrt.metrics import MetricExtractor, RunOutputs

from fakes import FakeHost, fake_settings

CONFIG = """<?xml version="1.0" ?>
<config>
  <module name="controller"><param name="lastIteration" value="10" /></module>
  <module name="global"><param name="randomSeed" value="1" /></module>
</config>
"""
SCEN = "/home/u/model/scenario"
KNOBS = ("tax_rates", "subsidy_rates", "fare", "fleet_size")


class Setter:
    """A toy applier: sets a config key from the knob value."""

    def __init__(self, name: str):
        self.name = name

    def apply(self, value, draft, context):
        draft.set(f"toy.{self.name}", value, self.name)


class ShareProvider:
    needed_outputs = ["modestats.csv"]

    def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
        table = pd.read_csv(outputs.path("modestats.csv"), sep=";")
        mode = params["mode"]
        return pd.DataFrame({"element": [mode], "value": [float(table[mode].iloc[-1])]})


class MoneyProvider:
    needed_outputs = ["money.csv"]

    def __init__(self, column: str):
        self.column = column

    def amount(self, outputs: RunOutputs, run: RunFile, form, params: dict) -> float:
        return float(pd.read_csv(outputs.path("money.csv"), sep=";")[self.column].iloc[0])


PROVIDERS = {"toy:share": ShareProvider(), "toy:revenue": MoneyProvider("revenue"),
             "toy:cost": MoneyProvider("cost")}

METRICS = {
    "experiment": "toy", "version": "toy-1",
    "metrics": [
        {"name": "car_share", "provider": "toy:share", "quantity_params": {"mode": "car"},
         "inner_aggregator": {"name": "sum"}, "outer_aggregator": {"name": "sum"},
         "sense": "minimise", "role": "objective"},
        {"name": "pt_share", "provider": "toy:share", "quantity_params": {"mode": "pt"},
         "inner_aggregator": {"name": "sum"}, "outer_aggregator": {"name": "sum"},
         "sense": "maximise", "role": "objective"},
    ],
    "money_flows": {"vat_rate": 0.0, "revenue": {"provider": "toy:revenue"},
                    "operating_cost": {"provider": "toy:cost"}},
}
DOMAINS = {
    "experiment": "toy",
    "knobs": [
        {"knob": "tax_rates", "type": "real", "lower": 0.0, "upper": 1.0},
        {"knob": "subsidy_rates", "type": "real", "lower": 0.0, "upper": 1.0},
        {"knob": "fare", "type": "real", "lower": 0.0, "upper": 10.0, "form": "per_km"},
        {"knob": "fleet_size", "type": "integer", "lower": 0, "upper": 10},
    ],
}
SETTINGS = {"sample_size": 0.1, "iterations": 5, "seed": 1, "code_version": "abcdef1",
            "outputs_to_keep": ["modestats.csv", "money.csv"],
            "resources": {"cpus": 8, "mem_per_cpu_mb": 2560, "java_heap_gb": 10}}


def toy_outputs(knobs_m: dict, knobs_o: dict) -> tuple[str, str]:
    """The synthetic output files of a run; the values are a made-up function of the knobs."""
    t, s = knobs_m.get("tax_rates", 0.0), knobs_m.get("subsidy_rates", 0.0)
    u0, u1 = knobs_o.get("fare", 0.0) / 10.0, knobs_o.get("fleet_size", 0) / 10.0
    a, b = 0.3 + 0.4 * t, 0.5 + 0.2 * s
    profit = 1.0 - (u0 - a) ** 2 - (u1 - b) ** 2
    car = (t - 0.2) ** 2 + (s - 0.3) ** 2 + 0.05 * u0
    pt = 1.0 - ((t - 0.7) ** 2 + (s - 0.6) ** 2 + 0.05 * (1.0 - u1))
    modes = f"iteration;car;pt\n0;0.5;0.2\n1;{car};{pt}\n"
    money = f"revenue;cost\n{(profit + 1.0) * 0.1};{1.0 * 0.1}\n"
    return modes, money


def make_host(tmp_path: Path, fail: set[str] = frozenset()) -> tuple[FakeHost, list[str]]:
    """A fake host: sbatch writes the run's synthetic outputs into tmp_path/outputs/<run id>."""
    host = FakeHost()
    host.files[f"{SCEN}/toy_config.xml"] = CONFIG
    host.respond(r"describe --tags", CommandResult(0, "model-v2\n", ""))
    submitted: list[str] = []
    jobs: dict[str, str] = {}

    def sbatch(command: str) -> CommandResult:
        script = re.search(r"sbatch --parsable '?([^' ]+)", command).group(1)
        root = script.rsplit("/", 1)[0]
        run = from_yaml_text(host.files[f"{root}/run_file.yaml"], RunFile)
        job = str(100 + len(submitted))
        submitted.append(run.run_id)
        jobs[job] = run.run_id
        if run.run_id not in fail:
            modes, money = toy_outputs(run.municipality.knobs, run.operator.knobs)
            out = tmp_path / "outputs" / run.run_id
            out.mkdir(parents=True, exist_ok=True)
            (out / "modestats.csv").write_text(modes)
            (out / "money.csv").write_text(money)
        return CommandResult(0, job + "\n", "")

    def sacct(command: str) -> CommandResult:
        job = re.search(r"sacct -j (\d+)", command).group(1)
        state = "FAILED" if jobs[job] in fail else "COMPLETED"
        return CommandResult(0, f"{state}|2026-01-01T00:00:00|2026-01-01T01:00:00\n", "")

    host.respond(r"sbatch", sbatch)
    host.respond(r"sacct", sacct)
    return host, submitted


def make_flow(tmp_path: Path, host: FakeHost, experiment_extra: dict, *, metrics: dict = METRICS,
              registry: ApplierRegistry | None = None, **kwargs) -> ExperimentFlow:
    folder = tmp_path / "exp"
    dump_yaml(KnobDomains.model_validate(DOMAINS), folder / "domains.yaml")
    dump_yaml(MetricDefinitions.model_validate(metrics), folder / "metrics.yaml")
    kwargs.setdefault("results_dir", tmp_path / "results")
    kwargs.setdefault("cache_dir", tmp_path / "cache")
    data = {
        "experiment_id": "toy", "purpose": "test",
        "scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "reference_scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "knob_domains": "domains.yaml", "metric_definitions": "metrics.yaml", "run_settings": SETTINGS,
        "max_parallel": 2,
    }
    data.update(experiment_extra)
    experiment = Experiment.model_validate(data)
    dump_yaml(experiment, folder / "experiment.yaml")
    settings = fake_settings()
    registry = registry if registry is not None else ApplierRegistry([Setter(k) for k in KNOBS])
    executor = RunExecutor(settings, host, poll_seconds=0, sleep=lambda s: None)
    return ExperimentFlow(
        experiment, folder / "experiment.yaml", settings, host,
        builder=RunBuilder(settings, host, registry),
        orchestrator=Orchestrator(executor, max_parallel=2, poll_seconds=0, sleep=lambda s: None),
        extractor=MetricExtractor(load_yaml(folder / "metrics.yaml", MetricDefinitions), loader=PROVIDERS.__getitem__),
        outputs_for=lambda f, r: RunOutputs(tmp_path / "outputs" / f.run_id, f.run_id, 0.1),
        **kwargs)


def profile(t: float, s: float, fare: float, fleet: int) -> Profile:
    return Profile(municipality=Strategy(knobs={"tax_rates": t, "subsidy_rates": s}),
                   operator=Strategy(knobs={"fare": fare, "fleet_size": fleet}, forms={"fare": "per_km"}))


# -- pilot ---------------------------------------------------------------------------------------------

def test_pilot_runs_reference_and_profiles(tmp_path):
    host, submitted = make_host(tmp_path)
    profiles = [profile(0.2, 0.3, 4.0, 5), profile(0.5, 0.1, 6.0, 7)]
    flow = make_flow(tmp_path, host, {"profiles": [p.model_dump() for p in profiles]})
    assert flow.run() is None
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    res = flow.results_dir
    for run_id in submitted:
        assert load_yaml(res / "runs" / run_id / "run_record.yaml", RunRecord).status == "completed"
    assert not (res / "runs" / "toy-ref" / "metric_record.yaml").exists()
    rec = load_yaml(res / "runs" / "toy-r0000" / "metric_record.yaml", MetricRecord)
    assert rec.reference_run == "toy-ref"
    assert rec.values["car_share"].value == pytest.approx(toy_car(0.2, 0.3, 4.0))
    assert rec.money_flows is not None
    assert rec.money_flows.Pi == pytest.approx(
        1.0 - (0.4 - 0.38) ** 2 - (0.5 - 0.56) ** 2, abs=1e-9)


def toy_car(t, s, fare):
    return (t - 0.2) ** 2 + (s - 0.3) ** 2 + 0.05 * fare / 10.0


def test_run_files_of_the_flow(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    ref = flow.reference_run_file()
    assert ref.run_id == "toy-ref" and ref.is_reference and ref.reference_run is None
    run = flow.run_file_for(profile(0.1, 0.2, 3.0, 4), 7)
    assert run.run_id == "toy-r0007" and run.reference_run == "toy-ref"
    assert run.operator.knobs["fleet_size"] == 4
    assert run.settings.seed == flow.experiment.run_settings.seed     # no seed in the profile: the experiment's


def test_reserve_run_gets_its_own_seed(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    base = flow.experiment.run_settings.seed
    p = profile(0.1, 0.2, 3.0, 4).model_copy(update={"seed": base + 1234})
    run = flow.run_file_for(p, 3)
    assert run.settings.seed == base + 1234
    assert run.settings.iterations == flow.experiment.run_settings.iterations      # the rest is unchanged
    assert flow.experiment.run_settings.seed == base                               # the experiment is not changed
    assert flow.run_file_for(profile(0.1, 0.2, 3.0, 4), 4).settings.seed == base


def test_simulate_order_and_objective_signs(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    evs = flow.simulate([profile(0.2, 0.3, 4.0, 5), profile(0.9, 0.9, 1.0, 1)])
    assert [e.run_id for e in evs] == ["toy-r0000", "toy-r0001"]
    first = evs[0]
    assert first.status == "completed" and len(first.objectives) == 2
    assert first.objectives[0] == pytest.approx(toy_car(0.2, 0.3, 4.0))
    assert first.objectives[1] < 0            # the maximised metric enters with the minus sign
    assert first.profit == pytest.approx(1.0 - (0.4 - 0.38) ** 2 - (0.5 - 0.56) ** 2)
    assert flow.simulate([profile(0.1, 0.1, 1.0, 1)])[0].run_id == "toy-r0002"


def test_failed_run_and_unbuildable_profile(tmp_path):
    host, _ = make_host(tmp_path, fail={"toy-r0001"})
    flow = make_flow(tmp_path, host, {})
    bad = Profile(municipality=Strategy(knobs={"tax_rates": 5.0, "subsidy_rates": 0.1}),
                  operator=Strategy(knobs={"fare": 1.0, "fleet_size": 1}, forms={"fare": "per_km"}))
    evs = flow.simulate([profile(0.2, 0.3, 4.0, 5), profile(0.3, 0.3, 4.0, 5), bad])
    assert [e.status for e in evs] == ["completed", "failed", "failed"]
    assert evs[1].objectives == [] and evs[2].objectives == []
    msg = load_yaml(flow.results_dir / "runs" / "toy-r0002" / "run_record.yaml", RunRecord).message
    assert "tax_rates" in msg


def test_reference_record_is_reused_and_run_ids_continue(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    flow2 = make_flow(tmp_path, host, {})
    evs = flow2.simulate([profile(0.3, 0.3, 4.0, 5)])
    assert submitted.count("toy-ref") == 1
    assert [e.run_id for e in evs] == ["toy-r0001"]          # an id is never used twice
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]


def test_reference_failure_stops(tmp_path):
    host, _ = make_host(tmp_path, fail={"toy-ref"})
    flow = make_flow(tmp_path, host, {})
    with pytest.raises(RuntimeError, match="reference run toy-ref"):
        flow.run()


def test_report_hook(tmp_path):
    calls = []

    class Report:
        def build(self, report_file, results_dir):
            calls.append((report_file, results_dir))
            return report_file

    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Report(), report_file=tmp_path / "report.yaml")
    flow.run()
    assert calls == [(tmp_path / "report.yaml", flow.results_dir)]
    flow2 = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                      report_builder=Report())
    with pytest.raises(ValueError, match="report_file"):
        flow2.run()


# -- search --------------------------------------------------------------------------------------------

def test_toy_search_budget_12(tmp_path):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    host, submitted = make_host(tmp_path)
    search = {"epsilon": 0.02, "budget_runs": 12, "initial_policies": 2, "initial_responses": 3,
              "batch_policies": 2, "batch_responses": 3, "seed": 1}
    flow = make_flow(tmp_path, host, {"search": search})
    result = flow.run()
    assert isinstance(result, SearchResult)
    assert len(submitted) == 13                      # the reference run and 12 runs
    assert len(result.evaluations) == 12
    assert result.objective_names == ["car_share", "pt_share"]
    assert load_yaml(flow.results_dir / "search_result.yaml", SearchResult).experiment == "toy"


# -- constraints ---------------------------------------------------------------------------------------

def test_constraint_holds_value_minus_bound(tmp_path):
    metrics = dict(METRICS)
    metrics["metrics"] = METRICS["metrics"] + [
        {"name": "car_cap", "provider": "toy:share", "quantity_params": {"mode": "car"},
         "inner_aggregator": {"name": "sum"}, "outer_aggregator": {"name": "sum"},
         "sense": "minimise", "role": "constraint", "bound": 0.1}]
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {}, metrics=metrics)
    ev = flow.simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    car = toy_car(0.2, 0.3, 4.0)
    assert ev.constraints == pytest.approx([car - 0.1])
    assert ev.constraints[0] < 0                               # the constraint holds: G <= 0
    bad = flow.simulate([profile(0.9, 0.9, 4.0, 5)])[0]
    assert bad.constraints[0] == pytest.approx(toy_car(0.9, 0.9, 4.0) - 0.1) and bad.constraints[0] > 0


# -- checkpoint and resume -----------------------------------------------------------------------------

def test_evaluations_are_written_after_each_batch(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    first = load_yaml(flow.evaluations_path, EvaluationFile)
    assert [e.run_id for e in first.evaluations] == ["toy-r0000"]
    flow.simulate([profile(0.3, 0.3, 4.0, 5), profile(0.4, 0.3, 4.0, 5)])
    assert len(load_yaml(flow.evaluations_path, EvaluationFile).evaluations) == 3


def test_pilot_resume_skips_completed_profiles(tmp_path):
    fail = {"toy-r0001"}
    host, submitted = make_host(tmp_path, fail=fail)
    profiles = [profile(0.2, 0.3, 4.0, 5), profile(0.5, 0.1, 6.0, 7)]
    extra = {"profiles": [p.model_dump() for p in profiles]}
    flow = make_flow(tmp_path, host, extra)
    flow.run()
    assert flow.failed == ["toy-r0001"]
    fail.clear()
    flow2 = make_flow(tmp_path, host, extra)
    flow2.run()
    assert flow2.failed == []
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001", "toy-r0002"]     # only the failed profile runs again
    evs = load_yaml(flow2.evaluations_path, EvaluationFile).evaluations
    assert [e.status for e in evs] == ["completed", "failed", "completed"]
    flow3 = make_flow(tmp_path, host, extra)
    flow3.run()
    assert len(submitted) == 4                                                  # nothing is left to run


def test_reference_is_reused_only_when_completed_with_its_outputs(tmp_path):
    fail = {"toy-ref"}
    host, submitted = make_host(tmp_path, fail=fail)
    with pytest.raises(RuntimeError, match="did not complete"):
        make_flow(tmp_path, host, {}).run()
    fail.clear()
    make_flow(tmp_path, host, {}).run()
    assert submitted == ["toy-ref", "toy-ref"]            # the failed record is not reused
    make_flow(tmp_path, host, {}).run()
    assert submitted == ["toy-ref", "toy-ref"]            # the completed record is reused
    import shutil
    shutil.rmtree(tmp_path / "outputs" / "toy-ref", ignore_errors=True)
    make_flow(tmp_path, host, {}).run()
    assert submitted == ["toy-ref", "toy-ref", "toy-ref"]  # its outputs are gone: it runs again


def test_build_exception_gives_a_failed_evaluation(tmp_path):
    from zrt.hosts import HostError

    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    real = flow.builder.build

    def build(run, *a, **kw):
        if run.run_id == "toy-r0001":
            raise HostError("ssh failed")
        return real(run, *a, **kw)

    flow.builder.build = build
    evs = flow.simulate([profile(0.2, 0.3, 4.0, 5), profile(0.3, 0.3, 4.0, 5), profile(0.4, 0.3, 4.0, 5)])
    assert [e.status for e in evs] == ["completed", "failed", "completed"]
    assert "ssh failed" in load_yaml(flow.results_dir / "runs" / "toy-r0001" / "run_record.yaml", RunRecord).message


def test_search_resume_passes_the_prior_evaluations(tmp_path, monkeypatch):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    import zrt.search.driver as driver_module

    seen = {}

    class FakeDriver:
        def __init__(self, domains, settings, simulator, objectives, constraints, experiment):
            self.simulator = simulator

        def run(self, prior=None):
            seen["prior"] = prior
            new = self.simulator([profile(0.2, 0.3, 4.0, 5)])
            return SearchResult(experiment="toy", epsilon=0.02, objective_names=["car_share", "pt_share"],
                                evaluations=(prior or []) + new, policies=[], front=[])

    monkeypatch.setattr(driver_module, "SearchDriver", FakeDriver)
    search = {"epsilon": 0.02, "budget_runs": 12}
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {"search": search}).run()
    assert seen["prior"] is None
    flow2 = make_flow(tmp_path, host, {"search": search})
    flow2.run()
    assert [e.run_id for e in seen["prior"]] == ["toy-r0000"]
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]


# -- pre-flight ----------------------------------------------------------------------------------------

def test_preflight_lists_every_problem_in_one_message(tmp_path):
    metrics = {k: v for k, v in METRICS.items() if k != "money_flows"}
    metrics["metrics"] = [m for m in METRICS["metrics"] if m["role"] != "objective"]
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"search": {"epsilon": 0.1, "budget_runs": 5},
                                      "run_settings": {**SETTINGS, "outputs_to_keep": ["other.csv"]}},
                     metrics=metrics, registry=ApplierRegistry([Setter("tax_rates")]))
    with pytest.raises(ValueError) as info:
        flow.run()
    msg = str(info.value)
    assert "no applier for knob 'fare'" in msg and "no applier for knob 'fleet_size'" in msg
    assert "no applier for knob 'tax_rates'" not in msg
    assert "at least one metric with the role objective" in msg and "money_flows" in msg
    assert submitted == []                                     # nothing ran


def test_preflight_names_the_uncovered_output(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "outputs_to_keep": ["modestats.csv"]}})
    problems = flow.preflight()
    assert len(problems) == 2 and all("money.csv" in p for p in problems)      # revenue and cost providers
    covered = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "outputs_to_keep": ["*.csv"]}})
    assert covered.preflight() == []                           # fnmatch patterns count


def _flow_job_on_euler(tmp_path, cpus: int, **resources) -> ExperimentFlow:
    host, _ = make_host(tmp_path)
    settings = {**SETTINGS, "resources": {**SETTINGS["resources"], "cpus": cpus, **resources}}
    flow = make_flow(tmp_path, host, {"run_settings": settings})
    flow.host = LocalHost()                                    # the flow runs on Euler
    return flow


def test_preflight_stops_48_cores_of_a_flow_job_on_the_public_share(tmp_path, monkeypatch):
    monkeypatch.setenv("SLURM_JOB_ID", "123")
    problems = _flow_job_on_euler(tmp_path, 48).preflight()
    assert len(problems) == 1 and "ask for at most 47" in problems[0] and "48 cores" in problems[0]


def test_preflight_accepts_47_cores_or_no_flow_job_or_another_share(tmp_path, monkeypatch):
    monkeypatch.setenv("SLURM_JOB_ID", "123")
    assert _flow_job_on_euler(tmp_path, 47).preflight() == []
    assert _flow_job_on_euler(tmp_path, 48, share="other").preflight() == []
    monkeypatch.delenv("SLURM_JOB_ID")
    assert _flow_job_on_euler(tmp_path, 48).preflight() == []


def test_example_experiment_fails_the_preflight_only_for_missing_appliers(tmp_path):
    path = Path(__file__).resolve().parents[1] / "examples" / "experiment.yaml"
    flow = ExperimentFlow(load_yaml(path, Experiment), path, fake_settings(), FakeHost(),
                          results_dir=tmp_path / "r", cache_dir=tmp_path / "c")
    problems = flow.preflight()
    assert problems and all(p.startswith("no applier for knob") for p in problems)
    names = {p.split("'")[1] for p in problems}
    assert {"tax_rates", "fare", "fleet_size"} <= names


# -- results folder, cache, entry ----------------------------------------------------------------------

def test_default_results_dir_comes_from_the_settings(tmp_path):
    path = tmp_path / "experiment.yaml"
    experiment = Experiment.model_validate({
        "experiment_id": "toy", "purpose": "t", "scenario": {"model_tag": "m"}, "reference_scenario": {"model_tag": "m"},
        "knob_domains": "d.yaml", "metric_definitions": "m.yaml", "run_settings": SETTINGS})
    flow = ExperimentFlow(experiment, path, fake_settings(results_store_dir=str(tmp_path / "store")), FakeHost())
    assert flow.results_dir == tmp_path / "store" / "experiments" / "toy"
    with pytest.raises(ValueError, match="results_store_dir"):
        ExperimentFlow(experiment, path, fake_settings(), FakeHost())


def test_outputs_cache_is_outside_the_repository(tmp_path):
    from zrt.builder import RunFolder

    host, _ = make_host(tmp_path)
    host.files["/home/u/zrt_runs/toy/toy-r0000/outputs/modestats.csv"] = "iteration;car\n0;0.5\n"
    flow = make_flow(tmp_path, host, {})
    folder = RunFolder(root="/home/u/zrt_runs/toy/toy-r0000", experiment="toy", run_id="toy-r0000")
    record = RunRecord(run_id="toy-r0000", status="completed", code_version="abcdef1")
    out = ExperimentFlow._default_outputs(flow, folder, record)
    assert out.root == tmp_path / "cache" / "outputs" / "toy" / "toy-r0000"
    assert (out.root / "modestats.csv").read_text() == "iteration;car\n0;0.5\n"
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    bad = make_flow(tmp_path, host, {}, cache_dir=tmp_path / "repo" / "cache")
    with pytest.raises(ValueError, match="inside a git repository"):
        ExperimentFlow._default_outputs(bad, folder, record)


def test_experiment_entry_is_written_at_start_and_end(tmp_path):
    states = []

    class Report:
        def build(self, report_file, results_dir):
            states.append(yaml.safe_load((results_dir / "experiment_entry.yaml").read_text(encoding="utf-8")))
            return report_file

    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Report(), report_file=tmp_path / "report.yaml")
    flow.run()
    assert states[0]["status"] == "running" and states[0]["experiment_id"] == "toy"
    final = yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))
    assert final["status"] == "done" and final["runs"] == ["toy-r0000", "toy-ref"]
    assert final["purpose"] == "test" and final["run_settings"]["sample_size"] == 0.1
    assert final["epsilon"] is None and final["files"]["knob_domains"] == "inputs/knob_domains.yaml"


# -- inputs kept with the results ----------------------------------------------------------------------

INPUT_NAMES = {"experiment": "experiment.yaml", "knob_domains": "domains.yaml", "metric_definitions": "metrics.yaml"}


def test_inputs_are_copied_before_the_first_run(tmp_path):
    host, submitted = make_host(tmp_path)
    seen = {}
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    real = flow.builder.build

    def build(*a, **kw):
        seen["copies"] = sorted(p.name for p in (flow.results_dir / "inputs").iterdir())
        return real(*a, **kw)

    flow.builder.build = build
    flow.run()
    assert seen["copies"] == ["experiment.yaml", "knob_domains.yaml", "metric_definitions.yaml"]
    folder = tmp_path / "exp"
    for key, name in INPUT_NAMES.items():
        assert (flow.results_dir / "inputs" / f"{key}.yaml").read_bytes() == (folder / name).read_bytes()
    entry = yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))
    assert entry["files"] == {"experiment": "inputs/experiment.yaml", "knob_domains": "inputs/knob_domains.yaml",
                              "metric_definitions": "inputs/metric_definitions.yaml"}


def test_resume_with_unchanged_inputs_works(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    make_flow(tmp_path, host, extra).run()
    make_flow(tmp_path, host, extra).run()
    assert submitted == ["toy-ref", "toy-r0000"]


def test_resume_with_a_changed_input_stops(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    flow = make_flow(tmp_path, host, extra)
    flow.run()
    flow2 = make_flow(tmp_path, host, extra)
    with open(tmp_path / "exp" / "domains.yaml", "a", encoding="utf-8") as f:
        f.write("# changed\n")
    with pytest.raises(ValueError, match="inputs changed since the experiment started.*domains.yaml"):
        flow2.run()
    assert submitted == ["toy-ref", "toy-r0000"]
    stored = (flow.results_dir / "inputs" / "knob_domains.yaml").read_bytes()
    assert b"# changed" not in stored                                     # the copy is kept as it was


def test_input_edited_after_the_start_gives_no_error(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    flow.ensure_reference()
    copy = flow.results_dir / "inputs" / "experiment.yaml"
    before = copy.read_bytes()
    with open(tmp_path / "exp" / "experiment.yaml", "a", encoding="utf-8") as f:
        f.write("# edited during the experiment\n")
    flow._write_entry("done")
    assert copy.read_bytes() == before
    assert yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))["files"]["experiment"] == (
        "inputs/experiment.yaml")


def test_overwrite_inputs_logs_a_warning(tmp_path, caplog):
    host, _ = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    make_flow(tmp_path, host, extra).run()
    flow = make_flow(tmp_path, host, extra, overwrite_inputs=True)
    with open(tmp_path / "exp" / "domains.yaml", "a", encoding="utf-8") as f:
        f.write("# changed\n")
    with caplog.at_level("WARNING", logger="zrt.flow"):
        flow.run()
    assert any("domains.yaml" in r.message and "old inputs" in r.message for r in caplog.records)


def test_overwrite_inputs_replaces_the_copies(tmp_path):
    host, _ = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    make_flow(tmp_path, host, extra).run()
    flow = make_flow(tmp_path, host, extra, overwrite_inputs=True)
    with open(tmp_path / "exp" / "domains.yaml", "a", encoding="utf-8") as f:
        f.write("# changed\n")
    flow.run()
    copy = flow.results_dir / "inputs" / "knob_domains.yaml"
    assert copy.read_bytes() == (tmp_path / "exp" / "domains.yaml").read_bytes() and b"# changed" in copy.read_bytes()
