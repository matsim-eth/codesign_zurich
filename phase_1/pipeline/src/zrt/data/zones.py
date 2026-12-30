"""The shapes of the zones: the GeoJSON file that the experiment file names, read with the standard library."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

_SHAPES = ("Polygon", "MultiPolygon")


def _name(value: object) -> str | None:
    """The name in a property value: a text that is not empty, or a number as text; None for anything else."""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return value if isinstance(value, str) and value.strip() else None


def _features(path: Path) -> tuple[list, str | None]:
    """The features of the file, or why it gives none."""
    if not path.is_file():
        return [], f"the zones file {path} does not exist: correct zones.file of the experiment file"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        return [], f"the zones file {path} cannot be read as GeoJSON: {exc}"
    features = data.get("features") if isinstance(data, dict) else None
    if not isinstance(features, list) or data.get("type") != "FeatureCollection":
        return [], f"the zones file {path} is not a GeoJSON FeatureCollection"
    return features, None


def zone_problems(path: Path, name_property: str, choices: list[str]) -> list[str]:
    """One line per problem of the zones file: its features, their names, and the `choices` that it does not name."""
    features, failure = _features(Path(path))
    if failure is not None:
        return [failure]
    problems, names = [], []
    for i, feature in enumerate(features, start=1):
        feature = feature if isinstance(feature, dict) else {}
        properties, geometry = feature.get("properties"), feature.get("geometry")
        name = _name(properties.get(name_property)) if isinstance(properties, dict) else None
        if name is None:
            problems.append(f"feature {i} of the zones file {path} has no name in the property '{name_property}'")
        else:
            names.append(name)
        if not isinstance(geometry, dict) or geometry.get("type") not in _SHAPES:
            problems.append(f"feature {i} of the zones file {path} has no geometry of type {' or '.join(_SHAPES)}")
    problems += [f"the zones file {path} has {count} features with the name '{name}': give each zone its own name"
                 for name, count in Counter(names).items() if count > 1]
    if missing := [c for c in choices if c not in names]:
        problems.append(f"choices of service_area are not names of the zones file {path}: {', '.join(missing)}; "
                        f"known names: {', '.join(dict.fromkeys(names)) or 'none'}")
    return problems
