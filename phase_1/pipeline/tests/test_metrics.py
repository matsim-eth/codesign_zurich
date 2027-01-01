from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from zrt.data import (AggregatorSpec, MetricDefinition, MetricDefinitions, RunFile, RunSettings, ScenarioRef,
                      Strategy)
from zrt.metrics import MetricExtractor, RunOutputs, evaluate_metric, load_object
from zrt.metrics.examples import ModeShares
from zrt.metrics.scheme import _windows, evaluate_parts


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


def test_the_order_of_the_elements_changes_no_digit():
    rng = np.random.default_rng(1)
    df = pd.DataFrame({"element": np.arange(3000), "value": rng.lognormal(size=3000), "w": rng.random(3000),
                       "zone": rng.integers(0, 7, 3000)})
    d = defn(partition_key="zone", weights="w", outer_weights="w", inner_aggregator={"name": "mean"},
             outer_aggregator={"name": "mean"}, extensive=True)
    shuffled = [df.sample(frac=1, random_state=i) for i in range(10)]
    assert {evaluate_metric(d, s, None, 0.1) for s in shuffled} == {evaluate_metric(d, df, None, 0.1)}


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


def binned(start, end, width, step=None, **kw) -> MetricDefinition:
    """A metric with the time bins of the window [start, end)."""
    bins = {"width_s": width, "step_s": step}
    window = {"start_s": start, "end_s": end}
    return defn(time_bins=bins, partition_key="time_bin", filter={"time_window": window}, **kw)


def test_disjoint_time_bins():
    df = table([1.0, 2.0, 3.0], time=[0, 60, 120])
    d = binned(0, 200, 100, inner_aggregator=agg("sum"), outer_aggregator=agg("max"))
    assert evaluate_metric(d, df, None, 1.0) == 3.0  # bins: 3 and 3
    d = d.model_copy(update={"outer_aggregator": AggregatorSpec(name="sum")})
    assert evaluate_metric(d, df, None, 1.0) == 6.0


def test_sliding_windows_count_an_element_in_every_window():
    df = table([1.0, 2.0, 3.0], time=[0, 60, 120])
    kw = dict(start=0, end=200, width=100, step=50, inner_aggregator=agg("sum"))
    # windows [0,100): 1+2 = 3; [50,150): 2+3 = 5; [100,200): 3
    assert evaluate_metric(binned(outer_aggregator=agg("max"), **kw), df, None, 1.0) == 5.0
    assert evaluate_metric(binned(outer_aggregator=agg("sum"), **kw), df, None, 1.0) == 11.0
    # an element on the border of two windows belongs to the one that starts there
    df2 = table([7.0], time=[100])
    assert evaluate_metric(binned(outer_aggregator=agg("sum"), **kw), df2, None, 1.0) == 14.0  # [50,150), [100,200)


HOUR = 3600


def test_one_more_vehicle_in_an_empty_hour_does_not_improve_the_mean_delay():
    d = binned(0, 3 * HOUR, HOUR, inner_aggregator=agg("sum"), outer_aggregator=agg("mean"))
    empty_hour = table([60.0, 30.0], time=[0, HOUR])
    with_delay = table([60.0, 30.0, 6.0], time=[0, HOUR, 2 * HOUR])
    assert evaluate_metric(d, empty_hour, None, 1.0) == pytest.approx(30.0)
    assert evaluate_metric(d, with_delay, None, 1.0) == pytest.approx(32.0)


