from __future__ import annotations

import logging
import re
from pathlib import Path

import pytest
import yaml

from zrt.builder import (ApplierRegistry, BuildError, MatsimConfig, RunBuilder, RunFolder, default_registry,
                         load_overrides, load_runner_options)
from zrt.builder.matsim_config import NestedFileParam
from zrt.cli import main
from zrt.data import KnobDomain, KnobDomains, RunFile, RunRecord, Strategy, load_yaml
from zrt.hosts import CommandResult, ConnectionLost, HostError

from fakes import FakeHost, fake_settings
from test_flow import make_flow, make_host, profile

CONFIG = """<?xml version="1.0" ?>
<!DOCTYPE config SYSTEM "http://www.matsim.org/files/dtd/config_v2.dtd">
<config>
  <module name="controller">
    <param name="lastIteration" value="10" />
    <param name="outputDirectory" value="out" />
  </module>
  <module name="global">
    <param name="randomSeed" value="1" />
    <param name="numberOfThreads" value="2" />
  </module>
  <module name="toymodule">
    <param name="inputFile" value="data/network.xml.gz" />
    <param name="flavour" value="plain" />
    <parameterset type="toyset">
      <param name="tableFile" value="tables/rates.csv" />
    </parameterset>
  </module>
</config>
"""

SCEN = "/home/u/model/scenario"
CLONE = "/home/u/model"


def run_file(**over) -> RunFile:
    data = {
        "run_id": "r1", "experiment": "exp1",
        "scenario": {"model_tag": "model-v2", "config": "toy_config.xml"},
        "municipality": {"knobs": {"tax_rates": 0.1}},
        "operator": {"knobs": {"fleet_size": 5}},
        "reference_run": "exp1-ref",
        "settings": {"sample_size": 0.01, "iterations": 20, "seed": 7, "code_version": "abcdef1",
                     "resources": {"cpus": 8, "mem_per_cpu_mb": 2560, "java_heap_gb": 10}},
    }
    data.update(over)
    return RunFile.model_validate(data)


class Setter:
    """A toy applier: sets a config key from the knob value."""

    def __init__(self, name: str, key: str):
        self.name, self.key = name, key

    def apply(self, value, draft, context):
        draft.set(self.key, value, self.name)
        draft.add_file(f"{self.name}.txt", f"value={value}\n")


class ToyApplier:
    name = "toy"

    def apply(self, value, draft, context):
        pass


def registry(*extra) -> ApplierRegistry:
    return ApplierRegistry([Setter("tax_rates", "toymodule.tax"), Setter("fleet_size", "toymodule.fleet"), *extra])


@pytest.fixture
def host() -> FakeHost:
    h = FakeHost()
    h.files[f"{SCEN}/toy_config.xml"] = CONFIG
    h.respond(r"describe --tags", CommandResult(0, "model-v2\n", ""))
    return h


def builder(host, reg=None, **settings) -> RunBuilder:
    return RunBuilder(fake_settings(**settings), host, reg if reg is not None else registry())


def overrides(host, folder) -> dict[str, tuple[str, str]]:
    return {o.key: (o.value, o.source) for o in load_overrides(host.files[folder.overrides_file])}


# -- MatsimConfig ------------------------------------------------------------------------------------

def test_matsim_config():
    c = MatsimConfig.from_text(CONFIG)
    assert c.modules() == ["controller", "global", "toymodule"]
    assert c.get("controller", "lastIteration") == "10"
    assert c.get("controller", "nothing") is None and c.get("nomodule", "x") is None
    assert c.get("toymodule", "tableFile") is None  # inside a parameterset
    # a parameter inside a parameter set is not a parameter of the module
    assert c.file_params() == [("toymodule", "inputFile", "data/network.xml.gz")]
    assert c.nested_file_params() == [NestedFileParam("toymodule", ("toyset",), "tableFile", "tables/rates.csv")]


def test_nested_file_params_give_the_path_of_parameter_set_types():
    c = MatsimConfig.from_text(
        '<config><module name="m"><parameterset type="a"><parameterset type="b">'
        '<param name="f" value="x.xml" /><param name="n" value="3" />'
        '</parameterset></parameterset></module></config>')
    assert c.file_params() == []
    assert c.nested_file_params() == [NestedFileParam("m", ("a", "b"), "f", "x.xml")]


