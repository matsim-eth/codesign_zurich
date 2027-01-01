"""End-to-end tests of the experiment flow with a fake host and toy providers (illustrative values only)."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pandas as pd
import pytest
import yaml

from zrt import flow as flow_module
from zrt.builder import ApplierRegistry, BuildError, RunBuilder
from zrt.data import (Experiment, KnobDomains, MetricDefinitions, MetricRecord, Profile, RunFile, RunRecord,
                      SearchResult, Strategy, dump_yaml, from_yaml_text, load_yaml)
from zrt.data import common as data_common
from zrt.executor import Orchestrator, RunExecutor
from zrt.flow import EvaluationFile, ExperimentFlow, PendingBatch, PlatformFile
from zrt.hosts import CommandResult, ConnectionLost, HostError, LocalHost
from zrt.metrics import MetricExtractor, RunOutputs
from zrt.reproducibility import run_seed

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


class OutputsHost(FakeHost):
    """A FakeHost that records what is fetched and copies a single file to the target itself, as real hosts do."""

    def __init__(self) -> None:
        super().__init__()
        self.fetched: list[str] = []

    def get(self, remote: str, local: Path) -> None:
        self.fetched.append(remote)
        if remote in self.files:
            Path(local).parent.mkdir(parents=True, exist_ok=True)
            Path(local).write_text(self.files[remote], encoding="utf-8")
        else:
            super().get(remote, local)


def make_host(tmp_path: Path, fail: set[str] = frozenset()) -> tuple[FakeHost, list[str]]:
    """A fake host: sbatch writes the run's synthetic outputs into tmp_path/outputs/<run id>."""
    host = OutputsHost()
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
              registry: ApplierRegistry | None = None, domains: dict = DOMAINS, **kwargs) -> ExperimentFlow:
    folder = tmp_path / "exp"
    dump_yaml(KnobDomains.model_validate(domains), folder / "domains.yaml")
    dump_yaml(MetricDefinitions.model_validate(metrics), folder / "metrics.yaml")
    kwargs.setdefault("results_dir", tmp_path / "results")
    kwargs.setdefault("cache_dir", tmp_path / "cache")
    kwargs.setdefault("outputs_for", lambda f, r: RunOutputs(tmp_path / "outputs" / f.run_id, f.run_id, 0.1))
    data = {
        "experiment_id": "toy", "purpose": "test",
        "scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "reference_scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "knob_domains": "domains.yaml", "metric_definitions": "metrics.yaml", "run_settings": SETTINGS,
        "max_parallel": 2,
    }
    data.update(experiment_extra)
    bare = "search" not in data and not data.get("profiles")    # a flow that a test drives with simulate
    experiment = Experiment.model_validate({**data, "profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
                                           if bare else data)
    if bare:
        experiment = experiment.model_copy(update={"profiles": []})
    dump_yaml(experiment, folder / "experiment.yaml")
    settings = fake_settings()
    registry = registry if registry is not None else ApplierRegistry([Setter(k) for k in KNOBS])
    executor = RunExecutor(settings, host, poll_seconds=0, sleep=lambda s: None)
    return ExperimentFlow(
        experiment, folder / "experiment.yaml", settings, host,
        builder=RunBuilder(settings, host, registry),
        orchestrator=Orchestrator(executor, max_parallel=2, poll_seconds=0, sleep=lambda s: None),
        extractor=MetricExtractor(load_yaml(folder / "metrics.yaml", MetricDefinitions), loader=PROVIDERS.__getitem__),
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
    assert run.settings.seed == run_seed(flow.experiment.run_settings.seed, 7)   # no seed in the profile


def test_reserve_run_gets_its_own_seed(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    base = flow.experiment.run_settings.seed
    p = profile(0.1, 0.2, 3.0, 4).model_copy(update={"seed": base + 1234})
    run = flow.run_file_for(p, 3)
    assert run.settings.seed == base + 1234
    assert run.settings.iterations == flow.experiment.run_settings.iterations      # the rest is unchanged
    assert flow.experiment.run_settings.seed == base                               # the experiment is not changed
    assert flow.run_file_for(profile(0.1, 0.2, 3.0, 4), 4).settings.seed == run_seed(base, 4)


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
    (tmp_path / "report.yaml").write_text("experiments: [toy]\n", encoding="utf-8")
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Report(), report_file=tmp_path / "report.yaml", results_dir=tmp_path / "toy")
    flow.run()
    assert calls == [(tmp_path / "report.yaml", tmp_path)]        # the folder of the results folders
    assert flow.report_path == tmp_path / "report.yaml" and flow.report_waiting is None
    flow2 = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                      report_builder=Report(), results_dir=tmp_path / "toy")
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


def test_the_net_budget_of_the_money_flows_is_a_constraint(tmp_path):
    metrics = dict(METRICS)
    metrics["metrics"] = METRICS["metrics"] + [
        {"name": "budget", "money_flow": "B", "sense": "maximise", "role": "constraint", "bound": 0.5}]
    metrics["money_flows"] = {**METRICS["money_flows"], "incentives": {"provider": "toy:cost"}}
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {}, metrics=metrics)
    assert flow.preflight() == []
    flow.check()
    ev = flow.simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    # I = cost 0.1 per sample of 0.1 = 1.0, T = S = 0: B = -1, G = -B - bound = 0.5
    assert ev.status == "completed" and ev.constraints == pytest.approx([0.5])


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
    for file in (tmp_path / "outputs" / "toy-ref").iterdir():
        file.unlink()
    make_flow(tmp_path, host, {}).run()
    assert submitted == ["toy-ref"] * 4                    # a cleanup left its folder without the files


def _without_money(tmp_path: Path, host: FakeHost, run_id: str) -> None:
    """Make the run `run_id` write no money.csv, as a run without a robotaxi writes no robotaxi file."""
    pattern, sbatch = next(r for r in host.responses if r[0].pattern == "sbatch")

    def submit(command: str) -> CommandResult:
        result = sbatch(command)
        (tmp_path / "outputs" / run_id / "money.csv").unlink(missing_ok=True)
        for path in [p for p in host.files if p.endswith(f"/{run_id}/outputs/money.csv")]:
            del host.files[path]
        return result

    host.responses.insert(0, (pattern, submit))


def _only_money(monkeypatch) -> None:
    """Every provider reads money.csv only."""
    class Share(MoneyProvider):
        def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
            return pd.DataFrame({"element": ["x"], "value": [self.amount(outputs, None, None, {})]})

    monkeypatch.setitem(PROVIDERS, "toy:share", Share("revenue"))


@pytest.mark.parametrize("remote", [False, True])
def test_a_reference_run_without_the_files_of_the_providers_is_reused(tmp_path, monkeypatch, remote):
    """The reference run has no robotaxi: when every provider reads robotaxi files, it writes none of them."""
    host, submitted = make_host(tmp_path)
    where = {}
    if remote:
        _remote_outputs(tmp_path, host)
        where["outputs_for"] = None
    _without_money(tmp_path, host, "toy-ref")
    _only_money(monkeypatch)
    for _ in range(3):
        flow = make_flow(tmp_path, host, _one_profile(), **where)
        flow.run()
        assert flow.failed == [] and submitted == ["toy-ref", "toy-r0000"]


@pytest.mark.parametrize("left", ["no folder", "empty folder"])
def test_a_reference_run_that_a_cleanup_removed_before_its_first_copy_runs_again(tmp_path, left):
    """Another computer, or a new cache folder: there is no local copy yet."""
    host, submitted = make_host(tmp_path)
    _remote_outputs(tmp_path, host)
    make_flow(tmp_path, host, {}, outputs_for=None).run()
    for path in [p for p in host.files if "/toy-ref/outputs/" in p]:
        del host.files[path]
        if left == "empty folder":
            host.dirs.add(path.rsplit("/", 1)[0])
    make_flow(tmp_path, host, {}, outputs_for=None).run()
    assert submitted == ["toy-ref"]                         # the local copy is there
    make_flow(tmp_path, host, {}, outputs_for=None, cache_dir=tmp_path / "cache2").run()
    assert submitted == ["toy-ref", "toy-ref"]


def test_build_exception_gives_a_failed_evaluation(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    real = flow.builder.build

    def build(run, *a, **kw):
        if run.run_id == "toy-r0001":
            raise RuntimeError("the build broke")
        return real(run, *a, **kw)

    flow.builder.build = build
    evs = flow.simulate([profile(0.2, 0.3, 4.0, 5), profile(0.3, 0.3, 4.0, 5), profile(0.4, 0.3, 4.0, 5)])
    assert [e.status for e in evs] == ["completed", "failed", "completed"]
    record = load_yaml(flow.results_dir / "runs" / "toy-r0001" / "run_record.yaml", RunRecord)
    assert "the build broke" in record.message


def test_a_long_build_error_is_cut_after_the_personal_paths_are_removed(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.ensure_reference()

    def build(*a, **kw):
        raise RuntimeError("x" * 494 + " /home/u/model/scenario/y")

    flow.builder.build = build
    [evaluation] = flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    message = load_yaml(flow._record_path(evaluation.run_id), RunRecord).message
    assert message == ("RuntimeError while building: " + "x" * 494)[:500]


def _file_at_home(name: str) -> FileNotFoundError:
    return FileNotFoundError(2, "No such file or directory", str(Path(os.path.expanduser("~")) / name))


def test_no_record_holds_a_personal_path_of_this_computer(tmp_path):
    """Neither the record of a run that an applier stops nor the one of a metric whose provider misses a file."""
    class NoStreets(Setter):
        def apply(self, value, draft, context):
            if value == 0.5:
                raise _file_at_home("my_streets.geojson")
            super().apply(value, draft, context)

    class NoFile(ShareProvider):
        def elements(self, outputs, params):
            raise _file_at_home(".cache/zrt/toy/modestats.csv")

    host, _ = make_host(tmp_path)
    registry = ApplierRegistry([NoStreets("tax_rates"), *(Setter(k) for k in KNOBS if k != "tax_rates")])
    flow = make_flow(tmp_path, host, {}, registry=registry)
    flow._extractor = None                                         # the flow makes its own extractor
    flow.extractor._loader = {**PROVIDERS, "toy:share": NoFile()}.__getitem__
    evaluations = flow.simulate([profile(0.5, 0.3, 4.0, 5), profile(0.2, 0.3, 4.0, 5)])
    assert [e.status for e in evaluations] == ["failed", "failed"]
    run, metrics = flow._record_path("toy-r0000"), flow._metric_path("toy-r0001")
    assert "No such file or directory: '~" in load_yaml(run, RunRecord).message
    assert "No such file or directory: '<local_cache_dir>" in load_yaml(metrics, MetricRecord).missing["car_share"][0]
    user = Path(os.path.expanduser("~")).name
    assert user not in run.read_text(encoding="utf-8") and user not in metrics.read_text(encoding="utf-8")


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


# -- platform of a search ------------------------------------------------------------------------------

SEARCH = {"search": {"epsilon": 0.02, "budget_runs": 12}}


class OneRunDriver:
    """Stands in for the search driver: one batch of one run."""

    def __init__(self, domains, settings, simulator, objectives, constraints, experiment):
        self.simulator = simulator

    def run(self, prior=None):
        new = self.simulator([profile(0.2, 0.3, 4.0, 5)])
        return SearchResult(experiment="toy", epsilon=0.02, objective_names=["car_share", "pt_share"],
                            evaluations=(prior or []) + new, policies=[], front=[])


@pytest.fixture
def one_run_driver(monkeypatch):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    import zrt.search.driver as driver_module

    monkeypatch.setattr(driver_module, "SearchDriver", OneRunDriver)


def _platforms(flow: ExperimentFlow) -> list:
    return load_yaml(flow.platforms_path, PlatformFile).platforms


def _files(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def _change_platform(monkeypatch) -> None:
    versions, system = flow_module.library_versions(), flow_module.platform_record()
    monkeypatch.setattr(flow_module, "library_versions", lambda: {**versions, "numpy": "0.0", "commit": "other"})
    monkeypatch.setattr(flow_module, "platform_record",
                        lambda: {**system, "system": "other system", "processor": "other"})


def test_a_search_records_its_platform_once(tmp_path, one_run_driver):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, SEARCH)
    flow.run()
    first = _platforms(flow)
    assert len(first) == 1 and first[0].from_evaluation == 0
    assert first[0].versions == flow_module.library_versions()
    assert first[0].platform == flow_module.platform_record()
    make_flow(tmp_path, host, SEARCH).run()
    assert _platforms(flow) == first                       # the same platform adds nothing


def test_a_resume_on_another_platform_stops_and_changes_nothing(tmp_path, one_run_driver, monkeypatch):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, SEARCH)
    flow.run()
    before, runs = _files(flow.results_dir), list(submitted)
    _change_platform(monkeypatch)
    with pytest.raises(ValueError) as info:
        make_flow(tmp_path, host, SEARCH).run()
    msg = str(info.value)
    assert "numpy: " in msg and "-> 0.0" in msg and "-> other system" in msg
    assert "processor" not in msg and "commit" not in msg
    assert "new experiment id" in msg and "--accept-platform" in msg
    assert _files(flow.results_dir) == before and submitted == runs


def test_an_accepted_platform_is_appended_after_an_interrupted_batch(tmp_path, one_run_driver, monkeypatch, caplog):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, SEARCH)
    flow.run()                                              # one evaluation, chosen on the first platform

    def stop(*a, **kw):
        raise KeyboardInterrupt

    again = make_flow(tmp_path, host, SEARCH)
    again.orchestrator.run_all = stop
    with pytest.raises(KeyboardInterrupt):
        again.simulate([profile(0.3, 0.3, 4.0, 5), profile(0.4, 0.3, 4.0, 5)])
    _change_platform(monkeypatch)
    last = make_flow(tmp_path, host, SEARCH, accept_platform=True)
    last.run()
    entries = _platforms(last)
    assert [e.from_evaluation for e in entries] == [0, 3]      # 1 stored and the 2 of the interrupted batch
    assert entries[1].versions["numpy"] == "0.0" and entries[1].platform["system"] == "other system"
    assert "numpy: " in caplog.text
    make_flow(tmp_path, host, SEARCH).run()                    # the last entry counts: nothing to accept
    assert _platforms(last) == entries


