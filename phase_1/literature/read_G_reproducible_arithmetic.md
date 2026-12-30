# G. When does a seeded search give the same result to the last digit

Status: done (30 Dec 2026). Read: nine pages of documentation (P1–P8, P13) and one source file (P14) in full, one page
and three source files in part (P9–P12). Measured: thirteen checks of our own (M1–M13).

## Question

The search (`phase_1/spec.tex`, *Search driver*) seeds all its random choices. Still, the same search on another
computer chose other runs from its first batch on (Jira ZRT-80, 29 Dec 2026). What must be fixed, besides the seeds?

## Short answer

- Seeds fix the random numbers. They do not fix the rounding of the arithmetic.
- The rounding depends on the number of threads, on the instruction set and the maker of the processor, and on the
  versions of the libraries. The optimiser multiplies a difference in the last digit into another choice.
- Threads and instruction set can be fixed by environment variables, which the libraries read when they load.
- One part does not follow these variables: the vector library of oneMKL. PyTorch computes the square root, the logarithm
  and 13 other functions with it, and their last digit differs between processors of Intel and of AMD. The package
  computes these functions with numpy and SciPy instead.
- The versions can only be recorded and installed again.
- The mathematical functions of the operating system (exp, log) differ between Windows, macOS and Linux. Only one common
  operating system closes this gap: the container.

## What decides the last digits, and how to fix it

| Part | What it depends on | How to fix it | Source |
|---|---|---|---|
| PyTorch | release, platform, instruction set, threads | record the version; `ATEN_CPU_CAPABILITY=default`; one thread | P1, P2, P3 |
| Intel oneMKL, the linear algebra inside PyTorch on x86-64 | instruction set, threads | `MKL_CBWR=COMPATIBLE`; one thread | P4, P5, P6, P7, M5 |
| Vector library of oneMKL: `sqrt`, `log`, `exp` and 12 other functions of PyTorch on x86-64 | maker of the processor | numpy and SciPy in its place (`zrt.reproducibility.fix_vector_functions`) | P14, M11, M12, M13 |
| OpenBLAS, the linear algebra inside numpy and SciPy | instruction set, size of the L2 cache, threads | `OPENBLAS_CORETYPE=Prescott`, `OPENBLAS_L2_SIZE=256`, one thread | P8, P10, P11, M3 |
| numpy's own loops | instruction set | `NPY_DISABLE_CPU_FEATURES` | P9, M6 |
| Random generators | the seed | seed PyTorch, numpy and Python's own generator | P1 |
| C library of Linux (exp, log and others) | version, instruction set | a container with one version; `GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX,-AVX2,-FMA,-FMA4` | P12, M8 |

## Sources

