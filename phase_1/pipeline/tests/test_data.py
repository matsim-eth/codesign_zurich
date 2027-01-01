"""Tests of the data objects: validators, YAML round trips, error messages."""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path

import pytest
from pydantic import ValidationError

from zrt.data import (
    KNOBS,
    AggregatorSpec,
    Experiment,
    KnobDomain,
    KnobDomains,
    KnobInfo,
    MetricDefinition,
    MetricDefinitions,
    MetricRecord,
    MetricValue,
    MoneyFlows,
    PersonalSettings,
    Profile,
    Rebalancing,
    Resources,
    RunFile,
    RunRecord,
    RunSettings,
    ScenarioRef,
    SearchResult,
    SearchSettings,
    ServiceType,
    Strategy,
    TimeBins,
    TimeWindow,
    ZonesFile,
    dump_yaml,
    from_yaml_text,
    knob_info,
    load_yaml,
    to_yaml_text,
    write_text_atomic,
    zone_problems,
)

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def settings(**kw) -> dict:
    base = dict(sample_size=0.01, iterations=5, seed=1, code_version="96250dfae")
    base.update(kw)
    return base


def run_dict(**kw) -> dict:
    base = dict(
        run_id="r1",
        experiment="e1",
        scenario={"model_tag": "model-v2"},
        reference_run="r0",
        settings=settings(),
    )
    base.update(kw)
    return base


def dom(**kw) -> KnobDomain:
    base = dict(knob="fleet_size", type="integer", lower=0, upper=10)
    base.update(kw)
    return KnobDomain(**base)


# ---------------------------------------------------------------- knobs


def test_knob_info():
    assert knob_info("fare").has_form
    assert knob_info("fleet_size").owner == "operator"
    with pytest.raises(KeyError, match="unknown knob 'nope'.*fleet_size"):
        knob_info("nope")


# ---------------------------------------------------------------- run file


def test_run_file_ok():
    run = RunFile(**run_dict())
    assert run.settings.resources.cpus == 48


def test_resources_heap_and_time():
    with pytest.raises(ValidationError, match="java_heap_gb"):
        Resources(cpus=1, mem_per_cpu_mb=1024, java_heap_gb=1)
    Resources(cpus=1, mem_per_cpu_mb=2048, java_heap_gb=1)
    assert Resources(time="1-12:00:00").time == "1-12:00:00"
    with pytest.raises(ValidationError, match="HH:MM:SS"):
        Resources(time="4h")
    with pytest.raises(ValidationError):
        Resources(cpus=0)
    with pytest.raises(ValidationError):
        Resources(mem_per_cpu_mb=100)


@pytest.mark.parametrize("v", ["abc", "96250d", "g" * 8, "a" * 41, ""])
def test_code_version_rejected(v):
    with pytest.raises(ValidationError, match="code_version"):
        RunSettings(**settings(code_version=v))


@pytest.mark.parametrize("v", ["96250dfae", "A" * 40])
def test_code_version_accepted(v):
    RunSettings(**settings(code_version=v))


@pytest.mark.parametrize("s", [0, -0.1, 1.5])
def test_sample_size_rejected(s):
    with pytest.raises(ValidationError):
        RunSettings(**settings(sample_size=s))


def test_sample_size_one_ok():
    RunSettings(**settings(sample_size=1))


@pytest.mark.parametrize("data, message", [
    ({"form": "door-to-station"}, "needs at least one station"),
    ({"form": "door-to-door", "stations": ["a"]}, "takes no stations"),
    ({"form": "door-to-station", "stations": ["a", ""]}, "empty name"),
    ({"form": "door-to-station", "stations": ["a", "a"]}, "repeats 'a'"),
    ({"form": "kerb"}, "form"),
])
def test_service_type_rejected(data, message):
    with pytest.raises(ValidationError, match=message):
        ServiceType(**data)


@pytest.mark.parametrize("data, message", [
    ({"strategy": "grid", "depots": [""]}, "empty name"),
    ({"strategy": "grid", "depots": ["d", "d"]}, "repeats 'd'"),
    ({"strategy": "no spaces"}, "strategy"),
    ({}, "strategy"),
])
def test_rebalancing_rejected(data, message):
    with pytest.raises(ValidationError, match=message):
        Rebalancing(**data)


def test_service_settings_survive_a_yaml_round_trip():
    run = RunFile(**run_dict(settings=settings(
        service_type={"form": "door-to-station", "stations": ["s1", "s2"]},
        rebalancing={"strategy": "grid", "params": {"interval_s": 1800, "zones": ["z"]}, "depots": ["d1"]})))
    assert from_yaml_text(to_yaml_text(run), RunFile) == run
    assert ServiceType(form="door-to-door").stations == []
    plain = RunSettings(**settings())
    assert plain.service_type is None and plain.rebalancing is None


def test_robotaxi_settings_lists_what_the_run_sets_in_order():
    assert RunSettings(**settings()).robotaxi_settings() == {}
    found = RunSettings(**settings(rebalancing={"strategy": "grid"}, predicted_wait_limit_s=0.0,
                                   service_type={"form": "door-to-door"},
                                   robotaxi_predictions={"wait": 300.0})).robotaxi_settings()
    assert list(found) == ["robotaxi_predictions", "predicted_wait_limit_s", "service_type", "rebalancing"]
    assert found["predicted_wait_limit_s"] == 0.0
    assert found["service_type"] == {"form": "door-to-door", "stations": []}
    assert found["rebalancing"] == {"strategy": "grid", "params": {}, "depots": []}