def test_a_pilot_writes_no_platform_file(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    flow.run()
    assert not flow.platforms_path.exists()


def test_evaluations_without_a_platform_file_give_a_warning(tmp_path, one_run_driver, caplog):
    host, _ = make_host(tmp_path)
    make_flow(tmp_path, host, SEARCH).simulate([profile(0.2, 0.3, 4.0, 5)])
    flow = make_flow(tmp_path, host, SEARCH)
    flow.run()
    assert "no platform is recorded for the first 1 evaluations" in caplog.text
    assert [e.from_evaluation for e in _platforms(flow)] == [1]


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


def test_preflight_names_each_setting_without_applier(tmp_path):
    host, _ = make_host(tmp_path)
    run_settings = {**SETTINGS, "predicted_wait_limit_s": 0.0,
                    "service_type": {"form": "door-to-door"}, "rebalancing": {"strategy": "grid"}}
    flow = make_flow(tmp_path, host, {"run_settings": run_settings})
    assert flow.preflight() == [f"no applier for setting '{name}'"
                                for name in ("predicted_wait_limit_s", "service_type", "rebalancing")]


def test_preflight_counts_a_wait_limit_of_0_as_set(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "predicted_wait_limit_s": 0.0}})
    assert flow.preflight() == ["no applier for setting 'predicted_wait_limit_s'"]


class Checker(Setter):
    """A toy applier with a check of the run."""

    def __init__(self, name: str, check):
        super().__init__(name)
        self.check = check


def _refuse(run: RunFile) -> list[str]:
    return ["service_type: this form is not offered"]


def _checked_flow(tmp_path: Path, extra: dict, checker: Checker, **kwargs) -> tuple[ExperimentFlow, list[str]]:
    """A flow with the applier `checker` in place of any toy applier of its name, and a service type."""
    host, submitted = make_host(tmp_path)
    registry = ApplierRegistry([*(Setter(k) for k in KNOBS), checker])
    service = {"service_type": {"form": "door-to-door"}} if checker.name == "service_type" else {}
    run_settings = {**SETTINGS, **service}
    flow = make_flow(tmp_path, host, {"run_settings": run_settings, **extra}, registry=registry, **kwargs)
    return flow, submitted


def _three_fares(*fares: float) -> dict:
    return {"profiles": [profile(0.2, 0.3, fare, 5).model_dump() for fare in fares]}


def test_preflight_of_a_pilot_gives_one_line_for_a_refused_setting(tmp_path):
    flow, submitted = _checked_flow(tmp_path, _three_fares(4.0, 5.0, 6.0), Checker("service_type", _refuse))
    assert flow.preflight() == ["service_type: this form is not offered (profiles 1, 2, 3 of the experiment file)"]
    with pytest.raises(ValueError, match="not offered"):
        flow.run()
    assert submitted == []


def test_preflight_of_a_pilot_names_only_the_refused_profile(tmp_path):
    def check(run):
        return ["fare: too high"] if run.operator.knobs["fare"] > 5 else []

    flow, _ = _checked_flow(tmp_path, _three_fares(4.0, 6.0, 4.0), Checker("fare", check))
    assert flow.preflight() == ["fare: too high (profile 2 of the experiment file)"]


def test_preflight_of_a_pilot_names_a_knob_outside_its_domain(tmp_path):
    extra = _three_fares(4.0, 12.0, 4.0)
    extra["profiles"][2]["operator"]["forms"] = {}
    flow, submitted = _checked_flow(tmp_path, extra, Checker("fare", lambda run: []))
    assert flow.preflight() == [
        "knob 'fare': value 12.0 is outside the domain (profile 2 of the experiment file)",
        "knob 'fare': form None differs from the domain's form 'per_km' (profile 3 of the experiment file)"]
    with pytest.raises(ValueError, match="outside the domain"):
        flow.run()
    assert submitted == []


def test_preflight_of_a_pilot_names_a_check_that_raises(tmp_path):
    def check(run):
        raise RuntimeError("boom")

    flow, _ = _checked_flow(tmp_path, _three_fares(4.0), Checker("service_type", check))
    assert flow.preflight() == ["the checks of the appliers fail: RuntimeError: boom "
                                "(profile 1 of the experiment file)"]


def test_preflight_of_a_search_stops_a_refused_setting(tmp_path):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    flow, submitted = _checked_flow(tmp_path, SEARCH, Checker("service_type", _refuse))
    assert flow.preflight() == ["service_type: this form is not offered"]
    with pytest.raises(ValueError, match="not offered"):
        flow.run()
    assert submitted == []


def test_preflight_of_a_search_leaves_a_check_of_a_free_knob_to_the_builder(tmp_path, caplog):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")

    def check(run):
        return [] if run.operator.knobs["fare"] else ["fare: 0"]

    flow, _ = _checked_flow(tmp_path, SEARCH, Checker("service_type", check))
    with caplog.at_level("WARNING", logger="zrt.flow"):
        assert flow.preflight() == []
    warnings = [r.getMessage() for r in caplog.records if r.name == "zrt.flow" and "appliers" in r.getMessage()]
    assert len(warnings) == 1 and "KeyError" in warnings[0] and "'fare'" in warnings[0]
    assert "every run of the search fails when it is built, after the reference run" in warnings[0]


def test_preflight_of_a_search_checks_a_run_with_the_fixed_knobs_only(tmp_path):
    seen = []

    def check(run):
        seen.append((set(run.municipality.knobs), set(run.operator.knobs), run.is_reference))
        return []

    flow, _ = _checked_flow(tmp_path, SEARCH, Checker("service_type", check), domains=_fixed(fleet_size=5))
    flow.preflight()
    assert seen == [(set(), {"fleet_size"}, False)]


@pytest.mark.parametrize("change, fields", [
    ({"config": "other_config.xml"}, "config"),
    ({"model_tag": "model-v3", "variant": "v1"}, "model_tag, variant"),
    ({"people_knobs": {"utility_weights": [1.0]}}, "people_knobs"),
])
def test_preflight_stops_a_reference_scenario_that_differs(tmp_path, change, fields):
    host, submitted = make_host(tmp_path)
    reference = {"model_tag": "model-v2", "config": "toy_config.xml", **change}
    flow = make_flow(tmp_path, host, {"reference_scenario": reference},
                     registry=ApplierRegistry([Setter(k) for k in (*KNOBS, "utility_weights")]))
    problems = flow.preflight()
    assert len(problems) == 1
    assert f"differ in {fields}:" in problems[0]
    assert "a reference run has the scenario of the runs of its experiment" in problems[0]
    with pytest.raises(ValueError, match="reference_scenario"):
        flow.run()
    assert submitted == []                                     # nothing ran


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
    assert {"fare", "fleet_size"} <= names
    assert not names & {"tax_rates", "subsidy_rates"}          # money knobs need no applier


def test_example_experiment_has_one_scenario_on_the_supplied_config():
    path = Path(__file__).resolve().parents[1] / "examples" / "experiment.yaml"
    experiment = load_yaml(path, Experiment)
    assert experiment.scenario == experiment.reference_scenario
    assert experiment.scenario.config == "zurich_config.xml"
    assert "--drt-vehicles" in path.read_text(encoding="utf-8")


# -- results folder, cache, entry ----------------------------------------------------------------------

def test_default_results_dir_comes_from_the_settings(tmp_path):
    path = tmp_path / "experiment.yaml"
    experiment = Experiment.model_validate({
        "experiment_id": "toy", "purpose": "t", "scenario": {"model_tag": "m"}, "reference_scenario": {"model_tag": "m"},
        "knob_domains": "d.yaml", "metric_definitions": "m.yaml", "run_settings": SETTINGS,
        "profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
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
            states.append(yaml.safe_load((results_dir / "toy" / "experiment_entry.yaml").read_text(encoding="utf-8")))
            return report_file

    host, _ = make_host(tmp_path)
    (tmp_path / "report.yaml").write_text("experiments: [toy]\n", encoding="utf-8")
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]},
                     report_builder=Report(), report_file=tmp_path / "report.yaml", results_dir=tmp_path / "toy")
    real = flow._write_entry
    written = []
    flow._write_entry = lambda s: (written.append(s), real(s))
    flow.run()
    assert written[0] == "running" and states[0]["status"] == "done" and states[0]["experiment_id"] == "toy"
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


def _stop_at_the_write_of(monkeypatch, name: str) -> None:
    """A stop (Ctrl-C) just before the written file `name` takes its place."""
    real = data_common._replace

    def replace(source, target):
        if Path(target).name == name:
            raise KeyboardInterrupt
        real(source, target)

    monkeypatch.setattr(data_common, "_replace", replace)


def _with_crlf(path: Path) -> None:
    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))


def test_a_stop_while_an_input_is_copied_leaves_no_cut_copy(tmp_path, monkeypatch):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    source = tmp_path / "exp" / "domains.yaml"
    _with_crlf(source)
    _stop_at_the_write_of(monkeypatch, "knob_domains.yaml")
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    inputs = flow.results_dir / "inputs"
    assert sorted(p.name for p in inputs.iterdir()) == ["experiment.yaml"]
    assert submitted == []
    monkeypatch.undo()
    flow.run()
    assert (inputs / "knob_domains.yaml").read_bytes() == source.read_bytes()
    assert submitted == ["toy-ref", "toy-r0000"]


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


# -- outputs cache -------------------------------------------------------------------------------------

def _remote_outputs(tmp_path: Path, host: FakeHost) -> None:
    """Make the fake sbatch leave each run's outputs in its run folder on the host too."""
    sbatch = next(fn for pattern, fn in host.responses if pattern.pattern == "sbatch")

    def with_remote(command: str) -> CommandResult:
        script = re.search(r"sbatch --parsable '?([^' ]+)", command).group(1)
        root = script.rsplit("/", 1)[0]
        run_id = root.rsplit("/", 1)[1]
        result = sbatch(command)
        for name in ("modestats.csv", "money.csv"):
            local = tmp_path / "outputs" / run_id / name
            if local.is_file():
                host.files[f"{root}/outputs/{name}"] = local.read_text()
        return result

    host.responses.insert(0, (re.compile("sbatch"), with_remote))


def test_a_new_results_folder_never_reads_the_cached_outputs_of_an_old_run(tmp_path):
    host, _ = make_host(tmp_path)
    _remote_outputs(tmp_path, host)
    first = make_flow(tmp_path, host, {}, outputs_for=None).simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    second = make_flow(tmp_path, host, {}, outputs_for=None, results_dir=tmp_path / "results2")
    ev = second.simulate([profile(0.9, 0.9, 4.0, 5)])[0]
    assert first.run_id == ev.run_id == "toy-r0000"
    assert first.objectives[0] == pytest.approx(toy_car(0.2, 0.3, 4.0))
    assert ev.objectives[0] == pytest.approx(toy_car(0.9, 0.9, 4.0))


@pytest.mark.parametrize("marker", ["other job", "other end time", "no marker", "unreadable"])
def test_a_cache_of_another_job_is_fetched_again(tmp_path, marker, caplog):
    host, _ = make_host(tmp_path)
    remote = "/home/u/zrt_runs/toy/toy-r0000/outputs/modestats.csv"
    flow = make_flow(tmp_path, host, {}, outputs_for=None)
    folder = flow._folder("toy-r0000")

    def record(job: str, end: str) -> RunRecord:
        return RunRecord(run_id="toy-r0000", status="completed", code_version="abcdef1", slurm_job_id=job,
                         end_time=end)

    old = record("100", "2026-01-01T01:00:00Z")
    host.files[remote] = "old"
    out = flow.outputs_for(folder, old)
    host.files[remote] = "new"
    assert (flow.outputs_for(folder, old).root / "modestats.csv").read_text() == "old"    # same job: reused
    source = out.root.with_name("toy-r0000.source.yaml")
    assert yaml.safe_load(source.read_text(encoding="utf-8"))["slurm_job_id"] == "100"
    new = old
    if marker == "other job":
        new = record("101", "2026-01-01T01:00:00Z")
    elif marker == "other end time":
        new = record("100", "2026-01-02T01:00:00Z")
    elif marker == "no marker":
        source.rename(tmp_path / "gone")
    else:
        source.write_text(": [", encoding="utf-8")
    with caplog.at_level("INFO", logger="zrt.flow"):
        out = flow.outputs_for(folder, new)
    assert (out.root / "modestats.csv").read_text() == "new"
    assert (out.root.with_name("toy-r0000.old1") / "modestats.csv").read_text() == "old"
    assert any("toy-r0000" in r.getMessage() and "cache" in r.getMessage() for r in caplog.records)


def _stale_cache(tmp_path: Path, run_id: str) -> Path:
    cache = tmp_path / "cache" / "outputs" / "toy" / run_id
    cache.mkdir(parents=True)
    (cache / "modestats.csv").write_text("stale")
    return cache


def test_the_cache_is_retired_before_a_run_is_built(tmp_path):
    host, _ = make_host(tmp_path)
    cache = _stale_cache(tmp_path, "toy-r0000")
    make_flow(tmp_path, host, {}).simulate([profile(0.2, 0.3, 4.0, 5)])
    assert not cache.exists() and cache.with_name("toy-r0000.old1").is_dir()


