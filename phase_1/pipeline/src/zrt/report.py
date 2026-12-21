"""The hook of the report builder: the flow calls it after an experiment; the report team implements it."""
from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from .metrics.providers import load_object


@runtime_checkable
class ReportBuilder(Protocol):
    """Written by the report team. It reads the results of an experiment and writes the report."""

    def build(self, report_file: Path, results_dir: Path) -> Path:
        """Build the report described by `report_file` from the results in `results_dir`; return its path."""
        ...


def load_report_builder(import_path: str) -> ReportBuilder:
    """Load "package.module:Name"; a class is instantiated without arguments."""
    obj = load_object(import_path)
    if not isinstance(obj, ReportBuilder):
        raise TypeError(f"'{import_path}' has no method build(report_file, results_dir)")
    return obj
