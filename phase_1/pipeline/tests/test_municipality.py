"""The municipality's money flows and appliers. All values are invented."""
from __future__ import annotations

import pytest

from zrt.data import KnobDomains, MetricDefinitions, MoneyFlowDefinition, MoneyFlowsDefinition, RunFile
from zrt.metrics import MetricExtractor, MoneyFlowProvider, RunOutputs, load_object
from zrt.metrics.providers import provider_problems
from zrt.municipality import TAX_COMPONENTS, Subsidy, Tax
from zrt.municipality.money_flows import ACTIVITIES_FILE, MOVEMENTS_FILE, RIDES_FILE

ALL = ["fixed", "per_vehicle", "per_waiting_hour", "per_stop", "per_vehicle_km", "per_empty_vehicle_km"]

MOVEMENTS = """operator_id;vehicle_id;origin_link_id;origin_x;origin_y;destination_link_id;destination_x;destination_y;departure_time;arrival_time;distance;number_of_passengers
drt;v1;a;0.0;0.0;b;1.0;1.0;100.0;200.0;3000.0;0
drt;v1;b;1.0;1.0;c;2.0;2.0;300.0;500.0;5000.0;1
drt;v2;a;0.0;0.0;c;2.0;2.0;100.0;400.0;4000.0;2
drt;v2;c;2.0;2.0;a;0.0;0.0;500.0;700.0;2000.0;0
"""
# 14 km in all, 5 km without passengers

ACTIVITIES = """operator_id;vehicle_id;link_id;x;y;start_time;end_time;type
drt;v1;a;0.0;0.0;0.0;3600.0;DrtStay
drt;v1;b;1.0;1.0;3700.0;3760.0;DrtBusStop
drt;v1;c;2.0;2.0;4000.0;4060.0;DrtBusStop
drt;v1;c;2.0;2.0;4060.0;7660.0;DrtStay
drt;v2;depot;9.0;9.0;0.0;7200.0;DrtStay
drt;v2;c;2.0;2.0;7300.0;7360.0;DrtBusStop
drt;v2;a;0.0;0.0;7400.0;7460.0;DrtBusStop
"""
# waiting: 1 h on a, 1 h on c, 2 h on depot; four stops, on b, c, c and a

RIDES = """person_id;operator_id;main_mode;vehicle_id;origin_link_id;origin_x;origin_y;destination_link_id;destination_x;destination_y;departure_time;arrival_time;waiting_time;distance
p1;drt;drt;v1;b;1.0;1.0;c;5.0;5.0;25200.0;26000.0;120.0;5000.0
p2;drt;drt;v2;a;0.0;0.0;c;5.0;5.0;30000.0;31000.0;200.0;4000.0
p3;drt;drt;v2;a;8.0;8.0;c;9.0;9.0;70000.0;71000.0;200.0;4000.0
p4;drt;drt;NaN;a;1.0;1.0;null;NaN;NaN;26000.0;NaN;NaN;0.0
"""
# three rides served; p4 was never picked up

SQUARE = [[-2.0, -2.0], [2.0, -2.0], [2.0, 2.0], [-2.0, 2.0]]   # holds the origins of p1, p2 and p4
FAR = [[4.0, 4.0], [6.0, 4.0], [6.0, 6.0], [4.0, 6.0]]         # holds the destinations of p1 and p2


def make_run(tax=None, subsidy=None, fleet_size=40, **kw) -> RunFile:
    knobs = {k: v for k, v in (("tax_rates", tax), ("subsidy_rates", subsidy)) if v is not None}
    base = dict(
        run_id="r1", experiment="x", scenario={"model_tag": "invented"}, reference_run="ref",
        municipality={"knobs": knobs}, operator={"knobs": {} if fleet_size is None else {"fleet_size": fleet_size}},
        settings={"sample_size": 0.1, "iterations": 1, "seed": 1, "code_version": "abcdef1"},
    )
    base.update(kw)
    return RunFile(**base)


def make_outputs(tmp_path, s=0.1, movements=MOVEMENTS, activities=ACTIVITIES, rides=RIDES) -> RunOutputs:
    for name, text in ((MOVEMENTS_FILE, movements), (ACTIVITIES_FILE, activities), (RIDES_FILE, rides)):
        if text is not None:
            (tmp_path / name).write_text(text)
    return RunOutputs(tmp_path, "r1", s)


