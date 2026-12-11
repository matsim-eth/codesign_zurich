# Reading record D: batch, noisy, multi-objective Bayesian optimisation and its libraries

Status: done (11 Dec 2026). Read in full: papers 1 to 3 and the documentation pages listed as read in full;
a few pages read in part, as marked. Next: none; the leads below are not read.

## Question

Which multi-objective Bayesian optimisation (BO) methods handle noisy evaluations, constraints and
batches of parallel evaluations, for a budget of about 100 to 1,000 expensive runs on a cluster?
Which libraries implement them, and what does each support?

## Sources chosen

Study context read first: `phase_1/scoping.tex`, *Target* (k = 4 objectives, constraints G, noise per run);
`phase_1/spec.tex`, *Search driver* and *Search result* (the result holds the front "with its uncertainty").

| Source | Why (one line) |
|---|---|
| Daulton, Balandat, Bakshy 2021, qNEHVI | The reference method for noisy, batched, constrained multi-objective BO. |
| Ament et al. 2023, LogEI | The numerically robust "log" form of the EI family, behind BoTorch's qLogNEHVI. |
| Daulton et al. 2022, MORBO | Scales batched multi-objective BO to large batches and thousands of runs. |
| BoTorch documentation | The library that implements the three methods. |
| Ax documentation | The platform on BoTorch, with trial management for runs outside the library. |
| pymoo documentation | A library of evolutionary multi-objective methods, named in the brief. |

## Method papers

### Paper 1. qNEHVI: parallel BO of multiple noisy objectives

- **Bibliographic data.** S. Daulton, M. Balandat, E. Bakshy (2021). *Parallel Bayesian Optimization of
  Multiple Noisy Objectives with Expected Hypervolume Improvement.* Advances in Neural Information Processing
  Systems 34 (NeurIPS 2021). arXiv:2105.08195v2 (26 Oct 2021), DOI 10.48550/arXiv.2105.08195.
