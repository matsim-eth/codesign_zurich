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


@pytest.mark.parametrize("m_0", [0.0, -2.0])
def test_ratio_needs_a_positive_reference(m_0):
    with pytest.raises(ValueError, match=rf"metric 'm': the ratio to the reference needs m\(r_0\) > 0, "
                                         rf"but m\(r_0\) = {m_0}"):
        evaluate_metric(defn(comparison="ratio"), table([1.0]), table([m_0]), 1.0)


def test_element_difference_refuses_repeated_ids():
    r = pd.DataFrame({"element": ["a", "a"], "value": [10.0, 20.0]})
    r0 = pd.DataFrame({"element": ["a", "a"], "value": [4.0, 5.0]})
    d = defn(comparison="element_difference", inner_aggregator=agg("sum"))
    with pytest.raises(ValueError, match="metric 'm'.*1 repeated element ids in the run and 1 in the reference"):
        evaluate_metric(d, r, r0, 1.0)
    with pytest.raises(ValueError, match="0 repeated element ids in the run and 1 in the reference"):
        evaluate_metric(d, r.iloc[:1], r0, 1.0)


def test_filtered_sum_of_no_element_is_zero():
    d = defn(filter={"values": {"mode": ["robotaxi"]}}, inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    df = table([1.0, 2.0], mode=["car", "pt"])
    assert evaluate_metric(d, df, None, 1.0) == 0.0
    assert evaluate_metric(d, df.iloc[0:0], None, 1.0) == 0.0
    assert evaluate_metric(d.model_copy(update={"comparison": "difference"}), df, df, 1.0) == 0.0


def test_parts_of_no_element():
    df = table([1.0], mode=["car"], g=["a"], time=[0.0]).iloc[0:0]
    for kw in (dict(partition_key="g"), dict(partition_key="time_bin", time_bins={"width_s": 3600})):
        assert np.isnan(evaluate_metric(defn(outer_aggregator=agg("mean"), **kw), df, None, 1.0))
        assert evaluate_metric(defn(outer_aggregator=agg("sum"), **kw), df, None, 1.0) == 0.0
        d = defn(outer_aggregator=agg("sum"), outer_weights="count", **kw)
        assert evaluate_metric(d, df, None, 1.0) == 0.0
    # with no partition key the whole set is one part: its mean is missing, whatever the outer aggregator
    for outer in (agg("sum"), agg("share_above", theta=0.0)):
        assert np.isnan(evaluate_metric(defn(outer_aggregator=outer), df, None, 1.0))


def test_unused_category_is_not_a_part():
    df = table([1.0, 3.0], g=pd.Categorical(["a", "a"], categories=["a", "b"]))
    d = defn(partition_key="g", inner_aggregator=agg("sum"), outer_aggregator=agg("mean"))
    assert evaluate_metric(d, df, None, 1.0) == 4.0


def test_missing_partition_key_forms_one_more_part(caplog):
    df = table([1.0, 2.0, 60.0, 40.0], g=["a", "b", None, float("nan")])
    d = defn(partition_key="g", inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    with caplog.at_level("WARNING", logger="zrt.metrics.scheme"):
        assert evaluate_metric(d, df, None, 1.0) == 103.0
    assert "metric m: 2 elements have no value of the partition key 'g'" in caplog.text
    # None and NaN fall in the same part: the parts are 1, 2 and 100
    assert evaluate_metric(d.model_copy(update={"outer_aggregator": AggregatorSpec(name="max")}),
                           df, None, 1.0) == 100.0
    d = defn(partition_key="g", filter={"values": {"g": ["a", "b"]}}, inner_aggregator=agg("sum"),
             outer_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == 3.0


def test_time_bins_need_the_time_bin_partition_key():
    for key in (None, "mode"):
        with pytest.raises(ValueError, match="metric 'm': time_bins needs partition_key 'time_bin'"):
            defn(time_bins={"width_s": 3600}, partition_key=key)


@pytest.mark.parametrize("inner", [
    agg("mean"), agg("share_above", theta=0.0), agg("quantile", zeta=0.5),
    agg("power_mean", rho=2.0), agg("kolm_pollak", alpha=1.0),
])
def test_part_of_zero_weight_is_left_out(inner, caplog):
    # delays per hour, weighted by the vehicles of one category; the second hour has none of them
    df = table([2.0, 4.0, 9.0, 9.0], time=[0, 60, 3600, 3660], n=[1.0, 1.0, 0.0, 0.0])
    d = defn(time_bins={"width_s": 3600}, partition_key="time_bin", weights="n", inner_aggregator=inner)
    with caplog.at_level("INFO", logger="zrt.metrics.scheme"):
        v = evaluate_metric(d, df, None, 1.0)
    assert v == pytest.approx(evaluate_metric(d, df.iloc[:2], None, 1.0))
    assert np.isfinite(v)
    assert "metric m: 1 parts of zero total weight left out" in caplog.text


def test_part_of_zero_weight_leaves_out_its_outer_weight():
    df = table([1.0, 5.0, 100.0], g=["a", "b", "c"], w=[1.0, 1.0, 0.0], n=[1.0, 3.0, 50.0])
    d = defn(partition_key="g", weights="w", outer_weights="n")
    assert evaluate_metric(d, df, None, 1.0) == pytest.approx(4.0)  # (1 * 1 + 5 * 3) / 4
    d = defn(partition_key="g", weights="w", outer_weights="count", outer_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == 6.0


@pytest.mark.parametrize("outer", ["mean", "sum"])
def test_all_parts_of_zero_weight_is_nan(outer):
    df = table([2.0, 4.0], g=["a", "b"], w=[0.0, 0.0])
    kw = dict(weights="w", outer_aggregator=agg(outer))
    assert np.isnan(evaluate_metric(defn(partition_key="g", **kw), df, None, 1.0))
    assert np.isnan(evaluate_metric(defn(**kw), df, None, 1.0))


def test_part_of_zero_weight_with_a_nan_value_is_nan():
    df = table([2.0, float("nan")], g=["a", "b"], w=[1.0, 0.0])
    assert np.isnan(evaluate_metric(defn(partition_key="g", weights="w"), df, None, 1.0))


def test_zero_weight_part_is_kept_by_an_aggregator_without_weights():
    df = table([2.0, 4.0], g=["a", "b"], w=[1.0, 0.0])
    d = defn(partition_key="g", weights="w", inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    assert evaluate_metric(d, df, None, 1.0) == 6.0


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


class Broken(ToyQuantity):
    def elements(self, outputs, params):
        raise KeyError("x" * 1000)


def test_extractor_one_failing_metric_keeps_the_others(tmp_path, caplog):
    defs = MetricDefinitions(
        experiment="x", version="v1",
        metrics=[
            defn(name="broken", provider="toy:B"),
            defn(name="geo", provider="toy:Q", inner_aggregator=agg("power_mean", rho=0.0)),
            defn(name="avg", provider="toy:Q", role="objective"),
        ],
    )
    r = make_outputs(tmp_path, "r", [-1.0, 3.0])
    ext = MetricExtractor(defs, lambda p: Broken() if p == "toy:B" else ToyQuantity())
    with caplog.at_level("WARNING", logger="zrt.metrics.extractor"):
        rec = ext.extract(make_run(), r, r)
    assert rec.values["avg"].value == pytest.approx(1.0)
    assert rec.values["broken"].value is None and rec.values["geo"].value is None
    assert rec.missing["geo"] == ["ValueError: power_mean needs positive values"]
    assert rec.missing["broken"][0].startswith("KeyError: 'xxx") and len(rec.missing["broken"][0]) <= 300
    assert "metric broken" in caplog.text and "metric geo" in caplog.text


@pytest.mark.parametrize("bad", [float("nan"), float("inf")])
def test_extractor_value_that_is_not_finite(tmp_path, caplog, bad):
    r = make_outputs(tmp_path, "r", [1.0, bad])
    with caplog.at_level("WARNING", logger="zrt.metrics.extractor"):
        rec = MetricExtractor(definitions(), lambda p: ToyQuantity()).extract(make_run(), r, r)
    assert rec.values["avg"].value is None
    assert rec.missing["avg"] == ["not a finite value"]
    assert "metric avg" in caplog.text


@pytest.mark.parametrize("m_0, value", [(0.0, None), (-2.0, None), (4.0, 0.5)])
def test_extractor_ratio_to_the_reference(tmp_path, m_0, value):
    defs = MetricDefinitions(experiment="x", version="v1",
                             metrics=[defn(name="rel", provider="toy:Q", comparison="ratio", role="objective")])
    r = make_outputs(tmp_path, "r", [2.0])
    r0 = make_outputs(tmp_path, "r0", [m_0])
    rec = MetricExtractor(defs, lambda p: ToyQuantity()).extract(make_run(), r, r0)
    assert rec.values["rel"].value == value
    if value is None:
        assert rec.missing == {"rel": [f"ValueError: metric 'rel': the ratio to the reference needs m(r_0) > 0, "
                                       f"but m(r_0) = {m_0}"]}
    else:
        assert rec.missing == {}


@pytest.mark.parametrize("kw, fee", [({}, 1000.0), ({"extensive": True}, 1000.0), ({"extensive": False}, 100.0)])
def test_extractor_money_flow_that_is_a_lump_sum(tmp_path, kw, fee):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    money = MoneyFlowsDefinition(
        vat_rate=0.0, tax=MoneyFlowDefinition(provider="toy:T", params={"flow": "T"}, **kw),
        revenue=MoneyFlowDefinition(provider="toy:T", params={"flow": "R"}))
    r = make_outputs(tmp_path, "r", [1.0], sample_size=0.1)
    prov = FlowProvider({"T": 100.0, "R": 30.0})
    ext = MetricExtractor(definitions(money), lambda p: ToyQuantity() if p == "toy:Q" else prov)
    f = ext.extract(make_run(), r, r).money_flows
    assert (f.T, f.R) == pytest.approx((fee, 300.0))


class Raising(FlowProvider):
    def amount(self, outputs, run, form, params):
        raise ValueError("no fares")


@pytest.mark.parametrize("provider, reason", [
    (FlowProvider({"R": float("nan")}), "revenue: not a finite number"),
    (FlowProvider({"R": float("-inf")}), "revenue: not a finite number"),
    (Raising({}), "revenue: ValueError: no fares"),
])
def test_extractor_money_flow_that_fails(tmp_path, caplog, provider, reason):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    money = MoneyFlowsDefinition(
        vat_rate=0.0, revenue=MoneyFlowDefinition(provider="toy:R", params={"flow": "R"}))
    r = make_outputs(tmp_path, "r", [1.0])
    ext = MetricExtractor(definitions(money), lambda p: ToyQuantity() if p == "toy:Q" else provider)
    with caplog.at_level("WARNING", logger="zrt.metrics.extractor"):
        rec = ext.extract(make_run(), r, r)
    assert rec.money_flows is None and rec.missing["money_flows"] == [reason]
    assert rec.values["avg"].value == 2.0
    assert "money flows" in caplog.text and reason in caplog.text


def test_extractor_money_flows_that_overflow(tmp_path):
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    money = MoneyFlowsDefinition(
        vat_rate=0.0, revenue=MoneyFlowDefinition(provider="toy:R", params={"flow": "R"}))
    r = make_outputs(tmp_path, "r", [1.0])  # sample size 0.5: the division gives inf
    ext = MetricExtractor(definitions(money),
                          lambda p: ToyQuantity() if p == "toy:Q" else FlowProvider({"R": 1.5e308}))
    rec = ext.extract(make_run(), r, r)
    assert rec.money_flows is None and rec.missing["money_flows"] == ["revenue: not a finite number"]


@pytest.mark.parametrize("name", ["T", "S", "I", "R", "C", "Pi", "B"])
def test_money_flows_must_be_finite(name):
    from zrt.data import MoneyFlows

    flows = dict(T=0.0, S=0.0, I=0.0, R=0.0, C=0.0, Pi=0.0, B=0.0)
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError, match=f"money flow {name} is not a finite number"):
            MoneyFlows(**{**flows, name: bad})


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