def test_run_id_pattern():
    with pytest.raises(ValidationError):
        RunFile(**run_dict(run_id="-bad"))
    with pytest.raises(ValidationError):
        RunFile(**run_dict(run_id="a b"))


def test_extra_keys_forbidden():
    with pytest.raises(ValidationError):
        RunFile(**run_dict(surprise=1))


def test_reference_rules():
    RunFile(**run_dict(is_reference=True, reference_run=None))
    with pytest.raises(ValidationError, match="no reference_run"):
        RunFile(**run_dict(is_reference=True))
    with pytest.raises(ValidationError, match="no robotaxi.*fleet_size"):
        RunFile(**run_dict(is_reference=True, reference_run=None, operator={"knobs": {"fleet_size": 3}}))
    with pytest.raises(ValidationError, match="reference_run is required"):
        RunFile(**run_dict(reference_run=None))


def test_reference_run_has_no_knob_of_the_municipality():
    with pytest.raises(ValidationError, match="no knob of the municipality.*tax_rates, subsidy_rates"):
        RunFile(**run_dict(is_reference=True, reference_run=None,
                           municipality={"knobs": {"tax_rates": [0.1], "subsidy_rates": 0.2}}))
    # the knobs of the people belong to the scenario
    RunFile(**run_dict(is_reference=True, reference_run=None,
                       scenario={"model_tag": "m", "people_knobs": {"utility_weights": [1.0]}}))


def test_knob_owner_checks_name_the_knob():
    with pytest.raises(ValidationError, match="knob 'fleet_size' in municipality.knobs has owner 'operator'"):
        RunFile(**run_dict(municipality={"knobs": {"fleet_size": 3}}))
    with pytest.raises(ValidationError, match="knob 'tax_rates' in operator.knobs"):
        RunFile(**run_dict(operator={"knobs": {"tax_rates": [0.1]}}))
    with pytest.raises(ValidationError, match="knob 'fare' in scenario.people_knobs"):
        RunFile(**run_dict(scenario={"model_tag": "m", "people_knobs": {"fare": [1]}}))
    with pytest.raises(ValidationError, match="knob 'bogus' in operator.knobs is unknown"):
        RunFile(**run_dict(operator={"knobs": {"bogus": 1}}))
    RunFile(**run_dict(scenario={"model_tag": "m", "people_knobs": {"utility_weights": [1.0]}}))


def test_forms():
    RunFile(**run_dict(operator={"knobs": {"fare": [1.0]}, "forms": {"fare": "flat"}}))
    with pytest.raises(ValidationError, match="form given for knob 'fleet_size'"):
        RunFile(**run_dict(operator={"knobs": {"fleet_size": 1}, "forms": {"fleet_size": "x"}}))
    with pytest.raises(ValidationError, match="form given for knob 'fare'.*not set"):
        RunFile(**run_dict(operator={"forms": {"fare": "flat"}}))


# ---------------------------------------------------------------- knob domains


def test_domain_validators():
    dom()
    with pytest.raises(ValidationError, match="knob 'zzz' is unknown"):
        dom(knob="zzz")
    with pytest.raises(ValidationError, match="knob 'fleet_size' has type 'real'"):
        dom(type="real")
    with pytest.raises(ValidationError, match="knob 'fleet_size' needs lower and upper"):
        KnobDomain(knob="fleet_size", type="integer")
    with pytest.raises(ValidationError, match="knob 'fleet_size' needs lower <= upper"):
        dom(lower=5, upper=1)
    with pytest.raises(ValidationError, match="needs choices"):
        KnobDomain(knob="vehicle_type", type="categorical")
    with pytest.raises(ValidationError, match="needs choices"):
        KnobDomain(knob="service_area", type="zones", choices=[])
    with pytest.raises(ValidationError, match="fixed_value 11 is outside"):
        dom(fixed_value=11)
    with pytest.raises(ValidationError, match="knob 'fleet_size' has no form"):
        dom(form="f")
    with pytest.raises(ValidationError, match="dimension"):
        KnobDomain(knob="fare", type="real", dimension=2, lower=[0, 0, 0], upper=1)
    with pytest.raises(ValidationError):
        dom(dimension=0)
    assert KnobDomain(knob="fare", type="real", lower=0, upper=1, form="f").owner == "operator"


def test_contains_real_and_integer():
    r = KnobDomain(knob="tax_rates", type="real", lower=0, upper=1)
    assert r.contains(0) and r.contains(0.5) and r.contains(1.0)
    assert not r.contains(-0.1) and not r.contains(1.1)
    assert not r.contains(True) and not r.contains("a") and not r.contains([0.5])
    v = KnobDomain(knob="tax_rates", type="real", dimension=2, lower=0, upper=[1, 2])
    assert v.contains([0.5, 2]) and not v.contains([0.5, 2.1]) and not v.contains([0.5])
    assert not v.contains(0.5) and not v.contains([0.5, "x"])
    i = dom()
    assert i.contains(0) and i.contains(10) and not i.contains(11) and not i.contains(2.5)
    assert not i.contains(True) and not i.contains(2.0)


def test_contains_categorical_zones_placement():
    c = KnobDomain(knob="vehicle_type", type="categorical", choices=["a", "b"])
    assert c.contains("a") and not c.contains("c") and not c.contains(["a"])
    z = KnobDomain(knob="service_area", type="zones", choices=["z1", "z2"])
    assert z.contains([]) and z.contains(["z1", "z2"])
    assert not z.contains(["z1", "z1"]) and not z.contains(["z3"]) and not z.contains("z1")
    p = KnobDomain(knob="start_points", type="placement")
    assert p.contains({"rule": "grid"}) and p.contains({"rule": "grid", "params": {"n": 2}})
    assert not p.contains({"params": {}}) and not p.contains({"rule": "g", "other": 1})
    assert not p.contains("grid")


