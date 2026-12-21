from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from zrt.data import AggregatorSpec, MetricDefinition,MetricDefinitions, RunFile, RunSettings, ScenarioRef
from zrt.metrics import MetricExtractor, RunOutputs, evaluate_metric, load_object
from zrt.metrics.examples import ModeShares


def agg(name, **params):
    return {"name": name, "params": params}


def defn(**kw) -> MetricDefinition:
    base = dict(
        name="m", provider="toy:P", inner_aggregator=agg("mean"), outer_aggregator=agg("mean"),
        sense="minimise", role="diagnostic",
    )
    base.update(kw)
    return MetricDefinition(**base)


def table(values, **cols):
    return pd.DataFrame({"element": [f"e{i}" for i in range(len(values))], "value": values, **cols})


# ---- evaluate_metric ----

def test_plain_mean_and_sense():
    df = table([1.0, 2.0, 6.0])
    assert evaluate_metric(defn(), df, None, 1.0) == pytest.approx(3.0)
    assert evaluate_metric(defn(sense="maximise"), df, None, 1.0) == pytest.approx(-3.0)


def test_extensive_divides_by_sample_size():
    df = table([10.0, 20.0])
    assert evaluate_metric(defn(extensive=True), df, None, 0.1) == pytest.approx(150.0)
    assert evaluate_metric(defn(extensive=False), df, None, 0.1) == pytest.approx(15.0)


