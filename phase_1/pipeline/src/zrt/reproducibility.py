"""What a seeded search needs to repeat to the last bit: fixed numerical libraries, and a record of the platform.

The number of threads and the instruction set of the processor change the last bits of the arithmetic, and these can
change the next batch of the optimiser. The libraries read their settings when they load: `fix_settings` runs when
the package is imported, before numpy, SciPy and PyTorch. These settings do not make the vector library of Intel MKL
equal on all processors: `fix_vector_functions` replaces it when the search is imported. The module itself imports only
the standard library.
"""
from __future__ import annotations

import hashlib
import os
import platform
import subprocess
import sys
import warnings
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
# the parts of the package that compute nothing of a search: the command line, the report, the start of the container
_NOT_IN_DIGEST = ("__main__.py", "cli.py", "report.py", "container/")
_loaded_too_early: list[str] = []         # the libraries that were loaded before the settings were fixed
_replaced: list[object] = []              # keeps the replaced functions of PyTorch in force


def fix_settings() -> None:
    """Set the environment variables that fix the numerical libraries, over whatever the shell set."""
    values = {name: "1" for name in _THREADS}
    if _X86_64:
        values.update(_INSTRUCTIONS)
        os.environ.pop("NPY_ENABLE_CPU_FEATURES", None)     # numpy refuses to load with both variables set
    if any(os.environ.get(name) != value for name, value in values.items()):
        _loaded_too_early.extend(m for m in _LIBRARIES if m in sys.modules and m not in _loaded_too_early)
    os.environ.update(values)


def _vector_functions() -> dict[str, object]:
    """The functions that PyTorch computes with Intel MKL's vector library, as its header ATen/cpu/vml.h lists them,
    each with its replacement; `trunc`, which is also in that list, has no rounding."""
    import numpy as np
    from scipy import special

    return {"acos": np.arccos, "asin": np.arcsin, "atan": np.arctan, "cos": np.cos, "erf": special.erf,
            "erfc": special.erfc, "erfinv": special.erfinv, "exp": np.exp, "log": np.log, "log10": np.log10,
            "log2": np.log2, "sin": np.sin, "sqrt": np.sqrt, "tan": np.tan, "tanh": np.tanh}


def fix_vector_functions() -> None:
    """Make PyTorch compute the functions of `_vector_functions` with numpy and SciPy.

    With Intel MKL's vector library, their last digit differs between processors of Intel and of AMD, also with
    MKL_CBWR=COMPATIBLE. Nothing changes where PyTorch has no Intel MKL.
    """
    import numpy as np
    import torch

    if _replaced or not torch.backends.mkl.is_available():
        return
    library = torch.library.Library("aten", "IMPL")
    for name, function in _vector_functions().items():
        def into(x, *, out, function=function):
            if out.shape != x.shape:
                out.resize_(x.shape)
            with np.errstate(all="ignore"):       # as PyTorch: nan and inf without a warning
                if x.dtype == out.dtype == torch.float64:
                    function(x.detach().numpy(), out=out.detach().numpy())
                else:
                    values = x.detach() if x.is_complex() else x.detach().to(torch.float64)
                    out.copy_(torch.from_numpy(np.asarray(function(values.numpy()))))
            return out

        def new(x, into=into):
            # the result is in memory of PyTorch, with the layout and the type that PyTorch gives it
            whole = not (x.is_floating_point() or x.is_complex())
            return into(x, out=torch.empty_like(x, dtype=torch.get_default_dtype() if whole else None))

        def in_place(x, into=into):
            return into(x, out=x)

        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=".*operators may also be overridden", category=UserWarning)
            for form, kernel in (("", new), ("_", in_place), (".out", into)):
                library.impl(name + form, kernel, "CPU")
    _replaced.append(library)


def run_seed(base: int, number: int | str) -> int:
    """The random seed of run `number` of an experiment whose settings have the seed `base`: 48 bits of a hash.

    MATSim starts the random numbers of iteration i from seed + i. So the runs of two close seeds would share random
    numbers, shifted by some iterations. The seeds of this function are far from each other.
    """
    return int.from_bytes(hashlib.sha256(f"{base}:{number}".encode()).digest()[:6], "big")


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
    """12 hex digits of a SHA-256 over the Python files of `folder` that compute a search.

    The digits are the same for every line end of a checkout.
    """
    digest = hashlib.sha256()
    for name, path in sorted((p.relative_to(folder).as_posix(), p) for p in folder.rglob("*.py")):
        if not name.startswith(_NOT_IN_DIGEST):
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