@pytest.mark.parametrize("knob, kind", [("tax_rates", "real"), ("subsidy_rates", "real"), ("incentives", "real"),
                                        ("fleet_size", "integer")])
def test_a_knob_with_a_sign_refuses_a_negative_lower_bound(knob, kind):
    with pytest.raises(ValidationError, match=f"knob '{knob}': lower -1.* is negative"):
        KnobDomain(knob=knob, type=kind, lower=-1, upper=5)
    if kind == "real":
        with pytest.raises(ValidationError, match=f"knob '{knob}': lower -2.* is negative"):
            KnobDomain(knob=knob, type=kind, dimension=2, lower=[0, -2], upper=5)
    KnobDomain(knob=knob, type=kind, lower=0, upper=5)
    KnobDomain(knob="fare", type="real", lower=-1, upper=5)  # no sign for the fare


def test_the_fleet_is_one_number():
    with pytest.raises(ValidationError, match="knob 'fleet_size' is one number .* its dimension is 2"):
        KnobDomain(knob="fleet_size", type="integer", dimension=2, lower=0, upper=5)


def test_a_placement_rule_is_one_of_the_choices():
    p = KnobDomain(knob="start_points", type="placement", choices=["grid", "depot"])
    assert p.contains({"rule": "grid"}) and not p.contains({"rule": "random"})
    with pytest.raises(ValidationError, match="knob 'start_points': fixed_value"):
        KnobDomain(knob="start_points", type="placement", choices=["grid"], fixed_value={"rule": "random"})


@pytest.mark.parametrize("v", ["96250dfae\n", "A" * 40 + "\n"])
def test_code_version_with_a_line_break_is_refused(v):
    with pytest.raises(ValidationError, match="code_version"):
        RunSettings(**settings(code_version=v))


def test_time_with_a_line_break_is_refused():
    with pytest.raises(ValidationError, match="is not HH:MM:SS"):
        Resources(time="04:00:00\n")


def test_code_version_is_stored_in_lower_case():
    assert RunSettings(**settings(code_version="96250DFAE")).code_version == "96250dfae"


def make_domains() -> KnobDomains:
    return KnobDomains(
        experiment="e1",
        knobs=[
            KnobDomain(knob="tax_rates", type="real", lower=0, upper=1),
            KnobDomain(knob="incentives", type="real", lower=0, upper=2, form="flat"),
            KnobDomain(knob="service_area", type="zones", choices=["z1", "z2"], fixed_value=["z1"]),
            dom(),
            KnobDomain(knob="utility_weights", type="real", lower=-1, upper=1),
        ],
    )


def test_domains_unique_and_lookup():
    with pytest.raises(ValidationError, match="knob 'fleet_size' appears more than once"):
        KnobDomains(experiment="e", knobs=[dom(), dom()])
    d = make_domains()
    assert d.get("fleet_size") is not None and d.get("fare") is None
    assert [k.knob for k in d.for_owner("municipality")] == ["tax_rates", "incentives", "service_area"]
    assert [k.knob for k in d.free_knobs("municipality")] == ["tax_rates", "incentives"]
    assert [k.knob for k in d.for_owner("people")] == ["utility_weights"]


def test_check_strategy_ok():
    d = make_domains()
    s = Strategy(knobs={"tax_rates": 0.5, "incentives": 1.0, "service_area": ["z1"]}, forms={"incentives": "flat"})
    assert d.check_strategy("municipality", s) == []
    # a fixed knob may be omitted
    s = Strategy(knobs={"tax_rates": 0.5, "incentives": 1.0}, forms={"incentives": "flat"})
    assert d.check_strategy("municipality", s) == []
    assert d.check_strategy("operator", Strategy(knobs={"fleet_size": 3})) == []


def test_check_strategy_messages_name_the_knob():
    d = make_domains()
    msgs = d.check_strategy("municipality", Strategy(knobs={"tax_rates": 2.0, "service_area": ["z2"], "fare": 1}))
    text = "\n".join(msgs)
    assert "knob 'tax_rates': value 2.0 is outside the domain" in text
    assert "knob 'incentives' is free but missing" in text
    assert "knob 'service_area' is fixed to ['z1']" in text
    assert "knob 'fare' is unknown to the domains" in text
    assert all("knob '" in m for m in msgs)
    msgs = d.check_strategy(
        "municipality",
        Strategy(knobs={"tax_rates": 0.1, "incentives": 1.0}, forms={"incentives": "other"}),
    )
    assert len(msgs) == 1 and "knob 'incentives'" in msgs[0] and "form" in msgs[0]
    msgs = d.check_strategy("municipality", Strategy(knobs={"tax_rates": 0.1, "incentives": 1.0}))
    assert len(msgs) == 1 and "knob 'incentives'" in msgs[0]
    # a knob of another owner is unknown for this owner
    assert any("'fleet_size'" in m for m in d.check_strategy("municipality", Strategy(knobs={"fleet_size": 1})))


def test_check_people():
    d = make_domains()
    assert d.check_people({"utility_weights": 0.5}) == []
    assert "knob 'utility_weights': value 5 is outside" in d.check_people({"utility_weights": 5})[0]
    assert "knob 'utility_weights' is free but missing" in d.check_people({})[0]
    assert "knob 'added_demand' is unknown" in d.check_people({"utility_weights": 0, "added_demand": "x"})[0]


# ---------------------------------------------------------------- settings


