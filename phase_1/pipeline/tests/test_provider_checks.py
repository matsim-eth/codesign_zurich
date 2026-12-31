"""Tests of the optional check of a provider, in the pre-flight and in `zrt validate` (illustrative values only)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

from zrt.cli import main
from zrt.data import KnobDomains, MetricDefinitions
from zrt.metrics import provider_problems

from fakes import FakeHost
from test_flow import DOMAINS, METRICS, PROVIDERS, make_flow, make_host, profile

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class Checked:
    """A toy provider with a check."""

    needed_outputs: list[str] = []

    def __init__(self, check):
        self.check = check


def _two_rates(name, definition, domains) -> list[str]:
    dimension = domains.get("tax_rates").dimension
    return [] if dimension == 2 else [f"form 'two_parts' needs 2 tax rates, the knob tax_rates has {dimension}"]


def _definitions(metrics: list[dict] | None = None, **flows) -> MetricDefinitions:
    return MetricDefinitions.model_validate({**METRICS, "metrics": metrics or METRICS["metrics"],
                                             "money_flows": {"vat_rate": 0.0, **flows}})


def _problems(definitions: MetricDefinitions, providers: dict, domains: dict = DOMAINS) -> list[str]:
    return provider_problems(definitions, KnobDomains.model_validate(domains), providers.__getitem__)


def test_preflight_stops_a_refused_number_of_rates_before_any_job(tmp_path, monkeypatch):
    monkeypatch.setitem(PROVIDERS, "toy:tax", Checked(_two_rates))
    metrics = {**METRICS, "money_flows": {**METRICS["money_flows"], "tax": {"provider": "toy:tax"}}}
    domains = {**DOMAINS, "knobs": [{**DOMAINS["knobs"][0], "dimension": 3}, *DOMAINS["knobs"][1:]]}
    host, submitted = make_host(tmp_path)
    run = profile(0.2, 0.3, 4.0, 5).model_dump()
    run["municipality"]["knobs"]["tax_rates"] = [0.2, 0.2, 0.2]
    flow = make_flow(tmp_path, host, {"profiles": [run]}, metrics=metrics, domains=domains)
    message = ("money flow 'tax' (provider 'toy:tax'): form 'two_parts' needs 2 tax rates, "
               "the knob tax_rates has 3")
    assert flow.preflight() == [message]
    with pytest.raises(ValueError) as info:
        flow.run()
    assert message in str(info.value)
    assert submitted == []


def test_check_is_called_once_for_each_metric_in_the_order_of_the_file():
    calls = []

    def check(name, definition, domains):
        calls.append((name, definition.quantity_params["mode"]))
        return ["unknown mode"] if definition.quantity_params["mode"] == "pt" else []

    assert _problems(_definitions(), {"toy:share": Checked(check)}) == [
        "metric 'pt_share' (provider 'toy:share'): unknown mode"]
    assert calls == [("car_share", "car"), ("pt_share", "pt")]


def test_metrics_come_first_then_the_money_flows_in_the_order_of_their_fields():
    definitions = _definitions(operating_cost={"provider": "toy:flow"}, tax={"provider": "toy:flow"})
    checked = Checked(lambda name, definition, domains: ["no"])
    assert [p.split(" (")[0] for p in _problems(definitions, {"toy:share": checked, "toy:flow": checked})] == [
        "metric 'car_share'", "metric 'pt_share'", "money flow 'tax'", "money flow 'operating_cost'"]


def test_no_check_no_problem_and_entries_without_a_provider_are_skipped():
    budget = {"name": "budget", "money_flow": "B", "sense": "maximise", "role": "diagnostic"}
    definitions = _definitions([*METRICS["metrics"], budget], tax=None, revenue={"provider": "toy:revenue"})
    loaded = []

    def load(path):
        loaded.append(path)
        return PROVIDERS[path]

    assert provider_problems(definitions, KnobDomains.model_validate(DOMAINS), load) == []
    assert loaded == ["toy:share", "toy:share", "toy:revenue"]
    without = MetricDefinitions.model_validate({**METRICS, "money_flows": None})
    assert _problems(without, PROVIDERS) == []


def test_a_check_that_raises_is_a_problem():
    def check(name, definition, domains):
        return [definition.params["fare"]]

    definitions = _definitions(revenue={"provider": "toy:flow"})
    assert _problems(definitions, {**PROVIDERS, "toy:flow": Checked(check)}) == [
        "money flow 'revenue' (provider 'toy:flow'): its check fails: KeyError: 'fare'"]


def test_a_provider_that_cannot_be_loaded_is_a_problem_and_the_other_entries_are_checked():
    definitions = _definitions(tax={"provider": "toy:absent"}, revenue={"provider": "toy:flow"})
    checked = Checked(lambda name, definition, domains: ["no"])
    assert _problems(definitions, {**PROVIDERS, "toy:flow": checked}) == [
        "money flow 'tax' (provider 'toy:absent'): the provider cannot be loaded: KeyError: 'toy:absent'",
        "money flow 'revenue' (provider 'toy:flow'): no"]


def test_preflight_lists_a_provider_that_cannot_be_loaded_with_the_other_problems(tmp_path):
    metrics = {**METRICS, "money_flows": {**METRICS["money_flows"], "tax": {"provider": "toy:absent"}}}
    host, submitted = make_host(tmp_path)
    flow = make_flow(tmp_path, host, {"profiles": [profile(0.2, 0.3, 4.0, 500).model_dump()]}, metrics=metrics)
    with pytest.raises(ValueError) as info:
        flow.run()
    assert "fleet_size" in str(info.value)
    assert "money flow 'tax' (provider 'toy:absent'): the provider cannot be loaded" in str(info.value)
    assert submitted == []


@pytest.mark.parametrize("result", [None, "wrong form", ["wrong form", 1]])
def test_a_check_must_return_a_list_of_messages(result):
    definitions = _definitions(revenue={"provider": "toy:flow"})
    checked = Checked(lambda name, definition, domains: result)
    assert _problems(definitions, {**PROVIDERS, "toy:flow": checked}) == [
        "money flow 'revenue' (provider 'toy:flow'): its check must return a list of messages, "
        "an empty list when nothing is wrong"]


def test_a_check_cannot_change_the_experiment():
    def check(name, definition, domains):
        definition.params["rates"].append(3)
        domains.get("tax_rates").dimension = 7
        domains.knobs.clear()
        return []

    definitions = _definitions(revenue={"provider": "toy:flow", "params": {"rates": [1, 2]}})
    domains = KnobDomains.model_validate(DOMAINS)
    provider_problems(definitions, domains, {**PROVIDERS, "toy:flow": Checked(check)}.__getitem__)
    assert definitions.money_flows.revenue.params == {"rates": [1, 2]}
    assert domains == KnobDomains.model_validate(DOMAINS)


MODULE = """
class Shares:
    needed_outputs = ["modestats.csv"]

    def check(self, name, definition, domains):
        return [] if definition.quantity_params.get("modes") == ["car"] else ["only the mode car is known"]