def test_sliding_hours_with_a_quarter_step():
    d = binned(7 * HOUR, 9 * HOUR, HOUR, step=900, inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    # 5 windows: they start at 7:00, 7:15, ..., 8:00
    df = table([1.0], time=[8 * HOUR])  # in the windows of 7:15, 7:30, 7:45, 8:00
    assert evaluate_metric(d, df, None, 1.0) == 4.0
    mean = d.model_copy(update={"outer_aggregator": AggregatorSpec(name="mean")})
    assert evaluate_metric(mean, df, None, 1.0) == pytest.approx(4 / 5)
    # times outside [7:00, 9:00) are in no window
    df = table([1.0, 1.0], time=[7 * HOUR - 1, 9 * HOUR])
    assert evaluate_metric(d, df, None, 1.0) == 0.0


def test_maximum_over_the_windows():
    d = binned(0, 2 * HOUR, HOUR, step=1800, inner_aggregator=agg("sum"), outer_aggregator=agg("max"))
    # windows [0, 1 h), [0.5 h, 1.5 h), [1 h, 2 h): 1, 2 + 3 = 5, 3
    df = table([1.0, 2.0, 3.0], time=[0, 1800, HOUR])
    assert evaluate_metric(d, df, None, 1.0) == 5.0
    means = d.model_copy(update={"inner_aggregator": AggregatorSpec(name="mean")})
    assert evaluate_metric(means, table([4.0], time=[0]), None, 1.0) == 4.0  # empty windows have no mean


def test_outer_mean_with_weights_over_the_windows():
    df = table([2.0, 4.0, 10.0], time=[0, 60, HOUR], n=[1.0, 1.0, 6.0])
    kw = dict(start=0, end=3 * HOUR, width=HOUR, inner_aggregator=agg("mean"), outer_aggregator=agg("mean"))
    # hour means 3 and 10, the empty third hour has no mean
    assert evaluate_metric(binned(**kw), df, None, 1.0) == pytest.approx(6.5)
    assert evaluate_metric(binned(outer_weights="count", **kw), df, None, 1.0) == pytest.approx(16 / 3)
    assert evaluate_metric(binned(outer_weights="n", **kw), df, None, 1.0) == pytest.approx((2 * 3 + 6 * 10) / 8)
    # with sums, the empty hour counts 0 with its outer weight 0
    kw["inner_aggregator"] = agg("sum")
    assert evaluate_metric(binned(**kw), df, None, 1.0) == pytest.approx((6 + 10 + 0) / 3)
    assert evaluate_metric(binned(outer_weights="count", **kw), df, None, 1.0) == pytest.approx(22 / 3)


def test_time_bins_of_no_element():
    df = table([1.0], time=[0.0]).iloc[0:0]
    kw = dict(start=0, end=3 * HOUR, width=HOUR, outer_aggregator=agg("mean"))
    assert evaluate_metric(binned(inner_aggregator=agg("sum"), **kw), df, None, 1.0) == 0.0
    assert np.isnan(evaluate_metric(binned(inner_aggregator=agg("mean"), **kw), df, None, 1.0))


def test_a_run_and_its_reference_run_have_the_same_windows():
    d = binned(0, 3 * HOUR, HOUR, inner_aggregator=agg("sum"), comparison="difference")
    run = table([9.0], time=[0])
    ref = table([3.0, 3.0, 3.0], time=[0, HOUR, 2 * HOUR])
    assert evaluate_metric(d, run, ref, 1.0) == pytest.approx(3.0 - 3.0)


@pytest.mark.parametrize("width", [0.1, 0.7, 900.0])
def test_disjoint_time_bins_hold_every_time_of_the_window_once(width):
    edges = np.arange(61) * width
    times = np.concatenate([edges, np.nextafter(edges, -np.inf), np.nextafter(edges, np.inf)])
    times = times[(times >= 0) & (times < 60 * width)]
    d = binned(0, 60 * width, width, width, inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    parts = _windows(d, table(np.ones(len(times)), time=times))
    assert sorted(e for _, p in parts for e in p["element"]) == sorted(f"e{i}" for i in range(len(times)))


@pytest.mark.parametrize("width", range(1, 25))
def test_every_window_holds_the_bins_of_its_width(width):
    for step in range(1, width + 1):                    # in quarters of an hour, like the width
        last = (96 - width) // step
        end = last * step + width
        quarters = table(np.ones(end), time=900.0 * np.arange(end))
        d = binned(0, 900 * end, 900 * width, 900 * step, inner_aggregator=agg("sum"), outer_aggregator=agg("max"))
        assert [len(p) for _, p in _windows(d, quarters)] == [width] * (last + 1)
        assert evaluate_metric(d, quarters, None, 1.0) == width


@pytest.mark.parametrize("key, aggregator", [("weights", "inner_aggregator"), ("outer_weights", "outer_aggregator")])
@pytest.mark.parametrize("name", ["sum", "max", "min"])
def test_weights_that_the_aggregator_ignores_are_refused(key, aggregator, name):
    with pytest.raises(ValueError, match=rf"metric 'm': {key} 'w' has no effect with {aggregator} '{name}'.*"
                                         rf"leave {key} out.*filter"):
        defn(partition_key="g", **{key: "w", aggregator: agg(name)})


@pytest.mark.parametrize("run, ref", [(["a", "b"], ["c"]), (["a"], []), ([], ["c"])])
def test_element_difference_without_a_match_is_an_error(run, ref):
    frames = [pd.DataFrame({"element": pd.Series(e, dtype=object), "value": [1.0] * len(e)}) for e in (run, ref)]
    d = defn(comparison="element_difference", inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    with pytest.raises(ValueError, match=rf"metric 'm': element_difference found no element of the run \({len(run)} "
                                         rf"elements\) in the reference run \({len(ref)} elements\)"):
        evaluate_metric(d, frames[0], frames[1], 1.0)


def test_element_difference_of_two_runs_without_elements():
    d = defn(comparison="element_difference", inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    empty = table([1.0]).iloc[0:0]
    assert evaluate_metric(d, empty, empty, 1.0) == 0.0


def test_time_bins_need_a_time_window():
    with pytest.raises(ValueError, match="metric 'm': time_bins needs filter.time_window; add"):
        defn(time_bins={"width_s": HOUR}, partition_key="time_bin")


@pytest.mark.parametrize("start, end, width, step", [
    (0, 5400, HOUR, None),      # the last bin does not end at b
    (0, 1800, HOUR, None),      # shorter than one bin
    (0, HOUR + 100, HOUR, 900),
])
def test_time_window_that_does_not_end_with_a_bin_is_refused(start, end, width, step):
    with pytest.raises(ValueError, match="metric 'm': the time window .* set end_s to start_s \\+ width_s"):
        binned(start, end, width, step)


def test_time_window_of_exactly_one_bin():
    assert evaluate_metric(binned(10, 110, 100), table([5.0], time=[10]), None, 1.0) == 5.0
    binned(0, 0.3, 0.1)  # the division is whole up to rounding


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
        evaluate_metric(binned(0, 10, 10), table([1.0]), None, 1.0)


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
    # every part is empty and has no mean: the metric is missing, whatever the outer aggregator
    for outer in (agg("mean"), agg("sum")):
        assert np.isnan(evaluate_metric(defn(partition_key="g", outer_aggregator=outer), df, None, 1.0))
    sums = defn(partition_key="g", inner_aggregator=agg("sum"), outer_aggregator=agg("sum"))
    assert evaluate_metric(sums, df, None, 1.0) == 0.0
    d = defn(partition_key="g", outer_aggregator=agg("mean"), outer_weights="count")
    assert np.isnan(evaluate_metric(d, df, None, 1.0))
    # time bins exist without elements: their means are missing, so their sum is missing too
    for kw in (dict(outer_aggregator=agg("sum")), dict(outer_aggregator=agg("mean"), outer_weights="count")):
        d = binned(0, 3600, 3600, **kw)
        assert np.isnan(evaluate_metric(d, df, None, 1.0))
    # with no partition key the whole set is one part: its mean is missing, whatever the outer aggregator
    for outer in (agg("sum"), agg("share_above", theta=0.0)):
        assert np.isnan(evaluate_metric(defn(outer_aggregator=outer), df, None, 1.0))


def test_an_empty_part_is_left_out_unless_the_inner_aggregator_is_the_sum():
    df = table([10.0, 10.0], g=["a", "a"])                     # nothing happens in part b
    with_zero = table([10.0, 10.0, 0.0], g=["a", "a", "b"])    # the same, with an element of value 0 for b
    sums = defn(partition_key="g", inner_aggregator=agg("sum"), outer_aggregator=agg("mean"))
    assert evaluate_metric(sums, with_zero, None, 1.0) == 10.0       # (20 + 0) / 2: the provider returns the 0
    assert evaluate_metric(defn(partition_key="g"), df, None, 1.0) == 10.0       # no mean in b: b is left out
    assert evaluate_metric(defn(partition_key="g"), with_zero, None, 1.0) == 5.0  # so a 0 for b would be wrong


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
    d = binned(0, 7200, 3600, weights="n", inner_aggregator=inner)
    with caplog.at_level("INFO", logger="zrt.metrics.scheme"):
        v = evaluate_metric(d, df, None, 1.0)
    assert v == pytest.approx(evaluate_metric(d, df.iloc[:2], None, 1.0))
    assert np.isfinite(v)
    assert "metric m: 1 parts of zero total weight left out" in caplog.text


def test_part_of_zero_weight_leaves_out_its_outer_weight():
    df = table([1.0, 5.0, 100.0], g=["a", "b", "c"], w=[1.0, 1.0, 0.0], n=[1.0, 3.0, 50.0])
    d = defn(partition_key="g", weights="w", outer_weights="n")
    assert evaluate_metric(d, df, None, 1.0) == pytest.approx(4.0)  # (1 * 1 + 5 * 3) / 4
    d = defn(partition_key="g", weights="w", outer_weights="count")
    assert evaluate_metric(d, df, None, 1.0) == 3.0  # (1 + 5) / 2


@pytest.mark.parametrize("outer", ["mean", "sum"])
def test_all_parts_of_zero_weight_is_nan(outer):
    df = table([2.0, 4.0], g=["a", "b"], w=[0.0, 0.0])
    kw = dict(weights="w", outer_aggregator=agg(outer))
    assert np.isnan(evaluate_metric(defn(partition_key="g", **kw), df, None, 1.0))
    assert np.isnan(evaluate_metric(defn(**kw), df, None, 1.0))


def test_part_of_zero_weight_with_a_nan_value_is_nan():
    df = table([2.0, float("nan")], g=["a", "b"], w=[1.0, 0.0])
    assert np.isnan(evaluate_metric(defn(partition_key="g", weights="w"), df, None, 1.0))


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
    assert f.Pi == pytest.approx(88.0)
    assert f.B == pytest.approx(8.0)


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


def money_flow_definitions():
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    def mf(flow):
        return MoneyFlowDefinition(provider=f"toy:{flow}", params={"flow": flow})

    money = MoneyFlowsDefinition(vat_rate=0.1, tax=mf("T"), subsidy=mf("S"), incentives=mf("I"),
                                 revenue=mf("R"), operating_cost=mf("C"))
    kw = dict(role="diagnostic")
    return MetricDefinitions(experiment="x", version="v1", money_flows=money, metrics=[
        MetricDefinition(name="profit_min", money_flow="Pi", sense="minimise", **kw),
        MetricDefinition(name="profit_max", money_flow="Pi", sense="maximise", **kw),
        MetricDefinition(name="budget", money_flow="B", sense="maximise", role="constraint", bound=-3.0, unit="CHF"),
        MetricDefinition(name="budget_min", money_flow="B", sense="minimise", role="objective"),
    ])


class TripsFlow(FlowProvider):
    needed_outputs = ["trips.csv"]


def test_extractor_takes_a_metric_from_the_money_flows(tmp_path):
    prov = FlowProvider({"T": 10.0, "S": 4.0, "I": 2.0, "R": 110.0, "C": 50.0})
    r = make_outputs(tmp_path, "r", [1.0])
    rec = MetricExtractor(money_flow_definitions(), lambda p: prov).extract(make_run(), r, r)
    # per whole population (s = 0.5): T 20, S 8, I 4, R 200, C 100; Pi = 88, B = 8
    assert rec.vector(["profit_min", "profit_max", "budget", "budget_min"]) == pytest.approx([88.0, -88.0, -8.0, 8.0])
    assert list(rec.values) == ["profit_min", "profit_max", "budget", "budget_min"]
    budget = rec.values["budget"]
    assert (budget.role, budget.bound, budget.unit) == ("constraint", -3.0, "CHF")
    assert rec.missing == {}


def test_extractor_money_flow_metric_without_money_flows_gives_the_reason(tmp_path):
    r = make_outputs(tmp_path, "r", [1.0])
    ext = MetricExtractor(money_flow_definitions(), lambda p: TripsFlow({}))
    rec = ext.extract(make_run(), r, r)
    assert rec.money_flows is None and rec.values["budget"].value is None
    assert rec.missing["money_flows"] == ["trips.csv"]
    assert rec.missing["budget"] == ["money flow B: trips.csv"]
    assert rec.missing["profit_min"] == ["money flow Pi: trips.csv"]


def test_extractor_money_flow_metrics_of_the_reference_run_are_plus_zero(tmp_path):
    r = make_outputs(tmp_path, "r", [1.0])
    run = make_run().model_copy(update={"is_reference": True, "reference_run": None})
    rec = MetricExtractor(money_flow_definitions(), lambda p: TripsFlow({})).extract(run, r, None)
    values = [v.value for v in rec.values.values()]
    assert values == [0.0] * 4 and all(math.copysign(1.0, v) == 1.0 for v in values)
    assert rec.missing == {}


def test_extractor_money_flow_metrics_without_a_robotaxi(tmp_path):
    prov = FlowProvider({"I": 2.0})          # only the incentives are asked
    r = make_outputs(tmp_path, "r", [1.0])
    run = make_run().model_copy(update={"operator": Strategy(knobs={"fleet_size": 0})})
    assert not run.has_robotaxi
    rec = MetricExtractor(money_flow_definitions(), lambda p: prov).extract(run, r, r)
    assert rec.vector(["profit_min", "profit_max", "budget", "budget_min"]) == [0.0, 0.0, 4.0, -4.0]
    assert math.copysign(1.0, rec.values["profit_max"].value) == 1.0


class Broken(ToyQuantity):
    def elements(self, outputs, params):
        raise KeyError("x" * 1000)


def test_the_text_of_an_error_is_cleaned_before_it_is_cut(tmp_path):
    class Lost(ToyQuantity):
        def elements(self, outputs, params):
            raise ValueError("x" * 280 + " /home/ann/cache/trips.csv")

    defs = MetricDefinitions(experiment="x", version="v1", metrics=[defn(name="lost", provider="toy:L")])
    r = make_outputs(tmp_path, "r", [1.0])
    rec = MetricExtractor(defs, lambda p: Lost(), clean=lambda t: t.replace("/home/ann", "~")).extract(make_run(), r, r)
    assert rec.missing["lost"] == [("ValueError: " + "x" * 280 + " ~/cache/trips.csv")[:297] + "..."]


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


def no_robotaxi_run(tmp_path, providers, **changes):
    """The money flows of a run with a fleet of 0 vehicles, or with `changes`, with one provider per flow."""
    from zrt.data import MoneyFlowDefinition, MoneyFlowsDefinition

    money = MoneyFlowsDefinition(vat_rate=0.0, **{
        name: MoneyFlowDefinition(provider=f"toy:{name}", params={"flow": name}, extensive=False)
        for name in providers})
    run = make_run().model_copy(update=changes or {"operator": Strategy(knobs={"fleet_size": 0})})
    r = make_outputs(tmp_path, "r", [1.0])
    ext = MetricExtractor(definitions(money), lambda p: ToyQuantity() if p == "toy:Q" else providers[p[4:]])
    return ext.extract(run, r, r)


def test_extractor_no_robotaxi_no_robotaxi_flow(tmp_path):
    fee = FlowProvider({"tax": 1000.0})  # a fixed fee
    other = Raising({})
    rec = no_robotaxi_run(tmp_path, {"tax": fee, "subsidy": other, "revenue": other, "operating_cost": other,
                                     "incentives": FlowProvider({"incentives": 7.0})})
    f = rec.money_flows
    assert (f.T, f.S, f.I, f.R, f.C, f.Pi, f.B) == (0.0, 0.0, 7.0, 0.0, 0.0, 0.0, -7.0)
    assert rec.missing == {}


def test_extractor_no_robotaxi_needs_no_robotaxi_output(tmp_path):
    class Needy(FlowProvider):
        needed_outputs = ["fleet.csv"]

    rec = no_robotaxi_run(tmp_path, {"tax": Needy({}), "operating_cost": Needy({})})
    assert rec.money_flows.T == 0.0 and rec.money_flows.C == 0.0 and rec.missing == {}


def test_extractor_reference_run_has_no_flow_and_calls_no_provider(tmp_path):
    rec = no_robotaxi_run(tmp_path, {name: Raising({}) for name in ("tax", "subsidy", "incentives", "revenue",
                                                                    "operating_cost")},
                          is_reference=True, reference_run=None)
    f = rec.money_flows
    assert (f.T, f.S, f.I, f.R, f.C, f.Pi, f.B) == (0.0,) * 7 and rec.missing == {}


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


# ---- evaluate_parts ----

def parts_defn(**kw) -> MetricDefinition:
    base = dict(partition_key="link", keep_parts=True, outer_aggregator=None, inner_aggregator=agg("sum"))
    base.update(kw)
    return defn(**base)


def hourly(**kw) -> MetricDefinition:
    return parts_defn(partition_key="time_bin", time_bins={"width_s": 3600},
                      filter={"time_window": {"start_s": 0, "end_s": 10800}}, **kw)


def same(column, expected):
    np.testing.assert_array_equal(column.to_numpy(dtype=float), np.array(expected, dtype=float))


@pytest.mark.parametrize("inner, values", [("sum", [4.0, 0.0, 5.0]), ("mean", [2.0, np.nan, 5.0])])
def test_parts_per_hour_keep_the_empty_hour(inner, values):
    df = table([1.0, 3.0, 5.0], time=[0, 100, 7300])
    t = evaluate_parts(hourly(inner_aggregator=agg(inner)), df, None, 1.0)
    assert list(t.columns) == ["start_s", "end_s", "value", "elements"]
    same(t["start_s"], [0, 3600, 7200])
    same(t["end_s"], [3600, 7200, 10800])
    same(t["value"], values)
    same(t["elements"], [2, 0, 1])


def test_parts_per_link_are_sorted_by_the_key():
    t = evaluate_parts(parts_defn(), table([1.0, 2.0, 4.0], link=["b", "a", "b"]), None, 1.0)
    assert list(t.columns) == ["link", "value", "elements"]
    assert list(t["link"]) == ["a", "b"]
    same(t["value"], [2, 5])
    same(t["elements"], [1, 2])


@pytest.mark.parametrize("comparison, values", [("difference", [4.0, 3.0, np.nan, np.nan]),
                                                ("ratio", [3.0, np.nan, np.nan, np.nan])])
def test_parts_compare_each_part_with_the_reference(comparison, values, caplog):
    run = table([6.0, 3.0, 1.0], link=["a", "b", "c"])
    ref = table([2.0, 0.0, 7.0], link=["a", "b", "d"])
    with caplog.at_level("WARNING", logger="zrt.metrics.scheme"):
        t = evaluate_parts(parts_defn(comparison=comparison), run, ref, 1.0)
    assert list(t["link"]) == ["a", "b", "c", "d"]
    same(t["value"], values)
    same(t["elements"], [1, 1, 1, 0])
    assert "2 parts are in one of the two runs only" in caplog.text
    assert ("1 parts have no positive value in the reference run" in caplog.text) == (comparison == "ratio")


def test_parts_of_element_differences_are_those_of_the_matched_elements():
    run = table([5.0, 7.0, 9.0], link=["x", "x", "y"])
    ref = table([1.0, 2.0, 3.0]).assign(element=["e0", "e1", "e3"], link="x")
    t = evaluate_parts(parts_defn(comparison="element_difference"), run, ref, 1.0)
    assert list(t["link"]) == ["x"]
    same(t["value"], [9])
    same(t["elements"], [2])


def test_a_part_of_zero_weight_has_an_empty_value():
    df = table([1.0, 3.0, 10.0], link=["a", "a", "b"], w=[1.0, 3.0, 0.0])
    t = evaluate_parts(parts_defn(inner_aggregator=agg("mean"), weights="w"), df, None, 1.0)
    same(t["value"], [2.5, np.nan])
    same(t["elements"], [2, 1])


def test_elements_without_a_key_are_the_last_part(caplog):
    df = table([1.0, 2.0, 4.0], link=["b", None, "a"])
    with caplog.at_level("WARNING", logger="zrt.metrics.scheme"):
        t = evaluate_parts(parts_defn(), df, None, 1.0)
    assert list(t["link"][:2]) == ["a", "b"] and pd.isna(t["link"].iloc[2])
    same(t["value"], [4, 1, 2])
    assert "1 elements have no value of the partition key 'link'" in caplog.text


def csv_of(t):
    return t.to_csv(index=False, lineterminator="\n")


def test_whole_number_keys_stay_whole_with_a_missing_key():
    df = table([1.0, 2.0, 4.0], link=[102, None, 101])
    t = evaluate_parts(parts_defn(), df, None, 1.0)
    assert csv_of(t) == "link,value,elements\n101,4.0,1\n102,1.0,1\n,2.0,1\n"


def test_whole_number_keys_stay_whole_with_a_missing_key_in_the_reference_run():
    run = table([10.0, 30.0], link=[102, 101])
    ref = table([1.0, 5.0, 2.0], link=[102, None, 101])
    t = evaluate_parts(parts_defn(comparison="difference"), run, ref, 1.0)
    assert csv_of(t) == "link,value,elements\n101,28.0,1\n102,9.0,1\n,,0\n"


@pytest.mark.parametrize("keys, written", [
    ([1.0, 0.5, None], ["0.5", "1", ""]),
    ([1.0, -0.0, None], ["0", "1", ""]),
    ([-0.0, 0.5, 2.0], ["0", "0.5", "2"]),
    ([np.inf, 1.0, None], ["1", "inf", ""]),
    (["b", "a", None], ["a", "b", ""]),
    ([102, 101, 103], ["101", "102", "103"]),
])
def test_only_a_whole_number_loses_its_decimals(keys, written):
    t = evaluate_parts(parts_defn(), table([1.0, 2.0, 4.0], link=keys), None, 1.0)
    assert [row.split(",")[0] for row in csv_of(t).splitlines()[1:]] == written


def test_a_whole_key_is_written_the_same_way_whatever_the_other_keys_are():
    def keys(*link):
        t = evaluate_parts(parts_defn(), table([1.0] * len(link), link=list(link)), None, 1.0)
        return [row.split(",")[0] for row in csv_of(t).splitlines()[1:]]

    assert keys(1.0, 2.0) == ["1", "2"]
    assert keys(1.0, 2.0, 0.5) == ["0.5", "1", "2"]


def test_parts_follow_the_sense_without_a_negative_zero():
    df = table([2.0, 0.0], link=["a", "b"])
    t = evaluate_parts(parts_defn(sense="maximise"), df, None, 1.0)
    same(t["value"], [-2, 0])
    assert not np.signbit(t["value"].iloc[1])


def test_extensive_parts_are_divided_by_the_sample_size():
    df = table([1.0, 2.0], link=["a", "a"])
    same(evaluate_parts(parts_defn(extensive=True), df, None, 0.1)["value"], [30])


@pytest.mark.parametrize("comparison", ["none", "difference", "element_difference"])
@pytest.mark.parametrize("inner", ["sum", "mean", "max"])
def test_the_sum_of_the_parts_is_the_metric_with_the_outer_sum(inner, comparison):
    rng = np.random.default_rng(2)
    run = table(list(rng.lognormal(size=200)), link=[f"l{i % 7}" for i in range(200)])
    ref = table(list(rng.lognormal(size=200)), link=[f"l{i % 7}" for i in range(200)])
    kw = dict(inner_aggregator=agg(inner), comparison=comparison, extensive=True)
    t = evaluate_parts(parts_defn(**kw), run, ref, 0.1)
    whole = defn(partition_key="link", outer_aggregator=agg("sum"), **kw)
    assert t["value"].sum() == pytest.approx(evaluate_metric(whole, run, ref, 0.1), rel=1e-12)


# ---- extractor, parts ----

def parts_definitions(**kw) -> MetricDefinitions:
    metric = parts_defn(name="per_element", provider="toy:Q", partition_key="element", **kw)
    return MetricDefinitions(experiment="x", version="v1", metrics=[metric])


def test_extractor_writes_the_table_of_the_parts(tmp_path):
    r = make_outputs(tmp_path, "r", [1.0 / 3.0, 3.0])
    ext = MetricExtractor(parts_definitions(), lambda p: ToyQuantity())
    tables = tmp_path / "record" / "diagnostics"
    rec = ext.extract(make_run(), r, None, tables)
    assert rec.diagnostics == {"per_element": "diagnostics/per_element.csv"}
    assert rec.values == {} and rec.missing == {}
    first = (tmp_path / "record" / rec.diagnostics["per_element"]).read_bytes()
    assert first == b"element,value,elements\ne0,0.3333333333333333,1\ne1,3.0,1\n"
    ext.extract(make_run(), r, None, tables)
    assert (tables / "per_element.csv").read_bytes() == first


@pytest.mark.parametrize("values, provider, kw, with_folder, reason", [
    (None, ToyQuantity(), {}, True, "q.csv"),
    ([1.0], ToyQuantity(), {"comparison": "difference"}, True, "q.csv (reference)"),
    ([1.0], Broken(), {}, True, "KeyError: 'xxx"),
    ([1.0], ToyQuantity(), {"weights": "w", "inner_aggregator": agg("mean")}, True, "lack the columns ['w']"),
    ([1.0], ToyQuantity(), {}, False, "pass tables_dir to extract"),
])
def test_extractor_table_that_fails_is_missing(tmp_path, values, provider, kw, with_folder, reason):
    r = make_outputs(tmp_path, "r", values)
    r0 = make_outputs(tmp_path, "r0", None)
    tables = tmp_path / "diagnostics" if with_folder else None
    rec = MetricExtractor(parts_definitions(**kw), lambda p: provider).extract(make_run(), r, r0, tables)
    assert reason in rec.missing["per_element"][0]
    assert rec.diagnostics == {} and rec.values == {}
    assert not (tmp_path / "diagnostics").exists()


@pytest.mark.parametrize("values, provider", [([1.0], Broken()), (None, ToyQuantity())])
def test_extractor_leaves_the_old_table_of_a_missing_metric(tmp_path, values, provider):
    tables = tmp_path / "diagnostics"
    good = MetricExtractor(parts_definitions(), lambda p: ToyQuantity())
    good.extract(make_run(), make_outputs(tmp_path, "r", [1.0]), None, tables)
    (tables / "notes.csv").write_text("mine\n")
    r2 = make_outputs(tmp_path, "r2", values)
    rec = MetricExtractor(parts_definitions(), lambda p: provider).extract(make_run(), r2, None, tables)
    assert "per_element" in rec.missing and rec.diagnostics == {}
    assert sorted(f.name for f in tables.iterdir()) == ["notes.csv", "per_element.csv"]


def test_extractor_warns_of_a_table_without_any_value(tmp_path, caplog):
    r = make_outputs(tmp_path, "r", [1.0])
    r0 = make_outputs(tmp_path, "r0", [0.0])
    ext = MetricExtractor(parts_definitions(comparison="ratio"), lambda p: ToyQuantity())
    with caplog.at_level("WARNING", logger="zrt.metrics.extractor"):
        rec = ext.extract(make_run(), r, r0, tmp_path / "diagnostics")
    assert "every value of the table of its parts is empty" in caplog.text
    assert rec.diagnostics == {"per_element": "diagnostics/per_element.csv"}
    assert (tmp_path / "diagnostics" / "per_element.csv").read_text() == "element,value,elements\ne0,,1\n"
