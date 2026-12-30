"""Objects that the metric owners provide, and the outputs of one run (design, section 6)."""
from __future__ import annotations

import importlib
import inspect
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    import pandas

    from ..data import RunFile


class RunOutputs:
    """The kept output files of one run, in one folder."""

    def __init__(self, root: Path, run_id: str, sample_size: float) -> None:
        self.root = Path(root)
        self.run_id = run_id
        self.sample_size = sample_size

    def path(self, name: str) -> Path:
        return self.root / name

    def exists(self, name: str) -> bool:
        return self.path(name).exists()

    def missing(self, names: list[str]) -> list[str]:
        return [n for n in names if not self.exists(n)]


@runtime_checkable
class QuantityProvider(Protocol):
    """Written by a metric owner: the elements of one quantity and their values.

    Two equal runs write the same lines, but some files hold them in another order (spec.tex, Metric extraction).
    A provider that adds decimal numbers of several lines sorts them first, or adds them with `math.fsum`.
    """

    needed_outputs: list[str]

    def elements(self, outputs: RunOutputs, params: dict) -> pandas.DataFrame:
        """One row per element: column "element" (unique), "value", optional "time" and attributes."""
        ...


@runtime_checkable
class MoneyFlowProvider(Protocol):
    """Written by the owner of a money flow: its amount in the simulated run.

    It adds decimal numbers as a `QuantityProvider` does: the order of the lines must not matter.
    """

    needed_outputs: list[str]

    def amount(self, outputs: RunOutputs, run: RunFile, form: str | None, params: dict) -> float:
        """The amount before division by the sample size (revenue: fares charged, with VAT)."""
        ...


def load_object(import_path: str) -> object:
    """Load "package.module:Name"; a class is instantiated without arguments."""
    module_name, sep, attr = import_path.partition(":")
    if not sep or not module_name or not attr:
        raise ValueError(f"import path '{import_path}' must have the form 'package.module:Name'")
    obj = getattr(importlib.import_module(module_name), attr)
    return obj() if inspect.isclass(obj) else obj
