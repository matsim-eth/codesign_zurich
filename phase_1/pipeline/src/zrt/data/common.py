"""Base model, identifier pattern and YAML helpers shared by all data objects."""
from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import TypeVar

import yaml
from pydantic import BaseModel, ConfigDict, JsonValue

ID = r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"
KnobValue = JsonValue

T = TypeVar("T", bound="Model")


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


def write_text_atomic(path: str | Path, text: str) -> None:
    """Write a text file so that a process killed during the write leaves the old file or the new one, whole.

    The text goes to a temporary file in the same folder, which then replaces the target with `os.replace`. A
    failure removes the temporary file and leaves the target as it was. The parent folder is created.
    """
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f".{p.name}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, p)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def dump_yaml(obj: BaseModel, path: str | Path) -> None:
    """Write a model to a YAML file, atomically; the parent folder is created."""
    write_text_atomic(path, to_yaml_text(obj))
