"""Hosts: where bash commands run and where files live (this machine, or Euler over SSH)."""
from __future__ import annotations

import logging
import os
import re
import shlex
import shutil
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from .data import PersonalSettings

log = logging.getLogger(__name__)

_EXPANDABLE = re.compile(r"^[A-Za-z0-9_./~$-]+$")
_SAFE_PATH = re.compile(r"[A-Za-z0-9_./~+@:=,-]+")
_USER = re.compile(r"[a-z0-9_][a-z0-9_.-]*")
_VARIABLE = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)")
_GIT_BASH ="C:/Program Files/Git/bin/bash.exe"


@dataclass
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


class HostError(RuntimeError):
    """A command failed; the message holds the command and the stderr."""


class ConnectionLost(HostError):
    """ssh did not reach the host, or lost it: the command may have run or not."""


# the errors of the host (its connection, its file system, its programs), which can pass
HOST_ERRORS = (HostError, OSError, subprocess.SubprocessError)


@runtime_checkable
class Host(Protocol):
    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult: ...

    def write_text(self, path: str, text: str) -> None: ...

    def read_text(self, path: str) -> str: ...

    def exists(self, path: str) -> bool: ...

    def mkdir(self, path: str) -> None: ...

    def put(self, local: Path, remote: str) -> None: ...

    def get(self, remote: str, local: Path) -> None: ...

    def expand(self, path: str) -> str: ...


def check_safe_path(path: str, what: str = "path") -> str:
    """Return the path if it holds only safe characters (no space, quote, newline or '..' component)."""
    if not _SAFE_PATH.fullmatch(path) or ".." in path.split("/"):
        raise ValueError(f"{what} {path!r} has characters or a '..' component that are not allowed "
                         f"(use only A-Z a-z 0-9 _ . / ~ + @ : = , -)")
    return path


def _unique_sibling(target: Path) -> Path:
    """A new name beside `target`, for a copy that is renamed when complete."""
    # random, not the process number: in a container every process has the same number
    return target.with_name(f"{target.name}.part-{uuid.uuid4().hex[:8]}")


def _checked(command: str, result: CommandResult, check: bool) -> CommandResult:
    if check and result.returncode != 0:
        raise HostError(f"command failed (exit {result.returncode}): {command}\n{result.stderr.strip()}")
    return result


def _checked_ssh(command: str, result: CommandResult, check: bool) -> CommandResult:
    """As `_checked`, for ssh and scp: their exit status 255 raises ConnectionLost, also without `check`."""
    try:
        return _checked(command, result, check or result.returncode == 255)
    except HostError as exc:
        if result.returncode == 255:
            raise ConnectionLost(str(exc)) from None
        raise


def _decode(data: bytes | str | None) -> str:
    if data is None:
        return ""
    if isinstance(data, str):
        return data
    return data.decode("utf-8", errors="replace")


def _check_expandable(path: str) -> None:
    if not _EXPANDABLE.fullmatch(path):
        raise ValueError(f"path '{path}' has characters outside [A-Za-z0-9_./~$-] and cannot be expanded")


def _echo(host: Host, path: str, *, in_bash: bool = False) -> str:
    """The path as the shell of the host expands it; a variable that is not set, or is empty, is a HostError."""
    if re.search(r"\$(?![A-Za-z_])", path):
        raise HostError(f"path '{path}' has a '$' that starts no variable name: write $NAME or the folder itself")
    # ${NAME:?word} stops the shell with "NAME: word" when NAME is not set or is empty
    command = "echo " + _VARIABLE.sub(r"${\1:?zrt_unset}", path)
    if in_bash:    # the login shell of an account may be one that does not know this syntax
        command = f"bash -c {shlex.quote(command)}"
    result = host.run(command, check=False)
    if result.returncode != 0:
        unset = re.search(r"(\w+): zrt_unset", result.stderr)
        if unset:
            raise HostError(f"the variable {unset[1]} of the path '{path}' is not set, or is empty, on the host: set "
                            f"it there, or write the folder itself in your personal settings")
        raise HostError(f"command failed (exit {result.returncode}): echo {path}\n{result.stderr.strip()}")
    return result.stdout.strip()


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

    def get(self, remote: str, local: Path) -> None:
        """Copy a file or folder to `local`, through a sibling name, so that a partial copy never looks complete."""
        src, local = Path(remote), Path(local)
        local.parent.mkdir(parents=True, exist_ok=True)
        part = _unique_sibling(local)
        if src.is_dir():
            shutil.copytree(src, part)
        else:
            shutil.copy2(src, part)
        part.rename(local)

    def expand(self, path: str) -> str:
        _check_expandable(path)
        if "$" not in path and not path.startswith("~"):
            return path
        return _echo(self, path)