def test_matsim_config_errors():
    with pytest.raises(ValueError, match="not valid XML"):
        MatsimConfig.from_text("<config>")
    with pytest.raises(ValueError, match="root element"):
        MatsimConfig.from_text("<other/>")


def test_pyproject_declares_what_the_base_install_imports():
    """scipy is imported without the extra `search`; JsonValue needs pydantic 2.5."""
    text = (Path(__file__).parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    dependencies = text.split("dependencies = [", 1)[1].split("]", 1)[0]
    assert '"scipy"' in dependencies and '"pydantic>=2.5"' in dependencies


# -- registry ----------------------------------------------------------------------------------------

def test_registry_basics():
    reg = registry()
    assert reg.names() == ["tax_rates", "fleet_size"]
    assert reg.get("fleet_size").name == "fleet_size" and reg.get("zzz") is None
    assert default_registry().names() == []
    reg.add_check(lambda run: ["knob 'x' is not allowed"])
    assert reg.run_checks(run_file()) == ["knob 'x' is not allowed"]


def test_registry_load():
    applier = ApplierRegistry.load("test_builder:ToyApplier")
    assert isinstance(applier, ToyApplier) and applier.name == "toy"
    with pytest.raises(ValueError, match="package.module:Name"):
        ApplierRegistry.load("nocolon")


# -- build: success ----------------------------------------------------------------------------------

def test_build_success(host):
    folder = builder(host).build(run_file())
    assert folder == RunFolder("/home/u/zrt_runs/exp1/r1", "exp1", "r1")
    assert folder.job_script.endswith("/r1/job.sbatch") and folder.outputs_dir.endswith("/r1/outputs")
    assert folder.record_file.endswith("/run_record.yaml") and folder.relative_outputs() == "exp1/r1/outputs"
    ov = overrides(host, folder)
    assert ov["controller.lastIteration"] == ("19", "iterations")
    assert ov["global.randomSeed"] == ("7", "seed")
    assert ov["global.numberOfThreads"] == ("8", "resources.cpus")
    assert ov["toymodule.tax"] == ("0.1", "tax_rates")
    assert ov["toymodule.fleet"] == ("5", "fleet_size")
    assert "eqasim:networkCalibration.calibrate" not in ov
    assert RunFile.model_validate(yaml.safe_load(host.files[folder.run_file])) == run_file()
    assert host.files[f"{folder.root}/files/tax_rates.txt"] == "value=0.1\n"
    info = yaml.safe_load(host.files[folder.build_info_file])
    assert info["model_version"] == "model-v2" and info["code_version"] == "abcdef1"
    assert info["scenario_dir"] == SCEN and info["config"] == f"{SCEN}/toy_config.xml"
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00", info["built_at"])     # two builds differ
    assert any("git -C /home/u/model describe --tags --exact-match" in c for c in host.commands)


def test_build_expands_settings(host):
    host.files["/home/u/model/scenario/toy_config.xml"] = CONFIG
    folder = builder(host, runs_root="$HOME/r", scenario_dir="$HOME/model/scenario").build(run_file())
    assert folder.root == "/home/u/r/exp1/r1"


def test_network_calibration(host):
    run = run_file(settings={**run_file().settings.model_dump(), "network_calibration": ["a", "b"]})
    folder = builder(host).build(run)
    assert overrides(host, folder)["eqasim:networkCalibration.calibrate"] == ("a,b", "network_calibration")


def test_load_overrides_roundtrip():
    text = yaml.safe_dump([{"key": "a.b", "value": "1", "source": "s"}])
    assert load_overrides(text) == load_overrides(text) and load_overrides(text)[0].value == "1"
    assert load_overrides("") == []


def test_order_of_knobs_and_replacement(host):
    seen = []

    class Rec:
        def __init__(self, name):
            self.name = name

        def apply(self, value, draft, context):
            seen.append(self.name)

    reg = ApplierRegistry([Rec("utility_weights"), Rec("subsidy_rates"), Rec("tax_rates"), Rec("fleet_size"),
                           Rec("fare")])
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml",
                             "people_knobs": {"utility_weights": [1.0]}},
                   municipality={"knobs": {"tax_rates": 0.1, "subsidy_rates": 0.2}},
                   operator={"knobs": {"fleet_size": 5, "fare": [1.0]}, "forms": {"fare": "flat"}})
    builder(host, reg).build(run)
    assert seen == ["utility_weights", "subsidy_rates", "tax_rates", "fare", "fleet_size"]