def test_settings_load_and_require(tmp_path):
    f = tmp_path / "settings.local.yaml"
    f.write_text("euler_user: u1\nssh_auth_sock:\neuler_share:\nruns_root: /r\n", encoding="utf-8")
    s = PersonalSettings.load(f)
    assert s.euler_user == "u1" and s.euler_share == "public" and s.ssh_auth_sock is None
    s.require("euler_user", "runs_root")
    with pytest.raises(ValueError, match="scenario_dir.*results_store_dir"):
        s.require("runs_root", "scenario_dir", "results_store_dir")
    with pytest.raises(FileNotFoundError, match="cp .*settings.template.yaml"):
        PersonalSettings.load(tmp_path / "missing" / "settings.local.yaml")
    f.write_text("", encoding="utf-8")
    assert PersonalSettings.load(f).euler_user is None
    f.write_text("unknown_key: 1\n", encoding="utf-8")
    with pytest.raises(ValidationError):
        PersonalSettings.load(f)


def test_settings_cache_dir_and_jar_path_and_template(tmp_path):
    f = tmp_path / "settings.local.yaml"
    f.write_text("local_cache_dir:\njar_path:\n", encoding="utf-8")
    s = PersonalSettings.load(f)
    assert s.local_cache_dir == "~/.cache/zrt" and s.jar_path.startswith("$HOME/")
    f.write_text("local_cache_dir: /somewhere/cache\n", encoding="utf-8")
    assert PersonalSettings.load(f).local_cache_dir == "/somewhere/cache"
    template = Path(__file__).resolve().parents[2] / "settings.template.yaml"
    keys = {line.split(":")[0] for line in template.read_text(encoding="utf-8").splitlines()
            if line and not line.startswith("#")}
    assert keys == set(PersonalSettings.model_fields)


@pytest.mark.parametrize("key", ["results_store_dir", "local_cache_dir"])
def test_the_folders_of_this_computer_take_variables(tmp_path, monkeypatch, key):
    monkeypatch.setenv("ZRT_TEST_FOLDER", tmp_path.as_posix())
    monkeypatch.setenv("ZRT_TEST_EMPTY", "")
    monkeypatch.delenv("ZRT_TEST_UNSET", raising=False)
    f = tmp_path / "settings.local.yaml"
    for text in ("$ZRT_TEST_FOLDER/results", "${ZRT_TEST_FOLDER}/results"):
        f.write_text(f"{key}: {text}\n", encoding="utf-8")
        assert getattr(PersonalSettings.load(f), key) == f"{tmp_path.as_posix()}/results"
    f.write_text(f"{key}: ~/results\n", encoding="utf-8")
    assert getattr(PersonalSettings.load(f), key) == os.path.expanduser("~/results")
    for name in ("ZRT_TEST_UNSET", "ZRT_TEST_EMPTY"):
        f.write_text(f"{key}: ${name}/my_folder\n", encoding="utf-8")
        with pytest.raises(ValidationError, match=f"the variable {name} is not set, or is empty") as error:
            PersonalSettings.load(f)
        assert "my_folder" not in str(error.value)      # the message shows no personal path


def test_the_folders_on_euler_keep_their_variables(tmp_path):
    f = tmp_path / "settings.local.yaml"
    f.write_text("runs_root: $SCRATCH/zrt_runs\nscenario_dir: $HOME/scenario\n", encoding="utf-8")
    s = PersonalSettings.load(f)
    assert (s.runs_root, s.scenario_dir) == ("$SCRATCH/zrt_runs", "$HOME/scenario")      # Euler replaces them


def test_settings_load_default_path(tmp_path, monkeypatch):
    (tmp_path / "phase_1").mkdir()
    (tmp_path / "phase_1" / "settings.template.yaml").write_text("euler_user:\n", encoding="utf-8")
    (tmp_path / "phase_1" / "settings.local.yaml").write_text("euler_user: abc\n", encoding="utf-8")
    sub = tmp_path / "phase_1" / "pipeline"
    sub.mkdir()
    monkeypatch.chdir(sub)
    assert PersonalSettings.load().euler_user == "abc"


# ---------------------------------------------------------------- records


def test_run_record():
    RunRecord(run_id="r", status="completed", code_version="abc1234")
    with pytest.raises(ValidationError, match="message is required"):
        RunRecord(run_id="r", status="failed", code_version="abc1234")
    RunRecord(run_id="r", status="failed", code_version="abc1234", message="oom")
    with pytest.raises(ValidationError):
        RunRecord(run_id="r", status="pending", code_version="abc1234")


def test_money_flows():
    m = MoneyFlows.from_flows(T=1.0, S=0.5, I=0.25, R=10.0, C=4.0)
    assert m.Pi == pytest.approx(5.5) and m.B == pytest.approx(0.25)
    MoneyFlows(T=1, S=0.5, I=0.25, R=10, C=4, Pi=5.5, B=0.25)
    with pytest.raises(ValidationError, match="Pi must equal"):
        MoneyFlows(T=1, S=0.5, I=0.25, R=10, C=4, Pi=5.0, B=0.25)
    with pytest.raises(ValidationError, match="B must equal"):
        MoneyFlows(T=1, S=0.5, I=0.25, R=10, C=4, Pi=5.5, B=0.0)


def test_metric_record_vector():
    rec = MetricRecord(
        run_id="r",
        reference_run="r0",
        definitions_version="v",
        values={
            "a": MetricValue(value=1.0, role="objective"),
            "b": MetricValue(value=None, role="diagnostic"),
        },
    )
    assert rec.vector(["b", "a"]) == [None, 1.0]
    with pytest.raises(KeyError):
        rec.vector(["c"])


