"""The knobs of the study (scoping.tex, section Knobs)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Owner = Literal["municipality", "operator", "people"]
KnobKind = Literal["real", "integer", "categorical", "zones", "placement"]


@dataclass(frozen=True)
class KnobInfo:
    owner: Owner
    symbol: str
    kind: KnobKind
    has_form: bool = False
    nonnegative: bool = False  # scoping.tex states the sign: the knob is >= 0


KNOBS: dict[str, KnobInfo] = {
    "tax_rates": KnobInfo("municipality", "gamma", "real", nonnegative=True),
    "subsidy_rates": KnobInfo("municipality", "psi", "real", nonnegative=True),
    "incentives": KnobInfo("municipality", "d", "real", has_form=True, nonnegative=True),
    "service_area": KnobInfo("municipality", "Z", "zones", has_form=True),
    "fleet_size": KnobInfo("operator", "N", "integer", nonnegative=True),
    "start_points": KnobInfo("operator", "", "placement"),
    "vehicle_type": KnobInfo("operator", "", "categorical"),
    "fare": KnobInfo("operator", "f", "real", has_form=True),
    "utility_weights": KnobInfo("people", "", "real"),
    "added_demand": KnobInfo("people", "", "categorical"),
}
MONEY_KNOBS = ("tax_rates", "subsidy_rates")      # they act on the money flows only: no applier is needed
# the service area is a set of zones, or a list of streets (ids of links of the road network)
SERVICE_AREA_FORMS = ("zones", "streets")


def normal_form(knob: str, form: str | None) -> str | None:
    """The form as the domains compare it: "zones" of the service area is the same as no form."""
    return None if knob == "service_area" and form == "zones" else form


def knob_info(name: str) -> KnobInfo:
    """The description of a knob; the KeyError names the knob and lists the known ones."""
    try:
        return KNOBS[name]
    except KeyError:
        raise KeyError(f"unknown knob '{name}'; known knobs: {', '.join(KNOBS)}") from None