def test_draft_set_replaces_same_key():
    from zrt.builder import RunFolderDraft
    d = RunFolderDraft(run_file())
    d.set("a.b", 1, "x")
    d.set("a.b", 2, "y")
    assert [(o.key, o.value, o.source) for o in d.overrides] == [("a.b", "2", "y")]


# -- build: errors -----------------------------------------------------------------------------------

def test_error_missing_settings(host):
    with pytest.raises(BuildError, match="runs_root"):
        builder(host, runs_root=None).build(run_file())
    with pytest.raises(BuildError, match="scenario_dir"):
        builder(host, scenario_dir=None).build(run_file())


def domains(**over) -> KnobDomains:
    return KnobDomains(experiment="exp1", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10),
    ])


def test_error_outside_domain_names_knob(host):
    run = run_file(municipality={"knobs": {"tax_rates": 5.0}})
    with pytest.raises(BuildError, match="tax_rates"):
        builder(host).build(run, domains())
    assert not any("describe" in c for c in host.commands)  # stopped before the git step


def test_error_operator_domain_and_missing_free_knob(host):
    with pytest.raises(BuildError, match="fleet_size"):
        builder(host).build(run_file(operator={"knobs": {"fleet_size": 50}}), domains())
    with pytest.raises(BuildError, match="fleet_size.*missing"):
        builder(host).build(run_file(operator={"knobs": {}}), domains())


def test_registry_check_runs_and_names_knob(host):
    reg = registry()
    reg.add_check(lambda run: ["knob 'fleet_size': zones outside the service area"])
    with pytest.raises(BuildError, match="service area"):
        builder(host, reg).build(run_file(), domains())


class CheckedFleet(Setter):
    """A toy applier with a check of its own: it rejects every run that has its knob."""

    def __init__(self, name: str = "fleet_size", key: str = "toymodule.fleet"):
        super().__init__(name, key)

    def check(self, run):
        return [f"knob '{self.name}': start points outside the service area"]


def test_applier_checks_run_in_the_order_of_the_names_and_only_for_knobs_of_the_run():
    reg = ApplierRegistry([CheckedFleet("tax_rates"), CheckedFleet("fleet_size"), CheckedFleet("fare"),
                           Setter("subsidy_rates", "x.y")])
    reg.add_check(lambda run: ["added"])
    problems = reg.run_checks(run_file(municipality={"knobs": {"tax_rates": 0.1, "subsidy_rates": 0.2}}))
    assert problems[0] == "added" and [p.split("'")[1] for p in problems[1:]] == ["fleet_size", "tax_rates"]
    ref = run_file(is_reference=True, reference_run=None, municipality={"knobs": {}}, operator={"knobs": {}})
    assert reg.run_checks(ref) == ["added"]


def test_checks_run_without_knob_domains(host):
    reg = registry()
    reg.add_check(lambda run: ["knob 'fleet_size': not allowed"])
    with pytest.raises(BuildError, match="not allowed"):
        builder(host, reg).build(run_file())


def test_applier_check_stops_the_build_from_the_command_line(host, tmp_path, capsys):
    settings = tmp_path / "settings.local.yaml"
    settings.write_text(yaml.safe_dump(fake_settings().model_dump(mode="json", exclude_none=True)))
    path = tmp_path / "run.yaml"
    path.write_text(yaml.safe_dump(run_file(municipality={"knobs": {}}).model_dump(mode="json", exclude_none=True)))
    code = main(["--settings", str(settings), "build", str(path), "--applier", "test_builder:CheckedFleet"],
                host_factory=lambda name, s: host)
    assert code == 1 and "outside the service area" in capsys.readouterr().err
    assert not any(f.startswith("/home/u/zrt_runs") for f in host.files)


def sampled_config(value: str) -> str:
    return CONFIG.replace("</config>", f'<module name="eqasim"><param name="sampleSize" value="{value}" />'
                                       f'</module></config>')


