"""The game host: a `LocalHost` that plays the cluster, so that the real flow runs the test game (spec.tex, Test game).

It answers `sbatch`, `sacct`, `scancel` and the two git checks of the executor without a shell, and runs the game when
a job is submitted. Every other command goes to `LocalHost`.
"""
from __future__ import annotations

import fnmatch
import itertools
import logging
import os
import random
import re
import shlex
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

import yaml

from zrt.builder.matsim_config import MatsimConfig
from zrt.data import PersonalSettings, RunFile, from_yaml_text, write_text_atomic
from zrt.flow import inside_git_repository
from zrt.hosts import CommandResult, LocalHost

from .model import FLEET_FILE, PERSONS_FILE, GameFile, GameRun, load_game, simulate

log = logging.getLogger(__name__)

GAME_CODE_VERSION = "9a3e5c1d7b2f4a6081c3e5d7f9b1a3c5e7092b4d"   # what `git rev-parse HEAD` answers; run files use a prefix
GAME_MODEL_TAG = "game-v1"                                       # what `git describe --tags` answers
GAME_CONFIG = "game_config.xml"                                  # the scenario's config; it names the game file
GAME_FILE = "game.yaml"

_CONFIG_TEXT = f"""<?xml version="1.0" ?>
<config>
  <module name="game"><param name="gameFile" value="{GAME_FILE}" /></module>
</config>
"""


class GameHost(LocalHost):
    """Plays Euler for the game.

    `fail_fraction` makes that fraction of the jobs end in the state FAILED. Whether a job fails is a fixed function
    of `seed` and the run id, so that a stopped and resumed experiment fails the same runs as an uninterrupted one;
    the reference run never fails unless `fail_reference` is set (without it, no experiment can start).

    `stop_after=N` is an option of this test tool, to test a stop and a resume: after N jobs have been submitted,
    the next submission raises `KeyboardInterrupt`, as a crash or Ctrl-C would. The reference run counts as one job
    (the first), so `stop_after=1` stops at the first run of the first batch and `stop_after=0` at the reference
    run. The job that raises is not run.

    `state_dir`, if given, keeps the job table in files `<job id>.yaml` there, written atomically. A new host with the
    same folder (the resumed process) then answers `sacct` for the jobs of the earlier one and continues the job
    numbers. Each experiment needs its own folder (the command line uses `<local_cache_dir>/game/jobs/<experiment
    id>`): two hosts that share a folder number their jobs alike and overwrite each other's files. Without
    `state_dir`, the table lives in memory only.
    """

    def __init__(self, *, fail_fraction: float = 0.0, seed: int = 0, fail_reference: bool = False,
                 code_version: str = GAME_CODE_VERSION, model_tag: str = GAME_MODEL_TAG,
                 stop_after: int | None = None, state_dir: Path | None = None) -> None:
        super().__init__()
        if not 0.0 <= fail_fraction <= 1.0:
            raise ValueError("fail_fraction must be in [0, 1]")
        if stop_after is not None and stop_after < 0:
            raise ValueError("stop_after must be at least 0")
        self.fail_fraction = fail_fraction
        self.fail_reference = fail_reference
        self.code_version = code_version
        self.model_tag = model_tag
        self.seed = seed
        self.stop_after = stop_after
        self.state_dir = Path(state_dir) if state_dir is not None else None
        first_job = 1000
        if self.state_dir is not None and self.state_dir.is_dir():
            first_job = max([int(p.stem) for p in self.state_dir.glob("*.yaml") if p.stem.isdigit()] + [999]) + 1
        self._jobs = itertools.count(first_job)
        self._states: dict[str, tuple[str, datetime, datetime]] = {}
        self._games: dict[tuple[str, int], GameFile] = {}
        self.submitted: list[str] = []          # the run ids, in the order of submission

    # -- commands ----------------------------------------------------------------------------------------------

    def run(self, command: str, *, login_shell: bool = False, check: bool = True,
            timeout: float | None = None) -> CommandResult:
        try:
            parts = shlex.split(command)
        except ValueError:
            parts = []
        words = list(parts)
        while words and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=\S*", words[0]):   # drop VAR=value prefixes
            words.pop(0)
        if words[:2] == ["sbatch", "--parsable"] and len(words) == 3:
            return self._sbatch(words[2])
        if words[:2] == ["sacct", "-j"] and len(words) > 2:
            return self._sacct(words[2])
        if words[:1] == ["scancel"]:
            return CommandResult(0, "", "")
        if words[:1] == ["git"] and "rev-parse" in words and "HEAD" in words:
            return CommandResult(0, self.code_version + "\n", "")
        if words[:1] == ["git"] and "describe" in words and "--exact-match" in words:
            return CommandResult(0, self.model_tag + "\n", "")
        return super().run(command, login_shell=login_shell, check=check, timeout=timeout)

    def expand(self, path: str) -> str:
        """Expand `~` and environment variables in Python; a Windows path is given with forward slashes."""
        return os.path.expandvars(os.path.expanduser(path)).replace("\\", "/")

    # -- the cluster -------------------------------------------------------------------------------------------

    def _game_for(self, root: Path) -> GameFile:
        """The game file that the scenario's config of the run folder names (module game, parameter gameFile)."""
        info = yaml.safe_load(self.read_text(f"{root.as_posix()}/build_info.yaml")) or {}
        config = Path(info["config"])
        value = MatsimConfig.from_text(self.read_text(config.as_posix())).get("game", "gameFile")
        if value is None:
            raise ValueError(f"the config {config} has no parameter game.gameFile")
        path = (config.parent / value).resolve()
        key = (str(path), path.stat().st_mtime_ns)
        if key not in self._games:
            self._games[key] = load_game(path)
        return self._games[key]

    def _sbatch(self, script: str) -> CommandResult:
        root = Path(script).parent
        run = from_yaml_text(self.read_text(f"{root.as_posix()}/run_file.yaml"), RunFile)
        if self.stop_after is not None and len(self.submitted) >= self.stop_after:
            raise KeyboardInterrupt(f"the game host stops after {self.stop_after} jobs (stop_after)")
        job = str(next(self._jobs))
        self.submitted.append(run.run_id)
        start = datetime.now(timezone.utc)
        error = None
        draw = random.Random(f"{self.seed}:{run.run_id}").random()       # a function of the seed and the run id
        if draw < self.fail_fraction and (self.fail_reference or not run.is_reference):
            error = "the game host made this job fail (fail_fraction)"
        else:
            try:
                self._play(root, run)
            except Exception as exc:  # a job that cannot run ends in the state FAILED, as on the cluster
                error = f"{type(exc).__name__}: {exc}"
        if error is not None:
            log.warning("game job %s of run %s failed: %s", job, run.run_id, error)
            self.write_text(f"{root.as_posix()}/slurm-{job}.err", error + "\n")
        self._states[job] = ("FAILED" if error else "COMPLETED", start, datetime.now(timezone.utc))
        self._save_job(job)
        return CommandResult(0, job + "\n", "")

    def _save_job(self, job: str) -> None:
        if self.state_dir is not None:
            state, start, end = self._states[job]
            write_text_atomic(self.state_dir / f"{job}.yaml",
                              yaml.safe_dump({"state": state, "start": start.isoformat(), "end": end.isoformat()}))

    def _load_job(self, job: str) -> None:
        path = None if self.state_dir is None else self.state_dir / f"{job}.yaml"
        if path is not None and path.is_file():
            d = yaml.safe_load(path.read_text(encoding="utf-8"))
            self._states[job] = (d["state"], datetime.fromisoformat(d["start"]), datetime.fromisoformat(d["end"]))

    def _play(self, root: Path, run: RunFile) -> None:
        """Run the game on a run folder; write the kept output files into `<run folder>/outputs/`."""
        sim = simulate(self._game_for(root), GameRun.from_run_file(run))
        keep = run.settings.outputs_to_keep
        out = root / "outputs"
        out.mkdir(parents=True, exist_ok=True)
        for name, table in ((PERSONS_FILE, sim.persons), (FLEET_FILE, sim.fleet)):
            if any(fnmatch.fnmatchcase(name, pattern) for pattern in keep):
                table.to_csv(out / name, index=False, lineterminator="\n")

    def _sacct(self, job: str) -> CommandResult:
        if job not in self._states:
            self._load_job(job)
        if job not in self._states:
            return CommandResult(1, "", f"sacct: error: Invalid job id specified: {job}")
        state, start, end = self._states[job]
        fmt = "%Y-%m-%dT%H:%M:%S"
        return CommandResult(0, f"{state}|{start.strftime(fmt)}|{end.strftime(fmt)}\n", "")