# ---------------------------------------------------------------- metric definitions


def agg(name="sum", **params):
    return AggregatorSpec(name=name, params=params)


def test_aggregator_params():
    agg("quantile", zeta=0.5)
    agg("share_above", theta=3)
    agg("power_mean", rho=0)
    agg("kolm_pollak", alpha=-1)
    agg("mean")
    for name, params, msg in [
        ("quantile", {}, "needs the parameter 'zeta'"),
        ("quantile", {"zeta": 0}, "zeta in"),
        ("quantile", {"zeta": 1}, "zeta in"),
        ("share_above", {}, "'theta'"),
        ("power_mean", {}, "'rho'"),
        ("kolm_pollak", {}, "'alpha'"),
        ("kolm_pollak", {"alpha": 0}, "alpha != 0"),
        ("sum", {"zeta": 0.5}, "does not take"),
        ("quantile", {"zeta": 0.5, "rho": 1}, "does not take"),
    ]:
        with pytest.raises(ValidationError, match=msg):
            AggregatorSpec(name=name, params=params)
    with pytest.raises(ValidationError):
        AggregatorSpec(name="median")


def test_time_bins_and_window():
    TimeBins(width_s=3600)
    TimeBins(width_s=3600, step_s=1800)
    TimeBins(width_s=3600, step_s=3600)
    with pytest.raises(ValidationError):
        TimeBins(width_s=0)
    with pytest.raises(ValidationError, match="step_s"):
        TimeBins(width_s=3600, step_s=7200)
    with pytest.raises(ValidationError, match="step_s"):
        TimeBins(width_s=3600, step_s=0)
    TimeWindow(start_s=0, end_s=1)
    with pytest.raises(ValidationError, match="end_s"):
        TimeWindow(start_s=1, end_s=1)


def metric(**kw) -> dict:
    base = dict(
        name="m1",
        provider="pkg.mod:Name",
        inner_aggregator={"name": "sum"},
        outer_aggregator={"name": "sum"},
        sense="minimise",
        role="objective",
    )
    base.update(kw)
    return base


def test_metric_definition_rules():
    MetricDefinition(**metric())
    MetricDefinition(**metric(role="constraint", bound=0.0))
    with pytest.raises(ValidationError, match="metric 'm1' is a constraint and needs a bound"):
        MetricDefinition(**metric(role="constraint"))
    with pytest.raises(ValidationError, match="not a constraint"):
        MetricDefinition(**metric(bound=1.0))
    with pytest.raises(ValidationError, match="time_bins"):
        MetricDefinition(**metric(partition_key="time_bin"))
    MetricDefinition(**metric(partition_key="time_bin", time_bins={"width_s": 3600},
                              filter={"time_window": {"start_s": 0, "end_s": 86400}}))
    MetricDefinition(**metric(partition_key="mode"))
    with pytest.raises(ValidationError):
        MetricDefinition(**metric(name="bad name"))
    with pytest.raises(ValidationError):
        MetricDefinition(**metric(comparison="sum"))


def test_metric_definitions_collection():
    defs = MetricDefinitions(
        experiment="e",
        version="1",
        metrics=[
            metric(name="a"),
            metric(name="b", role="constraint", bound=1.0),
            metric(name="c", role="diagnostic"),
            metric(name="d"),
        ],
    )
    assert [m.name for m in defs.objectives()] == ["a", "d"]
    assert [m.name for m in defs.constraints()] == ["b"]
    with pytest.raises(ValidationError, match="metric 'a' appears more than once"):
        MetricDefinitions(experiment="e", version="1", metrics=[metric(name="a"), metric(name="a")])
    MetricDefinitions(
        experiment="e", version="1", metrics=[], money_flows={"vat_rate": 0.081, "tax": {"provider": "p:Q"}}
    )
    with pytest.raises(ValidationError):
        MetricDefinitions(experiment="e", version="1", metrics=[], money_flows={"vat_rate": -1})


def money_metric(**kw) -> dict:
    base = dict(name="m1", money_flow="B", sense="maximise", role="objective")
    base.update(kw)
    return base


@pytest.mark.parametrize("extra", [{}, {"money_flow": "Pi"}, {"role": "constraint", "bound": 5.0},
                                   {"role": "diagnostic", "unit": "CHF"},
                                   {"extensive": False, "comparison": "none"}])
def test_a_money_flow_metric_needs_no_provider_and_no_aggregator(extra):
    m = MetricDefinition(**money_metric(**extra))
    assert m.provider is None and m.inner_aggregator is None and m.outer_aggregator is None
    assert MetricDefinition.model_validate(m.model_dump(mode="json")) == m


@pytest.mark.parametrize("given, data", [("both", metric(money_flow="B")),
                                         ("neither", money_metric(money_flow=None))])
def test_a_metric_has_exactly_one_of_provider_and_money_flow(given, data):
    with pytest.raises(ValidationError, match=f"metric 'm1' has {given} of the keys provider and money_flow"):
        MetricDefinition(**data)


@pytest.mark.parametrize("key", ["inner_aggregator", "outer_aggregator"])
def test_a_metric_with_a_provider_needs_both_aggregators(key):
    data = metric()
    del data[key]
    with pytest.raises(ValidationError, match=f"metric 'm1' has a provider and needs {key}"):
        MetricDefinition(**data)