@pytest.mark.parametrize("reference", [False, True])
@pytest.mark.parametrize("keep, written", [
    (["dmc_logsums.csv"], True),
    (["modestats.csv", "*.csv"], True),
    (["dmc_*"], True),
    ([], False),
    (["modestats.csv", "*.gz"], False),
    (["ITERS/it.*/*.csv"], False),      # a pattern does not reach from a subfolder to the top
])
def test_the_run_writes_the_logsums_when_it_keeps_them(host, keep, written, reference):
    over = {"is_reference": True, "reference_run": None, "municipality": {"knobs": {}},
            "operator": {"knobs": {}}} if reference else {}
    run = run_file(**over, settings={**run_file().settings.model_dump(), "outputs_to_keep": keep})
    host.files[f"{SCEN}/toy_config.xml"] = sampled_config("0.01")
    ov = overrides(host, builder(host).build(run))
    assert ov.get("eqasim.writeLogsums") == (("true", "outputs_to_keep") if written else None)


def test_a_config_without_eqasim_gets_no_logsum_parameter(host):
    run = run_file(settings={**run_file().settings.model_dump(), "outputs_to_keep": ["*.csv"]})
    assert "eqasim.writeLogsums" not in overrides(host, builder(host).build(run))


@pytest.mark.parametrize("reference", [False, True])
def test_sample_size_must_be_the_one_of_the_scenario(host, reference):
    over = {"is_reference": True, "reference_run": None, "municipality": {"knobs": {}},
            "operator": {"knobs": {}}} if reference else {}
    host.files[f"{SCEN}/toy_config.xml"] = sampled_config("1.0")
    with pytest.raises(BuildError, match=r"sample_size is 0\.01.*sampleSize.*1\.0.*belongs to the scenario"):
        builder(host).build(run_file(**over))
    host.files[f"{SCEN}/toy_config.xml"] = sampled_config("1e-2")
    builder(host).build(run_file(**over))


def test_sample_size_of_the_config_that_is_not_a_number(host):
    host.files[f"{SCEN}/toy_config.xml"] = sampled_config("all")
    with pytest.raises(BuildError, match=r"eqasim\.sampleSize.*not a number.*'all'"):
        builder(host).build(run_file())


def test_fixed_people_knob_must_be_in_the_scenario(host):
    people = KnobDomains(experiment="exp1", knobs=[
        *domains().knobs,
        KnobDomain(knob="utility_weights", type="real", lower=0.0, upper=1.0, fixed_value=0.5)])
    assert "add it to people_knobs" in people.check_people({})[0]
    assert people.check_people({"utility_weights": 0.5}) == []
    with pytest.raises(BuildError, match=r"utility_weights.*0\.5.*leaves it out"):
        builder(host).build(run_file(), people)


@pytest.mark.parametrize("knob", ["tax_rates", "subsidy_rates"])
def test_money_knob_needs_no_applier(host, knob):
    reg = ApplierRegistry([Setter("fleet_size", "toymodule.fleet")])
    folder = builder(host, reg).build(run_file(municipality={"knobs": {knob: 0.1}}))
    assert list(overrides(host, folder))[-1] == "toymodule.fleet"
    assert knob not in {source for _, source in overrides(host, folder).values()}


@pytest.mark.parametrize("owner, knob, value, form", [("municipality", "incentives", 0.5, "flat"),
                                                     ("operator", "fare", 2.0, None)])
def test_a_fixed_knob_that_the_run_file_leaves_out_is_refused(host, owner, knob, value, form):
    with_fixed = KnobDomains(experiment="exp1", knobs=[
        *domains().knobs,
        KnobDomain(knob=knob, type="real", lower=0.0, upper=5.0, fixed_value=value, form=form)])
    with pytest.raises(BuildError, match=rf"knob '{knob}' is fixed to {value}.*leaves it out: add it to {owner}.knobs"):
        builder(host).build(run_file(), with_fixed)
    reference = run_file(is_reference=True, reference_run=None, municipality={"knobs": {}}, operator={"knobs": {}})
    builder(host).build(reference, with_fixed)