def files_are_here(host: Host) -> bool:
    """Whether the files of the runs lie on this computer, so that nothing is copied."""
    return isinstance(host, LocalHost) or getattr(host, "files_are_here", False)


class SshHost:
    """Commands run on Euler through the ssh command, with the person's own SSH agent."""

    def __init__(self, user: str, hostname: str = "euler.ethz.ch", ssh_auth_sock: str | None = None,
                 connect_timeout: int = 20) -> None:
        if not _USER.fullmatch(user):
            raise ValueError(f"ssh user '{user}' is not allowed (lower case letters, digits, _ . -; no leading -)")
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

    def _call(self, args: list[str], *, input: str | None = None, timeout: float | None = None,
              cwd: str | None = None) -> CommandResult:
        # Bytes in and out: text mode on Windows would turn every "\n" of the input into "\r\n".
        data = None if input is None else input.encode("utf-8")
        done = subprocess.run(args, input=data, capture_output=True, text=False, timeout=timeout,
                              env=self._env(), cwd=cwd)
        return CommandResult(done.returncode, _decode(done.stdout), _decode(done.stderr))

    def _options(self) -> list[str]:
        """No question to the person, and exit status 255 when the host does not answer.

        A connection can go silent in the middle of a call, for example when the network changes. Without the last two
        options, ssh and scp wait on; with them they end after about 2 minutes. The ssh server answers their messages
        itself, so a long command that prints nothing goes on.
        """
        return ["-o", "BatchMode=yes", "-o", f"ConnectTimeout={self.connect_timeout}",
                "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=3"]

    def _ssh_args(self, command: str) -> list[str]:
        return ["ssh", *self._options(), self.target, command]

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None, input: str | None = None) -> CommandResult:
        """Run the command on the host; the exit status 255 raises ConnectionLost also with `check=False`."""
        remote = f"bash -l -c {shlex.quote(command)}" if login_shell else command
        try:
            result = self._call(self._ssh_args(remote), input=input, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            # the arguments of ssh hold the account name, and the text of the error can reach a run record
            raise subprocess.TimeoutExpired(command, exc.timeout) from None
        # 255 is the exit status of ssh itself: the command may not have run
        return _checked_ssh(command, result, check)

    def write_text(self, path: str, text: str) -> None:
        folder = path.rsplit("/", 1)[0] if "/" in path else "."
        self.run(f"mkdir -p {shlex.quote(folder)} && cat > {shlex.quote(path)}", input=text)

    def read_text(self, path: str) -> str:
        return self.run(f"cat {shlex.quote(path)}").stdout

    def exists(self, path: str) -> bool:
        """True or False by `test -e`; an ssh failure (exit 255) raises ConnectionLost and is not read as 'absent'."""
        return self.run(f"test -e {shlex.quote(path)}", check=False).returncode == 0

    def mkdir(self, path: str) -> None:
        self.run(f"mkdir -p {shlex.quote(path)}")

    def _scp_base(self) -> list[str]:
        return ["scp", "-r", *self._options()]

    def put(self, local: Path, remote: str) -> None:
        # Modern scp speaks SFTP, which does not run the remote shell: no quoting, a safe path instead.
        check_safe_path(remote, "remote path")
        args = self._scp_base() + [str(local), f"{self.target}:{remote}"]
        _checked_ssh(" ".join(args), self._call(args), True)

    def get(self, remote: str, local: Path) -> None:
        """Copy a remote file or folder to `local`: into a sibling name first, renamed when the copy is complete.

        scp runs in the local parent folder with a relative target, because on Windows scp reads 'C:' as a host.
        """
        check_safe_path(remote, "remote path")
        local = Path(local)
        local.parent.mkdir(parents=True, exist_ok=True)
        part = _unique_sibling(local)
        args = self._scp_base() + [f"{self.target}:{remote}", part.name]
        _checked_ssh(" ".join(args), self._call(args, cwd=str(local.parent)), True)
        part.rename(local)

    def expand(self, path: str) -> str:
        _check_expandable(path)
        return _echo(self, path, in_bash=True)
