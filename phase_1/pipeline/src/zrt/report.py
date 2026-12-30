"""The report of several experiments: the hook of the report builder, which the report team implements.

`build_report` is called by `zrt report` and by the experiment flow at the end of an experiment.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Protocol, runtime_checkable

import yaml

from .metrics.providers import load_object

log = logging.getLogger(__name__)


@runtime_checkable
class ReportBuilder(Protocol):
    """Written by the report team. It reads the results of the experiments and writes the report."""

    def build(self, report_file: Path, results_dir: Path) -> Path:
        """Build the report described by `report_file`; return its path.

        `results_dir` is the folder of the results folders: the results of the experiment `<experiment_id>` of the
        report file are in `results_dir/<experiment_id>/`.
        """
        ...


class ReportNotReady(ValueError):
    """Some experiments of a report are not done. `missing` maps each of them to its state."""

    def __init__(self, report_file: Path, experiments_root: Path, missing: dict[str, str]) -> None:
        self.missing = missing
        names = ", ".join(f"{name} ({state})" for name, state in missing.items())
        super().__init__(f"the report of {report_file} is not ready: these experiments are not done in "
                         f"{experiments_root}: {names}")


def load_report_builder(import_path: str) -> ReportBuilder:
    """Load "package.module:Name"; a class is instantiated without arguments."""
    obj = load_object(import_path)
    if not isinstance(obj, ReportBuilder):
        raise TypeError(f"'{import_path}' has no method build(report_file, results_dir)")
    return obj


def report_experiments(report_file: Path) -> list[str]:
    """The experiment identifiers under the key `experiments` of the report file.

    It is the only key that the package reads; the other keys belong to the owner of the report builder.
    """
    try:
        data = yaml.safe_load(Path(report_file).read_text(encoding="utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError) as exc:
        raise ValueError(f"the report file {report_file} cannot be read as YAML: {exc}") from exc
    experiments = data.get("experiments") if isinstance(data, dict) else None
    if not isinstance(experiments, list) or not experiments or not all(isinstance(e, str) and e for e in experiments):
        raise ValueError(f"the report file {report_file} needs a non-empty list of experiment identifiers under "
                         f"the key 'experiments'")
    return experiments


def _state(folder: Path) -> str | None:
    """None when the experiment of the results folder `folder` is done; otherwise a text that says what it is."""
    if not folder.is_dir():
        return "no results folder"
    entry = folder / "experiment_entry.yaml"
    if not entry.is_file():
        return "no experiment entry"
    try:
        data = yaml.safe_load(entry.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, yaml.YAMLError):
        return "unreadable experiment entry"
    status = data.get("status") if isinstance(data, dict) else None
    return None if status == "done" else f"status {status}"


def report_problems(report_builder: ReportBuilder | None, report_file: Path | None, experiment_id: str,
                    results_dir: Path) -> list[str]:
    """What would stop the report at the end of the experiment `experiment_id`."""
    if report_builder is None:
        return []
    if report_file is None:
        return ["a report builder needs a report file (report_file; --report-file)"]
    try:
        listed = report_experiments(report_file)
    except (ValueError, OSError) as exc:
        return [str(exc)]
    if experiment_id in listed and results_dir.name != experiment_id:
        return [f"the report lists the experiment {experiment_id}, but its results folder is {results_dir}: it must "
                f"have the name {experiment_id}, beside those of the other experiments (--results-dir)"]
    return []


def report_after_experiment(builder: ReportBuilder, report_file: Path | None, experiment_id: str,
                            results_dir: Path) -> tuple[Path | None, str | None]:
    """The report of an experiment that is done: its path, or why the report is left for later."""
    if report_file is None:
        raise ValueError("report_file is needed when a report builder is given")
    try:
        return build_report(builder, report_file, results_dir.parent), None
    except ReportNotReady as exc:
        if experiment_id in exc.missing:     # this experiment is done, but not where the report looks for it
            raise ValueError(f"{exc}. The experiment {experiment_id} is done, and its results are in "
                             f"{results_dir}: a report needs them in a folder with the name {experiment_id}, beside "
                             f"those of the other experiments (--results-dir)") from exc
        waiting = f"{exc}. Build the report later with 'zrt report'."
        log.info("%s", waiting)
        return None, waiting
    except RuntimeError as exc:
        raise RuntimeError(f"{exc}. The experiment {experiment_id} is done: build the report "
                           f"later with 'zrt report'") from exc


def _one_image(folder: Path) -> bool:
    """Whether the search of the results folder `folder` ran in one container image from start to end."""
    try:
        data = yaml.safe_load((folder / "platforms.yaml").read_text(encoding="utf-8"))
        images = {entry["platform"].get("container") for entry in data["platforms"]}
        first = data["platforms"][0]["from_evaluation"]      # earlier evaluations have no known platform
    except (OSError, UnicodeDecodeError, yaml.YAMLError, KeyError, IndexError, TypeError, AttributeError):
        return False
    return first == 0 and len(images) == 1 and None not in images


def build_report(builder: ReportBuilder, report_file: Path, experiments_root: Path) -> Path:
    """Build the report once every experiment of the report file is done; return the path of the report.

    `experiments_root` is the folder of the results folders. Raises `ReportNotReady` when an experiment is not
    done, and RuntimeError when the report builder fails.
    """
    report_file, experiments_root = Path(report_file), Path(experiments_root)
    states = {name: _state(experiments_root / name) for name in report_experiments(report_file)}
    missing = {name: state for name, state in states.items() if state is not None}
    if missing:
        raise ReportNotReady(report_file, experiments_root, missing)
    for name in states:
        folder = experiments_root / name
        if (folder / "search_result.yaml").exists() and not _one_image(folder):
            log.warning("the search of the experiment %s did not run in the container from start to end: another "
                        "computer may not repeat its result (README, The container)", name)
    try:
        return builder.build(report_file, experiments_root)
    except Exception as exc:  # the builder is the report team's code: any of its errors is reported
        log.info("the report builder failed on the report file %s", report_file, exc_info=True)
        raise RuntimeError(f"the report builder failed on the report file {report_file}: "
                           f"{type(exc).__name__}: {exc}") from exc