def test_the_cache_is_retired_before_a_pending_run_is_built(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    flow = make_flow(tmp_path, host, extra)
    flow.ensure_reference()

    def stop(*a, **kw):
        raise KeyboardInterrupt

    flow.builder.build = stop
    with pytest.raises(KeyboardInterrupt):
        flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    cache = _stale_cache(tmp_path, "toy-r0000")
    make_flow(tmp_path, host, extra).run()
    assert submitted == ["toy-ref", "toy-r0000"]
    assert not cache.exists() and cache.with_name("toy-r0000.old1").is_dir()


def test_the_cache_of_a_polled_run_is_not_retired(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    flow = make_flow(tmp_path, host, extra)
    flow.ensure_reference()

    def stop(handle):
        raise KeyboardInterrupt

    flow.orchestrator.executor.state = stop
    with pytest.raises(KeyboardInterrupt):
        flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    cache = _stale_cache(tmp_path, "toy-r0000")
    make_flow(tmp_path, host, extra).run()
    assert submitted == ["toy-ref", "toy-r0000"]
    assert cache.is_dir() and not cache.with_name("toy-r0000.old1").exists()


def _cached(cache: Path) -> list[str]:
    return sorted(p.relative_to(cache).as_posix() for p in cache.rglob("*") if p.is_file())


def _run_with_outputs(tmp_path: Path, files: dict[str, str]):
    """A flow with the default outputs, and one completed run whose output folder on the host holds `files`."""
    host, _ = make_host(tmp_path)
    for name, text in files.items():
        host.files[f"/home/u/zrt_runs/toy/toy-r0000/outputs/{name}"] = text
    flow = make_flow(tmp_path, host, {}, outputs_for=None)
    record = RunRecord(run_id="toy-r0000", status="completed", code_version="abcdef1", slurm_job_id="100",
                       end_time="2026-01-01T01:00:00Z")
    return host, flow, flow._folder("toy-r0000"), record


def test_only_the_needed_outputs_reach_the_cache(tmp_path):
    host, _ = make_host(tmp_path)
    _remote_outputs(tmp_path, host)
    job = next(fn for pattern, fn in host.responses if pattern.pattern == "sbatch")

    def with_extra_files(command: str) -> CommandResult:
        result = job(command)
        root = re.search(r"sbatch --parsable '?([^' ]+)", command).group(1).rsplit("/", 1)[0]
        for name in ("events.xml", "other.csv", "ITERS/it.1/x.csv"):
            host.files[f"{root}/outputs/{name}"] = "extra"
        return result

    host.responses.insert(0, (re.compile("sbatch"), with_extra_files))
    flow = make_flow(tmp_path, host, {}, outputs_for=None)
    ev = flow.simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    for run_id in ("toy-ref", "toy-r0000"):
        assert _cached(tmp_path / "cache" / "outputs" / "toy" / run_id) == ["modestats.csv", "money.csv"]
    assert ev.status == "completed" and ev.objectives[0] == pytest.approx(toy_car(0.2, 0.3, 4.0))
    rec = load_yaml(flow.results_dir / "runs" / "toy-r0000" / "metric_record.yaml", MetricRecord)
    assert rec.missing == {} and rec.money_flows is not None


def test_a_needed_output_in_a_folder_keeps_its_path(tmp_path, monkeypatch):
    monkeypatch.setitem(PROVIDERS, "toy:share", NestedProvider())
    host, flow, folder, record = _run_with_outputs(
        tmp_path, {"ITERS/it.1/x.csv": "x", "ITERS/it.1/y.csv": "y", "money.csv": "m"})
    assert _cached(flow.outputs_for(folder, record).root) == ["ITERS/it.1/x.csv", "money.csv"]


def test_a_second_call_for_the_same_job_fetches_nothing(tmp_path):
    host, flow, folder, record = _run_with_outputs(tmp_path, {"modestats.csv": "a", "money.csv": "m"})
    flow.outputs_for(folder, record)
    assert len(host.fetched) == 2
    assert _cached(flow.outputs_for(folder, record).root) == ["modestats.csv", "money.csv"]
    assert len(host.fetched) == 2


def test_an_output_needed_later_is_added_to_the_cache(tmp_path):
    host, flow, folder, record = _run_with_outputs(tmp_path, {"modestats.csv": "a"})
    out = flow.outputs_for(folder, record)
    assert _cached(out.root) == ["modestats.csv"] and out.missing(["money.csv"]) == ["money.csv"]
    host.files[f"{folder.outputs_dir}/money.csv"] = "m"
    assert _cached(flow.outputs_for(folder, record).root) == ["modestats.csv", "money.csv"]
    assert [p.rsplit("/", 1)[1] for p in host.fetched] == ["modestats.csv", "money.csv"]
    assert not out.root.with_name("toy-r0000.old1").exists()


def test_a_missing_output_folder_leaves_no_cache(tmp_path):
    host, flow, folder, record = _run_with_outputs(tmp_path, {})
    with pytest.raises(FileNotFoundError, match="does not exist"):
        flow.outputs_for(folder, record)
    assert not (tmp_path / "cache" / "outputs" / "toy" / "toy-r0000").exists()


# -- pre-flight: the patterns of the outputs ------------------------------------------------------------

class NestedProvider(ShareProvider):
    needed_outputs = ["ITERS/it.1/x.csv"]


@pytest.mark.parametrize("pattern, covered", [
    ("*.csv", False), ("ITERS/*.csv", False), ("ITERS?it.1/x.csv", False), ("ITERS/it.*/x.csv", True),
    ("ITERS/*/*.csv", True), ("ITERS/it.[0-9]/x.csv", True),
])
def test_preflight_patterns_do_not_cross_folders(tmp_path, monkeypatch, pattern, covered):
    monkeypatch.setitem(PROVIDERS, "toy:share", NestedProvider())
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "outputs_to_keep": [pattern, "money.csv"]}})
    problems = flow.preflight()
    assert problems == [] if covered else (len(problems) == 1 and "ITERS/it.1/x.csv" in problems[0])


@pytest.mark.parametrize("needed, pattern, covered", [
    ("modestats.csv", "modestats.csv", True), ("modestats.csv", "*.csv", True), (".hidden", "*", False),
    (".hidden", ".*", True), ("a/.hidden", "a/?hidden", False), ("a/b", "a/*", True), ("a/b", "*", False),
])
def test_preflight_patterns_match_like_a_bash_glob(tmp_path, monkeypatch, needed, pattern, covered):
    provider = ShareProvider()
    provider.needed_outputs = [needed]
    monkeypatch.setitem(PROVIDERS, "toy:share", provider)
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "outputs_to_keep": [pattern, "money.csv"]}})
    assert (flow.preflight() == []) == covered


# -- fixed knobs ---------------------------------------------------------------------------------------

def _fixed(**values) -> dict:
    return {**DOMAINS, "knobs": [{**k, "fixed_value": values[k["knob"]]} if k["knob"] in values else k
                                 for k in DOMAINS["knobs"]]}


def test_complete_adds_the_fixed_knobs_to_a_copy():
    domains = KnobDomains.model_validate(_fixed(fare=4.0, fleet_size=5, tax_rates=0.5))
    given = Strategy(knobs={"fleet_size": 5})
    done = domains.complete("operator", given)
    assert done.knobs == {"fleet_size": 5, "fare": 4.0} and done.forms == {"fare": "per_km"}
    assert given.knobs == {"fleet_size": 5} and given.forms == {}
    assert domains.complete("municipality", Strategy()).knobs == {"tax_rates": 0.5}


@pytest.mark.parametrize("extra", [
    {"search": {"epsilon": 0.1, "budget_runs": 5}},
    {"profiles": [{"municipality": {"knobs": {"tax_rates": 0.1, "subsidy_rates": 0.1}},
                   "operator": {"knobs": {"fare": 1.0}, "forms": {"fare": "per_km"}}}]},
])
def test_preflight_needs_an_applier_for_a_fixed_knob(tmp_path, extra):
    if "search" in extra:
        pytest.importorskip("torch")
        pytest.importorskip("botorch")
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, extra, domains=_fixed(fleet_size=5),
                     registry=ApplierRegistry([Setter(k) for k in KNOBS if k != "fleet_size"]))
    assert flow.preflight() == ["no applier for knob 'fleet_size'"]


def test_a_profile_without_a_fixed_knob_gets_its_value(tmp_path):
    applied = []

    class Recorder(Setter):
        def apply(self, value, draft, context):
            applied.append((draft.run.run_id if hasattr(draft, "run") else None, value))
            super().apply(value, draft, context)

    p = Profile(municipality=Strategy(knobs={"tax_rates": 0.2, "subsidy_rates": 0.3}),
                operator=Strategy(knobs={"fleet_size": 5}))
    extra = {"profiles": [p.model_dump()]}
    registry = ApplierRegistry([Setter(k) for k in KNOBS if k != "fare"] + [Recorder("fare")])
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, extra, domains=_fixed(fare=4.0), registry=registry)
    flow.run()
    run = from_yaml_text(host.files["/home/u/zrt_runs/toy/toy-r0000/run_file.yaml"], RunFile)
    assert run.operator.knobs == {"fleet_size": 5, "fare": 4.0} and run.operator.forms == {"fare": "per_km"}
    assert [v for _, v in applied] == [4.0]
    assert flow.experiment.profiles[0] == p                     # the profile is not changed
    flow2 = make_flow(tmp_path, host, extra, domains=_fixed(fare=4.0), registry=registry)
    flow2.run()
    assert submitted == ["toy-ref", "toy-r0000"]                # the completed profile is not run again


# -- missing money flows and values that are not finite --------------------------------------------------

class AbsentMoney(MoneyProvider):
    needed_outputs = ["absent.csv"]


def test_missing_money_flows_give_a_failed_evaluation(tmp_path, monkeypatch, caplog):
    monkeypatch.setitem(PROVIDERS, "toy:cost", AbsentMoney("cost"))
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    with caplog.at_level("WARNING", logger="zrt.flow"):
        ev = flow.simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    assert ev.status == "failed" and ev.objectives == [] and ev.profit is None
    assert any("toy-r0000" in r.getMessage() and "absent.csv" in r.getMessage()
               for r in caplog.records if r.name == "zrt.flow")
    assert (flow.results_dir / "runs" / "toy-r0000" / "metric_record.yaml").is_file()


@pytest.mark.parametrize("what", ["objective", "constraint", "profit"])
def test_a_value_that_is_not_finite_gives_a_failed_evaluation(tmp_path, caplog, what):
    metrics = dict(METRICS)
    metrics["metrics"] = METRICS["metrics"] + [
        {"name": "cap", "provider": "toy:share", "quantity_params": {"mode": "car"},
         "inner_aggregator": {"name": "sum"}, "outer_aggregator": {"name": "sum"},
         "sense": "minimise", "role": "constraint", "bound": 0.1}]
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {}, metrics=metrics)
    real = flow.extractor.extract

    def extract(*a):                          # an extractor that lets such a value through
        record = real(*a)
        if what == "profit":
            record.money_flows = record.money_flows.model_copy(update={"Pi": float("nan")})
        else:
            record.values["car_share" if what == "objective" else "cap"].value = float("inf")
        return record

    flow.extractor.extract = extract
    with caplog.at_level("WARNING", logger="zrt.flow"):
        ev = flow.simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    assert ev.status == "failed" and ev.objectives == [] and ev.constraints == [] and ev.profit is None
    assert any("toy-r0000" in r.getMessage() and "finite" in r.getMessage() for r in caplog.records)
    assert (flow.results_dir / "runs" / "toy-r0000" / "metric_record.yaml").is_file()


# -- a pilot: a completed run is evaluated again -----------------------------------------------------------

class BrokenMoney(MoneyProvider):
    """A provider with a fault: every run that it reads has no money flows."""

    def amount(self, outputs: RunOutputs, run: RunFile, form, params: dict) -> float:
        raise ValueError("a fault of the provider")


class MoreMoney(MoneyProvider):
    needed_outputs = ["money.csv", "extra.csv"]


def _one_profile() -> dict:
    return {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}


def _broken_pilot(tmp_path: Path, monkeypatch, extra: dict) -> tuple[FakeHost, list[str], ExperimentFlow]:
    """A pilot whose runs all complete and have no evaluation; the provider is repaired after it."""
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, extra)
    with monkeypatch.context() as patch:
        patch.setitem(PROVIDERS, "toy:cost", BrokenMoney("cost"))
        flow.run()
    assert flow.failed == submitted[1:]
    return host, submitted, flow


def _stored(flow: ExperimentFlow) -> list[tuple[str, str]]:
    return [(e.run_id, e.status) for e in load_yaml(flow.evaluations_path, EvaluationFile).evaluations]


def test_a_completed_run_with_a_missing_metric_is_evaluated_again_without_a_job(tmp_path, monkeypatch):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _one_profile())
    flow = make_flow(tmp_path, host, _one_profile())
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000"]
    assert _stored(flow) == [("toy-r0000", "completed")] and flow.failed == []
    assert load_yaml(flow.results_dir / "runs" / "toy-r0000" / "metric_record.yaml", MetricRecord).missing == {}


def test_a_run_that_fails_the_evaluation_again_is_named_and_not_simulated(tmp_path, monkeypatch):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _one_profile())
    monkeypatch.setitem(PROVIDERS, "toy:cost", BrokenMoney("cost"))
    flow = make_flow(tmp_path, host, _one_profile())
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000"]
    assert flow.failed == ["toy-r0000"] and _stored(flow) == [("toy-r0000", "failed")]


@pytest.mark.parametrize("left", ["no folder", "empty folder"])
def test_a_run_whose_outputs_are_gone_is_simulated_again(tmp_path, monkeypatch, caplog, left):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _one_profile())
    outputs = tmp_path / "outputs" / "toy-r0000"
    outputs.rename(tmp_path / "removed")
    if left == "empty folder":
        outputs.mkdir()
    flow = make_flow(tmp_path, host, _one_profile())
    with caplog.at_level("WARNING", logger="zrt.flow"):
        flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _stored(flow) == [("toy-r0000", "failed"), ("toy-r0001", "completed")] and flow.failed == []
    assert any("toy-r0000" in r.getMessage() and "are gone" in r.getMessage() for r in caplog.records)


def test_a_run_without_the_files_of_the_providers_is_evaluated_again_and_not_simulated(tmp_path, monkeypatch):
    """Its other files show that no cleanup removed them: a new simulation would write none of them either."""
    host, submitted = make_host(tmp_path)
    _without_money(tmp_path, host, "toy-r0000")
    _only_money(monkeypatch)
    for _ in range(2):
        flow = make_flow(tmp_path, host, _one_profile())
        flow.run()
        assert flow.failed == ["toy-r0000"] and submitted == ["toy-ref", "toy-r0000"]


def test_a_run_with_other_settings_is_simulated_again(tmp_path, monkeypatch, caplog):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _one_profile())
    extra = {**_one_profile(), "run_settings": {**SETTINGS, "iterations": 6}}
    flow = make_flow(tmp_path, host, extra, overwrite_inputs=True)
    with caplog.at_level("WARNING", logger="zrt.flow"):
        flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-ref", "toy-r0001"]
    assert _stored(flow) == [("toy-r0000", "failed"), ("toy-r0001", "completed")]
    assert any("toy-r0000" in r.getMessage() and "settings.iterations" in r.getMessage() for r in caplog.records)


def test_a_profile_listed_twice_has_both_runs_evaluated_again(tmp_path, monkeypatch):
    twice = {"profiles": _one_profile()["profiles"] * 2}
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, twice)
    flow = make_flow(tmp_path, host, twice)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _stored(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")] and flow.failed == []


def test_a_profile_listed_twice_gets_the_second_run_that_it_misses(tmp_path):
    fail = {"toy-r0001"}
    host, submitted = make_host(tmp_path, fail)
    twice = {"profiles": _one_profile()["profiles"] * 2}
    make_flow(tmp_path, host, twice).run()
    fail.clear()
    flow = make_flow(tmp_path, host, twice)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001", "toy-r0002"]
    assert flow.failed == []


def test_a_failed_evaluation_of_a_removed_profile_stays(tmp_path, monkeypatch):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _one_profile())
    other = {"profiles": [profile(0.5, 0.1, 6.0, 7).model_dump()]}
    flow = make_flow(tmp_path, host, other, overwrite_inputs=True)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _stored(flow) == [("toy-r0000", "failed"), ("toy-r0001", "completed")] and flow.failed == []


def test_a_search_does_not_evaluate_a_failed_run_again(tmp_path, monkeypatch, one_run_driver):
    host, submitted = make_host(tmp_path)
    with monkeypatch.context() as patch:
        patch.setitem(PROVIDERS, "toy:cost", BrokenMoney("cost"))
        make_flow(tmp_path, host, SEARCH).run()
    flow = make_flow(tmp_path, host, SEARCH)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _stored(flow) == [("toy-r0000", "failed"), ("toy-r0001", "completed")]
    assert load_yaml(flow.results_dir / "runs" / "toy-r0000" / "metric_record.yaml", MetricRecord).missing


