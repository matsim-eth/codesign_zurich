"""A minimal reader of a MATSim config file (XML with modules and parameters)."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass

FILE_SUFFIXES = (".xml", ".xml.gz", ".csv", ".csv.gz", ".txt", ".shp", ".gpkg", ".geojson", ".json",
                 ".yml", ".yaml", ".zst")


@dataclass(frozen=True)
class NestedFileParam:
    """A file parameter inside a parameter set: its module, the types of the sets from the module down
    to the parameter, its name and its value."""

    module: str
    sets: tuple[str, ...]
    param: str
    value: str


def _is_file(value: str) -> bool:
    return value.lower().endswith(FILE_SUFFIXES)


class MatsimConfig:
    def __init__(self, root: ET.Element) -> None:
        self._root = root

    @classmethod
    def from_text(cls, text: str) -> MatsimConfig:
        """Parse the XML text of a config; a DOCTYPE line is ignored and never fetched."""
        try:
            root = ET.fromstring(text.lstrip("﻿").encode("utf-8"))
        except ET.ParseError as e:
            raise ValueError(f"the MATSim config is not valid XML: {e}") from e
        if root.tag != "config":
            raise ValueError(f"the MATSim config has root element '{root.tag}', expected 'config'")
        return cls(root)

    def _module(self, name: str) -> ET.Element | None:
        for m in self._root.findall("module"):
            if m.get("name") == name:
                return m
        return None

    def get(self, module: str, param: str) -> str | None:
        """Value of a parameter placed directly in a module, or None."""
        m = self._module(module)
        if m is None:
            return None
        for p in m.findall("param"):
            if p.get("name") == param:
                return p.get("value")
        return None

    def modules(self) -> list[str]:
        return [m.get("name", "") for m in self._root.findall("module")]

    def file_params(self) -> list[tuple[str, str, str]]:
        """(module, param, value) of every parameter placed directly in a module whose value looks like a
        file name. The parameters inside parameter sets are given by nested_file_params."""
        found = []
        for m in self._root.findall("module"):
            for p in m.findall("param"):
                value = p.get("value") or ""
                if _is_file(value):
                    found.append((m.get("name", ""), p.get("name", ""), value))
        return found

    def nested_file_params(self) -> list[NestedFileParam]:
        """Every parameter inside a parameter set whose value looks like a file name."""
        found: list[NestedFileParam] = []

        def walk(element: ET.Element, module: str, sets: tuple[str, ...]) -> None:
            for child in element.findall("parameterset"):
                path = (*sets, child.get("type", ""))
                for p in child.findall("param"):
                    value = p.get("value") or ""
                    if _is_file(value):
                        found.append(NestedFileParam(module, path, p.get("name", ""), value))
                walk(child, module, path)

        for m in self._root.findall("module"):
            walk(m, m.get("name", ""), ())
        return found
