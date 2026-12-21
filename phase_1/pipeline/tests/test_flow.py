"""End-to-end tests of the experiment flow with a fake host and toy providers (illustrative values only)."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pytest

from zrt.builder import ApplierRegistry, RunBuilder
from zrt.data import (Experiment, KnobDomains, MetricDefinitions, MetricRecord, Profile, RunFile, RunRecord,
                      SearchResult, Strategy, dump_yaml, from_yaml_text, load_yaml)
from zrt.executor import Orchestrator, RunExecutor
from zrt.flow import ExperimentFlow
from zrt.hosts import CommandResult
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


def make_flow(tmp_path: Path, host: FakeHost, experiment_extra: dict, **kwargs) -> ExperimentFlow:
    folder = tmp_path / "exp"
    dump_yaml(KnobDomains.model_validate(DOMAINS), folder / "domains.yaml")
    dump_yaml(MetricDefinitions.model_validate(METRICS), folder / "metrics.yaml")
    data = {
        "experiment_id": "toy", "purpose": "test",
        "scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "reference_scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "knob_domains": "domains.yaml", "metric_definitions": "metrics.yaml", "run_settings": SETTINGS,
        "max_parallel": 2,
    }
    data.update(experiment_extra)
    experiment = Experiment.model_validate(data)
    settings = fake_settings()
    registry = ApplierRegistry([Setter(k) for k in KNOBS])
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
        assert load_yaml(res / "run_records" / f"{run_id}.yaml", RunRecord).status == "completed"
    assert not (res / "metric_records" / "toy-ref.yaml").exists()
    rec = load_yaml(res / "metric_records" / "toy-r0000.yaml", MetricRecord)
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
    msg = load_yaml(flow.results_dir / "run_records" / "toy-r0002.yaml", RunRecord).message
    assert "tax_rates" in msg


def test_reference_record_is_reused(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    flow2 = make_flow(tmp_path, host, {})
    flow2.simulate([profile(0.3, 0.3, 4.0, 5)])
    assert submitted.count("toy-ref") == 1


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
    flow2 = make_flow(tmp_path, host, {}, report_builder=Report())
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