def test_a_copy_that_fails_in_the_evaluation_again_stops_and_the_next_call_evaluates(tmp_path, monkeypatch):
    host, submitted = _remote_host(tmp_path)
    extra = {**_one_profile(), "run_settings": {**SETTINGS,
                                                "outputs_to_keep": [*SETTINGS["outputs_to_keep"], "extra.csv"]}}
    with monkeypatch.context() as patch:
        patch.setitem(PROVIDERS, "toy:cost", BrokenMoney("cost"))
        make_flow(tmp_path, host, extra, outputs_for=None).run()
    # the repaired provider needs one more file that the run kept, so the call copies it
    monkeypatch.setitem(PROVIDERS, "toy:cost", MoreMoney("cost"))
    host.files["/home/u/zrt_runs/toy/toy-r0000/outputs/extra.csv"] = "x"
    _break_get(host, "toy-r0000", 10)
    with pytest.raises(RuntimeError, match="run toy-r0000 cannot be copied or read.*start the same command again"):
        make_flow(tmp_path, host, extra, outputs_for=None).run()
    flow = make_flow(tmp_path, host, extra, outputs_for=None)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000"]
    assert _stored(flow) == [("toy-r0000", "completed")]


def test_a_stop_keeps_the_runs_already_evaluated_again(tmp_path, monkeypatch):
    host, submitted, _ = _broken_pilot(tmp_path, monkeypatch, _two_profiles())
    flow = make_flow(tmp_path, host, _two_profiles())
    real, seen = flow.extractor.extract, []

    def extract(run, *a):
        if seen:
            raise KeyboardInterrupt
        seen.append(run.run_id)
        return real(run, *a)

    flow.extractor.extract = extract
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    assert _stored(flow) == [("toy-r0000", "completed"), ("toy-r0001", "failed")]
    again = make_flow(tmp_path, host, _two_profiles())
    real_again, seen_again = again.extractor.extract, []

    def count(run, *a):
        seen_again.append(run.run_id)
        return real_again(run, *a)

    again.extractor.extract = count
    again.run()
    assert seen_again == ["toy-r0001"] and submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _stored(again) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


# -- the job of the reference run across a stop ---------------------------------------------------------

def _stop_while_polling(flow: ExperimentFlow) -> None:
    def stop(handle):
        raise KeyboardInterrupt

    flow.orchestrator.executor.state = stop


def _count_builds(flow: ExperimentFlow) -> list[str]:
    built: list[str] = []
    real = flow.builder.build

    def build(run, *a, **kw):
        built.append(run.run_id)
        return real(run, *a, **kw)

    flow.builder.build = build
    return built


def test_the_reference_job_is_polled_after_a_stop(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    _stop_while_polling(flow)
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    assert yaml.safe_load((flow.results_dir / "reference_job.yaml").read_text(encoding="utf-8")) == {
        "run_id": "toy-ref", "job_id": "100", "done": False}
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    flow2.run()
    assert built == [] and submitted == ["toy-ref"]
    assert load_yaml(flow2.results_dir / "runs" / "toy-ref" / "run_record.yaml", RunRecord).status == "completed"


def test_the_record_of_the_reference_job_in_the_run_folder_is_used(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})

    def stop(record):
        raise KeyboardInterrupt

    flow._save_record = stop              # the job has ended, its record is in the run folder only
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    flow2.orchestrator.executor.state = lambda handle: pytest.fail("the job is not polled")
    flow2.ensure_reference()
    assert built == [] and submitted == ["toy-ref"]
    assert load_yaml(flow2.results_dir / "runs" / "toy-ref" / "run_record.yaml", RunRecord).slurm_job_id == "100"


def test_the_reference_runs_again_when_the_recorded_job_failed(tmp_path):
    fail = {"toy-ref"}
    host, submitted = make_host(tmp_path, fail=fail)
    flow = make_flow(tmp_path, host, {})
    _stop_while_polling(flow)
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    cache = _stale_cache(tmp_path, "toy-ref")
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    real = flow2.orchestrator.executor.finish

    def finish(handle):
        record = real(handle)
        fail.clear()          # the next job completes
        return record

    flow2.orchestrator.executor.finish = finish
    flow2.ensure_reference()
    assert built == ["toy-ref"] and submitted == ["toy-ref", "toy-ref"]
    assert not cache.exists()


def test_a_stop_after_a_second_reference_job_polls_the_second(tmp_path):
    fail = {"toy-ref"}
    host, submitted = make_host(tmp_path, fail=fail)
    with pytest.raises(RuntimeError, match="did not complete"):
        make_flow(tmp_path, host, {}).run()
    fail.clear()
    flow = make_flow(tmp_path, host, {})
    _stop_while_polling(flow)
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    flow2.ensure_reference()       # the failed record of the first job does not count for the second
    assert built == [] and submitted == ["toy-ref", "toy-ref"]


# -- the seed of a profile -------------------------------------------------------------------------------

def test_the_evaluations_of_a_batch_keep_the_seed_of_their_profile(tmp_path):
    host, _ = make_host(tmp_path, fail={"toy-r0001"})
    flow = make_flow(tmp_path, host, {})
    bad = Profile(municipality=Strategy(knobs={"tax_rates": 5.0, "subsidy_rates": 0.1}),
                  operator=Strategy(knobs={"fare": 1.0, "fleet_size": 1}, forms={"fare": "per_km"}), seed=13)
    profiles = [profile(0.2, 0.3, 4.0, 5).model_copy(update={"seed": 11}),
                profile(0.3, 0.3, 4.0, 5).model_copy(update={"seed": 12}), bad, profile(0.4, 0.3, 4.0, 5)]
    evs = flow.simulate(profiles)
    assert [e.status for e in evs] == ["completed", "failed", "failed", "completed"]
    assert [e.profile.seed for e in evs] == [11, 12, 13, None]
    assert [e.profile.seed for e in load_yaml(flow.evaluations_path, EvaluationFile).evaluations] == [11, 12, 13, None]


@pytest.mark.parametrize("stopped_at", ["build", "poll"])
def test_a_resumed_batch_keeps_the_seeds(tmp_path, stopped_at):
    host, _ = make_host(tmp_path)
    p = profile(0.2, 0.3, 4.0, 5).model_copy(update={"seed": 11})
    extra = {"profiles": [p.model_dump()]}
    flow = make_flow(tmp_path, host, extra)
    flow.ensure_reference()

    def stop(*a, **kw):
        raise KeyboardInterrupt

    if stopped_at == "build":
        flow.builder.build = stop
    else:
        flow.orchestrator.executor.state = stop
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    flow2 = make_flow(tmp_path, host, extra)
    flow2.run()
    assert [e.profile.seed for e in flow2.evaluations] == [11]


def test_a_pilot_profile_with_a_seed_is_not_run_again(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_copy(update={"seed": 11}).model_dump()]}
    make_flow(tmp_path, host, extra).run()
    make_flow(tmp_path, host, extra).run()
    assert submitted == ["toy-ref", "toy-r0000"]


# -- what a resume takes as built, and which record counts ------------------------------------------------

def _stop_in_the_build(flow: ExperimentFlow, profiles: list[Profile]) -> None:
    """Stop the flow at the first build of a batch: pending.yaml is written, no run folder is built."""
    flow.ensure_reference()

    def stop(*a, **kw):
        raise KeyboardInterrupt

    flow.builder.build = stop
    with pytest.raises(KeyboardInterrupt):
        flow.simulate(profiles)


def test_a_resume_never_takes_the_run_folder_or_record_of_an_old_run(tmp_path):
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {}).simulate([profile(0.2, 0.3, 4.0, 5)])
    old_record = host.files["/home/u/zrt_runs/toy/toy-r0000/run_record.yaml"]
    new = profile(0.9, 0.9, 4.0, 5)
    results2 = tmp_path / "results2"                       # an emptied results folder: the ids restart at r0000
    _stop_in_the_build(make_flow(tmp_path, host, {}, results_dir=results2), [new])
    assert host.files["/home/u/zrt_runs/toy/toy-r0000/run_record.yaml"] == old_record
    flow = make_flow(tmp_path, host, {}, results_dir=results2)
    built = _count_builds(flow)
    flow._load_state()
    flow._finish_pending(flow.ensure_reference())
    assert built == ["toy-r0000"]
    assert submitted == ["toy-ref", "toy-r0000", "toy-ref", "toy-r0000"]
    ev = flow.evaluations[0]
    assert ev.objectives[0] == pytest.approx(toy_car(0.9, 0.9, 4.0))
    assert load_yaml(results2 / "runs" / "toy-r0000" / "run_record.yaml", RunRecord).slurm_job_id == "103"


@pytest.mark.parametrize("damage", ["partial", "other knobs", "other seed", "unreadable run file"])
def test_a_resume_builds_a_folder_again_unless_it_is_the_whole_folder_of_the_run(tmp_path, damage):
    host, submitted = make_host(tmp_path)
    p = profile(0.2, 0.3, 4.0, 5)
    flow = make_flow(tmp_path, host, {})
    flow.ensure_reference()

    def stop(*a, **kw):
        raise KeyboardInterrupt

    flow.orchestrator.executor.submit = stop               # the folder is built, the job is not submitted
    with pytest.raises(KeyboardInterrupt):
        flow.simulate([p])
    root = "/home/u/zrt_runs/toy/toy-r0000"
    run = from_yaml_text(host.files[f"{root}/run_file.yaml"], RunFile)
    if damage == "partial":
        del host.files[f"{root}/build_info.yaml"]          # the builder writes it last
        del host.files[f"{root}/overrides.yaml"]
    elif damage == "unreadable run file":
        host.files[f"{root}/run_file.yaml"] = "run_id: ["
    else:
        other = (run.model_copy(update={"operator": Strategy(knobs={"fare": 1.0, "fleet_size": 5},
                                                             forms={"fare": "per_km"})})
                 if damage == "other knobs"
                 else run.model_copy(update={"settings": run.settings.model_copy(update={"seed": 99})}))
        host.files[f"{root}/run_file.yaml"] = yaml.safe_dump(other.model_dump(mode="json"))
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    flow2._load_state()
    flow2._finish_pending(flow2.ensure_reference())
    assert built == ["toy-r0000"]
    assert any(c.startswith(f"mv {root} ") for c in host.commands)         # the old folder is moved aside
    assert submitted == ["toy-ref", "toy-r0000"]
    assert from_yaml_text(host.files[f"{root}/run_file.yaml"], RunFile) == run
    assert flow2.evaluations[0].status == "completed"


def test_a_resume_keeps_a_whole_run_folder(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.ensure_reference()

    def stop(*a, **kw):
        raise KeyboardInterrupt

    flow.orchestrator.executor.submit = stop
    with pytest.raises(KeyboardInterrupt):
        flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    flow2 = make_flow(tmp_path, host, {})
    built = _count_builds(flow2)
    flow2._load_state()
    flow2._finish_pending(flow2.ensure_reference())
    assert built == [] and submitted == ["toy-ref", "toy-r0000"]


def test_a_job_whose_run_folder_is_gone_is_cancelled_and_submitted_again(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.ensure_reference()
    _stop_while_polling(flow)
    with pytest.raises(KeyboardInterrupt):
        flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    del host.files["/home/u/zrt_runs/toy/toy-r0000/build_info.yaml"]
    flow2 = make_flow(tmp_path, host, {})
    flow2._load_state()
    flow2._finish_pending(flow2.ensure_reference())
    assert "scancel 101" in host.commands
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0000"]
    assert load_yaml(flow2.results_dir / "runs" / "toy-r0000" / "run_record.yaml", RunRecord).slurm_job_id == "102"


# -- one flow per results folder --------------------------------------------------------------------------

def test_a_second_flow_on_the_experiment_stops(tmp_path):
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    flow = make_flow(tmp_path, host, extra)
    real = flow.builder.build
    seen = {}

    def build(*a, **kw):
        if not seen:                                       # while the first flow runs
            seen["lock"] = yaml.safe_load(flow.lock_path.read_text(encoding="utf-8"))
            with pytest.raises(ValueError, match=r"flow\.lock.*If no flow runs on this experiment, remove the file"):
                make_flow(tmp_path, host, extra).run()
            seen["kept"] = flow.lock_path.is_file()        # the second flow leaves the lock of the first
        return real(*a, **kw)

    flow.builder.build = build
    flow.run()
    assert set(seen["lock"]) == {"pid", "started"} and seen["lock"]["pid"] == os.getpid()
    assert str(seen["lock"]["started"]).endswith("+00:00")
    assert seen["kept"] and submitted == ["toy-ref", "toy-r0000"]
    assert not flow.lock_path.exists()


@pytest.mark.parametrize("error", [RuntimeError, KeyboardInterrupt])
def test_the_lock_is_removed_after_an_error(tmp_path, error):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    seen = []

    def fail(*a, **kw):
        seen.append(flow.lock_path.is_file())
        raise error("stop")

    flow.builder.build = fail
    with pytest.raises(error):
        flow.run()
    assert seen == [True] and not flow.lock_path.exists()


# -- extra input files ------------------------------------------------------------------------------------

def test_an_extra_input_is_kept_and_a_change_stops_the_resume(tmp_path):
    host, submitted = make_host(tmp_path)
    game = tmp_path / "game.yaml"
    game.write_text("a: 1\n", encoding="utf-8")
    extra = {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]}
    flow = make_flow(tmp_path, host, extra, extra_inputs={"game": game})
    flow.run()
    copy = flow.results_dir / "inputs" / "game.yaml"
    assert copy.read_bytes() == game.read_bytes()
    entry = yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))
    assert entry["files"]["game"] == "inputs/game.yaml"
    game.write_text("a: 2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="inputs changed since the experiment started.*game.yaml"):
        make_flow(tmp_path, host, extra, extra_inputs={"game": game}).run()
    assert submitted == ["toy-ref", "toy-r0000"] and copy.read_text(encoding="utf-8") == "a: 1\n"
    make_flow(tmp_path, host, extra, extra_inputs={"game": game}, overwrite_inputs=True).run()
    assert copy.read_bytes() == game.read_bytes()


def test_a_search_started_outside_the_container_does_not_go_on_inside_it(tmp_path, one_run_driver, monkeypatch):
    monkeypatch.delenv("ZRT_IMAGE", raising=False)
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, SEARCH).run()
    monkeypatch.setenv("ZRT_IMAGE", "zrt:abc")
    with pytest.raises(ValueError, match="container: nothing -> zrt:abc"):
        make_flow(tmp_path, host, SEARCH).run()
    assert submitted == ["toy-ref", "toy-r0000"]
    make_flow(tmp_path, host, SEARCH, accept_platform=True).run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]


# -- the reference run belongs to the present settings --------------------------------------------------

