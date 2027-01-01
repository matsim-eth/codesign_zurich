"""Fakes for tests that must run without Euler."""
from __future__ import annotations

import re
import shlex
from pathlib import Path
from typing import Callable

from zrt.data import PersonalSettings
from zrt.hosts import CommandResult, HostError


DEFAULT_HEAD = "abcdef1234567890abcdef1234567890abcdef12"  # starts with the code_version of the tests


class FakeHost:
    """A Host in memory: files in a dict, commands recorded, answers chosen by regular expressions."""

    def __init__(self) -> None:
        self.files: dict[str, str] = {}
        self.dirs: set[str] = set()
        self.commands: list[str] = []
        self.responses: list[tuple[re.Pattern, Callable[[str], CommandResult]]] = []

    def respond(self, pattern: str, result: CommandResult | Callable[[str], CommandResult]) -> None:
        """Answer every command that matches `pattern` (re.search) with `result`."""
        fn = result if callable(result) else (lambda _c, r=result: r)
        self.responses.append((re.compile(pattern), fn))

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult:
        self.commands.append(command)
        result = CommandResult(0, "", "")
        for pattern, fn in self.responses:
            if pattern.search(command):
                result = fn(command)
                break
        else:
            if "rev-parse HEAD" in command:  # the jar's repository is at the code version of the tests
                result = CommandResult(0, DEFAULT_HEAD + "\n", "")
            elif command.startswith("mv "):
                self._move(*shlex.split(command)[1:3])
            elif command.startswith("find "):       # the first file below a folder, as `-type f -print -quit` gives it
                folder = shlex.split(command)[1].rstrip("/") + "/"
                result = CommandResult(0, next((f"{f}\n" for f in self.files if f.startswith(folder)), ""), "")
        if check and result.returncode != 0:
            raise HostError(f"command failed (exit {result.returncode}): {command}\n{result.stderr.strip()}")
        return result

    def write_text(self, path: str, text: str) -> None:
        self.files[path] = text

    def read_text(self, path: str) -> str:
        if path not in self.files:
            raise FileNotFoundError(path)
        return self.files[path]

    def exists(self, path: str) -> bool:
        p = path.rstrip("/")
        return p in self.files or p in self.dirs or any(f.startswith(p + "/") for f in self.files)

    def mkdir(self, path: str) -> None:
        self.dirs.add(path.rstrip("/"))

    def put(self, local: Path, remote: str) -> None:
        local = Path(local)
        if local.is_dir():
            for f in local.rglob("*"):
                if f.is_file():
                    self.files[f"{remote}/{f.relative_to(local).as_posix()}"] = f.read_text(encoding="utf-8")
        else:
            self.files[remote] = local.read_text(encoding="utf-8")

    def _move(self, src: str, dst: str) -> None:
        """What `mv src dst` does to the files and folders held in memory."""
        src = src.rstrip("/")
        for path in [p for p in self.files if p == src or p.startswith(src + "/")]:
            self.files[dst + path[len(src):]] = self.files.pop(path)
        for d in [d for d in self.dirs if d == src or d.startswith(src + "/")]:
            self.dirs.discard(d)
            self.dirs.add(dst + d[len(src):])

    def get(self, remote: str, local: Path) -> None:
        local = Path(local)
        prefix = remote.rstrip("/") + "/"
        local.mkdir(parents=True, exist_ok=True)
        if remote in self.files:
            local.joinpath(Path(remote).name).write_text(self.files[remote], encoding="utf-8")
        for path, text in self.files.items():
            if path.startswith(prefix):
                target = local / path[len(prefix):]
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")

    def expand(self, path: str) -> str:
        return path.replace("$HOME", "/home/u").replace("$SCRATCH", "/scratch/u")


def fake_settings(**overrides) -> PersonalSettings:
    values = dict(runs_root="/home/u/zrt_runs", scenario_dir="/home/u/model/scenario", euler_user="u")
    values.update(overrides)
    return PersonalSettings(**values)
