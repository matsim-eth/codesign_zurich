"""The search result records the versions that made it."""
from __future__ import annotations

import platform

import pytest

from zrt.data import KnobDomain, KnobDomains, SearchResult, SearchSettings, from_yaml_text, to_yaml_text


def test_a_search_result_has_the_versions_and_the_platform():
    torch = pytest.importorskip("torch")
    botorch = pytest.importorskip("botorch")
    from zrt.search.driver import SearchDriver

    domains = KnobDomains(experiment="toy", knobs=[
        KnobDomain(knob="tax_rates", type="real", lower=0.0, upper=1.0),
        KnobDomain(knob="fleet_size", type="integer", lower=0, upper=10)])
    settings = SearchSettings(epsilon=0.1, budget_runs=1)
    result = SearchDriver(domains, settings, lambda profiles: [], ["a"], [], "toy").run()
    assert list(result.versions) == ["python", "zrt", "commit", "torch", "botorch", "gpytorch", "linear_operator",
                                     "numpy", "scipy", "pandas"]
    assert result.versions["python"] == platform.python_version()
    assert result.versions["torch"] == str(torch.__version__) and result.versions["botorch"] == botorch.__version__
    assert len(result.versions["zrt"]) == 12 and "missing" not in result.versions.values()
    assert list(result.platform) == ["system", "machine", "processor", "numerical_settings"]
    again = from_yaml_text(to_yaml_text(result), SearchResult)
    assert again.versions == result.versions and again.platform == result.platform


def test_an_earlier_search_result_without_versions_is_still_read():
    text = "experiment: toy\nepsilon: 0.1\nobjective_names: [a]\nevaluations: []\npolicies: []\nfront: []\n"
    result = from_yaml_text(text, SearchResult)
    assert result.versions == {} and result.platform == {}
