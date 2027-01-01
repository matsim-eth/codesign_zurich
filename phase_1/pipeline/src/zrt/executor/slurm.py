"""The Slurm job script of one run, and the reading of the answers of sacct."""
from __future__ import annotations

import re
import shlex
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Literal

from zrt.builder.appliers import RUNNER_OPTION_NAME
from zrt.data import PersonalSettings, RunFile
from zrt.hosts import check_safe_path

if TYPE_CHECKING:
    from zrt.builder.appliers import Override, RunnerOption
    from zrt.builder.builder import RunFolder

JAVA_MODULES = ("stack/2024-06 gcc/12.2.0", "openjdk/25.0.2_10")  # spec, Euler facts; one module load each

SlurmState = Literal["pending", "running", "completed", "failed", "cancelled"]

_PATTERN = re.compile(r"[A-Za-z0-9_.*?/-]+")
_KEY = re.compile(r"[A-Za-z0-9_.:-]+")
_ACCOUNT = re.compile(r"[A-Za-z0-9_.-]+")
_TIME = re.compile(r"(\d+-)?\d{1,2}:\d{2}:\d{2}")
_BUILT_AT = re.compile(r"[0-9TZ:.+-]+")

_FAILED = {"FAILED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE"}
_PENDING = {"PENDING", "REQUEUED", "CONFIGURING"}
_RUNNING = {"RUNNING", "COMPLETING", "SUSPENDED"}


_JAR = re.compile(r"[A-Za-z0-9_./~$-]+")


def _q(text: str) -> str:
    """Double-quote a path for bash; the paths hold no quote, backslash, backtick, dollar sign or line break."""
    if re.search(r'["\\`$\r\n]', text):
        raise ValueError(f"path {text!r} holds a character that is not allowed in a job script")
    return f'"{text}"'


def _no_break(text: str, what: str) -> None:
    if "\n" in text or "\r" in text:
        raise ValueError(f"{what} holds a line break, which is not allowed in a job script")


def _job_name(run_id: str) -> str:
    return f"zrt-{run_id[:60]}"


def render_job_script(folder: RunFolder, run: RunFile, overrides: list[Override],
                      settings: PersonalSettings, scenario_dir: str,
                      options: list[RunnerOption] | None = None, built_at: str | None = None) -> str:
    """The text of job.sbatch: Slurm header, modules, the java call with one override or runner option per line,
    the copy of outputs. `built_at`, the build time of the folder, becomes the comment of the job."""
    res = run.settings.resources
    account = res.share or settings.euler_share
    if not _ACCOUNT.fullmatch(account):
        raise ValueError(f"Slurm account '{account}' has characters that are not allowed")
    if not _TIME.fullmatch(res.time):
        raise ValueError(f"time '{res.time}' is not HH:MM:SS or D-HH:MM:SS")
    if built_at is not None and not _BUILT_AT.fullmatch(built_at):
        raise ValueError(f"built_at {built_at!r} is not a time")
    for pattern in run.settings.outputs_to_keep:
        # a pattern is relative to the output folder of the job: it names no file outside it
        if not _PATTERN.fullmatch(pattern) or pattern.startswith("/") or ".." in pattern.split("/"):
            raise ValueError(
                f"outputs_to_keep pattern '{pattern}' is not allowed: use only A-Z a-z 0-9 _ . * ? / - , "
                f"not empty, no leading '/' and no '..'"
            )
    root = folder.root
    check_safe_path(root, "run folder")  # the root enters the #SBATCH lines
    jar = settings.jar_path
    if not _JAR.fullmatch(jar) or ".." in jar.split("/"):
        raise ValueError(f"jar_path {jar!r} is not allowed: use only A-Z a-z 0-9 _ . / ~ $ - and no '..'")
    config = run.scenario.config
    if ".." in config.split("/"):
        raise ValueError(f"scenario.config {config!r} has a '..' component")
    for text, what in [(scenario_dir, "scenario_dir"), (config, "scenario.config")]:
        _no_break(text, what)
    for o in overrides:
        _no_break(str(o.value), f"value of override '{o.key}'")
    options = options or []
    for p in options:  # the builder checks both too
        if not RUNNER_OPTION_NAME.fullmatch(p.name):
            raise ValueError(f"runner option {p.name!r} is not allowed in a job script")
        _no_break(str(p.value), f"value of runner option '{p.name}'")
    # one new output folder per job: MATSim stops when its output folder is not empty
    out_var = f"$SCRATCH/zrt_runs/{folder.experiment}/{folder.run_id}/output-$SLURM_JOB_ID"
    lines = [
        "#!/bin/bash",
        f"#SBATCH --job-name={_job_name(folder.run_id)}",
        *([] if built_at is None else [f"#SBATCH --comment={built_at}"]),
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
        f"java -Djava.awt.headless=true -Xmx{res.java_heap_gb}g -jar {jar} \\",
        f"  --config-path {_q(scenario_dir + '/' + run.scenario.config)} \\",
        '  --config:controller.outputDirectory "$OUT" \\',
    ]
    for o in overrides:
        if not _KEY.fullmatch(o.key):
            raise ValueError(f"override key '{o.key}' has characters that are not allowed")
        lines.append(f"  --config:{o.key} {shlex.quote(str(o.value))} \\")
    lines += [f"  --{p.name} {shlex.quote(str(p.value))} \\" for p in options]
    # the last java line has no continuation
    lines[-1] = lines[-1].removesuffix(" \\")
    for pattern in run.settings.outputs_to_keep:
        # the folders below $OUT are kept: ITERS/it.1/x.csv lands in outputs/ITERS/it.1/x.csv (no cp --parents,
        # which the cp of macOS does not have). With set -e, a failed mkdir or cp ends the job with an error;
        # the two are not joined by &&, which would hide a failed mkdir. A pattern without match copies nothing.
        dest = _q(root + "/outputs/")
        lines.append(
            f'cd "$OUT" && for f in {pattern}; do if [ -e "$f" ]; then mkdir -p {dest}"$(dirname "$f")"; '
            f'cp -a "$f" {dest}"$f"; fi; done'
        )
    return "\n".join(lines) + "\n"


def _parse_time(text: str) -> datetime | None:
    """A time of sacct as an aware datetime in UTC: a naive time is taken as UTC (sacct runs with TZ=UTC)."""
    text = text.strip()
    if not text or text.lower() in ("unknown", "none", "n/a"):
        return None
    try:
        t = datetime.fromisoformat(text)
    except ValueError:
        return None
    return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)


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