@pytest.mark.parametrize("change, field", [({"sample_size": 0.2}, "settings.sample_size"),
                                           ({"seed": 2}, "settings.seed"),
                                           ({"resources": {**SETTINGS["resources"], "cpus": 6}},
                                            "settings.resources.cpus")])
def test_the_reference_runs_again_when_its_settings_changed(tmp_path, caplog, change, field):
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {}).run()
    changed = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, **change}}, overwrite_inputs=True)
    with caplog.at_level("WARNING", logger="zrt.flow"):
        changed.run()
    assert submitted == ["toy-ref", "toy-ref"]
    assert any(f"another {field}" in r.getMessage() for r in caplog.records)


def test_the_reference_is_reused_when_only_the_time_changed(tmp_path):
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {}).run()
    settings = {**SETTINGS, "resources": {**SETTINGS["resources"], "time": "08:00:00"}}
    make_flow(tmp_path, host, {"run_settings": settings}, overwrite_inputs=True).run()
    assert submitted == ["toy-ref"]


def test_settings_that_cannot_be_compared_give_a_warning(tmp_path, caplog):
    """The run folder is gone, as after a cleanup of the scratch storage, and the local copy of the outputs is there."""
    host, submitted = make_host(tmp_path)
    _remote_outputs(tmp_path, host)
    make_flow(tmp_path, host, {}, outputs_for=None).run()
    for path in [p for p in host.files if "/toy-ref/" in p]:
        del host.files[path]
    settings = {**SETTINGS, "sample_size": 0.2}
    with caplog.at_level("WARNING", logger="zrt.flow"):
        make_flow(tmp_path, host, {"run_settings": settings}, outputs_for=None, overwrite_inputs=True).run()
    assert submitted == ["toy-ref"]
    assert any("the run file of run toy-ref cannot be read, so its settings cannot be compared" in r.getMessage()
               for r in caplog.records)


# -- a copy that fails ----------------------------------------------------------------------------------

def _break_get(host: FakeHost, run_id: str, times: int) -> None:
    """Make the next `times` copies of an output of `run_id` fail as a lost connection does."""
    real, left = host.get, [times]

    def get(remote: str, local: Path) -> None:
        if f"/{run_id}/" in remote and left[0]:
            left[0] -= 1
            raise HostError("connection lost")
        real(remote, local)

    host.get = get


def _remote_host(tmp_path: Path) -> tuple[FakeHost, list[str]]:
    host, submitted = make_host(tmp_path)
    _remote_outputs(tmp_path, host)
    return host, submitted


def test_a_copy_that_fails_once_gives_a_completed_evaluation(tmp_path):
    host, submitted = _remote_host(tmp_path)
    _break_get(host, "toy-r0000", 1)
    ev = make_flow(tmp_path, host, {}, outputs_for=None).simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    assert ev.status == "completed" and submitted == ["toy-ref", "toy-r0000"]


def test_a_copy_that_always_fails_stops_and_the_next_call_evaluates_the_run(tmp_path):
    host, submitted = _remote_host(tmp_path)
    working = host.get
    _break_get(host, "toy-r0000", 99)
    profiles = [profile(0.2, 0.3, 4.0, 5), profile(0.3, 0.3, 4.0, 5)]
    with pytest.raises(RuntimeError, match="toy-r0000.*start the same command again"):
        make_flow(tmp_path, host, {}, outputs_for=None).simulate(profiles)
    batch = load_yaml(tmp_path / "results" / "pending.yaml", PendingBatch)
    assert not batch.done and batch.runs[0].evaluation is None and batch.runs[0].job_id is not None
    assert batch.runs[1].evaluation.status == "completed"            # the other run is settled
    with pytest.raises(RuntimeError, match="toy-r0000.*start the same command again"):    # the resume, still broken
        flow = make_flow(tmp_path, host, {}, outputs_for=None)
        flow._load_state()
        flow._finish_pending(flow.ensure_reference())
    host.get = working
    flow = make_flow(tmp_path, host, {"profiles": [p.model_dump() for p in profiles]}, outputs_for=None,
                     overwrite_inputs=True)
    flow.run()
    assert [e.status for e in flow.evaluations] == ["completed", "completed"]
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]        # no new job


def test_a_reference_copy_that_fails_stops_and_the_next_call_submits_nothing(tmp_path):
    host, submitted = _remote_host(tmp_path)
    working = host.get
    _break_get(host, "toy-ref", 99)
    for _ in range(2):      # after the run, then on the reuse of its record
        with pytest.raises(RuntimeError, match="reference run toy-ref.*start the same command again"):
            make_flow(tmp_path, host, {}, outputs_for=None).simulate([profile(0.2, 0.3, 4.0, 5)])
    host.get = working
    ev = make_flow(tmp_path, host, {}, outputs_for=None).simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    assert ev.status == "completed" and submitted == ["toy-ref", "toy-r0000"]


def test_a_missing_output_folder_gives_a_failed_evaluation(tmp_path, caplog):
    host, submitted = _remote_host(tmp_path)
    real = host.exists
    host.exists = lambda path: False if path.endswith("/toy-r0000/outputs") else real(path)
    with caplog.at_level("WARNING", logger="zrt.flow"):
        ev = make_flow(tmp_path, host, {}, outputs_for=None).simulate([profile(0.2, 0.3, 4.0, 5)])[0]
    assert ev.status == "failed"
    assert any("toy-r0000" in r.getMessage() and "no outputs" in r.getMessage() for r in caplog.records)


# -- pre-flight of a search and of the people's knobs ---------------------------------------------------

def test_preflight_warns_about_a_search_without_delta(tmp_path, caplog):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    host, _ = make_host(tmp_path)
    without = {k: v for k, v in SEARCH["search"].items() if k != "delta"}
    with caplog.at_level("WARNING", logger="zrt.flow"):
        assert make_flow(tmp_path, host, {"search": {**without, "delta": [0.1, 0.1]}}).preflight() == []
        assert "no delta" not in caplog.text
        assert make_flow(tmp_path, host, {"search": without}).preflight() == []
    assert "the search has no delta: its front is P_eps, for tests only" in caplog.text


def test_preflight_names_a_delta_of_another_length(tmp_path):
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    host, submitted = make_host(tmp_path)
    search = {"search": {**SEARCH["search"], "delta": [0.1]}}
    flow = make_flow(tmp_path, host, search)
    problems = flow.preflight()
    assert len(problems) == 1 and "search.delta" in problems[0] and "2 objectives" in problems[0]
    with pytest.raises(ValueError, match="search.delta"):
        flow.run()
    assert submitted == []


def test_preflight_names_a_reserve_that_takes_the_whole_budget(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"search": {**SEARCH["search"], "reserve": 12}})
    problems = [p for p in flow.preflight() if "reserve" in p]
    assert len(problems) == 1 and "is 12" in problems[0] and "12 runs" in problems[0]
    with pytest.raises(ValueError, match="reserve"):
        flow.run()
    assert submitted == []
    smaller = make_flow(tmp_path, host, {"search": {**SEARCH["search"], "reserve": 11}})
    assert not any("reserve" in p for p in smaller.preflight())


@pytest.mark.parametrize("extra, named", [({}, True), ({"fixed_value": {"rule": "uniform"}}, False)])
def test_preflight_of_a_search_names_a_free_placement_rule(tmp_path, extra, named):
    host, submitted = make_host(tmp_path)
    domains = {**DOMAINS, "knobs": DOMAINS["knobs"] + [{"knob": "start_points", "type": "placement", **extra}]}
    flow = make_flow(tmp_path, host, SEARCH, domains=domains)
    problems = [p for p in flow.preflight() if "placement" in p]
    assert len(problems) == named and all("start_points" in p and "fixed_value" in p for p in problems)
    if named:
        with pytest.raises(ValueError, match="free placement rule"):
            flow.run()
    assert submitted == []
    pilot = make_flow(tmp_path, host, {}, domains=domains)     # its profiles give the values
    assert not any("placement" in p for p in pilot.preflight())


def test_preflight_names_the_libraries_that_cannot_be_imported(tmp_path, monkeypatch):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, SEARCH)
    monkeypatch.setattr(flow_module.importlib.util, "find_spec", lambda name: None)
    problems = flow.preflight()
    assert len(problems) == 1 and "torch and botorch" in problems[0] and ".[search]" in problems[0]
    with pytest.raises(ValueError, match="botorch"):
        flow.run()
    assert submitted == []


def test_preflight_names_the_money_flows_without_an_entry(tmp_path, caplog):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, SEARCH)
    path = tmp_path / "exp" / "metrics.yaml"
    path.write_text(yaml.safe_dump(METRICS), encoding="utf-8")      # as a person writes it: no null entries
    problems = [p for p in flow.preflight() if "money_flows" in p]
    assert len(problems) == 1 and "tax, subsidy, incentives" in problems[0] and "null" in problems[0]
    assert "revenue" not in problems[0]
    pilot = make_flow(tmp_path, host, {})
    path.write_text(yaml.safe_dump(METRICS), encoding="utf-8")
    with caplog.at_level("WARNING", logger="zrt.flow"):
        assert pilot.preflight() == []                              # a pilot goes on, and says what it counts as 0
    assert "no entry for tax, subsidy, incentives: the pilot counts each of them as 0" in caplog.text
    nulls = {**METRICS, "money_flows": {**METRICS["money_flows"], "tax": None, "subsidy": None, "incentives": None}}
    complete = make_flow(tmp_path, host, SEARCH, metrics=nulls)
    assert not any("money_flows" in p for p in complete.preflight())
    assert submitted == []


def test_a_people_knob_outside_its_domain_stops_before_the_first_job(tmp_path):
    domains = {**DOMAINS, "knobs": DOMAINS["knobs"] + [
        {"knob": "utility_weights", "type": "real", "lower": 0.0, "upper": 1.0}]}
    scenario = {"model_tag": "model-v2", "config": "toy_config.xml", "people_knobs": {"utility_weights": 2.0}}
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"scenario": scenario, "reference_scenario": scenario}, domains=domains,
                     registry=ApplierRegistry([Setter(k) for k in (*KNOBS, "utility_weights")]))
    with pytest.raises(ValueError, match="utility_weights"):
        flow.run()
    with pytest.raises(BuildError, match="utility_weights"):        # the reference run is built with the domains
        flow.ensure_reference()
    assert submitted == []


def test_the_record_of_a_run_that_cannot_be_built_has_no_personal_path(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    real = flow.builder.build

    def build(run, *args, **kwargs):
        if run.run_id == "toy-r0000":
            raise BuildError("cannot read /home/u/model/x and /scratch/u/y")
        return real(run, *args, **kwargs)

    flow.builder.build = build
    flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    message = load_yaml(flow.results_dir / "runs" / "toy-r0000" / "run_record.yaml", RunRecord).message
    assert message == "cannot read $HOME/model/x and $SCRATCH/y"


# -- the seed of each run ---------------------------------------------------------------------------------

def _seeds_on_the_host(host: FakeHost) -> dict[str, int]:
    """The seed in the run file of every run folder of the host, by run id."""
    runs = [from_yaml_text(text, RunFile) for path, text in host.files.items() if path.endswith("/run_file.yaml")]
    return {run.run_id: run.settings.seed for run in runs}


def _three_profiles() -> list[Profile]:
    return [profile(0.2, 0.3, 4.0, 5), profile(0.3, 0.3, 4.0, 5), profile(0.4, 0.3, 4.0, 5)]


def test_the_runs_of_an_experiment_and_its_reference_have_different_seeds(tmp_path):
    host, _ = make_host(tmp_path)
    make_flow(tmp_path, host, {}).simulate(_three_profiles())
    seeds = _seeds_on_the_host(host)
    assert seeds == {"toy-ref": run_seed(1, "ref"),
                     **{f"toy-r{n:04d}": run_seed(1, n) for n in range(3)}}
    assert len(set(seeds.values())) == 4


def test_the_same_experiment_file_gives_the_same_seeds_also_after_a_resume(tmp_path):
    whole, _ = make_host(tmp_path / "a")
    make_flow(tmp_path / "a", whole, {}).simulate(_three_profiles())
    stopped, _ = make_host(tmp_path / "b")
    _stop_in_the_build(make_flow(tmp_path / "b", stopped, {}), _three_profiles())
    flow = make_flow(tmp_path / "b", stopped, {})
    flow._load_state()
    flow._finish_pending(flow.ensure_reference())
    assert _seeds_on_the_host(stopped) == _seeds_on_the_host(whole)


def test_the_base_seed_of_the_settings_changes_every_seed(tmp_path):
    host, _ = make_host(tmp_path)
    one = make_flow(tmp_path, host, {})
    two = make_flow(tmp_path, host, {"run_settings": {**SETTINGS, "seed": 2}})
    p = profile(0.2, 0.3, 4.0, 5)
    assert one.reference_run_file().settings.seed != two.reference_run_file().settings.seed
    assert all(one.run_file_for(p, n).settings.seed != two.run_file_for(p, n).settings.seed for n in range(5))


# -- the empty service area ----------------------------------------------------------------------------

def _area_domains(fleet: dict, **area) -> dict:
    knobs = [k for k in DOMAINS["knobs"] if k["knob"] != "fleet_size"]
    knobs.append({"knob": "service_area", "type": "zones", "choices": ["z1", "z2"], **area})
    knobs.append({"knob": "fleet_size", "type": "integer", "lower": 0, "upper": 10, **fleet})
    return {"experiment": "toy", "knobs": knobs}


def _area_problems(tmp_path: Path, domains: dict, extra: dict | None = None) -> list[str]:
    host, _ = make_host(tmp_path)
    extra = {"search": {"epsilon": 0.02, "budget_runs": 6}} if extra is None else extra
    flow = make_flow(tmp_path, host, extra, domains=domains,
                     registry=ApplierRegistry([Setter(k) for k in (*KNOBS, "service_area")]))
    return [p for p in flow.preflight() if "service area" in p or "service_area" in p or "zones file" in p]


def _area_profile(area: list[str], **forms) -> dict:
    """A profile that sets the service area too, a free knob of `_area_domains`."""
    p = profile(0.2, 0.3, 4.0, 5).model_dump()
    p["municipality"]["knobs"]["service_area"] = area
    p["municipality"]["forms"].update(forms)
    return p


@pytest.mark.parametrize("fleet", [{"lower": 1}, {"fixed_value": 5}])
@pytest.mark.parametrize("area", [{}, {"fixed_value": []}])
def test_preflight_needs_a_fleet_of_0_when_the_area_can_be_empty(tmp_path, fleet, area):
    problems = _area_problems(tmp_path, _area_domains(fleet, **area))
    assert len(problems) == 1 and "fleet_size does not contain 0" in problems[0]


@pytest.mark.parametrize("fleet, area", [({}, {}), ({"fixed_value": 0}, {"fixed_value": []}),
                                         ({"lower": 1}, {"fixed_value": ["z1"]})])
def test_preflight_accepts_a_fleet_of_0_or_an_area_with_a_zone(tmp_path, fleet, area):
    assert _area_problems(tmp_path, _area_domains(fleet, **area)) == []


def test_preflight_has_no_fleet_check_without_a_search_or_a_fleet_knob(tmp_path):
    assert _area_problems(tmp_path, _area_domains({"lower": 1}), extra={}) == []
    domains = _area_domains({})
    domains["knobs"] = [k for k in domains["knobs"] if k["knob"] != "fleet_size"]
    assert _area_problems(tmp_path, domains) == []


def test_preflight_names_a_profile_with_an_empty_area_and_a_fleet(tmp_path):
    profiles = [profile(0.2, 0.3, 4.0, fleet).model_dump() for fleet in (5, 0, 5)]
    for p, area in zip(profiles, (["z1"], [], [])):
        p["municipality"]["knobs"]["service_area"] = area
    problems = _area_problems(tmp_path, _area_domains({}), extra={"profiles": profiles})
    assert len(problems) == 1
    assert problems[0].startswith("profile 3 of the experiment file makes no valid run: the service area is empty")


def test_preflight_stops_a_service_area_of_streets(tmp_path):
    zones = {"zones": _write_zones(tmp_path, ["z1"])}
    problems = _area_problems(tmp_path, _area_domains({}, form="streets", choices=["101", "102"]),
                              extra={**zones, "profiles": [_area_profile(["101"], service_area="streets")]})
    assert problems == ["knob 'service_area' has the form 'streets': a service area given as a list of streets "
                        "is not implemented, use zones"]             # the link ids are not names of zones


# -- the shapes of the zones ----------------------------------------------------------------------------

def _feature(name, kind: str = "Polygon") -> dict:
    ring = [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 0.0]]
    return {"type": "Feature", "properties": {"label": name},
            "geometry": {"type": kind, "coordinates": [ring] if kind == "Polygon" else [[ring]]}}