- **Evidence basis.** Read in full, 11 Dec 2026, arXiv HTML of v2 (https://arxiv.org/html/2105.08195): all
  sections 1 to 10 and Appendices A to J. Figures are images: only their captions were read, not the plotted
  values. One paragraph of §2 renders with lost spaces but is legible.
- **Problem.** Maximise M black-box objectives over a bounded set X ⊂ ℝ^d (§2). Observations are noisy:
  y_i = f(x_i) + ε_i, ε_i ~ N(0, Σ_i) (§5). Goal: a finite approximate Pareto front of high hypervolume (HV);
  the reference point r is "known and specified by the decision maker" (§4, after Def. 1).
- **Method.**
  - Noisy expected hypervolume improvement (NEHVI): the EHVI integrated over the posterior of f at the
    points already evaluated (eq. 2); Monte Carlo (MC) estimate in eq. 3. Plain EHVI on noisy data "spend[s]
    its evaluation budget trying to optimize noise" (§5, Fig. 3).
  - qNEHVI: batch version for q points, "asynchronous or batch" (§5.2, eq. 4). Candidates are chosen by a
    sequential greedy rule (§5.2, §6.1, eq. 6).
  - Cached box decompositions (CBD): the Pareto fronts and box decompositions are computed once per BO
    iteration on fixed posterior samples (§6). Same value as the inclusion-exclusion (IEP) form of qEHVI, but
    polynomial instead of exponential in q (§6.1; App. D, eqs. 9 and 10).
  - Optimisation of the acquisition by gradients with sample average approximation (SAA) (§7).
  - qNEHVI-1: a cheaper variant on one approximate sample path (random Fourier features, RFF) (§8).
  - Outcome constraints: feasibility-weighted NEHVI with a sigmoid for the indicator, temperature τ
    (App. I.1, eq. 21); batch form in App. I.2 (eqs. 22 to 24). Constraints are black-box and noisy.
- **Budget and cost.**
  - Initial design: 2(d+1) scrambled Sobol points; N = 128 quasi-MC samples (App. G.2).
  - Batch study: a fixed budget of 224 evaluations, q from 1 to 32 (Fig. 8, Fig. 17); the wall-time tables
    list q = 1, 8, 16, 32 (Tables 3 and 4).
  - Test problems: d from 2 to 8, and DTLZ2 with d from 5 to 20 (App. G.3, H.5); M from 2 to 4, and M = 5 for
    qNEHVI-1 only (App. H.8). Replications: 100 (20 for PESMO) (Fig. 7 caption).
  - Acquisition wall time, 4 objectives (CarSideImpact, M = 4, d = 7), GPU: 83 s at q = 1, 683 s at q = 8,
    2480 s at q = 32; CPU at q = 1: 541 s (Table 4). qNParEGO, same problem, GPU at q = 32: 220 s (Table 4).
  - Complexity of CBD for q candidates: O(N_opt N M (n+q)^M q) (App. D, eq. 9); the number of boxes is
    bounded by O(|P_t|^(⌊M/2⌋+1)) with |P_t| ≤ n (App. E). So cost grows fast with the objectives M.
- **Noise.** Gaussian; noise variances observed in most tests, a homoskedastic level inferred by maximum a
  posteriori (MAP) for the ABR simulator (§9). Tested noise: 1 % to 10 % of each objective's range (§9.1); a
  further study goes up to 30 % (§9.1; App. H.6, Fig. 18). qNEHVI is "the top performer in high-noise
  environments" (App. H.6).
- **Constraints.** Supported (App. I). Tested on Constrained BraninCurrin with noisy constraint slack, 5 %
  (App. G.3); evaluated on the feasible front (App. G.4).
- **Guarantees and limits, as stated.**
  - One-step Bayes-optimal for HV maximisation, noisy or noiseless (abstract; §5.1).
  - SAA convergence of the acquisition maximiser (Theorem 1, §7; proof App. E): X compact, GP prior with
    continuously differentiable mean and covariance.
  - Greedy batch selection: regret at most (1/e)·α* by submodularity (§5.2, App. F); footnote 8 notes that
    submodularity "technically requires a finite search space".
  - Batches cost samples: less information than sequential runs, for the same number of runs (§9.1).
  - Limits (§10): no decoupled evaluation of single objectives; exact HV cost is super-polynomial in M.
  - Integer inputs only by randomised rounding (AutoML problem, App. G.3); the search space is continuous.
- **Reporting the front under noise.** Main results use the noiseless values at the evaluated points. App. J
  adds a practical rule: pick the in-sample designs that the posterior mean calls Pareto optimal (Fig. 23);
  "The quality of the Pareto set depends on the model fit" (App. J).
- **Software.** qNEHVI code announced for release under the MIT licence on publication; qEHVI, qNParEGO and
  TS-TCH taken from BoTorch, MIT licence (App. G.1). Independent GP per outcome, Matérn 5/2 kernel with ARD, MAP hyperparameters (§9).
- **Relevance to our study (my reading).**
  - It covers our case: k = 4 noisy objectives, black-box constraints G, batches of runs. The seed noise of
    MATSim fits the Gaussian noise model only as an assumption to be checked on repeated runs.
  - The acquisition cost (minutes per batch at M = 4, Table 4) is small against 1.5 to 2 h per run. It grows
    with the number n of runs (App. D), so a budget near 1,000 runs needs a check of this cost.
  - The paper is single-level: it does not treat a nested best response. Its knobs are continuous; our
    categorical knobs and zone subsets need other tools.
  - App. J gives one way to fill the field *front* of the *Search result*: posterior-mean selection among
    evaluated runs.

### Paper 2. LogEI: numerically robust expected improvement, including qLogEHVI

- **Bibliographic data.** S. Ament, S. Daulton, D. Eriksson, M. Balandat, E. Bakshy (2023). *Unexpected
  Improvements to Expected Improvement for Bayesian Optimization.* NeurIPS 2023 (spotlight). arXiv:2310.20708v3
  (7 Jan 2025), DOI 10.48550/arXiv.2310.20708.
- **Evidence basis.** Read in full, 11 Dec 2026, arXiv HTML of v3 (https://arxiv.org/html/2310.20708): §1 to §7
  and Appendices A to D. Figures are images: only their captions were read.
- **Problem.** Improvement-based acquisition functions (EI and its family) have values and gradients that
  vanish numerically in most of the domain (§1, Fig. 1). The difficulty grows with the number of
  observations, the dimension and the number of constraints (abstract; §3, Theorem 1).
- **Method.**
  - LogEI: a stable computation of log EI, with the same maximisers as EI when max EI > 0 (§4.1, eqs. 8 and 9;
    App. A.1, Lemma 3).
  - qLogEI: smooth approximations (softplus, p-norm) of the Monte Carlo utility, computed in log space
    (§4.2, eq. 10); relative error bounded by the temperatures τ₀, τ_max and q (Lemma 2). "Fat-tailed"
    approximations keep gradients for large batches (App. A.4).
  - Constraints: LogCEI adds the log probability of feasibility (§4.3); the Monte Carlo version uses a fat
    sigmoid for each constraint indicator (App. A.5).
  - Multiple objectives: qLogEHVI, built on the inclusion-exclusion form of qEHVI (§4.4; App. A.6).
  - Noise: qLogNEI, the noisy single-objective version (App. A.8). The noisy multi-objective version
    qLogNEHVI is named once (§5, text on Fig. 7) but not defined in the paper.
- **Budget and cost.**
  - Constrained engineering problems: 110 evaluations, against 30 runs of 80,000 evaluations of a genetic
    algorithm in the literature (App. D.7).
  - Multi-objective tests: 6 problems, 2 or 3 objectives, 2 to 30 dimensions, sequential q = 1 (App. D.5,
    Fig. 20); batch sizes compared on two problems (Fig. 7).
  - Large batches: q = 50 optimised jointly with the trust-region method TuRBO, 50-dimensional Ackley; 512
    Monte Carlo samples instead of the BoTorch default 128 (App. D.6).
  - Acquisition wall time, multi-objective, CPU: qLogEHVI 2.1 s to 31.6 s, qEHVI 0.6 s to 3.0 s (Table 1).
    The paper states no meaningful increase in computational complexity (§7).
  - 32 replicates; Matérn 5/2 kernel with ARD; inputs scaled to the unit cube; objectives standardised (App. D.1).
- **Noise.** qLogNEI tested at several noise levels, q = 1 (App. D.4, Fig. 19); its advantage grows with the
  dimension and with larger noise (App. D.4).
- **Constraints.** LogCEI tested on four engineering problems with black-box constraints (§5, Fig. 4). The
  benchmarks use the analytic version, not the Monte Carlo one (App. A.5). Cross-batch constraints need joint
  batch optimisation (App. D.8).
- **Guarantees and limits, as stated.**
  - Same maximisers as EI (Lemma 3); bounded approximation error for qLogEI (Lemma 2).
  - Only continuous domains are treated; discrete and mixed domains are "largely orthogonal" (App. B).
  - Gains depend on the surrogate: with poor predictions, better acquisition values need not help (§6,
    *On model quality*). Gains may be small or appear late (§6).
  - Joint batch optimisation can match or beat sequential greedy selection, above all for large q (§2.3, §5,
    App. D.3).
- **Software.** "All of our methods are available as part of BoTorch" (§1, *Contributions*); all experiments
  use BoTorch (§5; App. D.1).
- **Relevance to our study (my reading).**
  - Our budget grows to hundreds of runs, with constraints: the regime where plain EI-type functions stall
    (abstract; §3). The log versions are the safer choice; the authors "strongly suggest" the switch (§6).
  - The text describes no test that combines noise, several objectives and constraints. That combination
    rests on Paper 1 (App. I) and on the library.
  - The paper does not treat categorical knobs or zone subsets (App. B).

### Paper 3. MORBO: multi-objective BO with trust regions, for large budgets

- **Bibliographic data.** S. Daulton, D. Eriksson, M. Balandat, E. Bakshy (2022). *Multi-Objective Bayesian
  Optimization over High-Dimensional Search Spaces.* UAI 2022 ("To appear at UAI 2022", arXiv comments).
  arXiv:2109.10964v4 (15 Jun 2022), DOI 10.48550/arXiv.2109.10964.
- **Evidence basis.** Read in full, 11 Dec 2026, arXiv HTML of v4 (https://arxiv.org/html/2109.10964): §1 to
  §6 and Appendices A to F. Figures are images: only their captions were read.
- **Problem.** M ≥ 2 objectives and V ≥ 0 black-box constraints g(x) ≥ 0 over a compact X ⊂ ℝ^d (§2.1.1), with
  many parameters and thousands of evaluations. Global GPs "scale cubically with the number of observations"
  (abstract).
- **Method.**
  - Several trust regions (TRs) share all observations; each fits a local GP on the data in a cube of edge 2L
    (§3, §3.3).
  - Batch selection: Thompson sampling, then sequential greedy maximisation of the global HV improvement over a
    discrete candidate set (§3.1; App. A). The same rule allows "fully asynchronous optimization" (§3.1).
  - TR centres: the feasible Pareto point with the largest HV contribution, "assuming noise-free observations"
    (§3.2); without feasible points, the least total constraint violation (App. B).
  - Restarts by random HV scalarisations under a global GP sample (§3.4).
- **Budget and cost.**
  - Trajectory planning, d = 60: 2,000 evaluations, q = 50, 200 initial points (§5.1).
  - Optical design, d = 146: 10,000 evaluations, q = 50, 250 initial points; other BO methods stopped at 2,000
    (DGEMO 1,000) for run time (§5.1).
  - Vehicle design, d = 222, 54 constraints: 10,000 evaluations, q = 50, 300 initial points (§5.1).
  - Four objectives: DTLZ3, DTLZ5, DTLZ7 with M = 4, d = 100, q = 50 (App. F.4). Batch selection time at M = 4,
    q = 50: MORBO 293 s to 977 s, qNEHVI 58 s to 4,413 s (Table 5). At M = 4, qNEHVI "exceeded GPU memory"
    during acquisition optimisation (Table 2, caption).
  - Model fitting with a global GP: almost 20 minutes at the end of the optical run, against 10 s with local
    models (App. E.1, Fig. 8). Overall: 30 hours of overhead against under one hour for 10,000 runs (§5.2).
  - 20 replications; V100 GPU (§5). Defaults: 5 TRs, τ_fail = max(10, d/3) (§5.2); L_init = 0.8,
    L_max = 1.6, L_min = 0.01 (App. D.1).
- **Noise.** The experiments report no observation noise. The regret bound allows Gaussian noise
  (Theorem 4.1), but centre selection assumes noise-free values (§3.2).
- **Constraints.** Up to 54 black-box constraints (§5.1); an infeasible candidate gets the negative constraint
  violation as its value (App. A, footnote 2).
- **Guarantees and limits, as stated.**
  - Cumulative HV regret R_T ≤ M²(√(2eπ)B/2)^M √(d γ_T T ln T), counted in TR restarts, not in evaluations
    (Theorem 4.1; proof in App. C).
  - Cost "scales poorly with the number of objectives" (§6). Built for large batches; "other methods may be
    more suitable" for small budgets in low dimension (§6). In low dimension (d = 5, M = 3), qNEHVI did best
    (App. F.1, Fig. 9).
- **Software.** Implemented in BoTorch (§5).
- **Relevance to our study (my reading).**
  - MORBO targets more parameters and more runs than our study plans: its smallest real budget is 2,000 runs
    with q = 50 (§5.1). On the optical problem, no BO baseline other than MORBO competes with NSGA-II beyond
    500 evaluations (§5.1, *Optical design problem*).
  - Its local models are one answer to GP cost if the budget nears 1,000 runs (App. E.1). Its noise-free
    centre rule needs care with the seed noise of MATSim (§3.2).

## Libraries

### Library 1. BoTorch

- **Version read.** Documentation v0.18.1, the current version (each page: "Last updated on Jun 8, 2026").
  PyPI lists 0.18.1, uploaded 8 Jun 2026, Python ≥ 3.11 (metadata only).
- **Pages read in full, 11 Dec 2026.**
  - https://botorch.org/docs/multi_objective (*Multi-Objective Bayesian Optimization*)
  - https://botorch.org/docs/constraints (*Constraints*)
  - https://botorch.org/docs/objectives (*Objectives*)
  - https://botorch.org/docs/batching (*Batching*)
  - https://botorch.org/docs/optimization (*Optimization*)
  - https://botorch.org/docs/models (*Models*)
  - https://botorch.org/docs/acquisition (*Acquisition Functions*)
  - https://botorch.org/docs/botorch_and_ax (*Using BoTorch with Ax*)
  - https://github.com/pytorch/botorch/blob/main/LICENSE (licence file, first lines)
- **Read in part, 11 Dec 2026.** API reference https://botorch.readthedocs.io/en/latest/acquisition.html: only
  the entry of the class `qLogNoisyExpectedHypervolumeImprovement`.
- **Not read.** The tutorials (for example *Multi-Objective Bayesian Optimization*, 52,520 characters; and
  *constrained_multi_objective_bo*, 40,418 characters). No claim here rests on them.

| Feature | Support | Where |
|---|---|---|
| Multi-objective methods | qLogNEHVI, qLogEHVI, qLogNParEGO, analytic EHVI; the "Log" variants "offer improved numerics" | *Multi-Objective BO*, first paragraph and footnote 2 |
| Batches of parallel evaluations | q-batch acquisition functions; joint optimisation by default, `sequential=True` for greedy; joint and sequential similar at q = 5, sequential 2 to 6 times slower; for large q sequential "might be preferred" | *Batching*, *Batch Acquisition Functions*; *Optimization*, *Joint vs. Sequential Candidate Generation* |
| Batch rule of qLogNParEGO | a new random scalarisation per candidate, sequential greedy via `optimize_acqf_list` | *Multi-Objective BO*, *Multi-Objective Acquisition Functions* |
| Noisy evaluations | homoskedastic noise inferred (`SingleTaskGP`) or fixed noise given as `train_Yvar`; a heteroskedastic model is not implemented "out of the box" | *Models*, *Noise: Homoskedastic, fixed, and heteroskedastic* |
| Outcome constraints | feasibility indicator multiplies the acquisition utility; argument `constraints` of compatible functions; sigmoid approximation | *Constraints*, *Outcome Constraints*; *Objectives* |
| Constraints in qLogNEHVI | callables, "negative values imply feasibility"; result is the expected feasible hypervolume; temperature `eta` | API entry of `qLogNoisyExpectedHypervolumeImprovement` |
| Parameter constraints | linear equality and inequality constraints on the inputs, in `optimize_acqf` | *Constraints*, *Parameter Constraints* |
| Several objectives, cost | "a pareto front is created for each mc sample", costly for m > 2; parameter `alpha` gives approximate box decompositions to limit cost as m grows; `prune_baseline` "generally recommended" | API entry of `qLogNoisyExpectedHypervolumeImprovement` |
| Mixed or categorical variables | `MixedSingleTaskGP` for discrete plus continuous features | *Models*, *Single-Task GPs* |
| Custom models | any model with a `posterior` method whose posterior has `rsample()` works with the Monte Carlo acquisition functions | *Models*, *Implementing Custom Models* |
| Many observations | `fit_gpytorch_mll` (L-BFGS-B) recommended for exact GPs; "other optimizers may be necessary" for thousands of observations; approximate GP models for large data | *Optimization*, *Model Fitting*; *Models*, *Other useful models* |
| Asynchronous evaluation outside the library | `X_pending`: points "submitted for function evaluation, but have not yet been evaluated"; cached box decompositions for pending points (`cache_pending`) | API entry of `qLogNoisyExpectedHypervolumeImprovement` |
| Loop and job management | none in BoTorch: Ax provides loop control and data storage; otherwise the user writes the loop | *Using BoTorch with Ax*, *When to use BoTorch through Ax*, *When not to use Ax* |
| Monte Carlo samples | default 500 base samples in the MC acquisition functions (the LogEI paper, App. D.6, cites 128 as the default then) | *Acquisition Functions*, *MC, q-MC, and Fixed Base Samples* |
| Licence | MIT | `LICENSE` file |

- **Relevance to our study (my reading).**
  - BoTorch has every building block of Paper 1 and Paper 2: qLogNEHVI with noisy outcome constraints,
    pending runs and batches. It has no job management: the *Search driver* would submit the Euler jobs.
  - The page *Using BoTorch with Ax* advises plain BoTorch for "structured feature or design spaces". Our
    service area (a subset of zones) and the nested best response are of that kind.

### Library 2. Ax

- **Version read.** Documentation 1.3.1, the current version (each page: "Last updated on Jun 9, 2026"). PyPI
  lists `ax-platform` 1.3.1, uploaded 9 Jun 2026, Python ≥ 3.11 (metadata only).
- **Pages read in full, 11 Dec 2026.**
  - https://ax.dev/docs/why-ax (*Why Ax?*)
  - https://ax.dev/docs/intro-to-bo (*Introduction to Bayesian Optimization*)
  - https://ax.dev/docs/experiment (*Experiment + Trials*)
  - https://ax.dev/docs/orchestration (*Orchestration*)
  - https://ax.dev/docs/generation_strategy (*Generation Strategy*)
  - https://ax.dev/docs/recipes/multi-objective-optimization (*Multi-Objective Optimization with Ax*)
  - https://ax.dev/docs/recipes/outcome-constraints (*Specifying Outcome Constraints*)
  - https://ax.dev/docs/recipes/attach-trial (*Manually Sampling Specific Parameterizations*)
  - https://github.com/facebook/Ax/blob/main/LICENSE (licence file, first lines)
- **Not read.** The tutorial *Automating Orchestration* (https://ax.dev/docs/tutorials/automating/, 24,698
  characters), which shows how to write the `IRunner` and `IMetric` interfaces.
- **Note.** The pages *Experiment + Trials*, *Orchestration* and *Generation Strategy* describe "non-API
  components", which "may change between major library versions" (each page, first box).
- **Absence (pages above, 11 Dec 2026).** No page read names the acquisition function that Ax uses by default
  for multiple objectives.

| Feature | Support | Where |
|---|---|---|
| Methods | Bayesian optimisation implemented in BoTorch; example strategy: Sobol initialisation, then a BoTorch node (or a transfer-learning node when past experiments exist) | *Why Ax?*, *State-of-the-art methods*; *Generation Strategy*, example nodes |
| Batches of parallel evaluations | "suggesting multiple designs to evaluate in parallel (both synchronously and asynchronously)"; independent runs at the same time are separate one-arm trials, not a `BatchTrial` | *Why Ax?*, *Expressive API*; *Experiment + Trials*, *Trial and Batch Trial* |
| Noisy evaluations | handles "noisy observations"; repeated trials of one arm may give different data | *Why Ax?*, *Expressive API*; *Experiment + Trials*, *Experiment* |
| Outcome constraints | inequalities on metrics, absolute or relative to a baseline; trials may still violate them | *Specifying Outcome Constraints*, step 1; *Experiment + Trials*, *Can Ax still create trials that will violate constraints?* |
| Parameter constraints | linear inequalities on numerical parameters only; no non-linear and no equality constraints | *Experiment + Trials*, *Parameter Constraints* and the two questions after it |
| Several objectives | `configure_optimization(objectives=...)`; `get_pareto_frontier()`; keep the number of objectives "relatively small"; objective thresholds act as the reference point | *Multi-Objective Optimization with Ax*, steps 1 and 3; *Experiment + Trials*, *OptimizationConfig* |
| Mixed or categorical variables | range parameters (int or float; integers rounded), choice parameters (int, float, bool, string), fixed parameters; "mixed spaces" | *Experiment + Trials*, *SearchSpace and Parameters*; *Why Ax?* |
| Custom models and methods | custom generation strategy through `set_generation_strategy` (not backward-compatible); `ExternalGenerationNode` for non-Ax methods | *Generation Strategy*, *Specifying a custom GenerationStrategy*, *External Generation Node* |
| Asynchronous evaluation outside the library | the `Orchestrator` deploys trials to "an arbitrary external system asynchronously", polls status, fetches data; user writes a `Runner` and a `Metric`; concurrency limits; tolerated failures; SQL storage and resumption | *Orchestration*, *Ax Orchestrator component*, *Key features*, *Metrics and Runners* |
| Manual trials | `attach_trial` adds a chosen parameterisation, for example a baseline | *Manually Sampling Specific Parameterizations* |
| Trial status | candidate, staged, running, completed, failed, abandoned, early stopped | *Experiment + Trials*, *Trial Lifecycle and Status* |
| Licence | MIT | `LICENSE` file |

- **Relevance to our study (my reading).**
  - Ax fits the *Search driver* for the single-level part: it keeps the record of every run (statuses,
    failures, storage), which the *Search result* needs. A `Runner` would submit Euler jobs; a `Metric` would
    read the metric record.
  - Its search space has no type for a subset of zones and no nested best response. Both need a custom
    encoding or a loop written in BoTorch.

### Library 3. pymoo

- **Version read.** Documentation 0.6.2 (home page https://pymoo.org/, "Version: 0.6.2"). PyPI lists 0.6.2,
  uploaded 28 Jun 2026, Python ≥ 3.10 (metadata only).
- **Pages read in full, 11 Dec 2026.**
  - https://pymoo.org/algorithms/list.html (*List Of Algorithms*)
  - https://pymoo.org/algorithms/usage.html (*Usage*: functional, next, ask and tell)
  - https://pymoo.org/constraints/index.html (*Constraint Handling*)
  - https://pymoo.org/customization/mixed.html (*Mixed Variable Problem*)
  - https://pymoo.org/customization/subset.html (*Subset Selection Problem*)
  - https://pymoo.org/parallelization/index.html (*Parallelization*)
  - https://pymoo.org/parallelization/custom.html (*Custom Parallelization*)
- **Read in part.** https://pymoo.org/license.html: the first 4,000 of 9,735 characters (the licence name and
  the first sections).
- **Absence (pages above, 11 Dec 2026).** No page read mentions noisy evaluations, a surrogate model or an
  acquisition function. The algorithm list holds evolutionary and swarm methods; its one "Bayesian" entry,
  KGB-DMOEA, is for problems that change over time.

| Feature | Support | Where |
|---|---|---|
| Methods | evolutionary multi-objective methods: NSGA-II, NSGA-III, MOEA/D, SMS-EMOA (hypervolume-based survival), SPEA2 and others | *List Of Algorithms*, table |
| Batches of parallel evaluations | a population is evaluated as one set; the user can parallelise `_evaluate` (thread pool, process pool) | *Parallelization*, overview; *Custom Parallelization* |
| Ask and tell | `algorithm.ask()` returns a population; `algorithm.tell(infills=pop)` takes the results; evaluation can sit outside the library ("problem-independent") | *Usage*, *Ask and Tell*, *Problem-independent* |
| Noisy evaluations | not mentioned | (pages above) |
| Constraints | inequality `G ≤ 0` and equality `H`; "feasibility first" in most algorithms; penalty; violation as an objective; ε-constraint; repair; equality constraints handled poorly by most algorithms | *Constraint Handling*, overview and note |
| Several objectives | "multi" and "many" objective algorithms; NSGA-III for more than two objectives | *List Of Algorithms*, column *Objective(s)* |
| Mixed or categorical variables | `Real`, `Integer`, `Choice`, `Binary`; `MixedVariableGA`; multi-objective by a rank-and-crowding survival | *Mixed Variable Problem* |
| Subsets | binary encoding with custom sampling, crossover and mutation; toy example: 100 items, 10 chosen, 6,000 evaluations | *Subset Selection Problem* |
| Custom models | not mentioned | (pages above) |
| Asynchronous evaluation outside the library | only the ask-and-tell loop, one population per step | *Usage*, *Ask and Tell* |
| Licence | Apache License 2.0 | *License* |

- **Evaluation counts in the examples.** NSGA-II with 100 individuals and 10 generations: 1,000 evaluations
  (*Usage*); mixed-variable GA: 1,000 evaluations (*Mixed Variable Problem*).
- **Relevance to our study (my reading).**
  - With 100 to 1,000 runs, an evolutionary method alone spends the budget in a few generations. Paper 1
    states that evolutionary algorithms "generally suffer from high sample complexity" (§2) and reports BO
    far ahead of a multi-objective CMA-ES (App. H.9).
  - pymoo can still serve inside the search driver, where evaluations are cheap: on the surrogate, or for
    zone subsets. Paper 1 used NSGA-II on cheap functions to estimate true fronts (App. G.4) and cites
    NSGA-II on the posterior mean to estimate a model front (App. J).

## Answer for the main agent

- **Method for noise, constraints and batches.** qNEHVI integrates EHVI over the posterior at the evaluated
  points: one-step Bayes-optimal under noise (Paper 1, §5.1, eq. 2). Noisy constraints by feasibility weighting
  (App. I); batches by cached box decompositions, polynomial in q (§6.1; App. D). Plain EHVI on noisy data
  wastes runs on the noise (§5, Fig. 3).
- **Use the log version.** BoTorch implements qLogNEHVI, qLogEHVI and qLogNParEGO; the log variants have better
  numerics (BoTorch, *Multi-Objective BO*, footnote 2). Plain EI-type functions stall more as observations and
  constraints grow (Paper 2, abstract; §3). Paper 2 names qLogNEHVI once (§5) but does not define it.
- **Cost with 4 objectives.** At M = 4 the acquisition takes 83 s (q = 1), 683 s (q = 8) and 2480 s (q = 32)
  on a GPU, against 220 s for qNParEGO at q = 32 (Paper 1, Table 4). Cost grows like (n+q)^M (App. D). At
  M = 4 and q = 50, qNEHVI "exceeded GPU memory" (Paper 3, Table 2, caption). BoTorch offers approximate box
  decompositions (`alpha`) for many objectives (API entry of qLogNEHVI).
- **Budget evidence.** Paper 1's batch study: 224 evaluations, q up to 32, d ≤ 8 (Fig. 8, Fig. 17; App. G.3).
  Paper 2: 110 evaluations on constrained problems (App. D.7). Paper 3 (MORBO): 2,000 to 10,000 evaluations
  with q = 50, also M = 4 at d = 100 (§5.1; App. F.4); built for large batches, not for small budgets in low
  dimension (§6). No source read tests 4 noisy objectives, constraints and about 1,000 runs together.
- **Batches cost samples.** Synchronous batches give "less information" than sequential runs for the same count
  (Paper 1, §9.1); "by and large", qNEHVI reaches the largest HV as q grows (§9.1, Fig. 8). Runs still in
  progress enter as pending points, `X_pending` (BoTorch API entry of qLogNEHVI).
- **Noise model.** Gaussian; either one inferred constant variance or known variances (`train_Yvar`); BoTorch has
  no heteroskedastic model "out of the box" (BoTorch, *Models*, *Noise*). Paper 1 tested 1 % to 30 % of each
  objective's range (§9.1).
- **Libraries.** BoTorch (MIT): all components, no job management (*Using BoTorch with Ax*). Ax (MIT): an
  `Orchestrator` that runs trials on an external system with a user `Runner` and `Metric`, concurrency limits,
  failure tolerance and SQL storage (*Orchestration*). pymoo (Apache 2.0): evolutionary and swarm methods
  (*List Of Algorithms*); no noise or surrogate on the pages read.
- **Mixed knobs.** Papers 1 and 2 treat continuous spaces only (Paper 1, §2; Paper 2, App. B); Paper 1 rounds
  integers (App. G.3). BoTorch has `MixedSingleTaskGP` (*Models*); Ax has choice parameters and linear parameter
  constraints only (*Experiment + Trials*). No library page read offers a native type for a subset of zones;
  pymoo shows a binary encoding with custom operators (*Subset Selection Problem*).
- **Front with uncertainty.** Under noise, Paper 1 suggests choosing the evaluated designs that the posterior
  mean calls Pareto optimal (App. J). The HV needs a reference point: given by the decision-maker (§4), or
  nadir − 0.1·(ideal − nadir) (App. G.4); in Ax, objective thresholds play this role (*Experiment + Trials*).
- **Nested loop and best response.** No source read uses these methods inside a bilevel loop or treats a
  best-response rule (decision 1). BoTorch suggests writing one's own loop for "structured feature or design
  spaces" (*Using BoTorch with Ax*, *When not to use Ax*).

## Leads not read

- S. Daulton, M. Balandat, E. Bakshy (2020). *Differentiable Expected Hypervolume Improvement for Parallel
  Multi-Objective Bayesian Optimization*, NeurIPS 2020 (Paper 1, ref. [11]): origin of qEHVI, qParEGO and qNParEGO.
- S. Daulton, X. Wan, D. Eriksson, M. Balandat, M. A. Osborne, E. Bakshy (2022). *Bayesian optimization over
  discrete and mixed spaces via probabilistic reparameterization*, NeurIPS 2022 (Paper 2, ref. [15]): for the
  vehicle type, the fleet size and the zone subsets.
- B. Letham, B. Karrer, G. Ottoni, E. Bakshy (2019). *Constrained Bayesian optimization with noisy experiments*,
  Bayesian Analysis 14(2), DOI 10.1214/18-BA1110 (BoTorch, *Constraints*, footnote 2; Paper 1, ref. [37]).
- D. Eriksson, M. Poloczek (2021). *Scalable constrained Bayesian optimization* (SCBO), AISTATS 2021 (Paper 2,
  ref. [22]).
- D. Horn, M. Dagge, X. Sun, B. Bischl (2017). *First investigations on noisy model-based multi-objective
  optimization*, DOI 10.1007/978-3-319-54157-0_21 (Paper 1, ref. [26]): the simulation community's view on noise.
- E. C. Garrido-Merchán, D. Hernández-Lobato (2019, 2020). Predictive entropy search with constraints, and its
  parallel version (Paper 1, refs. [20, 21]).
- Ax tutorial *Automating Orchestration* (https://ax.dev/docs/tutorials/automating/): how to write `IRunner`
  and `IMetric`.
- BoTorch tutorials *multi_objective_bo* and *constrained_multi_objective_bo* (botorch.org/docs/tutorials/).

## Needs a download

- None so far: every work read had an HTML full text.