def tax(tmp_path, rates, components=ALL, run=None, **params) -> float:
    run = run or make_run(tax=rates)
    return Tax().amount(make_outputs(tmp_path), run, "linear", {"components": components, **params})


def subsidy(tmp_path, rates, classes=None, **outputs) -> float:
    params = {} if classes is None else {"classes": classes}
    return Subsidy().amount(make_outputs(tmp_path, **outputs), make_run(subsidy=rates), "per_ride", params)


# ---- tax ----

def test_providers_meet_the_interface():
    for path in ("zrt.municipality.money_flows:Tax", "zrt.municipality.money_flows:Subsidy"):
        assert isinstance(load_object(path), MoneyFlowProvider)
    assert Tax.needed_outputs == [MOVEMENTS_FILE, ACTIVITIES_FILE] and Subsidy.needed_outputs == [RIDES_FILE]
    assert list(TAX_COMPONENTS) == ALL


@pytest.mark.parametrize("component, rate, amount", [
    ("fixed", 500.0, 50.0),                  # 500 CHF a day: the sample's share at s = 0.1
    ("per_vehicle", 2.0, 8.0),               # 2 CHF x 40 vehicles of the real fleet x s
    ("per_waiting_hour", 3.0, 12.0),         # 4 vehicle-hours of waiting
    ("per_stop", 0.5, 2.0),                  # four stops
    ("per_vehicle_km", 0.2, 2.8),            # 14 km
    ("per_empty_vehicle_km", 0.4, 2.0),      # 5 km without passengers
])
def test_tax_of_one_component(tmp_path, component, rate, amount):
    assert tax(tmp_path, rate, components=[component]) == pytest.approx(amount)
    rates = [rate if c == component else 0.0 for c in ALL]
    assert tax(tmp_path, rates) == pytest.approx(amount)


def test_tax_is_the_sum_of_its_components(tmp_path):
    assert tax(tmp_path, [500.0, 2.0, 3.0, 0.5, 0.2, 0.4]) == pytest.approx(50.0 + 8.0 + 12.0 + 2.0 + 2.8 + 2.0)


def test_tax_follows_the_order_of_the_components(tmp_path):
    assert tax(tmp_path, [0.2, 500.0], components=["per_vehicle_km", "fixed"]) == pytest.approx(2.8 + 50.0)


def test_zero_rates_give_no_tax_and_read_no_output(tmp_path):
    run = make_run(tax=[0.0] * 6, fleet_size=None)
    assert Tax().amount(RunOutputs(tmp_path / "absent", "r1", 0.1), run, "linear", {"components": ALL}) == 0.0


def test_reference_run_has_no_tax_and_no_subsidy(tmp_path):
    ref = make_run(is_reference=True, reference_run=None, fleet_size=None)
    assert Tax().amount(make_outputs(tmp_path), ref, "linear", {"components": ALL}) == 0.0
    assert Subsidy().amount(make_outputs(tmp_path), ref, "per_ride", {}) == 0.0


def test_waiting_and_stops_on_private_links_are_free(tmp_path):
    assert tax(tmp_path, [3.0, 0.5], ["per_waiting_hour", "per_stop"], private_links=["depot"]) == pytest.approx(
        3.0 * 2 + 0.5 * 4)
    assert tax(tmp_path, [3.0, 0.5], ["per_waiting_hour", "per_stop"], private_links=["depot", "c"]) == pytest.approx(
        3.0 * 1 + 0.5 * 2)


def test_activity_types_are_parameters_and_an_unknown_type_stops(tmp_path):
    (tmp_path / "o").mkdir()
    out = make_outputs(tmp_path / "o", activities=ACTIVITIES + "drt;v2;c;2.0;2.0;7400.0;7500.0;Charging\n")
    run, params = make_run(tax=[3.0]), {"components": ["per_waiting_hour"]}
    with pytest.raises(ValueError, match=r"types \['Charging'\] are in none of"):
        Tax().amount(out, run, "linear", params)
    assert Tax().amount(out, run, "linear", {**params, "other_types": ["Charging"]}) == pytest.approx(12.0)
    as_waiting = {**params, "waiting_types": ["DrtStay", "Charging"]}
    assert Tax().amount(out, run, "linear", as_waiting) == pytest.approx(3.0 * (4 + 100 / 3600))