def test_the_message_of_a_failed_build_holds_no_personal_path_in_the_run_record(tmp_path):
    flow_host, _ = make_host(tmp_path)
    flow = make_flow(tmp_path, flow_host, {})
    build = flow.builder.build

    def failing(run, *args, **kwargs):
        if run.is_reference:
            return build(run, *args, **kwargs)
        raise BuildError("cannot read /home/u/zrt_runs/toy/x, /home/u/model/scenario/y, /home/u/z and /scratch/u/w")

    flow.builder.build = failing
    [evaluation] = flow.simulate([profile(0.2, 0.3, 4.0, 5)])
    record = load_yaml(flow._record_path(evaluation.run_id), RunRecord)
    assert record.message == "cannot read <runs_root>/toy/x, $HOME/model/scenario/y, $HOME/z and $SCRATCH/w"


def test_valid_domains_pass(host):
    builder(host).build(run_file(), domains())


def test_error_model_tag(host):
    host.responses.clear()
    host.respond(r"describe --tags", CommandResult(0, "model-v1\n", ""))
    with pytest.raises(BuildError, match="model_tag 'model-v2'.*model-v1"):
        builder(host).build(run_file())
    host.responses.clear()
    host.respond(r"describe --tags", CommandResult(128, "", "fatal: no tag"))
    with pytest.raises(BuildError, match="model_tag"):
        builder(host).build(run_file())


def test_error_config_missing_or_bad(host):
    run = run_file(scenario={"model_tag": "model-v2", "config": "absent.xml"})
    with pytest.raises(BuildError, match="scenario.config 'absent.xml'"):
        builder(host).build(run)
    host.files[f"{SCEN}/bad.xml"] = "<config>"
    run = run_file(scenario={"model_tag": "model-v2", "config": "bad.xml"})
    with pytest.raises(BuildError, match="scenario.config 'bad.xml'"):
        builder(host).build(run)


@pytest.mark.parametrize("error", [OSError("stale file handle"), HostError("command failed (exit 1)"),
                                   ConnectionLost("connection timed out")])
def test_an_error_of_the_host_while_the_config_is_read_goes_up(host, error):
    """It is no error of this run: the flow tries the build again."""
    def read_text(path: str) -> str:
        raise error

    host.read_text = read_text
    with pytest.raises(type(error)) as raised:
        builder(host).build(run_file())
    assert raised.value is error


def test_error_no_applier_for_knob(host):
    with pytest.raises(BuildError, match="no applier for knob 'fleet_size'"):
        builder(host, ApplierRegistry([Setter("tax_rates", "toymodule.tax")])).build(run_file())


def test_robotaxi_settings_need_appliers(host):
    base = run_file().settings.model_dump()
    run = run_file(settings={**base, "robotaxi_predictions": {"wait": 300.0}})
    with pytest.raises(BuildError, match="setting 'robotaxi_predictions'"):
        builder(host).build(run)
    run = run_file(settings={**base, "predicted_wait_limit_s": 600.0})
    with pytest.raises(BuildError, match="setting 'predicted_wait_limit_s'"):
        builder(host).build(run)
    folder = builder(host, registry(Setter("predicted_wait_limit_s", "toymodule.waitLimit"))).build(run)
    assert overrides(host, folder)["toymodule.waitLimit"] == ("600.0", "predicted_wait_limit_s")


def test_reference_run_skips_the_appliers_of_the_robotaxi_settings(host):
    called: list[str] = []

    class RobotaxiSetting:
        """A toy applier of a robotaxi setting: it records the call, sets an override and adds a runner option."""

        def __init__(self, name: str):
            self.name = name

        def apply(self, value, draft, context):
            called.append(self.name)
            draft.set(f"toymodule.{self.name}", value, self.name)
            draft.add_option(f"mode-parameter:{self.name}", 1.0, self.name)

    names = ["robotaxi_predictions", "predicted_wait_limit_s"]
    reg = registry(*[RobotaxiSetting(n) for n in names])
    settings = {**run_file().settings.model_dump(), "robotaxi_predictions": {"wait": 300.0},
                "predicted_wait_limit_s": 600.0}
    ref = run_file(run_id="ref", is_reference=True, reference_run=None, municipality={"knobs": {}},
                   operator={"knobs": {}}, settings=settings)
    folder = builder(host, reg).build(ref)
    assert called == []
    assert not {f"toymodule.{n}" for n in names} & set(overrides(host, folder))
    assert load_runner_options(host.files[folder.runner_options_file]) == []

    folder = builder(host, reg).build(run_file(settings=settings))
    assert called == names
    assert {f"toymodule.{n}" for n in names} <= set(overrides(host, folder))
    assert [o.source for o in load_runner_options(host.files[folder.runner_options_file])] == names


