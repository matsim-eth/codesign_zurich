"""A seeded search repeats to the last digit, whatever the shell sets (zrt.reproducibility)."""
from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

from zrt import reproducibility as rp

TESTS = Path(__file__).resolve().parent
SRC = TESTS.parent / "src"
X86_64 = rp.platform_record()["machine"] == "x86-64"
FIXED = (*rp._THREADS, *rp._INSTRUCTIONS)


def _start(script: str, **settings: str) -> subprocess.Popen:
    """A new Python process with these numerical settings in its shell, and none of those of this process."""
    env = {k: v for k, v in os.environ.items() if k not in FIXED}
    env.update(settings, PYTHONPATH=os.pathsep.join([str(SRC), str(TESTS)]))
    return subprocess.Popen([sys.executable, "-c", script], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True)


def _output(process: subprocess.Popen) -> dict:
    """The JSON on the last line of the output of a process of `_start`."""
    out, err = process.communicate(timeout=900)
    assert process.returncode == 0, err
    return json.loads(out.splitlines()[-1])


EFFECT = """
import json, os
import zrt
import numpy, scipy.linalg, torch
try:
    from numpy._core import _multiarray_umath as core
except ImportError:
    from numpy.core import _multiarray_umath as core
try:
    from threadpoolctl import threadpool_info
    openblas = [(p["num_threads"], p.get("architecture")) for p in threadpool_info()
                if p["internal_api"] == "openblas"]
except ImportError:
    openblas = None
print(json.dumps({"threads": torch.get_num_threads(), "capability": torch.backends.cpu.get_cpu_capability(),
                  "openblas": openblas, "l2": os.environ.get("OPENBLAS_L2_SIZE"),
                  "features": {f: core.__cpu_features__[f] for f in ("FMA3", "AVX2", "X86_V3")
                               if f in core.__cpu_dispatch__},      # numpy 2.4 has X86_V3 for the other two
                  "record": zrt.reproducibility.platform_record()}))
"""


def test_the_settings_of_the_shell_are_overwritten():
    pytest.importorskip("torch")
    got = _output(_start(EFFECT, OMP_NUM_THREADS="4", MKL_CBWR="AVX2", OPENBLAS_CORETYPE="Haswell",
                         OPENBLAS_L2_SIZE="1024", ATEN_CPU_CAPABILITY="avx2"))
    assert got["threads"] == 1
    assert got["record"]["numerical_settings"].startswith("one thread")
    if not X86_64:
        return
    assert got["capability"] == "DEFAULT"
    assert got["features"] and not any(got["features"].values()), got["features"]
    assert got["l2"] == "256"      # no library reports the block size that follows from it
    if got["openblas"] is None:
        pytest.skip("threadpoolctl is missing: the threads and the core of OpenBLAS are not checked")
    # OpenBLAS reports Katmai for its Prescott kernels; it ignores an unknown core name without a word
    for threads, architecture in got["openblas"]:
        assert threads == 1 and architecture in ("Katmai", "Prescott")


FUNCTIONS = """
import json, os, warnings
import zrt
import numpy as np, torch
if "WITHOUT_MKL" in os.environ:
    torch.backends.mkl.is_available = lambda: False
warnings.simplefilter("error")
import zrt.search
rp = zrt.reproducibility
x = torch.linspace(0.01, 0.99, 600, dtype=torch.float64).reshape(20, 30)
wrong = []
for name, function in (rp._vector_functions() if rp._replaced else {}).items():
    f, exact = getattr(torch, name), torch.from_numpy(function(x.numpy()))
    y = x.clone()
    getattr(y, name + "_")()
    given = torch.empty(0, dtype=torch.float64)
    f(x, out=given)
    z = x[0, :5].clone().requires_grad_(True)
    checks = [torch.equal(f(x), exact), torch.equal(y, exact), torch.equal(given, exact),
              torch.equal(f(x.T), exact.T), f(x.T).stride() == x.T.stride(), f(x[0, 0]).shape == (),
              f(x[:0]).shape == (0, 30), f(x.float()).dtype == torch.float32, f(torch.tensor([0, 1])).is_floating_point(),
              torch.autograd.gradcheck(f, z), torch.equal(torch.func.vmap(f)(x), exact)]
    if name != "erfinv":      # not defined for complex numbers, neither in PyTorch nor in SciPy
        c = torch.complex(x[0], x[1])
        checks.append(torch.equal(f(c), torch.from_numpy(function(c.numpy()))))
    if not all(checks):
        wrong.append([name, checks])
odd = torch.tensor([-1.0, 0.0], dtype=torch.float64)
print(json.dumps({"mkl": torch.backends.mkl.is_available(), "replaced": len(rp._replaced), "wrong": wrong,
                  "log": [str(v) for v in torch.log(odd).tolist()]}))
"""


def test_the_vector_functions_of_pytorch_are_those_of_numpy_and_scipy():
    pytest.importorskip("botorch")
    here, without_mkl = (_output(p) for p in [_start(FUNCTIONS), _start(FUNCTIONS, WITHOUT_MKL="1")])
    assert here["log"] == without_mkl["log"] == ["nan", "-inf"]
    assert here["replaced"] == (1 if here["mkl"] else 0) and here["wrong"] == []
    assert without_mkl["replaced"] == 0      # as on a computer with an Apple processor: nothing to replace


def test_a_library_loaded_before_zrt_is_recorded():
    script = "import json, numpy, zrt; print(json.dumps(zrt.reproducibility.platform_record()))"
    assert _output(_start(script))["numerical_settings"] == "not fixed: numpy loaded before zrt"