def test_waiting_counts_inside_the_day_only(tmp_path):
    """A run can last 30 hours, and a vehicle uses the ground for at most 24 hours of a day."""
    idle = ACTIVITIES.splitlines()[0] + "\ndrt;v1;a;0.0;0.0;0.0;108000.0;DrtStay\n"
    run, params = make_run(tax=[1.0]), {"components": ["per_waiting_hour"]}
    assert Tax().amount(make_outputs(tmp_path, activities=idle), run, "linear", params) == pytest.approx(24.0)
    late = idle + "drt;v2;a;0.0;0.0;82800.0;90000.0;DrtStay\ndrt;v3;a;0.0;0.0;90000.0;93600.0;DrtStay\n"
    (tmp_path / "late").mkdir()
    out = make_outputs(tmp_path / "late", activities=late)
    assert Tax().amount(out, run, "linear", params) == pytest.approx(24.0 + 1.0)             # v2: 23 h to 24 h
    window = {**params, "day_start_s": 21600.0, "day_end_s": 79200.0}                           # 6 h to 22 h
    assert Tax().amount(out, run, "linear", window) == pytest.approx(16.0)
    whole = {**params, "day_end_s": 108000.0}                                                   # the 30 hours, stated
    assert Tax().amount(out, run, "linear", whole) == pytest.approx(30.0 + 2.0 + 1.0)


def test_stops_after_midnight_count(tmp_path):
    late = ACTIVITIES + "drt;v2;a;0.0;0.0;90000.0;90060.0;DrtBusStop\n"
    out = make_outputs(tmp_path, activities=late)
    assert Tax().amount(out, make_run(tax=[0.5]), "linear", {"components": ["per_stop"]}) == pytest.approx(2.5)


def test_waiting_without_a_start_or_an_end_reaches_to_the_edge_of_the_day(tmp_path):
    rows = "drt;v3;a;0.0;0.0;NaN;1800.0;DrtStay\ndrt;v3;a;0.0;0.0;84600.0;NaN;DrtStay\n"
    out = make_outputs(tmp_path, activities=ACTIVITIES + rows)
    run, params = make_run(tax=[3.0]), {"components": ["per_waiting_hour"]}
    assert Tax().amount(out, run, "linear", params) == pytest.approx(3.0 * (4 + 0.5 + 0.5))
    assert Tax().amount(out, run, "linear", {**params, "day_end_s": 86000.0}) == pytest.approx(
        3.0 * (4 + 0.5 + 1400 / 3600))
    bad = ACTIVITIES + "drt;v3;a;0.0;0.0;5000.0;4000.0;DrtStay\n"
    (tmp_path / "bad").mkdir()
    with pytest.raises(ValueError, match="ends before it starts"):
        Tax().amount(make_outputs(tmp_path / "bad", activities=bad), run, "linear", params)


def test_a_run_without_vehicle_movements_or_activities_pays_only_the_lump_sums(tmp_path):
    header = lambda text: text.splitlines()[0] + "\n"  # noqa: E731
    out = make_outputs(tmp_path, movements=header(MOVEMENTS), activities=header(ACTIVITIES))
    run = make_run(tax=[500.0, 2.0, 3.0, 0.5, 0.2, 0.4], fleet_size=0)
    assert Tax().amount(out, run, "linear", {"components": ALL}) == pytest.approx(50.0)


@pytest.mark.parametrize("rates, form, params, message", [
    (1.0, None, {"components": ["fixed"]}, "unknown form None"),
    (1.0, "progressive", {"components": ["fixed"]}, "unknown form 'progressive'"),
    (1.0, "linear", {}, "'components' must list"),
    (1.0, "linear", {"components": ["per_ride"]}, "must be distinct names of"),
    (1.0, "linear", {"components": [["fixed"]]}, "must be distinct names of"),
    (True, "linear", {"components": ["fixed"]}, "must hold numbers that are not negative"),
    (1.0, "linear", {"components": ["per_waiting_hour"], "day_start_s": 9.0, "day_end_s": 3.0}, "must be before 'day_end_s'"),
    (1.0, "linear", {"components": ["per_stop"], "private_links": [12345.0]}, "'private_links' must be a list of names"),
    ([1.0, 1.0], "linear", {"components": ["fixed", "fixed"]}, "must be distinct names of"),
    (1.0, "linear", {"components": ["fixed"], "depots": []}, r"unknown parameters \['depots'\]"),
    ([1.0, 2.0], "linear", {"components": ["fixed"]}, "has 2 rates, the form needs 1"),
    (1.0, "linear", {"components": ["fixed", "per_stop"]}, "has 1 rates, the form needs 2"),
    (["a"], "linear", {"components": ["fixed"]}, "must hold numbers that are not negative"),
    (-5.0, "linear", {"components": ["fixed"]}, "must hold numbers that are not negative"),
    ([1.0, float("inf")], "linear", {"components": ["fixed", "per_stop"]}, "must hold numbers that are not negative"),
    (1.0, "linear", {"components": ["per_stop"], "private_links": "123"}, "'private_links' must be a list of names"),
    (1.0, "linear", {"components": ["per_stop"], "stop_types": ["DrtStay"]}, "may be in one of waiting_types, stop_types and other_types only"),
    (1.0, "linear", {"components": ["per_waiting_hour"], "day_end_s": "midnight"}, "'day_end_s' must be a number of seconds"),
    (None, "linear", {"components": ["fixed"]}, "does not set the knob 'tax_rates'"),
])
def test_tax_refuses_a_wrong_form_or_wrong_rates(tmp_path, rates, form, params, message):
    with pytest.raises(ValueError, match=message):
        Tax().amount(make_outputs(tmp_path), make_run(tax=rates), form, params)