"""


@pytest.mark.parametrize("modes, module, problem", [
    (["car"], MODULE, None),
    (["tram"], MODULE, "only the mode car is known"),
    (["car"], "class Shares:\n    def check(self:\n", "the provider cannot be loaded: SyntaxError: "),
])
def test_validate_experiment_calls_the_checks(tmp_path, monkeypatch, capsys, modes, module, problem):
    (tmp_path / "checked_shares.py").write_text(module, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "checked_shares", raising=False)
    definitions = {**METRICS, "money_flows": None,
                   "metrics": [{**METRICS["metrics"][0], "provider": "checked_shares:Shares",
                                "quantity_params": {"modes": modes}}]}
    (tmp_path / "metric_definitions.yaml").write_text(yaml.safe_dump(definitions), encoding="utf-8")
    for name in ("experiment.yaml", "knob_domains.yaml"):
        (tmp_path / name).write_bytes((EXAMPLES / name).read_bytes())
    path = tmp_path / "experiment.yaml"
    code = main(["validate", "experiment", str(path)], host_factory=lambda name, s: FakeHost())
    out, err = capsys.readouterr()
    if problem is None:
        assert code == 0 and out.startswith("OK: ")
    else:
        assert code == 1 and out == ""
        assert err.startswith(f"error: metric 'car_share' (provider 'checked_shares:Shares'): {problem}")
        assert len(err.splitlines()) == 1