@pytest.mark.parametrize("key, value", [
    ("quantity_params", {"a": 1}), ("filter", {"values": {"mode": ["car"]}}), ("time_bins", {"width_s": 60}),
    ("partition_key", "mode"), ("inner_aggregator", {"name": "sum"}), ("outer_aggregator", {"name": "sum"}),
    ("weights", "w"), ("outer_weights", "count"), ("extensive", True), ("comparison", "difference"),
])
def test_a_money_flow_metric_refuses_the_keys_of_the_scheme(key, value):
    with pytest.raises(ValidationError, match=f"money flow B, to which these keys do not apply: {key}; leave"):
        MetricDefinition(**money_metric(**{key: value}))


def test_a_money_flow_metric_names_every_key_that_does_not_apply():
    with pytest.raises(ValidationError, match="do not apply: weights, extensive, comparison; leave them out"):
        MetricDefinition(**money_metric(weights="w", extensive=True, comparison="ratio"))


def test_a_money_flow_metric_needs_money_flows_in_the_file():
    with pytest.raises(ValidationError, match="metric 'm1' has money_flow: B, but the file has no money_flows"):
        MetricDefinitions(experiment="e", version="1", metrics=[money_metric()])
    MetricDefinitions(experiment="e", version="1", metrics=[money_metric()], money_flows={"vat_rate": 0.0})


def parts_metric(**kw) -> dict:
    base = dict(name="m1", provider="pkg.mod:Name", inner_aggregator={"name": "sum"}, partition_key="link",
                keep_parts=True, sense="minimise", role="diagnostic")
    base.update(kw)
    return base


@pytest.mark.parametrize("extra", [{}, {"comparison": "ratio"}, {"weights": "w", "inner_aggregator": {"name": "mean"}},
                                   {"partition_key": "time_bin", "time_bins": {"width_s": 3600},
                                    "filter": {"time_window": {"start_s": 0, "end_s": 7200}}}])
def test_a_diagnostic_keeps_its_parts_without_an_outer_aggregator(extra):
    m = MetricDefinition(**parts_metric(**extra))
    assert m.keep_parts and m.outer_aggregator is None
    assert MetricDefinition.model_validate(m.model_dump(mode="json")) == m


@pytest.mark.parametrize("changes, message", [
    ({"role": "objective"}, "metric 'm1' has keep_parts: true and the role objective: only a diagnostic"),
    ({"role": "constraint", "bound": 1.0}, "metric 'm1' has keep_parts: true and the role constraint"),
    ({"partition_key": None}, "metric 'm1' has keep_parts: true and needs a partition_key"),
    ({"partition_key": "value"}, "metric 'm1': partition_key 'value' is the name of another column"),
    ({"partition_key": "elements"}, "metric 'm1': partition_key 'elements' is the name of another column"),
    ({"partition_key": "time_bin"}, "metric 'm1': partition_key 'time_bin' needs time_bins"),
    ({"inner_aggregator": None}, "metric 'm1' has a provider and needs inner_aggregator$"),
    ({"outer_aggregator": {"name": "sum"}}, "metric 'm1' has keep_parts: true.*leave out outer_aggregator"),
    ({"outer_weights": "count"}, "metric 'm1' has keep_parts: true.*leave out outer_weights"),
])
def test_keep_parts_is_refused(changes, message):
    with pytest.raises(ValidationError, match=message.rstrip("$")):
        MetricDefinition(**parts_metric(**changes))


def test_two_tables_need_names_that_differ_in_more_than_the_case():
    one, two = MetricDefinition(**parts_metric(name="delay")), MetricDefinition(**parts_metric(name="Delay"))
    with pytest.raises(ValidationError, match="'delay' and 'Delay' have keep_parts: true and names that differ only"):
        MetricDefinitions(experiment="e", version="1", metrics=[one, two])
    number = {**two.model_dump(), "keep_parts": False, "outer_aggregator": {"name": "sum"}}
    MetricDefinitions(experiment="e", version="1", metrics=[one, number])        # one table only: no clash


def test_a_money_flow_metric_refuses_keep_parts():
    with pytest.raises(ValidationError, match="money flow B, to which these keys do not apply: keep_parts; leave"):
        MetricDefinition(**money_metric(keep_parts=True))


# ---------------------------------------------------------------- search result, experiment


def test_search_result_and_experiment():
    prof = Profile(municipality=Strategy(knobs={"tax_rates": 0.1}), operator=Strategy(knobs={"fleet_size": 2}))
    res = SearchResult(
        experiment="e",
        epsilon=0.0,
        objective_names=["a"],
        evaluations=[],
        policies=[],
        front=[],
        method={"name": "x", "budget_runs": 3},
    )
    assert from_yaml_text(to_yaml_text(res), SearchResult) == res
    with pytest.raises(ValidationError):
        SearchResult(experiment="e", epsilon=-1, objective_names=[], evaluations=[], policies=[], front=[])
    ref = ScenarioRef(model_tag="m")
    exp = Experiment(
        experiment_id="e1",
        purpose="p",
        scenario=ref,
        reference_scenario=ref,
        knob_domains="k.yaml",
        metric_definitions="m.yaml",
        run_settings=RunSettings(**settings()),
        profiles=[prof],
    )
    assert exp.status == "planned" and exp.search is None and exp.max_parallel == 1
    assert from_yaml_text(to_yaml_text(exp), Experiment) == exp
    with pytest.raises(ValidationError):
        Experiment(**{**exp.model_dump(), "max_parallel": 0})
    with pytest.raises(ValidationError):
        Experiment(**{**exp.model_dump(), "status": "paused"})
    search = {"epsilon": 0.1, "budget_runs": 5}
    assert Experiment(**{**exp.model_dump(), "profiles": [], "search": search}).search.budget_runs == 5
    with pytest.raises(ValidationError, match="both 'search' and 'profiles'"):
        Experiment(**{**exp.model_dump(), "search": search})
    with pytest.raises(ValidationError, match="neither 'search' nor 'profiles'"):
        Experiment(**{**exp.model_dump(), "profiles": []})