@pytest.mark.parametrize("fleet_size", [None, 2.5, -1])
def test_fee_per_vehicle_needs_the_fleet_size(tmp_path, fleet_size):
    with pytest.raises(ValueError, match="needs the knob 'fleet_size' of run 'r1', a whole number of vehicles"):
        tax(tmp_path, 2.0, ["per_vehicle"], run=make_run(tax=2.0, fleet_size=fleet_size))


def test_a_movement_that_the_run_does_not_finish_is_not_counted_as_empty(tmp_path):
    """The model counts the passengers at the arrival: without an arrival the count 0 says nothing."""
    out = make_outputs(tmp_path, movements=MOVEMENTS + "drt;v2;a;0.0;0.0;null;NaN;NaN;86000.0;NaN;3000.0;0\n")
    run = make_run(tax=[0.2, 0.4])
    params = {"components": ["per_vehicle_km", "per_empty_vehicle_km"]}
    assert Tax().amount(out, run, "linear", params) == pytest.approx(0.2 * 17 + 0.4 * 5)


def test_stop_types_are_a_parameter(tmp_path):
    params = {"components": ["per_stop"], "stop_types": ["DrtStay"], "waiting_types": ["DrtBusStop"]}
    assert Tax().amount(make_outputs(tmp_path), make_run(tax=[0.5]), "linear", params) == pytest.approx(0.5 * 3)


def test_the_order_of_the_lines_does_not_change_the_tax(tmp_path):
    """Two equal runs can write their lines in another order: the amount must be equal to the last digit."""
    import random

    def shuffled(text, seed):
        head, *rows = text.splitlines()
        random.Random(seed).shuffle(rows)
        return "\n".join([head] + rows) + "\n"

    rows = "".join(f"drt;v{i};a;0.0;0.0;c;2.0;2.0;{i}.0;{i + 50}.0;{1000.1 + 0.37 * i};{i % 2}\n" for i in range(400))
    stays = "".join(f"drt;v{i};a;0.0;0.0;{0.1 * i};{3600.3 + 0.7 * i};DrtStay\n" for i in range(400))
    params = {"components": ["per_vehicle_km", "per_empty_vehicle_km", "per_waiting_hour"]}
    run = make_run(tax=[0.213, 0.417, 3.31])
    amounts = set()
    for seed in range(5):
        (tmp_path / str(seed)).mkdir()
        out = make_outputs(tmp_path / str(seed), movements=shuffled(MOVEMENTS + rows, seed),
                           activities=shuffled(ACTIVITIES + stays, seed))
        amounts.add(Tax().amount(out, run, "linear", params))
    assert len(amounts) == 1


def test_a_run_without_a_robotaxi_has_no_tax_and_no_subsidy(tmp_path):
    """The core calls neither provider for a fleet of 0, so not even the fixed fee is due."""
    run = make_run(tax=[500.0, 2.0, 3.0, 0.5, 0.2, 0.4], subsidy=1.5, fleet_size=0)
    out = RunOutputs(tmp_path / "absent", "r1", 0.1)
    f = MetricExtractor(definitions()).extract(run, out, out).money_flows
    assert (f.T, f.S, f.B, f.Pi) == (0.0, 0.0, 0.0, 0.0)


