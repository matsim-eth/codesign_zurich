"""Knob appliers of the test game: each knob becomes one override `game.<knob>`, for the record of the run folder.

The game reads the knob values from the run file itself; the overrides only show in the run folder what was set.
"""
from __future__ import annotations

import json

from zrt.builder import ApplierRegistry
from zrt.data import KNOBS

GAME_KNOBS = ("tax_rates", "subsidy_rates", "incentives", "service_area", "fleet_size", "vehicle_type", "fare",
              "start_points")


class GameKnob:
    """Writes the value of one knob as the override `game.<name>`."""

    def __init__(self, name: str) -> None:
        self.name = name

    def apply(self, value, draft, context) -> None:
        draft.set(f"game.{self.name}", json.dumps(value), self.name)


def game_registry() -> ApplierRegistry:
    """A registry with one applier for each knob of the game."""
    assert all(k in KNOBS for k in GAME_KNOBS)
    return ApplierRegistry([GameKnob(k) for k in GAME_KNOBS])