# -- the set-up of a game experiment --------------------------------------------------------------------------

def game_root(settings: PersonalSettings) -> Path:
    """The folder of the game's runs, model stand-in and results: `<local_cache_dir>/game`."""
    return Path(settings.local_cache_dir).expanduser() / "game"


def prepare_game(settings: PersonalSettings, experiment_file: Path) -> PersonalSettings:
    """The personal settings for a game experiment, with the folders made.

    The runs, the stand-in of the model clone and the results go under `<local_cache_dir>/game`, which must lie
    outside every git repository. The game file is the file `game.yaml` beside the experiment file; it is copied
    into the scenario folder, next to a config that names it.
    """
    root = game_root(settings)
    if inside_git_repository(root):
        raise ValueError(f"the game folder {root} is inside a git repository; set local_cache_dir in your "
                         f"personal settings to a folder outside every repository")
    scenario = root / "model" / "scenario"
    scenario.mkdir(parents=True, exist_ok=True)
    source = Path(experiment_file).parent / GAME_FILE
    if not source.is_file():
        raise FileNotFoundError(f"the game file {source} is missing: it must lie beside the experiment file")
    target = scenario / GAME_FILE
    if not target.is_file() or target.read_bytes() != source.read_bytes():
        tmp = target.with_name(f".{target.name}.{uuid.uuid4().hex[:8]}.tmp")   # atomic: parallel experiments share it
        shutil.copyfile(source, tmp)
        os.replace(tmp, target)
    config = scenario / GAME_CONFIG
    if not config.is_file() or config.read_text(encoding="utf-8") != _CONFIG_TEXT:
        write_text_atomic(config, _CONFIG_TEXT)
    return settings.model_copy(update={
        "runs_root": (root / "runs").as_posix(),
        "scenario_dir": scenario.as_posix(),
        "results_store_dir": (root / "results").as_posix(),
    })