def _write_zones(tmp_path: Path, names: list, data: object = None) -> dict:
    """Write a zones file beside the experiment file; return the `zones` entry that names it."""
    data = {"type": "FeatureCollection", "features": [_feature(n) for n in names]} if data is None else data
    (tmp_path / "exp").mkdir(parents=True, exist_ok=True)
    (tmp_path / "exp" / "shapes.geojson").write_text(json.dumps(data), encoding="utf-8")
    return {"file": "shapes.geojson", "name_property": "label"}


def _zone_check(tmp_path: Path, entry: dict) -> list[str]:
    return _area_problems(tmp_path, _area_domains({}), extra={"zones": entry, "profiles": [_area_profile(["z1"])]})


def test_preflight_accepts_the_names_of_the_zones_file(tmp_path):
    data = {"type": "FeatureCollection", "features": [_feature("z1"), _feature("z2", "MultiPolygon"), _feature(3)]}
    assert _zone_check(tmp_path, _write_zones(tmp_path, [], data)) == []


def test_preflight_names_the_missing_choices_and_the_known_names(tmp_path):
    problems = _zone_check(tmp_path, _write_zones(tmp_path, ["z1", 7.0]))
    assert len(problems) == 1 and problems[0].endswith(": z2; known names: z1, 7")


@pytest.mark.parametrize("data, message", [
    ({"type": "Feature"}, "is not a GeoJSON FeatureCollection"),
    ([1], "is not a GeoJSON FeatureCollection"),
    ({"type": "FeatureCollection", "features": [_feature("z1"), _feature("z2"), _feature("")]},
     "feature 3 .* has no name in the property 'label'"),
    ({"type": "FeatureCollection", "features": [_feature("z1"), _feature("z2"), _feature("z2")]},
     "has 2 features with the name 'z2'"),
    ({"type": "FeatureCollection", "features": [_feature("z1"), _feature("z2", "LineString")]},
     "feature 2 .* has no geometry of type Polygon or MultiPolygon"),
])
def test_preflight_names_each_problem_of_the_zones_file(tmp_path, data, message):
    problems = _zone_check(tmp_path, _write_zones(tmp_path, [], data))
    assert len(problems) == 1 and re.search(message, problems[0]) and "\n" not in problems[0]


def test_preflight_names_a_zones_file_that_is_missing_or_not_json(tmp_path):
    entry = {"file": "none.geojson", "name_property": "label"}
    assert "does not exist" in _zone_check(tmp_path, entry)[0]
    entry = _write_zones(tmp_path, ["z1"])
    (tmp_path / "exp" / "shapes.geojson").write_text("{", encoding="utf-8")
    assert "cannot be read as GeoJSON" in _zone_check(tmp_path, entry)[0]


def test_the_zones_file_is_kept_with_the_results(tmp_path):
    host, _ = make_host(tmp_path)
    entry_in = _write_zones(tmp_path, ["z1"])
    flow = make_flow(tmp_path, host, {"zones": entry_in, "profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    flow.run()
    copy = flow.results_dir / "inputs" / "zones.geojson"
    assert copy.read_bytes() == (tmp_path / "exp" / "shapes.geojson").read_bytes()
    entry = yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))
    assert entry["files"]["zones"] == "inputs/zones.geojson" and entry["zones"] == {"name_property": "label"}


def test_an_experiment_without_zones_keeps_none(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump()]})
    flow.run()
    entry = yaml.safe_load(flow.entry_path.read_text(encoding="utf-8"))
    assert "zones" not in entry and "zones" not in entry["files"]
    assert not (flow.results_dir / "inputs" / "zones.geojson").exists()


# -- extract: the metrics of finished runs again --------------------------------------------------------

# the shares are compared with the reference run, so every value differs from the first records
METRICS_V2 = {**METRICS, "version": "toy-2",
              "metrics": [{**m, "comparison": "difference"} for m in METRICS["metrics"]]}


class TripsProvider(ShareProvider):
    needed_outputs = ["trips.csv"]                  # no run of the experiment kept this file


def _two_profiles() -> dict:
    return {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump(), profile(0.5, 0.1, 6.0, 7).model_dump()]}


def _pilot(tmp_path: Path, *, fail: set[str] = frozenset()) -> tuple[FakeHost, list[str]]:
    """A finished pilot of two profiles."""
    host, submitted = make_host(tmp_path, fail)
    make_flow(tmp_path, host, _two_profiles()).run()
    submitted.clear()
    return host, submitted


def _extract(tmp_path: Path, host: FakeHost, *, metrics: dict = METRICS_V2, **kw):
    return make_flow(tmp_path, host, _two_profiles(), metrics=metrics, **kw).extract()


def _metric_record(tmp_path: Path, run_id: str, name: str = "metric_record.toy-2.yaml") -> MetricRecord:
    return load_yaml(tmp_path / "results" / "runs" / run_id / name, MetricRecord)


def test_extract_writes_new_records_beside_the_old_ones(tmp_path):
    host, submitted = _pilot(tmp_path)
    before = _files(tmp_path / "results")
    done = _extract(tmp_path, host)
    assert done.version == "toy-2" and done.written == ["toy-r0000", "toy-r0001"]
    assert done.kept == [] and done.left_out == {} and done.missing == {}
    after = _files(tmp_path / "results")
    assert {name: after[name] for name in before} == before
    assert sorted(set(after) - set(before)) == ["inputs/metric_definitions.toy-2.yaml",
                                                "runs/toy-r0000/metric_record.toy-2.yaml",
                                                "runs/toy-r0001/metric_record.toy-2.yaml"]
    assert after["inputs/metric_definitions.toy-2.yaml"] == (tmp_path / "exp" / "metrics.yaml").read_bytes()
    assert submitted == []
    for run_id in ("toy-r0000", "toy-r0001"):
        new, old = _metric_record(tmp_path, run_id), _metric_record(tmp_path, run_id, "metric_record.yaml")
        assert new.definitions_version == "toy-2" and new.money_flows == old.money_flows
        assert new.values["car_share"].value != old.values["car_share"].value


@pytest.mark.parametrize("version, message", [
    ("toy-1", "already have the version 'toy-1'"), ("toy 2", "cannot be part of a file name"),
    ("a/b", "cannot be part of a file name"), ("toy-2\n", "cannot be part of a file name"),
])
def test_extract_refuses_a_version_that_cannot_name_new_records(tmp_path, version, message):
    host, _ = _pilot(tmp_path)
    before = _files(tmp_path / "results")
    with pytest.raises(ValueError, match=message):
        _extract(tmp_path, host, metrics={**METRICS_V2, "version": version})
    assert _files(tmp_path / "results") == before


def test_extract_refuses_other_definitions_of_a_version_it_has_used(tmp_path):
    host, _ = _pilot(tmp_path)
    _extract(tmp_path, host)
    before = _files(tmp_path / "results")
    with pytest.raises(ValueError, match="other definitions of the version 'toy-2'.*give the changed definitions"):
        _extract(tmp_path, host, metrics={**METRICS, "version": "toy-2"})
    assert _files(tmp_path / "results") == before


@pytest.mark.parametrize("change, name", [
    ({"experiment": {"purpose": "another"}}, "experiment.yaml"),
    ({"domains": {**DOMAINS, "knobs": DOMAINS["knobs"][:3] + [{**DOMAINS["knobs"][3], "upper": 20}]}},
     "domains.yaml"),
])
def test_extract_refuses_a_changed_input(tmp_path, change, name):
    host, _ = _pilot(tmp_path)
    before = _files(tmp_path / "results")
    flow = make_flow(tmp_path, host, {**_two_profiles(), **change.get("experiment", {})}, metrics=METRICS_V2,
                     domains=change.get("domains", DOMAINS))
    with pytest.raises(ValueError, match=f"{name} differs from its stored copy"):
        flow.extract()
    assert _files(tmp_path / "results") == before


PARTS = {"name": "share_parts", "provider": "toy:share", "quantity_params": {"mode": "car"},
         "inner_aggregator": {"name": "sum"}, "partition_key": "element", "keep_parts": True,
         "sense": "minimise", "role": "diagnostic"}


def test_a_run_writes_the_table_of_the_parts(tmp_path):
    host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, host, _two_profiles(), metrics={**METRICS, "metrics": [*METRICS["metrics"], PARTS]})
    assert flow.run() is None
    run_dir = flow.results_dir / "runs" / "toy-r0000"
    record = load_yaml(run_dir / "metric_record.yaml", MetricRecord)
    assert record.diagnostics == {"share_parts": "diagnostics/share_parts.csv"}
    assert "share_parts" not in record.values
    header, row = (run_dir / record.diagnostics["share_parts"]).read_text().splitlines()
    assert header == "element,value,elements"
    assert row == f"car,{record.values['car_share'].value!r},1"
    assert [e.status for e in flow.evaluations] == ["completed", "completed"]


def test_extract_writes_the_tables_of_its_version_beside_the_old_ones(tmp_path):
    host, _ = make_host(tmp_path)
    with_parts = [*METRICS["metrics"], PARTS]
    make_flow(tmp_path, host, _two_profiles(), metrics={**METRICS, "metrics": with_parts}).run()
    run_dir = tmp_path / "results" / "runs" / "toy-r0000"
    first = (run_dir / "diagnostics" / "share_parts.csv").read_bytes()
    changed = [*METRICS["metrics"], {**PARTS, "sense": "maximise"}]
    done = _extract(tmp_path, host, metrics={**METRICS, "version": "toy-2", "metrics": changed})
    assert done.written == ["toy-r0000", "toy-r0001"] and done.missing == {}
    record = _metric_record(tmp_path, "toy-r0000")
    assert record.diagnostics == {"share_parts": "diagnostics.toy-2/share_parts.csv"}
    assert (run_dir / record.diagnostics["share_parts"]).read_bytes() != first
    assert (run_dir / "diagnostics" / "share_parts.csv").read_bytes() == first


def _stopped_after_the_table(tmp_path: Path, monkeypatch) -> tuple[FakeHost, dict, Path]:
    """A pilot that stopped after the record and the table of its first run, whose parts fail from now on."""
    host, _ = make_host(tmp_path)
    metrics = {**METRICS, "metrics": [*METRICS["metrics"], PARTS]}
    flow = make_flow(tmp_path, host, _two_profiles(), metrics=metrics)
    real = flow._evaluate

    def stop(*a):
        real(*a)
        raise KeyboardInterrupt

    flow._evaluate = stop
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    run_dir = flow.results_dir / "runs" / "toy-r0000"
    (run_dir / "diagnostics" / "notes.csv").write_text("mine\n")

    def fail(*a):
        raise ValueError("no parts")

    monkeypatch.setattr("zrt.metrics.extractor.evaluate_parts", fail)
    return host, metrics, run_dir


def test_a_new_evaluation_removes_the_table_that_its_record_does_not_name(tmp_path, monkeypatch):
    host, metrics, run_dir = _stopped_after_the_table(tmp_path, monkeypatch)
    make_flow(tmp_path, host, _two_profiles(), metrics=metrics).run()
    record = load_yaml(run_dir / "metric_record.yaml", MetricRecord)
    assert record.diagnostics == {} and "share_parts" in record.missing
    assert [f.name for f in (run_dir / "diagnostics").iterdir()] == ["notes.csv"]


def test_a_stop_while_the_record_is_written_keeps_the_table_of_the_old_record(tmp_path, monkeypatch):
    host, metrics, run_dir = _stopped_after_the_table(tmp_path, monkeypatch)
    old = (run_dir / "metric_record.yaml").read_bytes()
    real = flow_module.dump_yaml

    def stop(model, path):
        if isinstance(model, MetricRecord):
            raise KeyboardInterrupt
        real(model, path)

    monkeypatch.setattr(flow_module, "dump_yaml", stop)
    with pytest.raises(KeyboardInterrupt):
        make_flow(tmp_path, host, _two_profiles(), metrics=metrics).run()
    assert (run_dir / "metric_record.yaml").read_bytes() == old
    assert (run_dir / load_yaml(run_dir / "metric_record.yaml", MetricRecord).diagnostics["share_parts"]).is_file()


def test_extract_removes_an_old_table_of_its_version_that_its_record_does_not_name(tmp_path):
    host, _ = _pilot(tmp_path)
    tables = tmp_path / "results" / "runs" / "toy-r0000" / "diagnostics.toy-2"
    tables.mkdir()
    for name in ("share_parts.csv", "notes.csv"):
        (tables / name).write_text("old\n")
    failing = {**PARTS, "partition_key": "link"}              # the elements have no such column
    _extract(tmp_path, host, metrics={**METRICS, "version": "toy-2", "metrics": [*METRICS["metrics"], failing]})
    assert _metric_record(tmp_path, "toy-r0000").diagnostics == {}
    assert [f.name for f in tables.iterdir()] == ["notes.csv"]