SERVICE_SETTINGS = {
    "service_type": {"form": "door-to-station", "stations": ["s1"]},
    "rebalancing": {"strategy": "grid", "params": {"interval_s": 1800}, "depots": ["d1"]},
}


class Recorder:
    """A toy applier of a setting: it records each value, and its `check` reports the given problems."""

    def __init__(self, name: str, problems: tuple[str, ...] = ()):
        self.name, self.problems = name, list(problems)
        self.values: list[object] = []
        self.checked: list[str] = []

    def check(self, run):
        self.checked.append(run.run_id)
        return self.problems

    def apply(self, value, draft, context):
        self.values.append(value)


def service_runs() -> tuple[RunFile, RunFile]:
    """A robotaxi run and a reference run that both set the service type and the rebalancing."""
    settings = {**run_file().settings.model_dump(), **SERVICE_SETTINGS}
    ref = run_file(run_id="ref", is_reference=True, reference_run=None, municipality={"knobs": {}},
                   operator={"knobs": {}}, settings=settings)
    return run_file(settings=settings), ref


def test_service_settings_reach_their_appliers_once_and_not_in_a_reference_run(host):
    appliers = [Recorder(name) for name in SERVICE_SETTINGS]
    run, ref = service_runs()
    b = builder(host, registry(*appliers))
    b.build(ref)
    assert [a.values for a in appliers] == [[], []]
    assert [a.checked for a in appliers] == [[], []]
    b.build(run)
    assert [a.values for a in appliers] == [[value] for value in SERVICE_SETTINGS.values()]
    assert [a.checked for a in appliers] == [["r1"], ["r1"]]


@pytest.mark.parametrize("name", list(SERVICE_SETTINGS))
def test_a_service_setting_without_applier_stops_the_build(host, name):
    run = run_file(settings={**run_file().settings.model_dump(), name: SERVICE_SETTINGS[name]})
    with pytest.raises(BuildError, match=f"no applier for setting '{name}'"):
        builder(host).build(run)


@pytest.mark.parametrize("name", list(SERVICE_SETTINGS))
def test_the_check_of_a_setting_applier_stops_the_build(host, name):
    run = run_file(settings={**run_file().settings.model_dump(), name: SERVICE_SETTINGS[name]})
    with pytest.raises(BuildError, match=f"setting '{name}' is not possible"):
        builder(host, registry(Recorder(name, (f"setting '{name}' is not possible",)))).build(run)


def test_existing_folder_and_overwrite(host):
    b = builder(host)
    b.build(run_file())
    with pytest.raises(BuildError, match="exists already"):
        b.build(run_file())
    b.build(run_file(), overwrite=True)


def test_overwrite_moves_the_old_folder_aside_and_keeps_it(host):
    b = builder(host)
    folder = b.build(run_file())
    host.files[f"{folder.root}/run_record.yaml"] = "old record"
    host.files[f"{folder.root}/outputs/old.csv"] = "old"
    b.build(run_file(), overwrite=True)
    moves = [c for c in host.commands if c.startswith("mv ")]
    assert len(moves) == 1
    prev = moves[0].split()[2]
    assert re.fullmatch(re.escape(folder.root) + r"\.prev-\d{8}T\d{6}Z", prev)
    assert host.files[f"{prev}/run_record.yaml"] == "old record"  # the old files are kept, not deleted
    assert host.files[f"{prev}/outputs/old.csv"] == "old"
    assert f"{folder.root}/run_record.yaml" not in host.files  # nothing old in the new folder
    assert f"{folder.root}/outputs/old.csv" not in host.files
    assert f"{folder.root}/run_file.yaml" in host.files and f"{folder.root}/job.sbatch" not in host.files