| | Work | Read | Facts with their location |
|---|---|---|---|
| P1 | PyTorch 2.16 documentation, *Reproducibility*, https://docs.pytorch.org/docs/2.16/notes/randomness.html (last updated 20 Nov 2026) | in full | First paragraph: complete reproducibility is not guaranteed across releases, commits or platforms, even with identical seeds. *Controlling sources of randomness*: seed PyTorch (`torch.manual_seed`), Python (`random.seed`) and numpy (`np.random.seed`) |
| P2 | PyTorch 2.16 documentation, *Threading Environment Variables*, https://docs.pytorch.org/docs/2.16/threading_environment_variables.html | in full | The table: `OMP_NUM_THREADS` and `MKL_NUM_THREADS` give the largest number of threads; for oneMKL, the second one wins |
| P3 | PyTorch 2.14.1, `aten/src/ATen/native/cpu/README.md`, https://github.com/pytorch/pytorch/blob/v2.14.1/aten/src/ATen/native/cpu/README.md | in full | Last section: `ATEN_CPU_CAPABILITY` chooses the code path on x64; `default` is the oldest supported vector instruction set |
| P4 | Intel oneMKL Developer Guide for Linux 2024.1, *Obtaining Numerically Reproducible Results*, https://www.intel.com/content/www/us/en/docs/onemkl/developer-guide-linux/2024-1/obtaining-numerically-reproducible-results.html | in full | Results repeat bit by bit when the calls are in one executable and the number of threads does not change. Causes of a difference: the code path chosen for the processor, the alignment of the data, the number of threads. A fixed path can cost more than half of the speed |
| P5 | the same guide, *Specifying Code Branches*, https://www.intel.com/content/www/us/en/docs/onemkl/developer-guide-linux/2024-1/specifying-code-branches.html | in full | The table: `COMPATIBLE` is SSE2 without the instructions rcpps and rsqrtps. The other fixed branches exist on Intel processors only. The note: a value that is wrong, or that the processor does not support, gives the branch AUTO without a warning |
| P6 | Intel oneMKL Developer Reference for C 2026.3, *Getting Started with Conditional Numerical Reproducibility*, https://www.intel.com/content/www/us/en/docs/onemkl/developer-reference-c/2026-3/getting-started-with-conditional-numerical.html | in full | *Intel or Intel-Compatible CPUs Supporting Intel SSE2*: with `COMPATIBLE` and a fixed number of threads, the calls give the same results on all these processors, through one SSE2 path |
| P7 | the same reference, *Reproducibility Conditions*, https://www.intel.com/content/www/us/en/docs/onemkl/developer-reference-c/2026-3/reproducibility-conditions.html | in full | First paragraph: the number of threads must be fixed. A result with NaN values may differ |
| P8 | OpenBLAS documentation, *Runtime variables*, http://www.openmathlib.org/OpenBLAS/docs/runtime_variables/ | in full | The list: the variables are read at the start; `OPENBLAS_CORETYPE` replaces the detected processor type, `OPENBLAS_L2_SIZE` the detected cache size, in builds for several processor types |
| P9 | NumPy 2.2 documentation, *CPU build options*, https://numpy.org/doc/2.2/reference/simd/build-options.html | in part: *Runtime dispatch* | `NPY_DISABLE_CPU_FEATURES` takes a list of features and is read when numpy is imported |
| P10 | OpenBLAS, `README.md`, https://github.com/OpenMathLib/OpenBLAS | in part: the passages on targets and threads | *Support for multiple targets in a single library*: on x86-64, the oldest target is Prescott. Threads: `OPENBLAS_NUM_THREADS` wins over `OMP_NUM_THREADS` |
| P11 | OpenBLAS 0.3.28, `kernel/setparam-ref.c`, https://github.com/OpenMathLib/OpenBLAS/blob/v0.3.28/kernel/setparam-ref.c | in part: lines 1369–1410 and 1520–1550 | For Prescott, the block sizes of a matrix product come from the size of the L2 cache: `dgemm_p = 28 * (l2 >> 7)`. When the size cannot be read, OpenBLAS takes 256 KB |
| P12 | GNU C Library 2.36, `sysdeps/x86_64/fpu/multiarch/ifunc-fma4.h` and `manual/tunables.texi`, https://github.com/bminor/glibc/tree/glibc-2.36 | in part: the selector; the entry `glibc.cpu.hwcaps` | The selector takes a variant with fused multiply-add when the processor has it, else one with SSE2. The tunable `glibc.cpu.hwcaps` can switch features off |
| P13 | ETH Zurich, HPC documentation, *Apptainer*, https://docs.hpc.ethz.ch/software/apptainer/ | in full | *Apptainer on Euler*: version 1.4, no module. *Setup*: access is restricted; request it with `get-access`. *Usage*: images from public registries; an image of one's own is built on a local workstation and copied, because building needs root rights and is not permitted on Euler. *Troubleshooting*: the group `ID-HPC-SINGULARITY` shows the access |
| P14 | PyTorch 2.14.1, `aten/src/ATen/cpu/vml.h`, as the installed package holds it (`torch/include/ATen/cpu/vml.h`) | in full | The lines `IMPLEMENT_VML_MKL(...)`: with oneMKL, PyTorch computes 16 functions with its vector library: acos, asin, atan, cos, erf, erfc, erfinv, exp, log, log10, log2, sin, sqrt, tan, tanh and trunc. All use the mode of high accuracy (`VML_HA`). The other functions use PyTorch's own code |

