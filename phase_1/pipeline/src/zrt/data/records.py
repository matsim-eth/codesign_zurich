"""Run record and metric record (spec.tex, Data objects)."""
from __future__ import annotations

import math
from datetime import datetime
from typing import Literal

from pydantic import model_validator

from .common import Model

RunStatus = Literal["completed", "failed", "cancelled"]
Role = Literal["objective", "constraint", "diagnostic"]


class RunRecord(Model):
    run_id: str
    status: RunStatus
    start_time: datetime | None = None
    end_time: datetime | None = None
    code_version: str
    model_version: str | None = None
    outputs: str | None = None
    message: str | None = None
    slurm_job_id: str | None = None

    @model_validator(mode="after")
    def _check(self) -> RunRecord:
        if self.status == "failed" and not self.message:
            raise ValueError("message is required when status is failed")
        return self


class MetricValue(Model):
    value: float | None
    unit: str | None = None
    role: Role
    bound: float | None = None


class MoneyFlows(Model):
    T: float
    S: float
    I: float  # noqa: E741
    R: float
    C: float
    Pi: float
    B: float

    @model_validator(mode="after")
    def _check(self) -> MoneyFlows:
        # first: every comparison with nan is false, so nan would pass the identities below
        for name in ("T", "S", "I", "R", "C", "Pi", "B"):
            if not math.isfinite(getattr(self, name)):
                raise ValueError(f"money flow {name} is not a finite number")
        tol = 1e-9 * (1 + max(abs(self.T), abs(self.S), abs(self.I), abs(self.R), abs(self.C)))
        if abs(self.Pi - (self.R - self.C - self.T + self.S)) > tol:
            raise ValueError("Pi must equal R - C - T + S")
        if abs(self.B - (self.T - self.S - self.I)) > tol:
            raise ValueError("B must equal T - S - I")
        return self

    @classmethod
    def from_flows(cls, T: float, S: float, I: float, R: float, C: float) -> MoneyFlows:  # noqa: E741
        return cls(T=T, S=S, I=I, R=R, C=C, Pi=R - C - T + S, B=T - S - I)


class MetricRecord(Model):
    run_id: str
    reference_run: str | None
    definitions_version: str
    values: dict[str, MetricValue]
    money_flows: MoneyFlows | None = None
    diagnostics: dict[str, str] = {}
    missing: dict[str, list[str]] = {}

    def vector(self, names: list[str]) -> list[float | None]:
        """The values of the named metrics, in the given order."""
        return [self.values[n].value for n in names]