def test_extract_needs_evaluations(tmp_path):
    host, _ = make_host(tmp_path)
    with pytest.raises(ValueError, match="experiment toy has no evaluation in .*run it first with 'zrt experiment'"):
        _extract(tmp_path, host)
    assert not (tmp_path / "results").exists()


def test_a_second_extract_keeps_the_records(tmp_path):
    host, submitted = _pilot(tmp_path)
    _extract(tmp_path, host)
    before = _files(tmp_path / "results")
    done = _extract(tmp_path, host)
    assert done.written == [] and done.kept == ["toy-r0000", "toy-r0001"] and done.left_out == {}
    assert _files(tmp_path / "results") == before and submitted == []


def test_an_extract_that_stopped_is_finished_by_the_next_call(tmp_path):
    host, _ = _pilot(tmp_path)
    flow = make_flow(tmp_path, host, _two_profiles(), metrics=METRICS_V2)
    real = flow.extractor.extract

    def stop_at_the_second(run, *rest):
        if run.run_id == "toy-r0001":
            raise KeyboardInterrupt
        return real(run, *rest)

    flow.extractor.extract = stop_at_the_second
    with pytest.raises(KeyboardInterrupt):
        flow.extract()
    assert not flow.lock_path.exists()
    done = _extract(tmp_path, host)
    assert done.kept == ["toy-r0000"] and done.written == ["toy-r0001"]


def test_a_stop_while_the_definitions_are_copied_leaves_no_cut_copy(tmp_path, monkeypatch):
    host, _ = _pilot(tmp_path)
    flow = make_flow(tmp_path, host, _two_profiles(), metrics=METRICS_V2)
    source = tmp_path / "exp" / "metrics.yaml"
    _with_crlf(source)
    inputs = tmp_path / "results" / "inputs"
    before = sorted(p.name for p in inputs.iterdir())
    _stop_at_the_write_of(monkeypatch, "metric_definitions.toy-2.yaml")
    with pytest.raises(KeyboardInterrupt):
        flow.extract()
    assert sorted(p.name for p in inputs.iterdir()) == before
    monkeypatch.undo()
    assert flow.extract().written == ["toy-r0000", "toy-r0001"]
    assert (inputs / "metric_definitions.toy-2.yaml").read_bytes() == source.read_bytes()


def test_extract_goes_on_after_an_extraction_that_raises(tmp_path):
    host, _ = _pilot(tmp_path)
    flow = make_flow(tmp_path, host, _two_profiles(), metrics=METRICS_V2)
    real = flow.extractor.extract

    def break_the_first(run, *rest):
        if run.run_id == "toy-r0000":
            raise KeyError("car")
        return real(run, *rest)

    flow.extractor.extract = break_the_first
    done = flow.extract()
    assert done.left_out == {"toy-r0000": "KeyError: 'car'"} and done.written == ["toy-r0001"]


def test_extract_leaves_out_a_run_whose_profile_is_no_longer_valid(tmp_path):
    host, _ = _pilot(tmp_path)
    path = tmp_path / "results" / "evaluations.yaml"
    stored = load_yaml(path, EvaluationFile)
    stored.evaluations[0].profile.municipality.knobs["service_area"] = []     # with a fleet of 5
    dump_yaml(stored, path)
    done = _extract(tmp_path, host)
    assert done.written == ["toy-r0001"] and list(done.left_out) == ["toy-r0000"]
    reason = done.left_out["toy-r0000"]
    assert reason.startswith("its profile makes no valid run: the service area is empty")
    assert "pydantic" not in reason and "\n" not in reason


@pytest.mark.parametrize("left", ["no folder", "empty folder"])
def test_extract_leaves_out_a_run_without_outputs(tmp_path, left):
    host, _ = _pilot(tmp_path)
    (tmp_path / "outputs" / "toy-r0000").rename(tmp_path / "moved")
    if left == "empty folder":
        (tmp_path / "outputs" / "toy-r0000" / "ITERS").mkdir(parents=True)
    done = _extract(tmp_path, host)
    assert list(done.left_out) == ["toy-r0000"] and done.left_out["toy-r0000"].startswith("no outputs")
    assert done.written == ["toy-r0001"]
    assert not (tmp_path / "results" / "runs" / "toy-r0000" / "metric_record.toy-2.yaml").exists()


def test_extract_says_nothing_of_a_failed_run(tmp_path):
    host, _ = _pilot(tmp_path, fail={"toy-r0000"})
    done = _extract(tmp_path, host)
    assert done.written == ["toy-r0001"] and done.kept == [] and done.left_out == {}


def test_extract_counts_a_metric_whose_output_was_not_kept(tmp_path, monkeypatch):
    host, _ = _pilot(tmp_path)
    monkeypatch.setitem(PROVIDERS, "toy:trips", TripsProvider())
    trips = {**METRICS["metrics"][0], "name": "trips", "provider": "toy:trips", "role": "diagnostic"}
    done = _extract(tmp_path, host, metrics={**METRICS_V2, "metrics": [*METRICS_V2["metrics"], trips]})
    assert done.written == ["toy-r0000", "toy-r0001"]
    assert done.missing == {"trips": (2, "trips.csv")}
    assert _metric_record(tmp_path, "toy-r0001").missing == {"trips": ["trips.csv"]}


def test_extract_stops_at_a_provider_that_cannot_be_loaded(tmp_path):
    host, _ = _pilot(tmp_path)
    before = _files(tmp_path / "results")
    bad = {**METRICS_V2, "metrics": [{**METRICS_V2["metrics"][0], "provider": "toy:absent"}]}
    with pytest.raises(KeyError, match="toy:absent"):
        _extract(tmp_path, host, metrics=bad)
    assert _files(tmp_path / "results") == before


@pytest.mark.parametrize("damage, message", [
    ("outputs", "outputs of the reference run toy-ref are gone"),
    ("files", "outputs of the reference run toy-ref are gone"),
    ("record", "reference run toy-ref has no completed record"),
])
def test_extract_needs_the_reference_run(tmp_path, damage, message):
    host, submitted = _pilot(tmp_path)
    if damage in ("outputs", "files"):
        (tmp_path / "outputs" / "toy-ref").rename(tmp_path / "moved")
        if damage == "files":
            (tmp_path / "outputs" / "toy-ref").mkdir()
    else:
        (tmp_path / "results" / "runs" / "toy-ref" / "run_record.yaml").rename(tmp_path / "moved.yaml")
    before = _files(tmp_path / "results")
    with pytest.raises(ValueError, match=message):
        _extract(tmp_path, host)
    assert _files(tmp_path / "results") == before and submitted == []


def test_extract_warns_of_an_unfinished_batch(tmp_path, caplog):
    host, _ = _pilot(tmp_path)
    batch = PendingBatch(experiment="toy", done=False,
                         runs=[{"run_id": "toy-r0002", "index": 2, "profile": profile(0.1, 0.1, 1.0, 1)}])
    dump_yaml(batch, tmp_path / "results" / "pending.yaml")
    with caplog.at_level("WARNING", logger="zrt.flow"):
        done = _extract(tmp_path, host)
    assert done.written == ["toy-r0000", "toy-r0001"]
    assert any("toy-r0002" in r.getMessage() for r in caplog.records)


def test_extract_holds_the_lock(tmp_path):
    host, _ = _pilot(tmp_path)
    flow = make_flow(tmp_path, host, _two_profiles(), metrics=METRICS_V2)
    real = flow.extractor.extract
    seen = []

    def extract(*args):
        with pytest.raises(ValueError, match=r"flow\.lock"):
            _extract(tmp_path, host)
        seen.append(flow.lock_path.is_file())
        return real(*args)

    flow.extractor.extract = extract
    flow.extract()
    assert seen == [True, True] and not flow.lock_path.exists()


def test_extract_completes_the_cache_from_the_cluster(tmp_path, monkeypatch):
    host, submitted = _remote_host(tmp_path)
    make_flow(tmp_path, host, _two_profiles(), outputs_for=None).run()
    for run_id in ("toy-ref", "toy-r0000", "toy-r0001"):     # a file of the runs that no provider read before
        host.files[f"/home/u/zrt_runs/toy/{run_id}/outputs/trips.csv"] = "iteration;car;pt\n1;0.1;0.2\n"
    monkeypatch.setitem(PROVIDERS, "toy:share", TripsProvider())
    working = host.get
    _break_get(host, "toy-r0000", 99)
    with pytest.raises(RuntimeError, match="toy-r0000.*start the same command again"):
        _extract(tmp_path, host, outputs_for=None)
    host.get = working
    done = _extract(tmp_path, host, outputs_for=None)
    assert done.written == ["toy-r0000", "toy-r0001"] and done.missing == {}
    assert len(submitted) == 3
    for run_id in ("toy-ref", "toy-r0000", "toy-r0001"):
        assert "trips.csv" in _cached(tmp_path / "cache" / "outputs" / "toy" / run_id)


def test_one_lost_copy_in_extract_leaves_no_run_out(tmp_path, monkeypatch):
    host, submitted = _remote_host(tmp_path)
    make_flow(tmp_path, host, _two_profiles(), outputs_for=None).run()
    for run_id in ("toy-ref", "toy-r0000", "toy-r0001"):
        host.files[f"/home/u/zrt_runs/toy/{run_id}/outputs/trips.csv"] = "iteration;car;pt\n1;0.1;0.2\n"
    monkeypatch.setitem(PROVIDERS, "toy:share", TripsProvider())
    _break_get(host, "toy-r0000", 1)
    done = _extract(tmp_path, host, outputs_for=None)
    assert done.written == ["toy-r0000", "toy-r0001"] and done.left_out == {}


# -- a lost call while a stored run is compared with the present settings ----------------------------------

def _lose_the_run_file(host: FakeHost, call: str, times: int) -> None:
    """Make the next `times` calls of `call` on the run file of the reference run fail as a lost connection does."""
    real, left = getattr(host, call), [times]

    def lost(path: str):
        if path.endswith("toy-ref/run_file.yaml") and left[0]:
            left[0] -= 1
            raise ConnectionLost("ssh: connection timed out")
        return real(path)

    setattr(host, call, lost)


@pytest.mark.parametrize("call", ["exists", "read_text"])
def test_one_lost_call_does_not_reuse_a_reference_run_with_other_settings(tmp_path, call):
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {}).ensure_reference()
    _lose_the_run_file(host, call, 1)
    settings = {**SETTINGS, "sample_size": 0.2}
    make_flow(tmp_path, host, {"run_settings": settings}, overwrite_inputs=True).ensure_reference()
    assert submitted == ["toy-ref", "toy-ref"]


@pytest.mark.parametrize("call", ["exists", "read_text"])
def test_a_connection_that_stays_lost_at_the_comparison_ends_the_call(tmp_path, call):
    host, submitted = make_host(tmp_path)
    make_flow(tmp_path, host, {}).ensure_reference()
    before = dict(host.files)
    _lose_the_run_file(host, call, 99)
    settings = {**SETTINGS, "sample_size": 0.2}
    flow = make_flow(tmp_path, host, {"run_settings": settings}, overwrite_inputs=True)
    with pytest.raises(RuntimeError, match="(?s)connection timed out.*toy-ref is not compared.*again later"):
        flow.ensure_reference()
    assert submitted == ["toy-ref"] and host.files == before


# -- no job can be submitted: the batch is kept -----------------------------------------------------------

def _refuse_sbatch(host: FakeHost) -> set[str]:
    """The run ids that sbatch refuses; the test fills and empties the set."""
    refused: set[str] = set()
    real = next(fn for pattern, fn in host.responses if pattern.pattern == "sbatch")

    def sbatch(command: str) -> CommandResult:
        if command.split("/")[-2] in refused:
            return CommandResult(1, "", "sbatch: error: invalid account")
        return real(command)

    host.responses.insert(0, (re.compile("sbatch"), sbatch))
    return refused


def _lose_the_connection(host: FakeHost, when) -> None:
    """The first command of a build raises ConnectionLost whenever `when()` is true."""
    def describe(command: str) -> CommandResult:
        if when():
            raise ConnectionLost("ssh: connection timed out")
        return CommandResult(0, "model-v2\n", "")

    host.responses.insert(0, (re.compile("describe --tags"), describe))


def _two() -> dict:
    return {"profiles": [profile(0.2, 0.3, 4.0, 5).model_dump(), profile(0.5, 0.1, 6.0, 7).model_dump()]}


def _pending(flow: ExperimentFlow) -> PendingBatch:
    return load_yaml(flow.pending_path, PendingBatch)


def _assert_kept(flow: ExperimentFlow, host: FakeHost, run_ids: list[str]) -> None:
    pending = _pending(flow)
    assert not pending.done and [r.run_id for r in pending.runs] == run_ids
    assert all(r.evaluation is None and r.job_id is None for r in pending.runs)
    assert not flow.evaluations_path.exists() and not flow.lock_path.exists()
    for run_id in run_ids:
        assert not (flow.results_dir / "runs" / run_id / "run_record.yaml").exists()
        assert f"/home/u/zrt_runs/toy/{run_id}/run_record.yaml" not in host.files


def _statuses(flow: ExperimentFlow) -> list[tuple[str, str]]:
    return [(e.run_id, e.status) for e in load_yaml(flow.evaluations_path, EvaluationFile).evaluations]


def test_a_batch_with_every_job_refused_is_kept_and_the_same_command_submits_it(tmp_path):
    host, submitted = make_host(tmp_path)
    refused = _refuse_sbatch(host)
    refused.update({"toy-r0000", "toy-r0001"})
    flow = make_flow(tmp_path, host, _two())
    with pytest.raises(RuntimeError,
                       match=r"(?s)no job could be submitted \(runs waiting: 2, tries: 10\).*The batch is kept"):
        flow.run()
    _assert_kept(flow, host, ["toy-r0000", "toy-r0001"])
    refused.clear()
    flow2 = make_flow(tmp_path, host, _two())
    flow2.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _statuses(flow2) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]
    assert flow2.failed == []


