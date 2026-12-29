"""The diagrams of phase_1 name every public class, function and method of zrt.

Public means: defined in a module of zrt (not imported from elsewhere), the name not starting with an underscore; for
a method, defined in the class itself, not inherited, and not a dunder. A class must appear by its name, a function or
method as `name(`, and a property, which the class views draw as an attribute, as `+name:`.
"""
import importlib
import inspect
import re
from pathlib import Path

import pytest
import zrt

PHASE_1 = Path(__file__).resolve().parents[2]
PACKAGE = Path(zrt.__file__).parent

# modules that are not imported, each with its reason
EXCLUDED_MODULES = {"zrt.__main__": "importing it runs the command line; it defines no name of its own"}


def _module_names():
    """The names of the modules of zrt, read from the files, so that none drops out without torch."""
    names = []
    for path in sorted(PACKAGE.rglob("*.py")):
        parts = ("zrt",) + path.relative_to(PACKAGE).with_suffix("").parts
        name = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
        if name not in EXCLUDED_MODULES:
            names.append(name)
    return names


def _diagram_text():
    """The text of the .puml files, without the comment lines."""
    lines = [line for f in sorted(PHASE_1.glob("*.puml")) for line in f.read_text(encoding="utf-8").splitlines()]
    text = "\n".join(line for line in lines if not line.lstrip().startswith("'"))
    return text.replace("\\n", " ")      # a line break inside a label


def _public_names(module):
    """(qualified name, pattern that the diagrams must match) of every public name defined in `module`."""
    for name, obj in vars(module).items():
        if name.startswith("_") or getattr(obj, "__module__", None) != module.__name__:
            continue
        if inspect.isfunction(obj):
            yield name, rf"\b{name}\("
        elif inspect.isclass(obj):
            yield name, rf"\b{name}\b"
            for member, value in vars(obj).items():
                if member.startswith("_"):
                    continue
                if isinstance(value, property):
                    yield f"{name}.{member}", rf"\+{member}:"
                elif inspect.isfunction(getattr(value, "__func__", value)):     # also class and static methods
                    yield f"{name}.{member}", rf"\b{member}\("


@pytest.mark.parametrize("module_name", _module_names())
def test_diagrams_name_every_public_name(module_name):
    if module_name.split(".")[:2] == ["zrt", "search"]:     # the package imports torch and botorch
        pytest.importorskip("torch")
        pytest.importorskip("botorch")
    module = importlib.import_module(module_name)
    text = _diagram_text()
    missing = [name for name, pattern in _public_names(module) if not re.search(pattern, text)]
    assert not missing, f"no diagram of phase_1 names these of {module_name}: {missing}"
