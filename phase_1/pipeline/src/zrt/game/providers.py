"""Providers of the test game: quantities and money flows on the game's two output files (spec.tex, Test game).

The metric core divides every extensive quantity and every extensive money flow (the default; all flows of the game
are extensive) by the sample size s; the providers give the values of the simulated run.
"""
from __future__ import annotations

import pandas as pd

from zrt.data import RunFile
from zrt.metrics import RunOutputs

from .model import FLEET_FILE, PERSONS_FILE

NEEDED = [PERSONS_FILE, FLEET_FILE]


def _persons(outputs: RunOutputs) -> pd.DataFrame:
    return pd.read_csv(outputs.path(PERSONS_FILE))


def _fleet(outputs: RunOutputs) -> pd.Series:
    return pd.read_csv(outputs.path(FLEET_FILE)).iloc[0]


def _knob(run: RunFile, owner: str, name: str, default):
    """The value of a knob of the run file; a reference run has no policy and no operator."""
    if run.is_reference:
        return default
    knobs = (run.municipality if owner == "municipality" else run.operator).knobs
    if name not in knobs:
        raise ValueError(f"run '{run.run_id}' does not set the knob '{name}'")
    return knobs[name]


# -- quantities -----------------------------------------------------------------------------------------------

class CarVehicleKm:
    """Car vehicle-km per person: the trip length when the person drives, 0 otherwise."""

    needed_outputs = [PERSONS_FILE]

    def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
        p = _persons(outputs)
        return pd.DataFrame({
            "element": p["person_id"], "value": p["length_km"].where(p["mode"] == "car", 0.0),
            "income": p["income"], "mode": p["mode"],
        })


class MoneyUtility:
    """Money utility of the choice per person (CHF); the column `income` is the attribute of the filter."""

    needed_outputs = [PERSONS_FILE]

    def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
        p = _persons(outputs)
        return pd.DataFrame({"element": p["person_id"], "value": p["money_utility"], "income": p["income"]})


class NetSpending:
    """The net spending of the municipality per person: the incentive paid minus the tax of the robotaxi ride.

    Its sum is -B = I - T + S, with S = 0. It reads the policy that the game wrote into the fleet file.
    """

    needed_outputs = [PERSONS_FILE, FLEET_FILE]

    def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
        p, f = _persons(outputs), _fleet(outputs)
        paid = p["mode"].map({"pt": f["incentive_pt"], "rt": f["incentive_rt"]}).fillna(0.0)
        tax = (p["mode"] == "rt") * f["tax_rate"] * (1.0 + f["empty_km_share"]) * p["length_km"]
        return pd.DataFrame({"element": p["person_id"], "value": paid - tax, "income": p["income"]})


# -- money flows ----------------------------------------------------------------------------------------------

class Revenue:
    """The fares charged on the rides, with VAT: sum of f_1 + f_2 * length."""

    needed_outputs = [PERSONS_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        f1, f2 = _knob(run, "operator", "fare", [0.0, 0.0])
        rides = _persons(outputs).query("mode == 'rt'")
        return float((f1 + f2 * rides["length_km"]).sum())


class OperatingCost:
    """c_veh * s * N + c_km * (ride and empty vehicle-km)."""

    needed_outputs = [FLEET_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        f = _fleet(outputs)
        return float(f["cost_per_vehicle_day"] * f["fleet_size"] * outputs.sample_size
                     + f["cost_per_km"] * (f["ride_km"] + f["empty_km"]))


class Tax:
    """gamma * (ride and empty vehicle-km of the robotaxis)."""

    needed_outputs = [FLEET_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        f = _fleet(outputs)
        return float(_knob(run, "municipality", "tax_rates", 0.0) * (f["ride_km"] + f["empty_km"]))


class Subsidy:
    """The game has no subsidy: psi is fixed to 0."""

    needed_outputs: list[str] = []

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        return 0.0


class Incentives:
    """d_PT * (PT trips) + d_RT * (robotaxi rides)."""

    needed_outputs = [PERSONS_FILE]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        d_pt, d_rt = _knob(run, "municipality", "incentives", [0.0, 0.0])
        modes = _persons(outputs)["mode"]
        return float(d_pt * (modes == "pt").sum() + d_rt * (modes == "rt").sum())
