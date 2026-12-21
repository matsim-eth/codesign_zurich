"""Example quantity provider: a diagnostic, not a metric of the study."""
from __future__ import annotations

import pandas as pd

from .providers import RunOutputs


class ModeShares:
    """Mode shares of the last iteration, from modestats.csv (columns: iteration, then one per mode)."""

    needed_outputs = ["modestats.csv"]

    def elements(self, outputs: RunOutputs, params: dict) -> pd.DataFrame:
        table = pd.read_csv(outputs.path("modestats.csv"), sep=";")
        last = table[table["iteration"] == table["iteration"].max()].iloc[-1]
        modes = [c for c in table.columns if c != "iteration"]
        return pd.DataFrame(
            {"element": modes, "value": [float(last[m]) for m in modes], "mode": modes}
        )