@pytest.mark.parametrize("size", ["initial_policies", "initial_responses", "batch_policies", "batch_responses"])
def test_the_sizes_of_the_search_settings_are_at_least_one(size):
    assert getattr(SearchSettings(epsilon=0.1, budget_runs=5, **{size: 1}), size) == 1
    with pytest.raises(ValidationError, match=size):
        SearchSettings(epsilon=0.1, budget_runs=5, **{size: 0})


def test_feasibility_level_of_the_search_settings():
    assert SearchSettings(epsilon=0.1, budget_runs=5).feasibility_level == 0.95
    assert SearchSettings(epsilon=0.1, budget_runs=5, feasibility_level=0.8).feasibility_level == 0.8
    for level in (0, 1, -0.1, 1.5):
        with pytest.raises(ValidationError):
            SearchSettings(epsilon=0.1, budget_runs=5, feasibility_level=level)


# ---------------------------------------------------------------- YAML round trips of the examples


@pytest.mark.parametrize(
    "name, cls",
    [
        ("run_file_reference.yaml", RunFile),
        ("run_file_robotaxi.yaml", RunFile),
        ("knob_domains.yaml", KnobDomains),
        ("metric_definitions.yaml", MetricDefinitions),
    ],
)
def test_example_round_trip(name, cls, tmp_path):
    first = load_yaml(EXAMPLES / name, cls)
    out = tmp_path / "sub" / name
    dump_yaml(first, out)
    assert load_yaml(out, cls) == first
    assert from_yaml_text(to_yaml_text(first), cls) == first
    assert (EXAMPLES / name).read_text(encoding="utf-8").startswith(
        "# Illustrative values: not a decision of the study."
    )


def test_examples_content():
    ref = load_yaml(EXAMPLES / "run_file_reference.yaml", RunFile)
    rob = load_yaml(EXAMPLES / "run_file_robotaxi.yaml", RunFile)
    assert ref.is_reference and not rob.is_reference and rob.reference_run == ref.run_id
    assert rob.scenario.config == "robotaxi_example/zurich_drt_config.xml"
    assert ref.settings.code_version == "96250dfae" and ref.scenario.model_tag == "model-v2"
    dom_ = load_yaml(EXAMPLES / "knob_domains.yaml", KnobDomains)
    assert len(dom_.for_owner("municipality")) == 4 and len(dom_.for_owner("operator")) == 4
    defs = load_yaml(EXAMPLES / "metric_definitions.yaml", MetricDefinitions)
    assert defs.metrics[0].provider == "zrt.metrics.examples:ModeShares"
    assert defs.metrics[0].role == "diagnostic"
    # a strategy that follows the domains passes the check
    s = Strategy(
        knobs={"tax_rates": [0.1, 0.2], "subsidy_rates": 0.1, "incentives": [1.0, 1.0]},
        forms={"incentives": "flat_per_trip"},
    )
    assert dom_.check_strategy("municipality", s) == []


def test_dump_yaml_creates_parent_and_keeps_order(tmp_path):
    run = RunFile(**run_dict())
    p = tmp_path / "a" / "b" / "run.yaml"
    dump_yaml(run, p)
    assert p.read_text(encoding="utf-8").splitlines()[0] == "run_id: r1"
    assert load_yaml(p, RunFile) == run
    with pytest.raises(ValidationError):
        from_yaml_text("run_id: x\n", RunFile)


def test_an_atomic_write_waits_while_another_process_has_the_file_open(tmp_path):
    p = tmp_path / "run.yaml"
    write_text_atomic(p, "old\n")
    reader = p.open(encoding="utf-8")               # on Windows, an open file cannot be replaced
    closer = threading.Timer(0.3, reader.close)
    closer.start()
    write_text_atomic(p, "new\n")
    closer.join()
    assert p.read_text(encoding="utf-8") == "new\n" and [q.name for q in tmp_path.iterdir()] == ["run.yaml"]


def test_an_atomic_write_gives_up_when_the_replace_stays_refused(tmp_path, monkeypatch):
    p = tmp_path / "run.yaml"
    write_text_atomic(p, "old\n")
    tries, waits = [], []

    def refused(src, dst):
        tries.append(dst)
        raise PermissionError("access is denied")

    monkeypatch.setattr(os, "replace", refused)
    monkeypatch.setattr(time, "sleep", waits.append)
    with pytest.raises(PermissionError, match="denied"):
        write_text_atomic(p, "new\n")
    assert len(tries) == len(waits) + 1 and 5 <= sum(waits) <= 10
    assert p.read_text(encoding="utf-8") == "old\n" and [q.name for q in tmp_path.iterdir()] == ["run.yaml"]


def test_atomic_write_leaves_the_old_file_when_the_replace_fails(tmp_path, monkeypatch):
    run = RunFile(**run_dict())
    p = tmp_path / "run.yaml"
    dump_yaml(run, p)
    old = p.read_bytes()
    other = run.model_copy(update={"run_id": "r2"})

    def broken(src, dst):
        raise OSError("killed during the write")

    monkeypatch.setattr(os, "replace", broken)
    with pytest.raises(OSError, match="killed"):
        dump_yaml(other, p)
    assert p.read_bytes() == old and load_yaml(p, RunFile) == run          # the old file, whole
    assert [q.name for q in tmp_path.iterdir()] == ["run.yaml"]            # no temporary file is left behind
    monkeypatch.undo()
    dump_yaml(other, p)
    assert load_yaml(p, RunFile) == other and [q.name for q in tmp_path.iterdir()] == ["run.yaml"]


