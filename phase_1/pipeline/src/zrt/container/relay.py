"""The channel between the program in the container and the program outside: one JSON object per line."""
from __future__ import annotations

import json
import subprocess
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from typing import TextIO

from ..hosts import CommandResult, ConnectionLost, Host, HostError

_CALLS = ("run", "write_text", "read_text", "exists", "mkdir", "put", "get", "expand")    # the methods of Host
_ERRORS = {"ValueError": ValueError, "FileNotFoundError": FileNotFoundError, "OSError": OSError,
           "ConnectionLost": ConnectionLost}


class RelayHost:
    """The host of the program inside: every call is made by the program outside, with its own host."""

    def __init__(self, requests: TextIO, answers: TextIO, files_are_here: bool) -> None:
        self.requests = requests
        self.answers = answers
        self.files_are_here = files_are_here
        self._number = 0

    def _ask(self, call: str, **arguments):
        """Send one call and return its value, or raise its error."""
        # SystemExit is not an Exception: the executor does not record the runs as failed when the channel is closed
        closed = SystemExit("the program outside the container has ended")
        self._number += 1
        try:
            self.requests.write(json.dumps({"number": self._number, "call": call, "arguments": arguments}) + "\n")
            self.requests.flush()
        except OSError:
            raise closed from None
        while True:
            line = self.answers.readline()
            if not line:
                raise closed
            answer = json.loads(line)
            if answer["number"] != self._number:      # the answer of a call that Ctrl-C ended
                continue
            if "error" in answer:
                if answer["error"] == "TimeoutExpired":
                    raise subprocess.TimeoutExpired(arguments.get("command", call), arguments.get("timeout"))
                raise _ERRORS.get(answer["error"], HostError)(answer["message"])
            return answer["value"]

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult:
        return CommandResult(**self._ask("run", command=command, login_shell=login_shell, check=check,
                                         timeout=timeout))

    def write_text(self, path: str, text: str) -> None:
        self._ask("write_text", path=path, text=text)

    def read_text(self, path: str) -> str:
        return self._ask("read_text", path=path)

    def exists(self, path: str) -> bool:
        return self._ask("exists", path=path)

    def mkdir(self, path: str) -> None:
        self._ask("mkdir", path=path)

    def put(self, local: Path, remote: str) -> None:
        self._ask("put", local=str(local), remote=remote)

    def get(self, remote: str, local: Path) -> None:
        self._ask("get", remote=remote, local=str(local))

    def expand(self, path: str) -> str:
        return self._ask("expand", path=path)


def answer(host: Host, line: str, local: Callable[[str], Path]) -> str:
    """One answer line for one request line, made with `host`; `local` gives the path of this computer."""
    request = json.loads(line)
    reply: dict = {"number": request["number"]}
    try:
        if request["call"] not in _CALLS:
            raise ValueError(f"'{request['call']}' is not a call of a host")
        arguments = dict(request["arguments"])
        if "local" in arguments:
            arguments["local"] = local(arguments["local"])
        value = getattr(host, request["call"])(**arguments)
        reply["value"] = asdict(value) if isinstance(value, CommandResult) else value
    except Exception as exc:  # every error of the host goes to the program inside
        reply.update(error=type(exc).__name__, message=str(exc))
    return json.dumps(reply)