def test_a_negative_distance_stops_the_tax(tmp_path):
    out = make_outputs(tmp_path, movements=MOVEMENTS + "drt;v2;a;0.0;0.0;c;2.0;2.0;800.0;900.0;-5.0;0\n")
    with pytest.raises(ValueError, match="a distance is negative"):
        Tax().amount(out, make_run(tax=[1.0]), "linear", {"components": ["per_vehicle_km"]})


def test_a_stop_fee_alone_does_not_read_the_times_of_the_waiting(tmp_path):
    out = make_outputs(tmp_path, activities=ACTIVITIES + "drt;v3;a;0.0;0.0;5000.0;4000.0;DrtStay\n")
    assert Tax().amount(out, make_run(tax=[0.5]), "linear", {"components": ["per_stop"]}) == pytest.approx(2.0)


@pytest.mark.parametrize("file, row, components, message", [
    ("movements", "drt;v2;a;0.0;0.0;c;2.0;2.0;800.0;900.0;NaN;0", ["per_vehicle_km"],
     r"eqasim_drt_vehicle_movements.csv: missing values in the columns \['distance'\]"),
    ("activities", "drt;v2;a;0.0;0.0;800.0;900.0;NaN", ["per_stop"],
     r"eqasim_drt_vehicle_activities.csv: missing values in the columns \['type'\]"),
    ("activities", "drt;v2;a;0.0;0.0;800.0;900.0;", ["per_stop"],
     r"eqasim_drt_vehicle_activities.csv: missing values in the columns \['type'\]"),
    ("activities", "drt;v2;;0.0;0.0;800.0;900.0;DrtBusStop", ["per_stop"],
     r"eqasim_drt_vehicle_activities.csv: missing values in the columns \['link_id'\]"),
    ("movements", "drt;v2;a;0.0;0.0;c;2.0;2.0;800.0;900.0;nan;0", ["per_vehicle_km"],
     r"eqasim_drt_vehicle_movements.csv: missing values in the columns \['distance'\]"),
    ("movements", "drt;v2;a;0.0;0.0;c;2.0;2.0;800.0;900.0;;0", ["per_vehicle_km"],
     r"eqasim_drt_vehicle_movements.csv: missing values in the columns \['distance'\]"),
    ("movements", "drt;v2;a;0.0;0.0;c;2.0;2.0;800.0;900.0;3000.0;", ["per_empty_vehicle_km"],
     r"eqasim_drt_vehicle_movements.csv: missing values in the columns \['number_of_passengers'\]"),
])
def test_tax_stops_on_a_missing_value(tmp_path, file, row, components, message):
    text = {"movements": MOVEMENTS, "activities": ACTIVITIES}[file] + row + "\n"
    with pytest.raises(ValueError, match=message):
        Tax().amount(make_outputs(tmp_path, **{file: text}), make_run(tax=[1.0]), "linear", {"components": components})


def test_link_identifiers_that_are_numbers_keep_their_text(tmp_path):
    numbered = ACTIVITIES
    for name, number in (("a", "0101"), ("b", "202"), ("c", "303"), ("depot", "0404")):
        numbered = numbered.replace(f";{name};", f";{number};")
    out = make_outputs(tmp_path, activities=numbered)
    run, params = make_run(tax=[3.0]), {"components": ["per_waiting_hour"]}
    assert Tax().amount(out, run, "linear", {**params, "private_links": ["0404"]}) == pytest.approx(3.0 * 2)
    assert Tax().amount(out, run, "linear", {**params, "private_links": [303]}) == pytest.approx(3.0 * 3)
    assert Tax().amount(out, run, "linear", {**params, "private_links": ["404"]}) == pytest.approx(3.0 * 4)


def test_identifiers_are_read_as_written(tmp_path):
    """`NA` and `null` are names; only `NaN`, which the model writes for a missing value, is missing."""
    acts = ACTIVITIES + "drt;NA;NA;0.0;0.0;8000.0;11600.0;DrtStay\ndrt;NA;007;0.0;0.0;11700.0;15300.0;DrtStay\n"
    out = make_outputs(tmp_path, activities=acts, rides=RIDES + "p5;drt;drt;NA;null;0.0;0.0;c;5.0;5.0;40000.0;41000.0;60.0;1.0\n")
    run, params = make_run(tax=[3.0], subsidy=1.5), {"components": ["per_waiting_hour"]}
    assert Tax().amount(out, run, "linear", params) == pytest.approx(3.0 * 6)
    assert Tax().amount(out, run, "linear", {**params, "private_links": ["NA", "007"]}) == pytest.approx(3.0 * 4)
    assert Tax().amount(out, run, "linear", {**params, "private_links": ["7"]}) == pytest.approx(3.0 * 6)
    assert Subsidy().amount(out, run, "per_ride", {}) == pytest.approx(1.5 * 4)