def test_no_move_when_the_folder_is_new(host):
    builder(host).build(run_file(), overwrite=True)
    assert not any(c.startswith("mv ") for c in host.commands)


def test_reference_run_checks_only_people_knobs(host):
    """A reference run has no knob of the municipality or of the operator, so their free knobs are not missing."""
    ref = run_file(is_reference=True, reference_run=None, municipality={"knobs": {}}, operator={"knobs": {}})
    builder(host).build(ref, domains())  # tax_rates and fleet_size are free in the domains
    people = KnobDomains(experiment="exp1", knobs=[
        *domains().knobs, KnobDomain(knob="utility_weights", type="real", lower=0.0, upper=1.0)])
    bad = run_file(run_id="r2", is_reference=True, reference_run=None, municipality={"knobs": {}},
                   operator={"knobs": {}},
                   scenario={"model_tag": "model-v2", "config": "toy_config.xml",
                             "people_knobs": {"utility_weights": 5.0}})
    with pytest.raises(BuildError, match="utility_weights"):
        builder(host).build(bad, people)


# -- runner options ----------------------------------------------------------------------------------

class FleetWriter:
    """A toy applier: writes a file and passes it to the runner, and sets two parameters."""

    name = "fleet_size"

    def apply(self, value, draft, context):
        draft.add_file("fleet.xml", f"<fleet size='{value}'/>\n")
        draft.add_option("drt-vehicles", draft.file_path("fleet.xml"), self.name)
        draft.add_option("mode-parameter:toy.asc", -1.5, self.name)
        draft.add_option("cost-parameter:toyFare_1", 2, self.name)


class OptionWriter:
    """A toy applier: adds one runner option with a given name and value."""

    name = "fleet_size"

    def __init__(self, option: str, value: object):
        self.option, self.value = option, value

    def apply(self, value, draft, context):
        draft.add_option(self.option, self.value, self.name)


def with_applier(applier) -> ApplierRegistry:
    return ApplierRegistry([Setter("tax_rates", "toymodule.tax"), applier])


def test_draft_add_option_replaces_same_name_and_file_path_is_in_the_run_folder():
    from zrt.builder import RunFolderDraft
    d = RunFolderDraft(run_file(), "/home/u/zrt_runs/exp1/r1")
    d.add_option("drt-vehicles", "a.xml", "x")
    d.add_option("mode-parameter:toy.asc", 1.0, "x")
    d.add_option("drt-vehicles", "b.xml", "y")
    assert [(o.name, o.value, o.source) for o in d.options] == [
        ("mode-parameter:toy.asc", "1.0", "x"), ("drt-vehicles", "b.xml", "y")]
    assert d.file_path("sub/fleet.xml") == "/home/u/zrt_runs/exp1/r1/files/sub/fleet.xml"


def test_file_path_without_a_run_folder_is_an_error():
    from zrt.builder import RunFolderDraft
    with pytest.raises(ValueError, match="run folder"):
        RunFolderDraft(run_file()).file_path("fleet.xml")


def test_build_writes_the_runner_options(host):
    folder = builder(host, with_applier(FleetWriter())).build(run_file())
    assert folder.runner_options_file == f"{folder.root}/runner_options.yaml"
    options = load_runner_options(host.files[folder.runner_options_file])
    assert [(o.name, o.value, o.source) for o in options] == [
        ("drt-vehicles", f"{folder.root}/files/fleet.xml", "fleet_size"),
        ("mode-parameter:toy.asc", "-1.5", "fleet_size"),
        ("cost-parameter:toyFare_1", "2", "fleet_size")]
    assert host.files[f"{folder.root}/files/fleet.xml"] == "<fleet size='5'/>\n"


def test_build_writes_an_empty_list_without_runner_options(host):
    folder = builder(host).build(run_file())
    assert yaml.safe_load(host.files[folder.runner_options_file]) == []
    assert load_runner_options("") == []


@pytest.mark.parametrize("name", ["config:controller.lastIteration", "config-path", "mode-parameter:",
                                  "mode-parameter:a b", "cost-parameter:a;b", "drt-vehicles:x", "drt-vehicles\n"])
def test_runner_option_with_another_name_is_refused(host, name):
    with pytest.raises(BuildError, match="runner option.*fleet_size"):
        builder(host, with_applier(OptionWriter(name, "1"))).build(run_file())
    assert not any(f.startswith("/home/u/zrt_runs") for f in host.files)  # nothing was written


