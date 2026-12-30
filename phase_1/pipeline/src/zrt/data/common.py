"""Base model, identifier pattern and YAML helpers shared by all data objects."""
from __future__ import annotations

import os
import time
import uuid
from pathlib import Path
from typing import TypeVar

import yaml
from pydantic import BaseModel, ConfigDict, JsonValue

ID = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"
KnobValue = JsonValue

T = TypeVar("T", bound="Model")

_REPLACE_WAITS = (0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 4.0)     # seconds between the tries of `_replace`


class Model(BaseModel):
    """Base of every data object: unknown keys are errors."""

    model_config = ConfigDict(extra="forbid")


def to_yaml_text(obj: BaseModel) -> str:
    """The YAML text of a model, with the fields in declaration order."""
    return yaml.safe_dump(obj.model_dump(mode="json"), sort_keys=False, allow_unicode=True)


def from_yaml_text(text: str, cls: type[T]) -> T:
    """Parse YAML text into a model of class `cls`."""
    return cls.model_validate(yaml.safe_load(text))


def load_yaml(path: str | Path, cls: type[T]) -> T:
    """Read a YAML file into a model of class `cls`."""
    return from_yaml_text(Path(path).read_text(encoding="utf-8"), cls)


def _replace(source: Path, target: Path) -> None:
    """`os.replace`, tried again for some seconds when it is refused.

    Windows refuses it while another process, such as a virus scanner or an editor, has the target open.
    """
    for wait in _REPLACE_WAITS:
        try:
            os.replace(source, target)
            return
        except PermissionError:
            time.sleep(wait)
    os.replace(source, target)


def write_text_atomic(path: str | Path, text: str) -> None:
    """Write a text file so that a process killed during the write leaves the old file or the new one, whole.

    The text goes to a temporary file in the same folder, which then replaces the target. A failure removes the
    temporary file and leaves the target as it was. The parent folder is created.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        _replace(tmp, p)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def dump_yaml(obj: BaseModel, path: str | Path) -> None:
    """Write a model to a YAML file, atomically; the parent folder is created."""
    write_text_atomic(path, to_yaml_text(obj))
