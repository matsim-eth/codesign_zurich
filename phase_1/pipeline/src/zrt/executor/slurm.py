"""The Slurm job script of one run, and the reading of the answers of sacct."""
from __future__ import annotations

import re
import shlex
from datetime import datetime
from typing import TYPE_CHECKING, Literal

from zrt.data import PersonalSettings, RunFile

if TYPE_CHECKING:
    from zrt.builder.appliers import Override
    from zrt.builder.builder import RunFolder

JAVA_MODULES = ("stack/2024-06 gcc/12.2.0", "openjdk/25.0.2_10")  # spec, Euler facts; one module load each

SlurmState = Literal["pending", "running", "completed", "failed", "cancelled"]

_PATTERN = re.compile(r"^[A-Za-z0-9_.*?/-]+$")
_KEY = re.compile(r"^[A-Za-z0-9_.:-]+$")
_ACCOUNT = re.compile(r"^[A-Za-z0-9_.-]+$")
_TIME = re.compile(r"^(\d+-)?\d{1,2}:\d{2}:\d{2}$")

_FAILED = {"FAILED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE"}
_PENDING = {"PENDING", "REQUEUED", "CONFIGURING"}
_RUNNING = {"RUNNING", "COMPLETING", "SUSPENDED"}


def _q(text: str) -> str:
    """Double-quote a path for bash; the paths hold no quote, backslash, backtick or dollar sign."""
    if re.search(r'["\\`$]', text):
        raise ValueError(f"path '{text}' holds a character that is not allowed in a job script")
    return f'"{text}"'


def render_job_script(folder: RunFolder, run: RunFile, overrides: list[Override],
                      settings: PersonalSettings, scenario_dir: str) -> str:
    """The text of job.sbatch: Slurm header, modules, the java call with one override per line, the copy of outputs."""
    res = run.settings.resources
    account = res.share or settings.euler_share
    if not _ACCOUNT.match(account):
        raise ValueError(f"Slurm account '{account}' has characters that are not allowed")
    if not _TIME.match(res.time):
        raise ValueError(f"time '{res.time}' is not HH:MM:SS or D-HH:MM:SS")
    for pattern in run.settings.outputs_to_keep:
        if not _PATTERN.match(pattern) or ".." in pattern.split("/"):
            raise ValueError(
                f"outputs_to_keep pattern '{pattern}' is not allowed: use only A-Z a-z 0-9 _ . * ? / - "
                f"and no '..'"
            )
    root = folder.root
    out_var = f"$SCRATCH/zrt_runs/{folder.experiment}/{folder.run_id}/output"
    lines = [
        "#!/bin/bash",
        f"#SBATCH --job-name=zrt-{folder.run_id[:60]}",
        f"#SBATCH --account={account}",
        "#SBATCH --ntasks=1",
        f"#SBATCH --cpus-per-task={res.cpus}",
        f"#SBATCH --mem-per-cpu={res.mem_per_cpu_mb}M",
        f"#SBATCH --time={res.time}",
        f"#SBATCH --output={root}/slurm-%j.out",
        f"#SBATCH --error={root}/slurm-%j.err",
        "set -euo pipefail",
    ]
    lines += [f"module load {m}" for m in JAVA_MODULES]
    lines += [
        f'OUT="{out_var}"',
        f'mkdir -p "$OUT" {_q(root + "/work")} {_q(root + "/outputs")}',
        f"cd {_q(root + '/work')}",
        f"java -Djava.awt.headless=true -Xmx{res.java_heap_gb}g -jar {settings.jar_path} \\",
        f"  --config-path {_q(scenario_dir + '/' + run.scenario.config)} \\",
        '  --config:controller.outputDirectory "$OUT" \\',
    ]
    for o in overrides:
        if not _KEY.match(o.key):
            raise ValueError(f"override key '{o.key}' has characters that are not allowed")
        lines.append(f"  --config:{o.key} {shlex.quote(str(o.value))} \\")
    # the last java line has no continuation
    lines[-1] = lines[-1].removesuffix(" \\")
    for pattern in run.settings.outputs_to_keep:
        lines.append(
            f'for f in "$OUT"/{pattern}; do [ -e "$f" ] && cp -a "$f" {_q(root + "/outputs/")}; done || true'
        )
    return "\n".join(lines) + "\n"


def _parse_time(text: str) -> datetime | None:
    text = text.strip()
    if not text or text.lower() in ("unknown", "none", "n/a"):
        return None
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return None


def parse_sacct(text: str) -> tuple[str, datetime | None, datetime | None]:
    """The state, start and end of the first line of `sacct -n -P -o State,Start,End`; empty text gives ''."""
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("|")
        state = parts[0].strip()
        start = _parse_time(parts[1]) if len(parts) > 1 else None
        end = _parse_time(parts[2]) if len(parts) > 2 else None
        return state, start, end
    return "", None, None


def map_state(slurm_state: str) -> SlurmState:
    """Map a Slurm state to pending, running, completed, failed or cancelled; an empty state is pending."""
    words = slurm_state.strip().upper().split()
    if not words:
        return "pending"
    state = words[0].rstrip("+")
    if state == "COMPLETED":
        return "completed"
    if state.startswith("CANCELLED"):
        return "cancelled"
    if state in _FAILED:
        return "failed"
    if state in _PENDING:
        return "pending"
    if state in _RUNNING:
        return "running"
    raise ValueError(f"unknown Slurm state '{slurm_state}'")