## Our measurements (29 and 30 Dec 2026)

One Windows computer with an Intel processor with AVX2; Python 3.10.11, torch 2.14.1 (oneMKL 2026.1), BoTorch 0.16.1,
numpy 2.2.6, SciPy 1.15.3. M1 to M4: the first batch of 12 profiles that the search chooses after the 40 stored
evaluations of the first design of the test game.

| | Check | Result |
|---|---|---|
| M1 | the same seeds and one thread, three times | the three batches are equal to the last digit |
| M2 | two threads instead of one | none of the 12 profiles is equal; the parameters of the fitted models differ by up to 2.8 % |
| M3 | the oldest instruction set in PyTorch and oneMKL; then another processor type in OpenBLAS alone | none of the 12 profiles is equal in the first case, parameters up to 4.4 % apart; the batch also changes in the second case |
| M4 | all settings fixed by the program before the libraries load; two runs that start with different settings of the shell | the two batches are equal to the last digit; one batch takes 95 s instead of 82 s |
| M5 | `MKL_CBWR` in oneMKL 2026.1, with matrix products, Cholesky factors, triangular solves, eigenvalues and exp in double precision | `COMPATIBLE` changes the digits of all of them, so the variable still works; it equals `SSE2` here; `AVX`, `AVX2` and a wrong value give the digits of no setting |
| M6 | `NPY_DISABLE_CPU_FEATURES` in numpy 2.2.6 | a name that the build does not know is ignored; a name of the build's baseline (SSE to SSE3) stops the import of numpy |
| M7 | a search on macOS against ours on Windows (Ilia's stored runs) | the first 40 evaluations, from the seeded first design, are equal within 5e-13; the searches part at the first batch that the optimiser chooses |
| M8 | 200,000 values of each of ten functions of the C library in the container (glibc 2.36), with the newer variants switched on and off | the last digits of exp, log, sin, cos, tan, atan, pow, tanh and lgamma change; those of erf do not. Switching off FMA alone gives the same digits as the whole setting on this processor. Windows gives a third result for exp |
| M9 | three searches of 70 runs in the container: with the settings of the image; under a shell that asks for other threads and instructions; with the newer variants of the C library on | the three search results are equal to the last digit. Windows gives the same first 40 runs, and other runs from the first batch of the optimiser on |
| M10 | the values of M8 in the same image under Docker and under Apptainer 1.4.5 | equal to the last digit |
| M11 | 474 operations of PyTorch, numpy, SciPy and Python, and the 359,536 operations of PyTorch in a small search, in the container on six computers of GitHub, against the same operations here | two computers with an Intel Xeon 6975P-C: all equal. Four computers with an AMD EPYC (9V74, 9V45): `sqrt`, `log`, `tan` and `atan` of PyTorch differ in the last digit of some values, and nothing else, except `cdist`, which uses `sqrt`. So `MKL_CBWR=COMPATIBLE` does not reach these functions, although P6 promises equal results for compatible processors |
| M12 | the same comparison after the change: numpy and SciPy compute the 15 functions of P14 that round. 536 operations, with 1.5 or 2 million values for each of the 15 functions, on eight computers of GitHub | all equal on the five processor types: Intel Xeon 6973P-C, 6975P-C and Platinum 8573C, AMD EPYC 7763 and 9V74 |
| M13 | the search of 70 runs of M9 after the same change, in the container on six computers of GitHub (Intel Xeon Platinum 8370C and 8573C, AMD EPYC 7763 and 9V74) and on the computer of M1 | the seven search results are equal to the last digit |

An unknown processor type in `OPENBLAS_CORETYPE` is also ignored without a warning. So a test must look at the effect of
a setting, not at the variable.

## What we take from it

- The package fixes the threads and the instruction set itself, before numpy, SciPy and PyTorch load, replaces the
  functions of oneMKL's vector library, and seeds the three generators (`phase_1/spec.tex`, *Search driver*).
- The search result and the results folder record the platform and the versions; a resume on another platform stops.
- The experiments of the report run in a container with one operating system and fixed libraries (`phase_1/spec.tex`,
  *Search driver*, *Container*).