def test_filter_values_and_time_window():
    df = table([1.0, 2.0, 3.0, 4.0], mode=["car", "pt", "car", "car"], time=[0, 10, 20, 30])
    d = defn(filter={"values": {"mode": ["car"]}}, inner_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == 8.0
    d = defn(filter={"values": {"mode": ["car"]}, "time_window": {"start_s": 20, "end_s": 30}},
             inner_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == 3.0  # [20, 30) excludes t = 30


def test_empty_after_filter_is_nan():
    df = table([1.0], mode=["pt"])
    assert np.isnan(evaluate_metric(defn(filter={"values": {"mode": ["car"]}}), df, None, 1.0))


def test_partition_by_column_with_weights():
    df = table([1.0, 3.0, 10.0], g=["a", "a", "b"], w=[1.0, 3.0, 5.0])
    d = defn(partition_key="g", weights="w", inner_aggregator=agg("mean"), outer_aggregator=agg("max"))
    # part a: (1 + 9) / 4 = 2.5; part b: 10
    assert evaluate_metric(d, df, None, 1.0) == pytest.approx(10.0)
    d = defn(partition_key="g", weights="w", inner_aggregator=agg("mean"), outer_aggregator=agg("min"))
    assert evaluate_metric(d, df, None, 1.0) == pytest.approx(2.5)


def test_outer_weights_count_and_column():
    df = table([1.0, 1.0, 1.0, 5.0], g=["a", "a", "a", "b"], w=[1.0, 1.0, 1.0, 9.0])
    kw = dict(partition_key="g", inner_aggregator=agg("mean"), outer_aggregator=agg("mean"))
    assert evaluate_metric(defn(**kw), df, None, 1.0) == pytest.approx(3.0)                       # (1 + 5) / 2
    assert evaluate_metric(defn(outer_weights="count", **kw), df, None, 1.0) == pytest.approx(2.0)  # (3 + 5) / 4
    assert evaluate_metric(defn(outer_weights="w", **kw), df, None, 1.0) == pytest.approx(4.0)       # (3 * 1 + 9 * 5) / 12


def test_outer_weights_validation_and_missing_column():
    with pytest.raises(ValueError, match="partition_key"):
        defn(outer_weights="count")
    with pytest.raises(ValueError, match="empty"):
        defn(partition_key="g", outer_weights=" ")
    d = defn(partition_key="g", outer_weights="nope")
    with pytest.raises(ValueError, match="nope"):
        evaluate_metric(d, table([1.0], g=["a"]), None, 1.0)


def test_element_difference_warns_about_unmatched_elements(caplog):
    df = table([3.0, 4.0, 5.0])                        # e0, e1, e2
    ref = pd.DataFrame({"element": ["e1", "e2", "e9"], "value": [1.0, 1.0, 7.0]})
    with caplog.at_level("WARNING", logger="zrt.metrics.scheme"):
        v = evaluate_metric(defn(comparison="element_difference"), df, ref, 1.0)
    assert v == pytest.approx(3.5)                     # the differences 4 - 1 and 5 - 1
    assert "dropped 1 elements of the run and 1 of the reference" in caplog.text
    caplog.clear()
    with caplog.at_level("WARNING", logger="zrt.metrics.scheme"):
        evaluate_metric(defn(comparison="element_difference"), df.iloc[1:], ref.iloc[:2], 1.0)
    assert caplog.text == ""


def test_disjoint_time_bins():
    df = table([1.0, 2.0, 3.0], time=[0, 60, 120])
    d = defn(time_bins={"width_s": 100}, partition_key="time_bin",
             inner_aggregator=agg("sum"), outer_aggregator=agg("max"))
    assert evaluate_metric(d, df, None, 1.0) == 3.0  # bins: 3 and 3
    d = d.model_copy(update={"outer_aggregator": AggregatorSpec(name="sum")})
    assert evaluate_metric(d, df, None, 1.0) == 6.0


def test_sliding_windows_count_an_element_in_every_window():
    df = table([1.0, 2.0, 3.0], time=[0, 60, 120])
    kw = dict(time_bins={"width_s": 100, "step_s": 50}, partition_key="time_bin", inner_aggregator=agg("sum"))
    # windows [0,100): 1+2 = 3; [50,150): 2+3 = 5; [100,200): 3
    assert evaluate_metric(defn(outer_aggregator=agg("max"), **kw), df, None, 1.0) == 5.0
    assert evaluate_metric(defn(outer_aggregator=agg("sum"), **kw), df, None, 1.0) == 11.0
    # an element on the border of two windows belongs to the one that starts there
    df2 = table([7.0], time=[100])
    assert evaluate_metric(defn(outer_aggregator=agg("sum"), **kw), df2, None, 1.0) == 14.0  # [50,150), [100,200)


def test_comparisons():
    r = table([1.0, 2.0, 6.0, 9.0])
    r0 = table([2.0, 2.0, 6.0])  # no e3
    assert evaluate_metric(defn(comparison="difference"), r, r0, 1.0) == pytest.approx(4.5 - 10 / 3)
    assert evaluate_metric(defn(comparison="ratio"), r, r0, 1.0) == pytest.approx(4.5 / (10 / 3))
    # element difference: matched on "element" (inner join): -1, 0, 0 -> mean -1/3
    assert evaluate_metric(defn(comparison="element_difference"), r, r0, 1.0) == pytest.approx(-1 / 3)
    assert evaluate_metric(defn(comparison="element_difference", sense="maximise"), r, r0, 1.0) == pytest.approx(1 / 3)


def test_element_difference_keeps_attributes_of_r_and_filters():
    r = table([5.0, 7.0], mode=["car", "pt"])
    r0 = table([1.0, 1.0], mode=["pt", "car"])
    d = defn(comparison="element_difference", filter={"values": {"mode": ["car"]}})
    assert evaluate_metric(d, r, r0, 1.0) == 4.0


def test_comparison_needs_reference_and_columns_are_checked():
    with pytest.raises(ValueError, match="reference"):
        evaluate_metric(defn(comparison="difference"), table([1.0]), None, 1.0)
    with pytest.raises(ValueError, match="'m'.*weights|weights"):
        evaluate_metric(defn(weights="weights"), table([1.0]), None, 1.0)
    with pytest.raises(ValueError, match="time"):
        evaluate_metric(defn(time_bins={"width_s": 10}, partition_key="time_bin"), table([1.0]), None, 1.0)


def test_ratio_with_zero_reference_is_nan():
    assert np.isnan(evaluate_metric(defn(comparison="ratio"), table([1.0]), table([0.0]), 1.0))


# ---- load_object ----

def test_load_object():
    assert isinstance(load_object("zrt.metrics.examples:ModeShares"), ModeShares)
    assert load_object("zrt.metrics.scheme:evaluate_metric") is evaluate_metric
    with pytest.raises(ValueError):
        load_object("no_colon")


# ---- RunOutputs ----

def test_run_outputs(tmp_path):
    (tmp_path / "a.csv").write_text("x")
    o = RunOutputs(tmp_path, "r", 0.1)
    assert o.exists("a.csv") and not o.exists("b.csv")
    assert o.missing(["a.csv", "b.csv"]) == ["b.csv"]
    assert o.path("a.csv") == tmp_path / "a.csv"


# ---- MetricExtractor with toy providers ----

class ToyQuantity:
    needed_outputs = ["q.csv"]

    def elements(self, outputs, params):
        df = pd.read_csv(outputs.path("q.csv"))
        df["value"] = df["value"] * params.get("scale", 1.0)
        return df


class FlowProvider:
    needed_outputs = []

    def __init__(self, amounts):
        self.amounts = amounts

    def amount(self, outputs, run, form, params):
        return self.amounts[params["flow"]]


def make_run(ref=True):
    return RunFile(
        run_id="r1", experiment="x", scenario=ScenarioRef(model_tag="t"),
        settings=RunSettings(sample_size=0.5, iterations=1, seed=0, code_version="abcdef1"),
        is_reference=False, reference_run="ref" if ref else None,
    )


def make_outputs(tmp_path, name, values, sample_size=0.5):
    root = tmp_path / name
    root.mkdir()
    if values is not None:
        pd.DataFrame({"element": [f"e{i}" for i in range(len(values))], "value": values}).to_csv(
            root / "q.csv", index=False)
    return RunOutputs(root, name, sample_size)


def definitions(money=None):
    return MetricDefinitions(
        experiment="x", version="v1", money_flows=money,
        metrics=[
            defn(name="avg", provider="toy:Q", quantity_params={"scale": 2.0}, role="objective", unit="u"),
            defn(name="gap", provider="toy:Q", comparison="difference", role="constraint", bound=1.5,
                 sense="maximise"),
        ],
    )


def test_extractor_values_and_cache(tmp_path):
    calls = []

    def loader(path):
        calls.append(path)
        return ToyQuantity()

    r = make_outputs(tmp_path, "r", [1.0, 3.0])
    r0 = make_outputs(tmp_path, "r0", [1.0, 1.0])
    rec = MetricExtractor(definitions(), loader).extract(make_run(), r, r0)
    assert calls == ["toy:Q"]
    assert rec.values["avg"].value == pytest.approx(4.0)
    assert rec.values["avg"].unit == "u" and rec.values["avg"].role == "objective"
    # gap: scale 1 (default params): mean 2 - mean 1 = 1, maximise -> -1
    assert rec.values["gap"].value == pytest.approx(-1.0)
    assert rec.values["gap"].bound == 1.5
    assert rec.reference_run == "ref" and rec.definitions_version == "v1" and rec.run_id == "r1"
    assert rec.money_flows is None and rec.missing == {}
    assert rec.vector(["gap", "avg"]) == [pytest.approx(-1.0), pytest.approx(4.0)]


def test_extractor_missing_outputs(tmp_path):
    r = make_outputs(tmp_path, "r", [1.0, 3.0])
    r0 = make_outputs(tmp_path, "r0", None)  # reference lacks q.csv
    rec = MetricExtractor(definitions(), lambda p: ToyQuantity()).extract(make_run(), r, r0)
    assert rec.values["avg"].value == pytest.approx(4.0)  # no comparison: reference not needed
    assert rec.values["gap"].value is None
    assert rec.missing == {"gap": ["q.csv (reference)"]}
    rec = MetricExtractor(definitions(), lambda p: ToyQuantity()).extract(make_run(), r, None)
    assert rec.missing == {"gap": ["reference run"]}
    empty = make_outputs(tmp_path, "r2", None)
    rec = MetricExtractor(definitions(), lambda p: ToyQuantity()).extract(make_run(), empty, r)
    assert rec.missing["avg"] == ["q.csv"] and rec.values["avg"].value is None


def test_extractor_sample_size_mismatch_of_reference(tmp_path):
    r = make_outputs(tmp_path, "r", [1.0, 3.0], sample_size=0.5)
    r0 = make_outputs(tmp_path, "r0", [1.0, 1.0], sample_size=0.25)
    rec = MetricExtractor(definitions(), lambda p: ToyQuantity()).extract(make_run(), r, r0)
    assert rec.values["avg"].value == pytest.approx(4.0)       # no comparison: unaffected
    assert rec.values["gap"].value is None
    assert rec.missing == {"gap": ["sample size of the reference run differs"]}


def test_extractor_money_flows(tmp_path):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    amounts = {"T": 10.0, "S": 4.0, "I": 2.0, "R": 110.0, "C": 50.0}
    prov = FlowProvider(amounts)

    def mf(flow):
        return MoneyFlowDefinition(provider=f"toy:{flow}", params={"flow": flow})

    money = MoneyFlowsDefinition(vat_rate=0.1, tax=mf("T"), subsidy=mf("S"), incentives=mf("I"),
                                 revenue=mf("R"), operating_cost=mf("C"))

    def loader(path):
        return ToyQuantity() if path == "toy:Q" else prov

    r = make_outputs(tmp_path, "r", [1.0])
    r0 = make_outputs(tmp_path, "r0", [1.0])
    rec = MetricExtractor(definitions(money), loader).extract(make_run(), r, r0)
    f = rec.money_flows
    assert (f.T, f.S, f.I, f.C) == pytest.approx((20.0, 8.0, 4.0, 100.0))
    assert f.R == pytest.approx(200.0)  # 110 / 1.1 / 0.5
    assert f.Pi == pytest.approx(f.R - f.C - f.T + f.S) == pytest.approx(88.0)
    assert f.B == pytest.approx(f.T - f.S - f.I) == pytest.approx(8.0)


def test_extractor_money_flow_without_definition_counts_zero(tmp_path):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    prov = FlowProvider({"T": 3.0})
    money = MoneyFlowsDefinition(
        vat_rate=0.0, tax=MoneyFlowDefinition(provider="toy:T", params={"flow": "T"}))
    r = make_outputs(tmp_path, "r", [1.0])
    ext = MetricExtractor(definitions(money), lambda p: ToyQuantity() if p == "toy:Q" else prov)
    f = ext.extract(make_run(), r, r).money_flows
    assert (f.T, f.S, f.I, f.R, f.C) == (6.0, 0.0, 0.0, 0.0, 0.0)
    assert f.Pi == -6.0 and f.B == 6.0


def test_extractor_money_flow_missing_outputs(tmp_path):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    class Needy(FlowProvider):
        needed_outputs = ["trips.csv"]

    money = MoneyFlowsDefinition(
        vat_rate=0.0, revenue=MoneyFlowDefinition(provider="toy:R", params={"flow": "R"}))
    r = make_outputs(tmp_path, "r", [1.0])
    ext = MetricExtractor(definitions(money), lambda p: ToyQuantity() if p == "toy:Q" else Needy({"R": 1.0}))
    rec = ext.extract(make_run(), r, r)
    assert rec.money_flows is None and rec.missing["money_flows"] == ["trips.csv"]


# ---- ModeShares ----

def test_mode_shares(tmp_path):
    (tmp_path / "modestats.csv").write_text(
        "iteration;car;pt;walk\n0;0.5;0.3;0.2\n1;0.4;0.4;0.2\n", encoding="utf-8")
    o = RunOutputs(tmp_path, "r", 1.0)
    df = ModeShares().elements(o, {})
    assert list(df["element"]) == ["car", "pt", "walk"]
    assert list(df["value"]) == pytest.approx([0.4, 0.4, 0.2])
    assert ModeShares.needed_outputs == ["modestats.csv"]
    d = defn(filter={"values": {"mode": ["pt", "walk"]}}, inner_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == pytest.approx(0.6)