# ---------------------------------------------------------------- domains that break the search


@pytest.fixture
def integers(monkeypatch):
    """An invented knob of several integers: the fleet is one number."""
    monkeypatch.setitem(KNOBS, "integers", KnobInfo("operator", "", "integer"))


@pytest.mark.parametrize("kw", [dict(lower=0.5, upper=10), dict(lower=0, upper=9.5),
                                dict(knob="integers", dimension=2, lower=0, upper=[3, 4.5]),
                                dict(lower=0.5, upper=10, fixed_value=3)])
def test_an_integer_knob_needs_integer_bounds(integers, kw):
    with pytest.raises(ValidationError, match="lower and upper must be integers"):
        dom(**kw)


@pytest.mark.parametrize("kw", [
    dict(knob="fleet_size", type="integer", lower=4, upper=4),
    dict(knob="tax_rates", type="real", lower=0.0, upper=0.0),
    dict(knob="tax_rates", type="real", dimension=2, lower=[0.0, 1.0], upper=[0.0, 1.0]),
    dict(knob="vehicle_type", type="categorical", choices=["small"]),
    dict(knob="vehicle_type", type="categorical", choices=["small", "small"]),
])
def test_a_free_knob_with_one_value_is_refused(kw):
    with pytest.raises(ValidationError, match="a knob with one value is a fixed knob: give it fixed_value"):
        KnobDomain(**kw)


def test_each_component_of_a_free_integer_knob_has_two_values(integers):
    with pytest.raises(ValidationError, match="component 1 has one value"):
        dom(knob="integers", dimension=2, lower=[0, 3], upper=[5, 3])


def test_domains_with_two_values_or_a_fixed_value_are_accepted():
    dom(lower=4, upper=5)
    dom(lower=4, upper=4, fixed_value=4)
    KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=0.0, fixed_value=0.0)
    KnobDomain(knob="tax_rates", type="real", dimension=2, lower=0.0, upper=[0.0, 1.0])    # continuous coordinates
    KnobDomain(knob="vehicle_type", type="categorical", choices=["small"], fixed_value="small")
    KnobDomain(knob="service_area", type="zones", choices=["z1"])                          # in or out: two values


# ---------------------------------------------------------------- iterations, service area, zones


def test_the_default_number_of_iterations_is_41():
    base = settings()
    del base["iterations"]
    assert RunSettings(**base).iterations == 41


@pytest.mark.parametrize("fleet", [1, None])
def test_an_empty_service_area_needs_a_fleet_of_0(fleet):
    knobs = dict(municipality={"knobs": {"service_area": []}}, operator={"knobs": {"fleet_size": fleet}})
    with pytest.raises(ValidationError, match="the service area is empty.*set fleet_size to 0"):
        RunFile(**run_dict(**knobs))


@pytest.mark.parametrize("area, operator, service", [
    ([], {"fleet_size": 0}, False), ([], {}, False), (["z1"], {"fleet_size": 0}, False), (["z1"], {"fleet_size": 3}, True)])
def test_a_fleet_of_0_or_an_area_with_a_zone_is_accepted(area, operator, service):
    run = RunFile(**run_dict(municipality={"knobs": {"service_area": area}}, operator={"knobs": operator}))
    assert run.has_robotaxi is service


def area_domain(**kw) -> KnobDomain:
    return KnobDomain(**{"knob": "service_area", "type": "zones", "choices": ["z1", "z2"], **kw})


def test_the_form_zones_of_the_service_area_is_no_form():
    assert area_domain(form="zones") == area_domain()
    domains = KnobDomains(experiment="e", knobs=[area_domain()])
    for forms in ({}, {"service_area": "zones"}):
        assert domains.check_strategy("municipality", Strategy(knobs={"service_area": ["z1"]}, forms=forms)) == []
    problems = domains.check_strategy("municipality", Strategy(knobs={"service_area": ["z1"]},
                                                               forms={"service_area": "streets"}))
    assert problems and "form 'streets' differs" in problems[0]


def test_the_form_streets_keeps_link_ids_and_other_forms_are_errors():
    domain = area_domain(form="streets", choices=["101", "102"])
    assert domain.form == "streets" and domain.contains(["102"])
    with pytest.raises(ValidationError, match="unknown form 'blocks': use zones or streets"):
        area_domain(form="blocks")
    with pytest.raises(ValidationError, match="unknown form 'blocks'"):
        RunFile(**run_dict(municipality={"knobs": {"service_area": ["z1"]}, "forms": {"service_area": "blocks"}}))
    for form in ("zones", "streets"):
        RunFile(**run_dict(municipality={"knobs": {"service_area": ["z1"]}, "forms": {"service_area": form}}))


def test_the_zones_entry_needs_its_two_keys():
    assert ZonesFile(file="a.geojson", name_property="bezeichnung").file == "a.geojson"
    for bad in ({"file": "a.geojson"}, {"name_property": "x"}, {"file": "a.geojson", "name_property": ""}):
        with pytest.raises(ValidationError):
            ZonesFile(**bad)


def test_the_12_city_districts_are_read_from_their_file():
    path = EXAMPLES.parents[1] / "geodata" / "city_districts" / "Stadtkreise.geojson"
    names = [f"Kreis {n}" for n in range(1, 13)]
    assert zone_problems(path, "bezeichnung", names) == []
    problems = zone_problems(path, "bezeichnung", ["Kreis 13"])
    assert len(problems) == 1 and "Kreis 13; known names:" in problems[0] and "Kreis 12" in problems[0]
