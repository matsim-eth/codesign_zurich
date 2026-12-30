"""The program inside the container: one experiment for the program outside (`zrt.container.outside`)."""
from __future__ import annotations

import argparse
import json
import os
import sys

from ..cli import make_host, run_command
from ..data import PersonalSettings
from .relay import RelayHost


def main() -> int:
    """Run the experiment of the start line; the channel is the old stdout and stdin."""
    requests = os.fdopen(os.dup(1), "w", encoding="utf-8", newline="\n")
    os.dup2(2, 1)      # every print goes to stderr, so it never mixes with the requests
    sys.stdout.reconfigure(line_buffering=True)
    sys.stdin.reconfigure(encoding="utf-8", newline="\n")
    start = json.loads(sys.stdin.readline())
    args = argparse.Namespace(**start["arguments"])
    settings = PersonalSettings.model_validate(start["settings"])

    def factory(name: str, settings: PersonalSettings, **options):
        if name == "game":
            return make_host(name, settings, **options)
        return RelayHost(requests, sys.stdin, start["files_are_here"])

    return run_command(args, settings, factory)


if __name__ == "__main__":
    raise SystemExit(main())
