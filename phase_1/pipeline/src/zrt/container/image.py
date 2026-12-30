"""The container image of zrt: its definition, its identity, and the two programs that run it (spec.tex, Container)."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from ..data import PersonalSettings

FOLDER = Path(__file__).resolve().parents[3] / "container"
FILES = ("Dockerfile", "requirements.lock")
APPTAINER = "ghcr.io/apptainer/apptainer@sha256:55b94a8aee7bcfc7942ce3b7124a96b438cc3996aa5f71736de3a905fb465738"


def image_id() -> str:
    """12 hex digits of a SHA-256 over the files that define the image: the same for every line end of a checkout."""
    digest = hashlib.sha256()
    for name in FILES:
        digest.update(name.encode() + b"\0" + (FOLDER / name).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()[:12]


def image_name() -> str:
    """The name of the image in Docker."""
    return f"zrt:{image_id()}"


def path_inside(path: Path | str) -> str:
    """The path in the container of an absolute path of this computer: `C:\\a\\b` is `/c/a/b`."""
    text = str(path)
    windows = re.match(r"[A-Za-z]:", text) is not None
    if windows or os.name == "nt":
        text = text.replace("\\", "/")
    if text.startswith("\\\\") or (os.name == "nt" and text.startswith("//")):
        raise ValueError(f"the container cannot use a folder on a network drive: {path}")
    drive, rest = (f"/{text[0].lower()}", text[2:]) if windows else ("", text)
    if "," in rest or ":" in rest:
        raise ValueError(f"the container cannot use a folder with a comma or a colon in its name: {path}")
    return drive + rest


def path_outside(path: str) -> Path:
    """The path on this computer of a path in the container: the inverse of `path_inside`."""
    drive = re.match(r"/([a-z])(?=/|$)", path)
    if os.name == "nt" and drive:
        return Path(f"{drive[1].upper()}:{path[2:] or '/'}")
    return Path(path)


@dataclass(frozen=True)
class Mount:
    """A folder of this computer that the container sees."""

    source: Path
    writable: bool = False

    @property
    def target(self) -> str:
        return path_inside(self.source)


def _fails(args: list[str]) -> bool:
    try:
        return subprocess.run(args, capture_output=True).returncode != 0
    except OSError:
        return True


class Docker:
    """The image runs with Docker, on a work computer."""

    def missing(self) -> str | None:
        """None when the image can run; otherwise what is missing and the command that repairs it."""
        if _fails(["docker", "version"]):
            return "Docker does not answer: start Docker Desktop, or the Docker service"
        if _fails(["docker", "image", "inspect", image_name()]):
            return f"the image {image_name()} is missing: build it with 'zrt container build'"
        return None

    def command(self, name: str, mounts: Sequence[Mount], env: dict[str, str]) -> list[str]:
        """The command that runs the program inside."""
        args = ["docker", "run", "--rm", "-i", "--init", "--network", "none", "--platform", "linux/amd64",
                "--name", name]
        if hasattr(os, "getuid"):      # the files of the run belong to the person, not to root
            args += ["--user", f"{os.getuid()}:{os.getgid()}", "--env", "HOME=/tmp"]
        for m in mounts:
            readonly = "" if m.writable else ",readonly"
            args += ["--mount", f"type=bind,source={m.source},target={m.target}{readonly}"]
        for key, value in env.items():
            args += ["--env", f"{key}={value}"]
        return args + [image_name(), "python", "-m", "zrt.container"]


class Apptainer:
    """The image runs with Apptainer from one file, on Euler."""

    def __init__(self, folder: Path) -> None:
        self.folder = Path(folder)

    @property
    def file(self) -> Path:
        return self.folder / f"zrt-{image_id()}.sif"

    def missing(self) -> str | None:
        """None when the image can run; otherwise what is missing and how to repair it."""
        if self.file.is_file():
            return None
        return f"the image file {self.file} is missing: copy it from a work computer (README, The container)"

    def command(self, name: str, mounts: Sequence[Mount], env: dict[str, str]) -> list[str]:
        """The command that runs the program inside; Apptainer gives the container no name."""
        args = ["apptainer", "exec", "--containall", "--pwd", "/"]
        for m in mounts:
            args += ["--bind", f"{m.source}:{m.target}:{'rw' if m.writable else 'ro'}"]
        for key, value in env.items():
            args += ["--env", f"{key}={value}"]
        return args + [str(self.file), "python", "-m", "zrt.container"]


def find_engine(settings: PersonalSettings) -> Docker | Apptainer:
    """The program that runs the image on this computer; ValueError when it cannot run the image."""
    engine: Docker | Apptainer
    if shutil.which("docker"):
        engine = Docker()
    elif shutil.which("apptainer"):
        engine = Apptainer(Path(settings.local_cache_dir).expanduser() / "container")
    else:
        raise ValueError("neither Docker nor Apptainer is installed: see README, The container")
    problem = engine.missing()
    if problem:
        raise ValueError(problem)
    return engine


def build(wheels: Path | None = None) -> str:
    """Build the image with Docker; return its name."""
    args = ["docker", "build", "--platform", "linux/amd64", "--build-arg", f"ID={image_id()}", "--tag", image_name()]
    if wheels is not None:
        args += ["--build-context", f"wheels={Path(wheels).resolve()}"]
    done = subprocess.run(args + [str(FOLDER)])
    if done.returncode != 0:
        raise RuntimeError(f"docker build failed (exit {done.returncode})")
    return image_name()


def write_sif(folder: Path) -> Path:
    """Write the image as one file for Apptainer into `folder`; return the file."""
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    name = f"zrt-{image_id()}.sif"
    script = f"cat > /tmp/zrt.tar && apptainer build --force /out/{name} docker-archive:/tmp/zrt.tar"
    save = subprocess.Popen(["docker", "save", image_name()], stdout=subprocess.PIPE)
    try:
        done = subprocess.run(["docker", "run", "-i", "--rm", "--privileged", "--network", "none", "--mount",
                               f"type=bind,source={folder},target=/out", "--entrypoint", "sh", APPTAINER, "-c", script],
                              stdin=save.stdout)
    finally:
        save.stdout.close()
        saved = save.wait()
    if done.returncode != 0 or saved != 0:
        raise RuntimeError(f"writing {folder / name} failed (docker save: exit {saved}, apptainer build: exit "
                           f"{done.returncode})")
    return folder / name
