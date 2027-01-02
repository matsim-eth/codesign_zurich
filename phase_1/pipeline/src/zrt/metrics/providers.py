"""Objects that the metric owners provide, and the outputs of one run (design, section 6)."""
from __future__ import annotations

import importlib
import inspect
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    import pandas

    from ..data import KnobDomains, MetricDefinitions, RunFile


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

    A provider may also have a method `check(name, definition, domains) -> list[str]`: the problems of the form and
    the parameters of one entry of the metric definitions that names it, one message each, and an empty list when
    nothing is wrong. `name` is the name of the metric or of the money flow, `definition` its entry
    (`MetricDefinition` or `MoneyFlowDefinition`) and `domains` the `KnobDomains` of the experiment.

    The pre-flight check of an experiment calls it before the first run, once for each entry that names the provider,
    and so does `zrt validate experiment` (`provider_problems`).
    """

    needed_outputs: list[str]

    def elements(self, outputs: RunOutputs, params: dict) -> pandas.DataFrame:
        """One row per element: column "element" (unique), "value", optional "time" and attributes.

        "time" is in seconds after midnight; for a link or a stop in a time bin, the start of the bin.
        """
        ...


@runtime_checkable
class MoneyFlowProvider(Protocol):
    """Written by the owner of a money flow: its amount in the simulated run.

    It adds decimal numbers as a `QuantityProvider` does: the order of the lines must not matter.

    It may have a method `check` of the form that `QuantityProvider` describes, for its entry of the money flows.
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


def provider_problems(definitions: MetricDefinitions, domains: KnobDomains,
                      load: Callable[[str], object] = load_object) -> list[str]:
    """The messages of the `check` of the providers, for each entry that names one, with the entry in front.

    A provider that cannot be loaded is a problem of its entry too.
    """
    entries = [("metric", m.name, m) for m in definitions.metrics if m.provider is not None]
    flows = definitions.money_flows
    if flows is not None:
        entries += [("money flow", name, getattr(flows, name)) for name in type(flows).model_fields
                    if name != "vat_rate" and getattr(flows, name) is not None]
    problems: list[str] = []
    for kind, name, definition in entries:
        where = f"{kind} '{name}' (provider '{definition.provider}')"
        try:
            check = getattr(load(definition.provider), "check", None)
        except Exception as exc:  # the code of an owner: its error is a problem of this entry
            problems.append(f"{where}: the provider cannot be loaded: {type(exc).__name__}: {exc}")
            continue
        if check is None:
            continue
        try:
            messages = check(name, definition.model_copy(deep=True), domains.model_copy(deep=True))
        except Exception as exc:
            problems.append(f"{where}: its check fails: {type(exc).__name__}: {exc}")
            continue
        if not isinstance(messages, list) or not all(isinstance(m, str) for m in messages):
            problems.append(f"{where}: its check must return a list of messages, an empty list when nothing is wrong")
            continue
        problems += [f"{where}: {message}" for message in messages]
    return problems
