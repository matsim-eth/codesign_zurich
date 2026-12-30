"""The search result records the versions that made it."""
from __future__ import annotations

import os
import platform
import re
from pathlib import Path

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
    in_container = ["container"] if os.environ.get("ZRT_IMAGE") is not None else []
    assert list(result.platform) == ["system", "machine", "processor", "numerical_settings"] + in_container
    again = from_yaml_text(to_yaml_text(result), SearchResult)
    assert again.versions == result.versions and again.platform == result.platform


def test_an_earlier_search_result_without_versions_is_still_read():
    text = "experiment: toy\nepsilon: 0.1\nobjective_names: [a]\nevaluations: []\npolicies: []\nfront: []\n"
    result = from_yaml_text(text, SearchResult)
    assert result.versions == {} and result.platform == {}


def test_the_lock_file_of_the_image_has_the_versions_of_constraints_txt():
    pipeline = Path(__file__).resolve().parents[1]
    locked = {}
    for line in (pipeline / "container" / "requirements.lock").read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"(\S+)==(\S+) --hash=sha256:[0-9a-f]{64}", line)
        assert match, line
        locked[match[1].lower().replace("_", "-")] = match[2].removesuffix("+cpu")
    constraints = (pipeline / "constraints.txt").read_text(encoding="utf-8").splitlines()
    wanted = dict(line.strip().split("==") for line in constraints if line.strip() and not line.startswith("#"))
    assert wanted
    for name, version in wanted.items():
        assert locked.get(name.lower().replace("_", "-")) == version, name