@pytest.mark.parametrize("cause", ["another model tag", "no config"])
def test_an_error_of_the_scenario_copy_fails_no_run(tmp_path, cause):
    """Every run has this error: if it made runs fail, a search would lose its whole budget at once."""
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, _two())
    flow.ensure_reference()
    if cause == "another model tag":
        config, reason = None, "found 'model-v3'"
        host.responses.insert(0, (re.compile("describe --tags"), lambda _: CommandResult(0, "model-v3\n", "")))
    else:
        config, reason = host.files.pop(f"{SCEN}/toy_config.xml"), "toy_config.xml' is missing"
    for _ in range(2):                                   # a new batch, then a restart that builds the kept one
        with pytest.raises(RuntimeError, match=rf"{reason}.*Every run of the experiment has.*The batch is kept"):
            make_flow(tmp_path, host, _two()).run()
        _assert_kept(flow, host, ["toy-r0000", "toy-r0001"])
    if config is None:
        host.responses.pop(0)
    else:
        host.files[f"{SCEN}/toy_config.xml"] = config
    make_flow(tmp_path, host, _two()).run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _statuses(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


def test_one_refused_run_beside_an_ended_one_is_kept_and_the_same_command_submits_it(tmp_path):
    host, submitted = make_host(tmp_path)
    refused = _refuse_sbatch(host)
    refused.add("toy-r0000")
    flow = make_flow(tmp_path, host, _two())
    with pytest.raises(RuntimeError, match=r"(?s)\(runs waiting: 1, tries: 10\).*kept.*submits the runs that wait"):
        flow.run()
    pending = _pending(flow)
    assert not pending.done and not flow.evaluations_path.exists()
    assert pending.runs[0].evaluation is None and pending.runs[0].job_id is None
    assert pending.runs[1].evaluation.status == "completed"
    assert not (flow.results_dir / "runs" / "toy-r0000" / "run_record.yaml").exists()
    refused.clear()
    flow2 = make_flow(tmp_path, host, _two())
    flow2.run()
    assert submitted == ["toy-ref", "toy-r0001", "toy-r0000"]
    assert _statuses(flow2) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]
    assert flow2.failed == [] and _pending(flow2).done


def test_a_connection_lost_while_the_whole_batch_is_built_keeps_the_batch(tmp_path):
    host, submitted = make_host(tmp_path)
    down = [True]
    _lose_the_connection(host, lambda: down[0] and bool(submitted))     # after the reference run
    flow = make_flow(tmp_path, host, _two())
    with pytest.raises(RuntimeError,
                       match=r"(?s)no answer \(ConnectionLost: .*connection timed out.*The batch is kept"):
        flow.run()
    _assert_kept(flow, host, ["toy-r0000", "toy-r0001"])
    down[0] = False
    flow2 = make_flow(tmp_path, host, _two())
    flow2.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _statuses(flow2) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


def test_one_lost_call_while_a_folder_is_built_gives_no_failed_run(tmp_path):
    host, submitted = make_host(tmp_path)
    lost: list[int] = []

    def once() -> bool:
        if submitted and not lost:
            lost.append(1)
            return True
        return False

    _lose_the_connection(host, once)
    flow = make_flow(tmp_path, host, _two())
    flow.run()
    assert lost and _statuses(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"] and _pending(flow).done


def test_a_connection_lost_while_the_reference_run_is_built_names_it(tmp_path):
    host, submitted = make_host(tmp_path)
    _lose_the_connection(host, lambda: True)
    with pytest.raises(RuntimeError, match=r"(?s)timed out.*reference run toy-ref is not built.*again later"):
        make_flow(tmp_path, host, _two()).run()
    assert submitted == []


def test_three_lost_copies_in_a_row_do_not_stop_the_flow(tmp_path):
    host, submitted = _remote_host(tmp_path)
    _break_get(host, "toy-r0000", 3)
    flow = make_flow(tmp_path, host, {}, outputs_for=None)
    [evaluation] = flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    assert evaluation.status == "completed" and submitted == ["toy-ref", "toy-r0000"]


class Failing(Setter):
    """An applier that raises `error` for the knob value `bad`, `times` times."""

    def __init__(self, name: str, bad: float, error: Exception, times: int = 99):
        super().__init__(name)
        self.bad, self.error, self.times = bad, error, times

    def apply(self, value, draft, context):
        if value == self.bad and self.times:
            self.times -= 1
            raise self.error
        super().apply(value, draft, context)


def _with_applier(applier: Setter) -> ApplierRegistry:
    return ApplierRegistry([applier if k == applier.name else Setter(k) for k in KNOBS])


@pytest.mark.parametrize("error", [OSError("no such table"), HostError("command failed")])
def test_an_error_of_the_host_that_an_applier_raises_fails_its_run_only(tmp_path, error):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, _two(), registry=_with_applier(Failing("fare", 4.0, error)))
    flow.run()
    assert _statuses(flow) == [("toy-r0000", "failed"), ("toy-r0001", "completed")]
    message = load_yaml(flow.results_dir / "runs" / "toy-r0000" / "run_record.yaml", RunRecord).message
    assert message == f"knob 'fare' cannot be applied: {type(error).__name__}: {error}"
    assert submitted == ["toy-ref", "toy-r0001"]


def test_an_applier_that_loses_the_connection_once_is_tried_again(tmp_path):
    host, submitted = make_host(tmp_path)
    applier = Failing("fare", 4.0, ConnectionLost("ssh: connection timed out"), times=1)
    flow = make_flow(tmp_path, host, _two(), registry=_with_applier(applier))
    flow.run()
    assert applier.times == 0 and _statuses(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


def test_a_build_error_keeps_its_failed_evaluation_beside_a_run_that_is_kept(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    flow.ensure_reference()
    down = [True]
    _lose_the_connection(host, lambda: down[0])
    bad = Profile(municipality=Strategy(knobs={"tax_rates": 5.0, "subsidy_rates": 0.1}),
                  operator=Strategy(knobs={"fare": 1.0, "fleet_size": 1}, forms={"fare": "per_km"}))
    with pytest.raises(RuntimeError, match="The batch is kept"):
        flow.simulate([bad, profile(0.2, 0.3, 4.0, 5)])
    pending = _pending(flow)
    assert pending.runs[0].evaluation.status == "failed" and pending.runs[1].evaluation is None
    down[0] = False
    flow2 = make_flow(tmp_path, host, {})
    flow2._load_state()
    flow2._finish_pending(flow2.ensure_reference())
    assert _statuses(flow2) == [("toy-r0000", "failed"), ("toy-r0001", "completed")]
    assert submitted == ["toy-ref", "toy-r0001"]


def test_a_start_during_an_outage_changes_nothing_and_the_next_call_polls_the_same_jobs(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, _two())
    flow.ensure_reference()
    _stop_while_polling(flow)
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    before = flow.pending_path.read_bytes()
    assert all(r.job_id is not None for r in _pending(flow).runs)

    def lost(*args, **kwargs):
        raise HostError("ssh: connection timed out")

    host.exists = lost
    flow2 = make_flow(tmp_path, host, _two())
    with pytest.raises(RuntimeError, match=r"(?s)gives an error or no answer .*connection timed out.*batch is kept"):
        flow2.run()
    assert flow2.pending_path.read_bytes() == before
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert not any(c.startswith("scancel") for c in host.commands)
    del host.exists
    flow3 = make_flow(tmp_path, host, _two())
    flow3.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    assert _statuses(flow3) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


def test_a_connection_lost_while_a_pending_run_is_built_again_leaves_the_batch(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {})
    _stop_in_the_build(flow, [profile(0.2, 0.3, 4.0, 5)])
    before = flow.pending_path.read_bytes()
    _lose_the_connection(host, lambda: True)
    flow2 = make_flow(tmp_path, host, {})
    flow2._load_state()
    with pytest.raises(RuntimeError, match="the host gives an error or no answer"):
        flow2._finish_pending(flow2.ensure_reference())
    assert flow2.pending_path.read_bytes() == before
    assert not (flow2.results_dir / "runs" / "toy-r0000" / "run_record.yaml").exists()


def _stop_after_the_first_job(tmp_path: Path) -> tuple[FakeHost, list[str], dict]:
    """Three profiles, one job at a time: the stop comes when the first job has ended and is not yet evaluated."""
    host, submitted = make_host(tmp_path)
    extra = {"profiles": [p.model_dump() for p in _three_profiles()]}
    flow = make_flow(tmp_path, host, extra)
    flow.orchestrator.max_parallel = 1
    flow.ensure_reference()

    def stop(*args, **kwargs):
        raise KeyboardInterrupt

    flow._evaluate = stop
    with pytest.raises(KeyboardInterrupt):
        flow.run()
    assert [r.evaluation for r in _pending(flow).runs] == [None, None, None]
    return host, submitted, extra


def _lose_call(host: FakeHost, number: int) -> list[str]:
    """Make the call `number` of the host fail as a lost connection does; the list gets the name of each call."""
    calls: list[str] = []

    def counted(name: str, real):
        def call(*args, **kwargs):
            calls.append(name)
            if len(calls) == number:
                raise ConnectionLost("ssh: connection timed out")
            return real(*args, **kwargs)
        return call

    for name in ("run", "read_text", "write_text", "exists", "mkdir", "put", "get", "expand"):
        setattr(host, name, counted(name, getattr(host, name)))
    return calls


def test_a_restart_goes_on_after_one_lost_call_while_it_checks_the_run_folders(tmp_path):
    """Only the first call of the command has no second try. A refused run is submitted after the other runs."""
    def restart(folder: Path, number: int) -> tuple[list[str], list[str], ExperimentFlow]:
        folder.mkdir()
        host, submitted, extra = _stop_after_the_first_job(folder)
        calls = _lose_call(host, number)
        flow = make_flow(folder, host, extra)
        flow.run()
        return calls, submitted, flow

    calls, jobs, whole = restart(tmp_path / "whole", 0)
    with pytest.raises(ConnectionLost):
        restart(tmp_path / "first", 1)
    checks = calls.index("run")        # the first command on the host comes after the checks of all folders
    assert checks > 6
    for number in range(2, checks + 1):
        _, submitted, flow = restart(tmp_path / str(number), number)
        assert sorted(submitted) == sorted(jobs), f"call {number}: {calls[number - 1]}"
        assert flow.evaluations == whole.evaluations, f"call {number}: {calls[number - 1]}"


def test_an_ended_run_is_evaluated_when_the_other_runs_of_its_batch_are_refused(tmp_path):
    host, submitted, extra = _stop_after_the_first_job(tmp_path)
    refused = _refuse_sbatch(host)
    refused.update({"toy-r0001", "toy-r0002"})
    flow = make_flow(tmp_path, host, extra)
    with pytest.raises(RuntimeError, match=r"no job could be submitted \(runs waiting: 2, tries: 10\)"):
        flow.run()
    pending = _pending(flow)
    assert pending.runs[0].evaluation.status == "completed"
    assert [(r.evaluation, r.job_id) for r in pending.runs[1:]] == [(None, None)] * 2
    refused.clear()
    flow2 = make_flow(tmp_path, host, extra)
    flow2.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001", "toy-r0002"]
    assert [s for _, s in _statuses(flow2)] == ["completed"] * 3


def test_one_error_names_the_outputs_that_cannot_be_read_and_the_kept_batch(tmp_path):
    host, submitted, extra = _stop_after_the_first_job(tmp_path)
    _refuse_sbatch(host).update({"toy-r0001", "toy-r0002"})

    def broken(folder, record):
        if folder.run_id == "toy-r0000":
            raise OSError("copy failed")
        return RunOutputs(tmp_path / "outputs" / folder.run_id, folder.run_id, 0.1)

    flow = make_flow(tmp_path, host, extra, outputs_for=broken)
    with pytest.raises(RuntimeError, match=r"(?s)toy-r0000 cannot be copied.*no job could be submitted.*is kept"):
        flow.run()


def test_a_refused_reference_run_has_no_record_and_the_next_call_submits_it(tmp_path):
    host, submitted = make_host(tmp_path)
    refused = _refuse_sbatch(host)
    refused.add("toy-ref")
    flow = make_flow(tmp_path, host, _two())
    with pytest.raises(RuntimeError, match=r"(?s)reference run toy-ref .*invalid account.*again later"):
        flow.run()
    assert not (flow.results_dir / "runs" / "toy-ref" / "run_record.yaml").exists()
    assert "/home/u/zrt_runs/toy/toy-ref/run_record.yaml" not in host.files
    refused.clear()
    make_flow(tmp_path, host, _two()).run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]


def _own_error(flow: ExperimentFlow, run_id: str) -> None:
    submit = flow.orchestrator.executor.submit

    def broken(folder):
        if folder.run_id == run_id:
            raise ValueError("the run file is not valid")
        return submit(folder)

    flow.orchestrator.executor.submit = broken


def test_a_run_with_an_error_of_its_own_stays_failed_in_a_kept_batch(tmp_path):
    host, submitted = make_host(tmp_path)
    _refuse_sbatch(host).add("toy-r0001")
    flow = make_flow(tmp_path, host, _two())
    _own_error(flow, "toy-r0000")
    with pytest.raises(RuntimeError, match=r"\(runs waiting: 1, tries: 10\)"):
        flow.run()
    pending = _pending(flow)
    assert not pending.done and pending.runs[0].evaluation.status == "failed"
    assert pending.runs[1].evaluation is None and pending.runs[1].job_id is None


def test_a_run_with_an_error_of_its_own_is_saved_before_the_host_stops_the_build(tmp_path):
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, _two())
    flow.ensure_reference()
    real = flow.builder.build

    def build(run, *a, **kw):
        if run.run_id == "toy-r0000":
            raise RuntimeError("the build broke")
        if run.run_id == "toy-r0001":
            raise ConnectionLost("ssh: connection timed out")
        return real(run, *a, **kw)

    flow.builder.build = build
    with pytest.raises(RuntimeError, match="The batch is kept"):
        flow.run()
    pending = _pending(flow)
    assert pending.runs[0].evaluation.status == "failed" and pending.runs[1].evaluation is None


def _refused_pilot(tmp_path: Path) -> tuple[FakeHost, list[str]]:
    """A pilot of two profiles whose jobs are all refused once; the later calls are accepted."""
    host, submitted = make_host(tmp_path)
    refused = _refuse_sbatch(host)
    refused.update({"toy-r0000", "toy-r0001"})
    with pytest.raises(RuntimeError, match="The batch is kept"):
        make_flow(tmp_path, host, _two()).run()
    refused.clear()
    return host, submitted


def test_a_kept_run_is_built_again_with_the_corrected_settings(tmp_path):
    host, submitted = _refused_pilot(tmp_path)
    resources = {**SETTINGS["resources"], "mem_per_cpu_mb": 3000}
    extra = {**_two(), "run_settings": {**SETTINGS, "resources": resources}}
    flow = make_flow(tmp_path, host, extra, overwrite_inputs=True)
    flow.run()
    assert submitted == ["toy-ref", "toy-r0000", "toy-r0001"]
    for run_id in ("toy-r0000", "toy-r0001"):
        run = from_yaml_text(host.files[f"/home/u/zrt_runs/toy/{run_id}/run_file.yaml"], RunFile)
        assert run.settings.resources.mem_per_cpu_mb == 3000
    assert _statuses(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]


def test_a_kept_run_with_unchanged_settings_is_not_built_again(tmp_path):
    host, submitted = _refused_pilot(tmp_path)
    flow = make_flow(tmp_path, host, _two())
    built = _count_builds(flow)
    flow.run()
    assert built == [] and not any(c.startswith("mv ") for c in host.commands)
    assert _statuses(flow) == [("toy-r0000", "completed"), ("toy-r0001", "completed")]
