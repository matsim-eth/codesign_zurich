"""What a seeded search needs to repeat to the last bit: fixed numerical libraries, and a record of the platform.

The number of threads and the instruction set of the processor change the last bits of the arithmetic, and these can
change the next batch of the optimiser. The libraries read their settings when they load: `fix_settings` runs when
the package is imported, before numpy, SciPy and PyTorch. Only the standard library is imported here.
"""
from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import sys
from importlib import metadata
from pathlib import Path

_X86_64 = platform.machine().lower() in {"amd64", "x86_64"}
_THREADS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
_INSTRUCTIONS = {
    "ATEN_CPU_CAPABILITY": "default",     # PyTorch: its oldest supported instruction set
    "MKL_CBWR": "COMPATIBLE",             # Intel MKL inside PyTorch: one code path on Intel and compatible processors
    "OPENBLAS_CORETYPE": "Prescott",      # OpenBLAS inside numpy and SciPy: its oldest x86-64 core
    "OPENBLAS_L2_SIZE": "256",            # OpenBLAS: block sizes that do not depend on the cache of the processor
    # numpy's own loops; nothing older than FMA3: a baseline name can make the import of numpy fail
    "NPY_DISABLE_CPU_FEATURES": "FMA3,AVX2,AVX512F,AVX512CD,AVX512_SKX,AVX512_CLX,AVX512_CNL,AVX512_ICL,AVX512_SPR,"
                                "X86_V3,X86_V4",
}
_LIBRARIES = ("numpy", "scipy", "torch")
_loaded_too_early: list[str] = []         # the libraries that were loaded before the settings were fixed


def fix_settings() -> None:
    """Set the environment variables that fix the numerical libraries, over whatever the shell set."""
    values = {name: "1" for name in _THREADS}
    if _X86_64:
        values.update(_INSTRUCTIONS)
        os.environ.pop("NPY_ENABLE_CPU_FEATURES", None)     # numpy refuses to load with both variables set
    if any(os.environ.get(name) != value for name, value in values.items()):
        _loaded_too_early.extend(m for m in _LIBRARIES if m in sys.modules and m not in _loaded_too_early)
    os.environ.update(values)


def _processor() -> str:
    """The model name of the processor."""
    name = platform.processor()
    if platform.system() == "Linux":
        try:
            lines = Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        name = next((l.partition(":")[2].strip() for l in lines if l.startswith("model name")), "")
    return name or "unknown"


def platform_record() -> dict[str, str]:
    """The computer as far as it matters for the arithmetic; the host name is never part of it."""
    system = platform.system()
    if system == "Windows":
        system = f"Windows {platform.version()}"
    elif system == "Linux":
        system = f"Linux, {' '.join(platform.libc_ver())}"
    elif system == "Darwin":
        system = f"macOS {platform.mac_ver()[0]}"
    if _loaded_too_early:
        settings = f"not fixed: {', '.join(_loaded_too_early)} loaded before zrt"
    else:
        settings = f"one thread, {'baseline instruction set' if _X86_64 else 'instruction set of the processor'}"
    return {"system": system, "machine": "x86-64" if _X86_64 else platform.machine(), "processor": _processor(),
            "numerical_settings": settings,
            **({"container": os.environ["ZRT_IMAGE"]} if "ZRT_IMAGE" in os.environ else {})}


def _digest(folder: Path) -> str:
    """12 hex digits of a SHA-256 over the Python files of `folder`: the same for every line end of a checkout."""
    digest = hashlib.sha256()
    for name, path in sorted((p.relative_to(folder).as_posix(), p) for p in folder.rglob("*.py")):
        digest.update(name.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()[:12]


def _commit(folder: Path) -> str:
    """The git commit of `folder`, with "+changes" when it has changes; "unknown" without git or a checkout."""
    def git(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, check=True,
                              timeout=30).stdout.strip()

    try:
        head = git("rev-parse", "--short=9", "HEAD")
        changes = git("status", "--porcelain", "--", ".")
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return f"{head}+changes" if changes else head


def code_commit() -> str:
    """The git commit of the code: ZRT_COMMIT when it is set, otherwise the commit of the package's checkout."""
    return os.environ.get("ZRT_COMMIT") or _commit(Path(__file__).resolve().parent)


def library_versions() -> dict[str, str]:
    """The versions of the code that computes a search. `commit` is information for a reader only."""
    def installed(name: str) -> str:
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            return "missing"

    try:
        import torch      # its own version names the build, such as +cpu
        torch_version = str(torch.__version__)
    except ImportError:
        torch_version = "missing"
    package = Path(__file__).resolve().parent
    return {"python": platform.python_version(), "zrt": _digest(package), "commit": code_commit(),
            "torch": torch_version,
            **{name: installed(name) for name in ("botorch", "gpytorch", "linear_operator", "numpy", "scipy",
                                                  "pandas")}}


def platform_changes(old: dict[str, str], new: dict[str, str]) -> list[str]:
    """The entries that decide the arithmetic and differ; `processor` and `commit` are information only."""
    return [f"{key}: {old.get(key, 'nothing')} -> {new.get(key, 'nothing')}" for key in {**old, **new}
            if key not in ("processor", "commit") and old.get(key) != new.get(key)]