# ---- subsidy ----

def test_subsidy_per_ride_served(tmp_path):
    assert subsidy(tmp_path, 1.5) == pytest.approx(4.5)            # p4 was not picked up
    assert subsidy(tmp_path, [1.5]) == pytest.approx(4.5)
    assert subsidy(tmp_path, 0.0) == 0.0


def test_subsidy_by_class_of_rides(tmp_path):
    morning = {"name": "morning", "time_window": {"start_s": 25200.0, "end_s": 30000.0}}   # p1; p2 leaves at the end
    centre = {"name": "from the centre", "origin_polygon": SQUARE}                          # p1 and p2
    to_far = {"destination_polygon": FAR}                                                    # p1 and p2
    later = {"time_window": {"start_s": 26000.0, "end_s": 80000.0}}                         # p2 and p3
    assert subsidy(tmp_path, [1.0], [morning]) == pytest.approx(1.0)
    assert subsidy(tmp_path, [1.0], [centre]) == pytest.approx(2.0)
    assert subsidy(tmp_path, [1.0], [to_far]) == pytest.approx(2.0)
    assert subsidy(tmp_path, [1.0], [{**morning, **centre}]) == pytest.approx(1.0)          # both conditions
    assert subsidy(tmp_path, [1.0], [{**later, **centre}]) == pytest.approx(1.0)            # the window drops p1, the square p3
    assert subsidy(tmp_path, [1.0], [{"origin_polygon": [[7.0, 7.0], [9.0, 7.0], [9.0, 9.0], [7.0, 9.0]],
                                      **to_far}]) == 0.0                                    # p3 starts there, ends elsewhere
    # a ride in several classes gets the rate of each: 2 x 1 + 1 x 10 + 3 x 100
    assert subsidy(tmp_path, [1.0, 10.0, 100.0], [centre, morning, {}]) == pytest.approx(312.0)


def test_subsidy_of_a_run_without_rides(tmp_path):
    header = RIDES.splitlines()[0] + "\n"
    assert subsidy(tmp_path, 1.5, rides=header) == 0.0
    filters = {"time_window": {"start_s": 0.0, "end_s": 86400.0}, "origin_polygon": SQUARE, "destination_polygon": FAR}
    assert subsidy(tmp_path, [1.5], [filters], rides=header) == 0.0


def test_zero_subsidy_rates_read_no_output(tmp_path):
    out = RunOutputs(tmp_path / "absent", "r1", 0.1)
    assert Subsidy().amount(out, make_run(subsidy=[0.0, 0.0]), "per_ride", {"classes": [{}, {}]}) == 0.0


def test_polygon_is_not_its_bounding_box(tmp_path):
    """An L-shaped area: (1, 1), the origin of p1, is in its bounding box but outside it; (0, 0) is inside."""
    ell = [[-1.0, -1.0], [3.0, -1.0], [3.0, 0.5], [0.5, 0.5], [0.5, 3.0], [-1.0, 3.0]]
    assert subsidy(tmp_path, [1.0], [{"origin_polygon": ell}]) == pytest.approx(1.0)        # p2 only


def test_a_ride_that_the_run_does_not_finish_has_no_destination(tmp_path):
    rides = RIDES + "p5;drt;drt;v1;a;0.0;0.0;null;NaN;NaN;86000.0;NaN;30.0;900.0\n"
    assert subsidy(tmp_path, 1.0, rides=rides) == pytest.approx(4.0)                         # picked up: served
    assert subsidy(tmp_path, [1.0], [{"destination_polygon": FAR}], rides=rides) == pytest.approx(2.0)
    assert subsidy(tmp_path, [1.0], [{"origin_polygon": SQUARE}], rides=rides) == pytest.approx(3.0)