@pytest.mark.parametrize("value", ["a\nb", "a\rb"])
def test_runner_option_value_with_a_line_break_is_refused(host, value):
    with pytest.raises(BuildError, match="drt-vehicles.*fleet_size.*line break"):
        builder(host, with_applier(OptionWriter("drt-vehicles", value))).build(run_file())


@pytest.mark.parametrize("field, value", [("config", "../x.xml"), ("config", "a/../x.xml"), ("config", "a b.xml"),
                                          ("config", "x.xml\n#"), ("variant", "../../x"), ("variant", "v 1"),
                                          ("variant", "v\n1")])
def test_scenario_config_and_variant_are_validated(host, field, value):
    scenario = {"model_tag": "model-v2", "config": "toy_config.xml", field: value}
    with pytest.raises(BuildError, match=f"scenario.{field}"):
        builder(host).build(run_file(scenario=scenario))


@pytest.mark.parametrize("runs_root", ["/home/u/my runs", "/home/u/r\n#SBATCH --x", "/home/u/'r'", "/home/u/../r"])
def test_runs_root_is_validated(host, runs_root):
    with pytest.raises(BuildError, match="runs_root"):
        builder(host, runs_root=runs_root).build(run_file())


def test_override_value_with_a_line_break_is_refused(host):
    reg = ApplierRegistry([Setter("tax_rates", "toymodule.tax"), Setter("fleet_size", "toymodule.fleet")])
    run = run_file(municipality={"knobs": {"tax_rates": "a\nb"}})
    with pytest.raises(BuildError, match="line break"):
        builder(host, reg).build(run)


# -- variants ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("listing, named", [("netwrok.xml.gz\nreadme.md\n", "netwrok.xml.gz"), ("", "empty")])
def test_variant_that_changes_nothing_is_refused(host, listing, named):
    host.respond(r"ls -1 .*variants/v1", CommandResult(0, listing, ""))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "v1"})
    with pytest.raises(BuildError, match=f"variant 'v1' changes nothing.*{named}"):
        builder(host).build(run)


def test_variant_file_that_replaces_nothing_is_warned_about(host, caplog):
    host.respond(r"ls -1 .*variants/v1", CommandResult(0, "network.xml.gz\nother.txt\nReadMe.md\n", ""))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "v1"})
    with caplog.at_level(logging.WARNING, logger="zrt.builder.builder"):
        builder(host).build(run)
    [message] = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert "other.txt" in message and "ReadMe" not in message and "network.xml.gz" not in message


def test_variant_overrides_file_params(host):
    host.respond(r"ls -1 .*variants/v1", CommandResult(0, "network.xml.gz\nother.txt\n", ""))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "v1"})
    folder = builder(host).build(run)
    ov = overrides(host, folder)
    assert ov["toymodule.inputFile"] == (f"{CLONE}/variants/v1/network.xml.gz", "variant:v1")
    assert "toymodule.tableFile" not in ov


def test_variant_with_a_file_of_a_parameter_set_is_refused(host):
    host.respond(r"ls -1 .*variants/v1", CommandResult(0, "rates.csv\n", ""))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "v1"})
    with pytest.raises(BuildError) as err:
        builder(host).build(run)
    message = str(err.value)
    for part in ("toymodule", "toyset", "tableFile", "rates.csv", "parameter set"):
        assert part in message


def test_variant_missing(host):
    host.respond(r"ls -1", CommandResult(2, "", "No such file"))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "nope"})
    with pytest.raises(BuildError, match="variant 'nope'"):
        builder(host).build(run)


def test_knob_applier_wins_over_variant(host):
    host.respond(r"ls -1", CommandResult(0, "network.xml.gz\n", ""))
    run = run_file(scenario={"model_tag": "model-v2", "config": "toy_config.xml", "variant": "v1"})
    reg = registry(Setter("subsidy_rates", "x.y"))
    reg.register(Setter("tax_rates", "toymodule.inputFile"))
    folder = builder(host, reg).build(run)
    assert overrides(host, folder)["toymodule.inputFile"] == ("0.1", "tax_rates")