SEARCH = """
import zrt
from test_search import toy_domains, toy_simulator
from zrt.data import SearchSettings
from zrt.search import SearchDriver

settings = SearchSettings(epsilon=0.02, budget_runs=16, initial_policies=3, initial_responses=2, batch_policies=2,
                          batch_responses=2, seed=1, reserve=2)
log, simulate = toy_simulator()
result = SearchDriver(toy_domains(), settings, simulate, ["F1", "F2"], ["G1"], "toy", num_restarts=2,
                      raw_samples=32, n_candidates=128).run()
print(result.model_dump_json())
"""


def test_a_seeded_search_gives_the_same_result_whatever_the_shell_sets():
    pytest.importorskip("botorch")
    one = _start(SEARCH, PYTHONHASHSEED="1", OMP_NUM_THREADS="4", MKL_NUM_THREADS="4", OPENBLAS_NUM_THREADS="4",
                 ATEN_CPU_CAPABILITY="avx2", MKL_CBWR="AVX2", OPENBLAS_CORETYPE="Haswell",
                 OPENBLAS_L2_SIZE="1024")
    two = _start(SEARCH, PYTHONHASHSEED="2", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2",
                 MKL_CBWR="SSE4_2", OPENBLAS_CORETYPE="Nehalem")
    a, b = _output(one), _output(two)
    # 6 runs of the first design, two batches of 4 that the optimiser chooses, 2 runs of the reserve
    assert len(a["evaluations"]) == 16 and a["method"]["reserve_runs"] == 2 and a["policies"]
    for key in a:
        assert a[key] == b[key], key


def test_a_step_seeds_the_random_module_of_python():
    pytest.importorskip("torch")
    pytest.importorskip("botorch")
    from zrt.data import SearchSettings
    from zrt.search import SearchDriver

    from test_search import toy_domains

    driver = SearchDriver(toy_domains(), SearchSettings(epsilon=0.02, budget_runs=1), lambda p: [], ["F1"], [], "toy")

    def draw(step: int) -> list[int]:
        driver._reseed(step)
        return random.sample(range(10**6), 5)

    assert draw(0) == draw(0) and draw(1) == draw(1)
    assert draw(0) != draw(1)


def test_the_digest_ignores_line_ends_and_sees_a_change(tmp_path):
    for name, end in (("lf", b"\n"), ("crlf", b"\r\n")):
        (tmp_path / name / "sub").mkdir(parents=True)
        (tmp_path / name / "a.py").write_bytes(b"x = 1" + end)
        (tmp_path / name / "sub" / "b.py").write_bytes(b"y = 2" + end + b"z = 3" + end)
    first = rp._digest(tmp_path / "lf")
    assert len(first) == 12 and first == rp._digest(tmp_path / "crlf")
    (tmp_path / "lf" / "sub" / "b.py").write_bytes(b"y = 3\nz = 3\n")
    assert rp._digest(tmp_path / "lf") != first


def test_the_digest_leaves_out_the_parts_that_compute_nothing_of_a_search(tmp_path):
    outside = ["__main__.py", "cli.py", "report.py", "container/outside.py"]
    inside = ["flow.py", "search/driver.py", "metrics/core.py"]
    for name in outside + inside:
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("x = 1\n")
    first = rp._digest(tmp_path)
    for name in outside:
        (tmp_path / name).write_text("x = 2\n")
        assert rp._digest(tmp_path) == first, name
    seen = {first}
    for name in inside:
        (tmp_path / name).write_text("x = 2\n")
        seen.add(rp._digest(tmp_path))
    assert len(seen) == 1 + len(inside)
    package = Path(rp.__file__).parent
    assert all((package / name).exists() for name in rp._NOT_IN_DIGEST)


def test_the_commit_is_unknown_outside_a_checkout(tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert rp._commit(tmp_path) == "unknown"


def test_platform_changes_ignores_the_entries_for_information():
    old = {"numpy": "1", "processor": "a", "commit": "b", "scipy": "2"}
    assert rp.platform_changes(old, {**old, "processor": "c", "commit": "d"}) == []
    new = {"numpy": "3", "processor": "a", "commit": "b", "pandas": "4"}
    assert rp.platform_changes(old, new) == ["numpy: 1 -> 3", "scipy: 2 -> nothing", "pandas: nothing -> 4"]


def test_the_test_process_has_fixed_settings():
    torch = pytest.importorskip("torch")
    assert os.environ["OMP_NUM_THREADS"] == "1" and torch.get_num_threads() == 1
    assert rp.platform_record()["numerical_settings"].startswith("one thread")


def test_the_container_entry_and_the_commit_come_from_the_environment(monkeypatch):
    monkeypatch.delenv("ZRT_IMAGE", raising=False)
    monkeypatch.delenv("ZRT_COMMIT", raising=False)
    outside = rp.platform_record()
    assert "container" not in outside
    monkeypatch.setenv("ZRT_IMAGE", "zrt:abc")
    monkeypatch.setenv("ZRT_COMMIT", "123456789+changes")
    inside = rp.platform_record()
    assert list(inside)[-1] == "container" and inside["container"] == "zrt:abc"
    assert rp.code_commit() == "123456789+changes" == rp.library_versions()["commit"]
    assert rp.platform_changes(outside, inside) == ["container: nothing -> zrt:abc"]
    assert rp.platform_changes(inside, {**inside, "processor": "another processor"}) == []