@pytest.mark.parametrize("row, column", [
    ("p5;drt;drt;v1;a;0.0;0.0;c;5.0;5.0;NaN;41000.0;30.0;900.0", "departure_time"),
    ("p5;drt;drt;v1;a;0.0;0.0;c;5.0;5.0;;41000.0;30.0;900.0", "departure_time"),
    ("p5;drt;drt;v1;a;nan;0.0;c;5.0;5.0;40000.0;41000.0;30.0;900.0", "origin_x"),
    ("p5;drt;drt;v1;a;0.0;;c;5.0;5.0;40000.0;41000.0;30.0;900.0", "origin_y"),
])
def test_a_ride_needs_its_departure_and_its_origin(tmp_path, row, column):
    message = rf"eqasim_drt_passenger_rides.csv: missing values in the columns \['{column}'\]"
    with pytest.raises(ValueError, match=message):
        subsidy(tmp_path, 1.0, rides=RIDES + row + "\n")


def test_a_ride_without_a_vehicle_is_not_served_however_the_file_writes_it(tmp_path):
    assert subsidy(tmp_path, 1.0, rides=RIDES.replace("p4;drt;drt;NaN;", "p4;drt;drt;;")) == pytest.approx(3.0)


def test_a_ride_that_arrived_needs_its_destination_for_a_destination_class(tmp_path):
    rides = RIDES.replace("p1;drt;drt;v1;b;1.0;1.0;c;5.0;5.0;", "p1;drt;drt;v1;b;1.0;1.0;c;NaN;5.0;")
    assert rides != RIDES
    assert subsidy(tmp_path, 1.0, rides=rides) == pytest.approx(3.0)
    with pytest.raises(ValueError, match="a ride that arrived has no destination"):
        subsidy(tmp_path, [1.0], [{"destination_polygon": FAR}], rides=rides)


@pytest.mark.parametrize("rates, form, params, message", [
    (1.0, None, {}, "unknown form None"),
    (1.0, "per_ride", {"zones": []}, r"unknown parameters \['zones'\]"),
    (1.0, "per_ride", {"classes": []}, "'classes' must be a list of classes"),
    (1.0, "per_ride", {"classes": [{"area": SQUARE}]}, r"unknown keys \['area'\]"),
    (1.0, "per_ride", {"classes": [{"time_window": {"start_s": 5.0, "end_s": 5.0}}]}, "needs start_s < end_s"),
    (1.0, "per_ride", {"classes": [{"origin_polygon": [[0.0, 0.0], [1.0, 1.0]]}]}, "at least three points"),
    (1.0, "per_ride", {"classes": [{"destination_polygon": None}]}, "at least three points"),
    (1.0, "per_ride", {"classes": [{"time_window": None}]}, "needs start_s < end_s"),
    ([1.0, 2.0], "per_ride", {}, "has 2 rates, the form needs 1"),
    (-1.0, "per_ride", {}, "must hold numbers that are not negative"),
    (None, "per_ride", {}, "does not set the knob 'subsidy_rates'"),
])
def test_subsidy_refuses_a_wrong_form_or_wrong_rates(tmp_path, rates, form, params, message):
    with pytest.raises(ValueError, match=message):
        Subsidy().amount(make_outputs(tmp_path), make_run(subsidy=rates), form, params)


# ---- with the core ----

def money(tax_kw=None, subsidy_kw=None) -> MoneyFlowsDefinition:
    tax_kw = {"provider": "zrt.municipality.money_flows:Tax", "form": "linear", "params": {"components": ALL},
              **(tax_kw or {})}
    subsidy_kw = {"provider": "zrt.municipality.money_flows:Subsidy", "form": "per_ride", **(subsidy_kw or {})}
    return MoneyFlowsDefinition(vat_rate=0.081, tax=MoneyFlowDefinition(**tax_kw),
                                subsidy=MoneyFlowDefinition(**subsidy_kw))


def definitions(**kw) -> MetricDefinitions:
    return MetricDefinitions(experiment="x", version="v1", metrics=[], money_flows=money(**kw))


def test_flows_of_the_record_are_those_of_the_real_day(tmp_path):
    """The core divides by s: the lump sums come back whole, the sums over the sample scaled up."""
    run = make_run(tax=[500.0, 2.0, 3.0, 0.5, 0.2, 0.4], subsidy=1.5)
    out = make_outputs(tmp_path, s=0.1)
    f = MetricExtractor(definitions()).extract(run, out, out).money_flows
    assert f.T == pytest.approx(500.0 + 2.0 * 40 + (12.0 + 2.0 + 2.8 + 2.0) / 0.1)
    assert f.S == pytest.approx(4.5 / 0.1)
    assert f.I == 0.0 and f.B == pytest.approx(f.T - f.S) and f.Pi == pytest.approx(f.S - f.T)


