"""Hosts: where bash commands run and where files live (this machine, or Euler over SSH)."""
from __future__ import annotations

import logging
import os
import re
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from .data import PersonalSettings

log = logging.getLogger(__name__)

_EXPANDABLE = re.compile(r"^[A-Za-z0-9_./~$-]+$")
_GIT_BASH = "C:/Program Files/Git/bin/bash.exe"


@dataclass
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


class HostError(RuntimeError):
    """A command failed; the message holds the command and the stderr."""


@runtime_checkable
class Host(Protocol):
    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult: ...

    def write_text(self, path: str, text: str) -> None: ...

    def read_text(self, path: str) -> str: ...

    def exists(self, path: str) -> bool: ...

    def mkdir(self, path: str) -> None: ...

    def put(self, local: Path, remote: str) -> None: ...

    def expand(self, path: str) -> str: ...


def _checked(command: str, result: CommandResult, check: bool) -> CommandResult:
    if check and result.returncode != 0:
        raise HostError(f"command failed (exit {result.returncode}): {command}\n{result.stderr.strip()}")
    return result


def _decode(data: bytes | str | None) -> str:
    if data is None:
        return ""
    if isinstance(data, str):
        return data
    return data.decode("utf-8", errors="replace")


def _check_expandable(path: str) -> None:
    if not _EXPANDABLE.match(path):
        raise ValueError(f"path '{path}' has characters outside [A-Za-z0-9_./~$-] and cannot be expanded")


class LocalHost:
    """Commands run with bash on this machine; files are read and written with pathlib."""

    def __init__(self) -> None:
        self.bash = shutil.which("bash") or _GIT_BASH

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult:
        args = [self.bash, "-l", "-c", command] if login_shell else [self.bash, "-c", command]
        done = subprocess.run(args, capture_output=True, text=True, timeout=timeout, encoding="utf-8")
        return _checked(command, CommandResult(done.returncode, done.stdout, done.stderr), check)

    def write_text(self, path: str, text: str) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def read_text(self, path: str) -> str:
        with Path(path).open("r", encoding="utf-8", newline="") as f:
            return f.read()

    def exists(self, path: str) -> bool:
        return Path(path).exists()

    def mkdir(self, path: str) -> None:
        Path(path).mkdir(parents=True, exist_ok=True)

    def put(self, local: Path, remote: str) -> None:
        local = Path(local)
        dest = Path(remote)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if local.is_dir():
            shutil.copytree(local, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(local, dest)

    def expand(self, path: str) -> str:
        _check_expandable(path)
        if "$" not in path and not path.startswith("~"):
            return path
        return self.run(f"echo {path}").stdout.strip()


class SshHost:
    """Commands run on Euler through the ssh command, with the person's own SSH agent."""

    def __init__(self, user: str, hostname: str = "euler.ethz.ch", ssh_auth_sock: str | None = None,
                 connect_timeout: int = 20) -> None:
        self.user = user
        self.hostname = hostname
        self.ssh_auth_sock = ssh_auth_sock
        self.connect_timeout = connect_timeout

    @classmethod
    def from_settings(cls, settings: PersonalSettings) -> SshHost:
        settings.require("euler_user")
        return cls(settings.euler_user, ssh_auth_sock=settings.ssh_auth_sock)  # type: ignore[arg-type]

    @property
    def target(self) -> str:
        return f"{self.user}@{self.hostname}"

    def _env(self) -> dict[str, str] | None:
        if not self.ssh_auth_sock:
            return None
        env = dict(os.environ)
        env["SSH_AUTH_SOCK"] = os.path.expanduser(self.ssh_auth_sock)
        return env

    def _call(self, args: list[str], *, input: str | None = None, timeout: float | None = None) -> CommandResult:
        # Bytes in and out: text mode on Windows would turn every "\n" of the input into "\r\n".
        data = None if input is None else input.encode("utf-8")
        done = subprocess.run(args, input=data, capture_output=True, text=False, timeout=timeout,
                              env=self._env())
        return CommandResult(done.returncode, _decode(done.stdout), _decode(done.stderr))

    def _ssh_args(self, command: str) -> list[str]:
        return ["ssh", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={self.connect_timeout}", self.target, command]

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None, input: str | None = None) -> CommandResult:
        remote = f"bash -l -c {shlex.quote(command)}" if login_shell else command
        return _checked(command, self._call(self._ssh_args(remote), input=input, timeout=timeout), check)

    def write_text(self, path: str, text: str) -> None:
        folder = path.rsplit("/", 1)[0] if "/" in path else "."
        self.run(f"mkdir -p {shlex.quote(folder)} && cat > {shlex.quote(path)}", input=text)

    def read_text(self, path: str) -> str:
        return self.run(f"cat {shlex.quote(path)}").stdout

    def exists(self, path: str) -> bool:
        return self.run(f"test -e {shlex.quote(path)}", check=False).returncode == 0

    def mkdir(self, path: str) -> None:
        self.run(f"mkdir -p {shlex.quote(path)}")

    def put(self, local: Path, remote: str) -> None:
        args = ["scp", "-r", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={self.connect_timeout}",
                str(local), f"{self.target}:{shlex.quote(remote)}"]
        _checked(" ".join(args), self._call(args), True)

    def expand(self, path: str) -> str:
        _check_expandable(path)
        return self.run(f"echo {path}").stdout.strip()