def test_zero_rates_give_zero_flows(tmp_path):
    out = make_outputs(tmp_path)
    f = MetricExtractor(definitions()).extract(make_run(tax=[0.0] * 6, subsidy=0.0), out, out).money_flows
    assert (f.T, f.S, f.I, f.B) == (0.0, 0.0, 0.0, 0.0)


# ---- the check before the runs ----

def domains(tax_dim=6, subsidy_dim=1, fleet=True, tax_lower=0.0) -> KnobDomains:
    knobs = [
        {"knob": "tax_rates", "type": "real", "dimension": tax_dim, "lower": tax_lower, "upper": 1.0},
        {"knob": "subsidy_rates", "type": "real", "dimension": subsidy_dim, "lower": 0.0, "upper": 1.0},
    ]
    if fleet:
        knobs.append({"knob": "fleet_size", "type": "integer", "lower": 0, "upper": 100})
    return KnobDomains(experiment="x", knobs=knobs)


def checks(defs: MetricDefinitions, doms: KnobDomains) -> list[str]:
    """The messages of the two providers, as the pre-flight check of an experiment collects them."""
    where = {"tax": "money flow 'tax' (provider 'zrt.municipality.money_flows:Tax'): ",
             "subsidy": "money flow 'subsidy' (provider 'zrt.municipality.money_flows:Subsidy'): "}
    out = []
    for message in provider_problems(defs, doms):
        flow = next(k for k, prefix in where.items() if message.startswith(prefix))
        out.append(f"{flow}| {message[len(where[flow]):]}")
    return out


def test_check_accepts_matching_definitions_and_domains():
    assert provider_problems(definitions(), domains()) == []
    assert Tax().check("tax", definitions().money_flows.tax, domains()) == []
    assert Subsidy().check("subsidy", definitions().money_flows.subsidy, domains()) == []


def test_check_names_each_problem():
    assert checks(definitions(), domains(tax_dim=2, subsidy_dim=3, fleet=False)) == [
        "tax| the form needs 6 rates, the knob 'tax_rates' has dimension 2",
        "tax| the fee per vehicle needs the knob 'fleet_size' in the knob domains",
        "subsidy| the form needs 1 rates, the knob 'subsidy_rates' has dimension 3",
    ]
    lump = definitions(tax_kw={"extensive": False}, subsidy_kw={"params": {"classes": "all"}})
    assert checks(lump, domains()) == [
        "tax| the provider returns the amount of the simulated run: set extensive to true",
        "subsidy| subsidy: 'classes' must be a list of classes of rides, in the order of the rates",
    ]
    assert checks(definitions(), KnobDomains(experiment="x", knobs=[])) == [
        "tax| the knob domains have no knob 'tax_rates'",
        "tax| the fee per vehicle needs the knob 'fleet_size' in the knob domains",
        "subsidy| the knob domains have no knob 'subsidy_rates'",
    ]


def test_check_finds_a_provider_under_the_wrong_flow():
    swapped = definitions(tax_kw={"provider": "zrt.municipality:Subsidy", "form": "per_ride", "params": {}},
                          subsidy_kw={"provider": "zrt.municipality.money_flows:Tax"})
    assert provider_problems(swapped, domains()) == [
        "money flow 'tax' (provider 'zrt.municipality:Subsidy'): this is the provider of the money flow 'subsidy'",
        "money flow 'subsidy' (provider 'zrt.municipality.money_flows:Tax'): this is the provider of the money flow "
        "'tax'",
    ]
    short = definitions(tax_kw={"provider": "zrt.municipality:Tax", "extensive": False})
    assert provider_problems(short, domains()) == [
        "money flow 'tax' (provider 'zrt.municipality:Tax'): the provider returns the amount of the simulated run: "
        "set extensive to true"]
    assert Tax().check("some_metric", object(), domains()) == ["this is the provider of the money flow 'tax'"]


def test_check_reads_the_parameters_and_the_bounds_before_a_run():
    wrong = definitions(tax_kw={"params": {"components": ALL, "private_links": "123"}})
    assert checks(wrong, domains()) == ["tax| tax: 'private_links' must be a list of names"]
    odd = domains(tax_lower=[0.0] * 5 + [float("nan")])
    assert checks(definitions(), odd) == ["tax| the lower bounds of the knob 'tax_rates' must be numbers"]
