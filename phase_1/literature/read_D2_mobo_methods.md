# Reading record D2: multi-objective Bayesian optimisation with constraints, noise and mixed spaces

Status: done (22 Dec 2026). The study context read (`spec.tex`, *Search driver*, lines 372-427 at commit f92454928,
see the bullets below; record B, lines 1-32 and 345-426; `search_method_options.md`; the *Leads not read* of records
D and A2). Read in full: works 1-5 and 8 (exceptions named in each entry); work 6a in its 2016 arXiv version. Read in
part: work 6b (§1, §2, §3.1, §3.2, §3.5, §4-§6). Not read: work 7's paper (ScienceDirect closed the connection;
*Needs a download*); its code was read instead. The downloaded HTML and text copies of the pages are not kept. No
browser pane was used. The main session checked the claims about the study's code and load-bearing claims of works 2
and 3 in the sources: section *Checks by the main session (22 Dec 2026)*. Updated 29 Dec 2026 (Jira ZRT-81, review
of pull request #6): where the study's text that this record cites is (bullets below); what work 2, §6.3, measures
and what it does not, and the source of the rule before the first feasible policy (*Checks by the main session*;
*Answer*, items 3, 6 and 7; work 2, *Budget and results* and *For us*).

- Topic: methods of Bayesian optimisation (BO) for several objectives, with noisy constraints, and with discrete,
  categorical and mixed variables; the libraries' tutorials for the study's own loop.
- Questions for each work: how constraints are handled under noise; how discrete, categorical and subset-valued
  variables are handled (the zone subsets of the service area matter most); batch sizes; how many evaluations the
  experiments used; what the work implies for the study's loop.
- The study's search, as this record read it (`spec.tex`, *Search driver*, at commit f92454928 of 21 Dec 2026, with
  its bullet *Implementation* on the package `zrt.search`): BoTorch in its own loop, version 0.16.1 in the study's
  environment (*Checks by the main session*); qLogNEHVI on the pessimistic outcomes under constraints; qLogNEI for
  the operator's responses; mixed knobs (an integer fleet size, a categorical vehicle type, a service area as one
  coordinate per zone, rounded at 0.5); runs noisy across random seeds; 300 to 600 runs planned.
- Where that text is (29 Dec 2026): that version of the section, and the package, are on the branches
  `ZRT-69-polish` and `ZRT-66-test-game`, not on `cmdp_codesign` or on the branch of this record; there the section
  has no bullet *Implementation*. Below, `spec.tex`, *Search driver*, and `zrt.search` mean that version. Commit
  f592b0d98 (22 Dec 2026, on `ZRT-66-test-game`) later changed the search (*Checks by the main session*).
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.

## Works

1. Letham, Karrer, Ottoni, Bakshy 2019, *Constrained Bayesian optimization with noisy experiments*, Bayesian
   Analysis 14(2) (arXiv:1706.07094).
2. Daulton, Wan, Eriksson, Balandat, Osborne, Bakshy 2022, *Bayesian optimization over discrete and mixed spaces
   via probabilistic reparameterization*, NeurIPS 2022 (arXiv:2210.10199).
3. Daulton, Balandat, Bakshy 2020, *Differentiable expected hypervolume improvement for parallel multi-objective
   Bayesian optimization*, NeurIPS 2020 (arXiv:2006.05078).
4. Eriksson, Poloczek 2021, *Scalable constrained Bayesian optimization* (SCBO), AISTATS 2021 (arXiv:2002.08526).
5. Horn, Dagge, Sun, Bischl 2017, *First investigations on noisy model-based multi-objective optimization*, EMO
   2017.
6. Garrido-Merchán, Hernández-Lobato 2019 and 2020: predictive entropy search for several objectives with
   constraints, and its parallel version.
7. Galuzio, de Vasconcelos Segundo, Coelho, Mariani 2020, *MOBOpt - multi-objective Bayesian optimization*,
   SoftwareX 12, 100520.
8. Documentation: the Ax tutorial *Automating Orchestration*; the BoTorch tutorials *multi_objective_bo* and
   *constrained_multi_objective_bo*.

## Entries

### Work 1. Letham, Karrer, Ottoni and Bakshy 2019: constrained Bayesian optimisation with noisy experiments

**Bibliographic data.** Letham, B., Karrer, B., Ottoni, G. and Bakshy, E. (2019). *Constrained Bayesian
optimization with noisy experiments*. Bayesian Analysis 14(2), 495–519. doi:10.1214/18-BA1110 (Crossref record).
Preprint arXiv:1706.07094: v1 of 21 Jun 2017, v2 of 26 Jun 2018 (arXiv page). Affiliation: Facebook.

**Evidence basis.** Read in full: the main text of arXiv v2 (§1–§7, Propositions 1–2, Algorithm 1, the captions of
Figs. 1–6) and the reference list, from the arXiv HTML `https://arxiv.org/html/1706.07094v2`, 22 Dec 2026. Not read:
the supplement (Figs. S5–S10, the test functions, the noise variances, the parameter ranges of §6.2, the
sensitivity to the penalty M); the arXiv HTML does not contain it. Not compared with the version of record. Figures
are images: only captions seen.

**Problem (§2.1–§2.2).** One objective f and J constraints c_j(x) ≤ 0. All are black boxes, observed together, over
continuous parameters. Observations are noisy: y_i = f(x_i) + ε_i, ε_i ~ N(0, τ_i²) (§2.1). Constraint data may
have heteroscedastic noise (§3.2). One level, one decision-maker. Setting: A/B tests, where the measurement error is
"on the same order as the effect size itself" (§6.1).

**Method (§3–§4).**
- Utility (§3.1): the best feasible observed objective, or a penalty −M when no observation is feasible. M should
  exceed the largest GP (Gaussian process) estimate of the objective (§3.1, footnote 1).
- EI (expected improvement) with infeasibility, Eq. (5): the constrained EI times the product of the probabilities
  of feasibility. When no observation is feasible, the factor is (M − μ(x)) instead of EI. So the acquisition trades
  the objective against feasibility; the heuristic of Gelbart et al. maximises feasibility only (§3.1, last
  paragraph).
- Noisy EI (NEI), Eq. (6): the expectation of Eq. (5) over the GP posterior of the true objective and constraint
  values at all observed points. For batches and asynchronous runs, the integral also covers the pending points
  (§3.2, last paragraph; §4, text before Algorithm 1).
- Computation (§4): quasi-Monte Carlo (QMC) samples from a scrambled Sobol sequence (Proposition 2, Eq. 7,
  Algorithm 1). One noiseless GP per sample is built once and cached; NEI and its gradient are then cheap (§4).
- Settings (§5): Matérn 5/2 kernel; NUTS sampling of the hyperparameters, used at their posterior mean; SLSQP with
  random restarts. All methods were given the true noise variance of each observation (§5).

**Constraints under noise.**
- Heuristics fail when noise is high. Gelbart et al. take the best GP mean that meets each constraint with
  probability ≥ 1 − δ_j; under high noise this replicates good points until feasibility is proven (§2.2). Spearmint
  EI needs an incumbent feasible with probability ≥ 0.99; with noisy constraints there was often none, and it then
  ignored the objective (§7).
- NEI needs no incumbent: it integrates over which observations are feasible (Eq. 6).
- The objective and each constraint are assumed independent; the analytic inner EI needs it. Correlation between
  objective and constraints is called an open challenge (§7).
- NEI gives no value to infeasible points, because the utility is myopic (§7).

**Discrete, categorical and subset variables.**
- Continuous parameters only (abstract; §1). In §6.2, integer flags were "rounded after optimization for each
  proposal".
- NEI is zero at observed points, so it never replicates (§3.2). The authors: this "prevents NEI from being useful
  for discrete problems" (§7).
- No categorical or subset-valued variable.

**Batches.** Greedy batches: each new point maximises NEI integrated over the pending outcomes (§2.3, Eq. 3; §3.2).
Tests: batches of 5 (§5.2); one batch of 3 (§6.1); asynchronous runs, about 3 at a time (§6.2).

**Budget and results.**
- Synthetic (§5, §5.2): 4 problems with 2 or 6 parameters and 1 or 2 constraints. 5 Sobol points, then 9 batches of
  5: 50 evaluations; 100 replicates. NEI was best on all four (Fig. 3). PESC (predictive entropy search with
  constraints) equalled NEI on one problem and was worse than EI with heuristics on the other three (§5.2). About
  10 s per iteration for every method (§5.2). Noise standard deviation: 5 on Branin, 0.2 on Hartmann6 (§7).
- QMC (§5.1): 16 QMC samples gave the same optimiser distance as 50 Monte Carlo samples (Fig. 2).
- Ranking system (§6.1): 6 parameters, one objective, one constraint; 31 Sobol configurations, then one NEI batch of
  3, which found a feasible improvement.
- Server compiler (§6.2): 7 flags, some integer; 30 Sobol and 70 NEI configurations, 100 A/B tests of several hours
  each, about 3 in parallel. Median probability of feasibility: 0.77 for the Sobol points, 0.89 for the NEI points
  (Fig. 6).
- Choosing the best point under noise (§2.5): maximise (B − μ_f(x)) times the probability of feasibility over the
  evaluated points, with B a baseline (Eq. 4); or take the best posterior mean among the points feasible with
  probability ≥ 1 − δ. NEI's chosen points were feasible and better than those of EI with heuristics (Fig. 4).

**Several objectives.** None. Trade-offs enter as constraints (§1).

**Guarantees and limits.** No convergence theorem. A positive NEI estimated by sampling implies a positive NEI (§7).
Limits named in §7: no replication, no value for infeasible points, independence of objective and constraints.

**Software.** No code link in the text read. The method ran "dozens of optimizations" at Facebook (§1). BoTorch's
*Constraints* page cites this work (record D, *Leads not read*).

**For us (my reading).**
- Decision 2, inner search: the operator's responses use qLogNEI on Π (`spec.tex`, *Search driver*). The noisy EI is
  this paper's NEI. Its evidence: integrating over the noisy incumbent beats a plug-in best (§2.1; Fig. 3).
- Decision 2, outer search: early on, no policy may be known to meet G. Eq. (5) shows a sound acquisition for that
  case: it weighs the objective against the probability of feasibility. Whether BoTorch's multi-objective version
  has such a branch is checked in work 3 and in the tutorials (work 8).
- Search result: §2.5 gives two rules to pick points under noisy constraints (Eq. 4, or feasibility with probability
  ≥ 1 − δ). The estimate of Q_ε needs one such rule for G.
- Knobs: rounding after optimisation is what the paper did for integers (§6.2). Its authors say NEI does not suit
  discrete problems (§7). So this paper does not support the study's rounding of the zone coordinates, the vehicle
  type and the fleet size; work 2 treats discrete knobs.
- Noise: the paper gives each observation's noise variance to the GP (§5). The noise pilot can supply it for the
  study's runs (BoTorch's `train_Yvar`, record D).
- Replicated seeds at the same knobs get no value from NEI (§3.2). A replication rule would sit outside the
  acquisition.
- F and G come from the same run, so they are likely correlated; the paper assumes independence (§7).
- Decision 4: the server case is the closest in cost per evaluation: 100 evaluations of several hours, 7 parameters,
  about 3 in parallel, one objective, one constraint. It does not size the study's budget, which has more objectives
  and two levels.
- It does not solve the study's problem: one objective, one level.

### Work 2. Daulton, Wan, Eriksson, Balandat, Osborne and Bakshy 2022: discrete and mixed spaces by probabilistic reparameterisation

**Bibliographic data.** Daulton, S., Wan, X., Eriksson, D., Balandat, M., Osborne, M. A. and Bakshy, E. (2022).
*Bayesian optimization over discrete and mixed spaces via probabilistic reparameterization*. Advances in Neural
Information Processing Systems 35 (NeurIPS 2022). Preprint arXiv:2210.10199, v1 of 18 Oct 2022, the only version
(arXiv page). Affiliations: University of Oxford; Meta. Code: github.com/facebookresearch/bo_pr (§6).

**Evidence basis.** Read in full: arXiv v1, from the HTML `https://arxiv.org/html/2210.10199v1`, 22 Dec 2026: §1–§7,
the checklist, Appendices A–N; the reference list skimmed for leads. Figures are images: only captions seen. So the
evaluation counts of the tests (the x-axes of Fig. 2) are not seen. Not compared with the NeurIPS version.

**Problem (§2).** One black box f over X × Z: d ≥ 0 continuous parameters and d_z ≥ 1 discrete ones (binary,
ordinal, categorical; Table 1). Observations may be noisy: y = f + ε, ε ~ N(0, σ²) (§2). Constraints and several
objectives: App. D. One level.

**Method (§3–§4).**
- The usual approach (§2, Table 1): one-hot encode the categoricals, optimise the acquisition over a continuous
  relaxation, then round. Binary and ordinal: round; categorical: argmax over z′ ∈ [0,1]^C.
- Its flaws (§2; Fig. 1, middle): the acquisition at a non-integer point ignores the rounding and can exceed every
  feasible value. In the worst case, BO picks the same relaxed point again and again; its rounding is a design
  already evaluated, with zero acquisition value.
- PR (probabilistic reparameterisation): maximise the probabilistic objective E_{Z∼p(Z|θ)}[α(x, Z)] over (x, θ)
  (Eq. 1; Algorithm 1). Z has independent components: Bernoulli for a binary, floor plus Bernoulli for an ordinal,
  categorical over the simplex (Table 2; Eq. 3). The acquisition is evaluated only at feasible discrete designs (§3).
- Estimation: a Monte Carlo (MC) estimate of the objective (Eq. 6); a score-function gradient (Eq. 7) with a
  moving-average baseline (Eq. 8; App. C.4); sigmoid or softmax transforms with temperature τ = 0.1 (Table 3;
  App. G).
- Theory: maximisers of the probabilistic objective give maximisers of the acquisition (Theorem 1), so PR keeps the
  acquisition's regret bounds (Corollary 1). Stochastic gradient ascent converges in probability to a global
  maximiser as the steps and restarts grow and τ → 0 (Theorem 2). For ordinals, the proof does not strictly hold
  (App. B, footnote 4).
- Settings (§6; App. C, C.2, C.3): N = 128 MC samples; Adam with learning rate 1/40; 20 restarts, at most 200 steps;
  starts chosen from 1,024 Sobol points. GP kernel: Matérn 5/2 on binary and ordinal parameters, a categorical
  kernel on categoricals, combined as k_cat × k_ord + k_cat + k_ord. Initial design: min(20, 2·d_eff) Sobol points,
  with d_eff counted after one-hot encoding.

**Constraints under noise.** No special treatment. Welded beam has 5 black-box constraints, solved with EI and
feasible regret (§6; §6.2). PR with trust regions uses SCBO's settings when there are constraints (App. C.2). The
text read gives no noise level for any test.

**Discrete, categorical and subset variables.**
- Types: binary, ordinal, categorical (Tables 1–4).
- Subsets: one binary per element. The SVM problem selects features with 50 binaries, plus 3 continuous parameters
  (§6.2).
- Categoricals tested: 4 levels (welded beam); 4, 12 and 4 levels (chemical reaction) (§6.2; App. J, Fig. 17).
- When feasible, enumerating the discrete options is the "gold standard"; PR matched it in log regret, in less wall
  time (App. E).

**Batches.** One design per iteration (Algorithm 1). No batch test in the text read.

**Budget and results.**
- 8 problems (§6.1–§6.2): Ackley (10 binary, 3 continuous); Mixed Int F1 (2 binary, 6 ordinal, 8 continuous);
  Rosenbrock (6 ordinal, 4 continuous); welded beam (1 binary, 1 categorical, 4 ordinal; 5 constraints); SVM feature
  selection (50 binary, 3 continuous); cellular network (15 ordinal, 15 continuous; a simulator); chemical reaction
  (3 categorical, 2 continuous); oil sorbent (5 ordinal, 2 continuous; 3 objectives, with EHVI).
- 20 replications (§6). HyBO ran only 60 iterations on SVM because of its wall time (§6). The other evaluation counts
  are in Fig. 2, not seen.
- Baselines (§6, first paragraph): two other ways to optimise the acquisition, the continuous relaxation ("Cont.
  Relax.") and "Exact Round" (ref. [26]: the acquisition evaluated at rounded designs, with finite-difference
  gradients; App. C.2); and two methods for mixed BO, a modified Casmopolitan and HyBO.
- PR, or PR with trust regions, beat every baseline on every problem; HyBO was comparable on Mixed Int F1 (§6.3). PR
  beat Cont. Relax. and Exact Round also on the constrained and the 3-objective problems (§6.3). No sentence of the
  text compares Cont. Relax. with Exact Round (my search, 29 Dec 2026; Fig. 2 not seen).
- Cost: PR's cost grows additively with the number of GPs when they are evaluated one after another; constrained and
  multi-objective cases therefore cost much wall time (§6.3). The tests took 2,009.82 hours on one V100 GPU (App. C).
  128 MC samples matched 1,024; 64 or fewer degraded slightly (App. F).
- EI worked better than UCB with PR on most problems (App. K).

**Several objectives.** One test with 3 objectives and EHVI; reference point from a scaled nadir point (App. C.1).
Trust regions for several objectives are left to future work (§6).

**Guarantees and limits.** Theorems 1–2 concern the optimisation of the acquisition; BO's own regret is inherited
where a bound exists (Corollary 1). Limit named: demanding MC integration (§7).

**Software.** Built on BoTorch (App. C.2). My check of the BoTorch source at tag v0.16.1 (GitHub listings and the
file `botorch/optim/optimize_mixed.py`, 22 Dec 2026):
- no PR module in `botorch/acquisition` or `botorch_community/acquisition`;
- `optimize_acqf_mixed_alternating` (docstring): alternating local search over integer (±1 step) and categorical
  (1-Hamming) neighbours, with L-BFGS steps on the continuous parameters. Integer dimensions with more than 20
  values are relaxed and rounded (`MAX_DISCRETE_VALUES = 20`). A batch of q points is built only sequentially.

**For us (my reading).**
- The study's encoding is the continuous relaxation of Table 1: a zone kept at 0.5 is binary rounding; the largest
  per-choice coordinate is the categorical argmax; the fleet size is ordinal rounding (`spec.tex`, *Search driver*).
  PR, or PR with trust regions, beat this relaxation on all eight problems (§6.3).
- Duplicates are a real risk for the study's loop. An evaluated design has zero NEI (work 1, §3.2), but a relaxed
  point near it can score high and round back to it (§2). The loop should at least reject a rounded proposal that
  repeats an evaluated design.
- Zone subsets: one binary per zone is the paper's way (SVM, 50 binaries). PR treats the binaries as independent
  (Eq. 3); nothing enforces a contiguous service area.
- Library route: `optimize_acqf_mixed_alternating` is in BoTorch 0.16.1 and evaluates the acquisition only at
  rounded designs; PR is not in BoTorch 0.16.1. This paper does not test `optimize_acqf_mixed_alternating`, and it
  does not compare its two baselines, the relaxation and the evaluation at rounded designs, with each other. So the
  case for the library route against the relaxation rests on the argument of §2, not on a result of §6.3.
- Computation time: the study models 4 objectives, the constraints and Π. PR's cost grows with the number of GPs
  (§6.3), on top of qLogNEHVI's cost at 4 objectives (record D). This bears on the Jira task on computation time.
- Enumeration: if the discrete part is small (a few vehicle types and fleet sizes), enumeration is the gold standard
  (App. E). The zone subsets grow as 2^n and need PR or local search.
- Decision 4: the initial design min(20, 2·d_eff) of App. C is one reference for the size of the Sobol design.
- It does not solve the study's problem: one level; one objective in seven of the eight tests. It addresses one
  step of the study's loop: maximising the acquisition over mixed knobs.

### Work 3. Daulton, Balandat and Bakshy 2020: differentiable expected hypervolume improvement for parallel multi-objective BO

**Bibliographic data.** Daulton, S., Balandat, M. and Bakshy, E. (2020). *Differentiable expected hypervolume
improvement for parallel multi-objective Bayesian optimization*. Advances in Neural Information Processing Systems 33
(NeurIPS 2020). Preprint arXiv:2006.05078: v1 of 9 Jun 2020, v2 of 11 Jun 2020, v3 of 23 Oct 2020 (arXiv page).
Affiliation: Facebook. Code: BoTorch (§5, footnote 5).

**Evidence basis.** Read in full: arXiv v3, from the HTML `https://arxiv.org/html/2006.05078v3`, 22 Dec 2026: §1–§7,
Appendices A–F, Tables 1–4; the reference list skimmed. Exception: the displayed algebra of the proofs in App. C was
skimmed; their statements and steps were read. Figures are images: only captions seen. Not compared with the NeurIPS
version.

**Problem (§1.1; §3.4).** M black-box objectives over a bounded continuous set X ⊂ R^d, to be maximised; V black-box
constraints c ≥ 0, observed with the objectives. Target: the feasible Pareto set (§3.4). Evaluations may run in
parallel (§1). One level. The method assumes noiseless observations (§6).

**Method (§3–§4).**
- qEHVI (the expected hypervolume improvement of q points): the hypervolume improvement of q points, computed on a
  box decomposition of the non-dominated space with the inclusion-exclusion principle (Eqs. 1–3), averaged over
  quasi-Monte Carlo (QMC) samples of the joint posterior (Eqs. 4–5). The reference point is assumed known (§3).
- Gradients by auto-differentiation; deterministic optimisation by sample average approximation, with almost sure
  convergence of the maximiser as the sample count grows (§4.2; App. C, Theorem 2). Proposition 1 (App. C): the
  sample gradient is unbiased.
- Batches: sequential greedy selection that integrates over the pending points (§4.3). Its regret is at most
  α*/e, because qEHVI is submodular (App. B). Integrating over the pending points beat imputing the posterior mean
  and beat joint optimisation (Fig. 2b).
- qParEGO, also new here (App. E.1.2): augmented Chebyshev scalarisation of posterior samples, MC EI, new random
  weights for each point of a batch. Constraints: EI weighted by the probability of feasibility. Noise: "trivially
  extended" with noisy EI (qNParEGO); the tests used plain EI because all problems were noiseless.
- Settings (App. E.1): independent GPs, Matérn 5/2 with ARD, MAP hyperparameters; 2(d + 1) Sobol initial points;
  N = 128 QMC samples; L-BFGS-B, at most 200 iterations.

**Constraints under noise.**
- Feasibility weighting at the sample level: an infeasible candidate adds zero hypervolume; the indicator becomes a
  sigmoid with temperature ε, exact as ε → 0 (§3.4; App. A.3, Eqs. 9–12). With MC integration, objectives and
  constraints need not be independent (App. A.3). Theorem 1 (App. A.3.1): the constrained improvement equals an
  unconstrained one in M + V dimensions.
- Noise is not treated: the method assumes noiseless data (§6). Tests with a constraint: C2-DTLZ2 (d = 12, M = 2,
  V = 1) and constrained Branin-Currin, both noiseless (§5; App. E.2).
- The text read has no rule for the case where no evaluated point is feasible (my check).

**Discrete, categorical and subset variables.** None: continuous X ⊂ R^d (§1.1). qEHVI is differentiable with
probability 1 only when the batch has no repeated points (§4.1, footnote 4).

**Batches.** q = 1, 2, 4, 8 in the timing tables (Tables 1, 3). Larger q converged faster per iteration for all
methods; qEHVI's performance per evaluation "does not deteriorate substantially" with q (§5.1, Fig. 4b; App. F.2).
The work grows as 2^q − 1 subsets (§3.3).

**Budget and results.**
- Problems (§5; App. E.2, F.1): Branin-Currin (d = 2, M = 2); C2-DTLZ2 (d = 12, M = 2, V = 1); DTLZ2 (d = 6,
  M = 2); vehicle crash safety (d = 5, M = 3, a surrogate); adaptive bitrate control (4 parameters, a simulator; the
  text says two objectives, its reference point has three components, Table 2).
- Budget stated once: 100 evaluations plus the initial Sobol design, 20 trials (Fig. 2 caption). Other budgets are in
  figures, not seen.
- qEHVI beat all baselines in sequential optimisation on every problem (§5.1, Fig. 3).
- Noise test (App. F.3): Branin-Currin with noise of standard deviation 1 % of each objective's range. qEHVI beat
  qNParEGO, PESMO and TS-TCH, which do model noise (Fig. 9).
- Wall time per acquisition optimisation (Table 1): sequential qEHVI 3.6–67.5 s on a CPU; at q = 8 on a V100 GPU,
  100–256 s.
- Four objectives (App. F.4): exact box decompositions become "prohibitively" costly at M ≥ 4. On DTLZ2 with M = 4
  (Table 4, CPU): exact qEHVI 459.33 s; approximate decomposition with ζ = 10^-3, 9.53 s; qParEGO 5.6 s. The coarser
  approximations still beat qParEGO in log hypervolume difference (Fig. 10). My check: the text says "2-7x" faster
  than exact; Table 4 gives 6.6x at M = 3 and 48x at M = 4 for ζ = 10^-3 (my arithmetic).

**Several objectives.** The core of the paper. Reference point (App. E.1.1): the hypervolume is sensitive to it; the
tests assume it is known. A dynamic reference point, y_nadir − 0.1·|y_nadir| of the observed front, gave similar
mean performance with higher variance; it may miss parts of a discontinuous front.

**Guarantees and limits.** Convergence of the acquisition maximiser under sample average approximation (Theorem 2);
the 1/e bound for greedy batches (App. B). No convergence result for BO itself. Limits (§6): noiseless observations;
scalability limited by the box decomposition, so high-dimensional objective spaces are out of reach.

**Software.** BoTorch (§5, footnote 5); the baselines PESMO, SMS-EGO and TS-TCH from Spearmint (§5, footnote 6).

**For us (my reading).**
- Decision 2, outer search: the study's qLogNEHVI descends from this paper's qEHVI, through the noisy version and
  the log transform (record D, Papers 1 and 2). From this paper come the feasibility weighting of constraints at the
  sample level (App. A.3) and the greedy batches over pending points (§4.3).
- Constraints G: an infeasible candidate adds nothing (App. A.3). The paper has no special branch for "no feasible
  point yet" (unlike work 1, Eq. 5). The reference point then decides what counts as an improvement. The study must
  fix a reference point in F space; a status-quo policy is one candidate.
- Four objectives: the study has k = 4. Exact decompositions are costly at M ≥ 4 (App. F.4; Table 4: 459 s against
  9.5 s with ζ = 10^-3 on a CPU). Record D found BoTorch's approximate decompositions (`alpha`). The study should set
  this option and time it; this bears on the Jira task on computation time.
- Batches: the cost grows as 2^q − 1 (§3.3). With q set to the number of parallel Euler runs, the cost per batch is
  the price of parallelism; sample efficiency per evaluation held up (§5.1, Fig. 4b).
- Fallback: qNParEGO handles noise and constraints at a much lower cost (App. E.1.2; Tables 1 and 4). It is the
  natural cheaper method for the fallback of `spec.tex`, *Search driver*.
- Knobs: continuous only. The discrete knobs need work 2's tools.
- Decision 4: 100 evaluations plus 2(d + 1) initial points for d = 6, M = 2 (Fig. 2). Two to four objectives and up
  to 12 parameters were tested, all noiseless. Nothing here sizes 300 to 600 noisy runs.
- It does not solve the study's problem: one level, noiseless, continuous.

### Work 4. Eriksson and Poloczek 2021: scalable constrained Bayesian optimisation (SCBO)

**Bibliographic data.** Eriksson, D. and Poloczek, M. (2021). *Scalable constrained Bayesian optimization*.
Proceedings of AISTATS 2021 (arXiv comment: "To appear in Proceedings of AISTATS 2021"). Preprint arXiv:2002.08526:
v1 of 20 Feb 2020, v2 of 24 Feb 2020, v3 of 28 Feb 2021 (arXiv page). The work was done at Uber AI (title-page
footnote).

**Evidence basis.** Read in full: arXiv v3, from the HTML `https://arxiv.org/html/2002.08526v3`, 22 Dec 2026: §1–§5
and the supplement, Appendices A–G, Table 1; the reference list not read. Exception: the rows of Table 2 (App. B)
were not read; the two timings quoted in the text of App. B were. Figures are images: only captions seen. Not
compared with the AISTATS version.

**Problem (§2, Eq. 1).** Minimise f(x) subject to c_ℓ(x) ≤ 0, ℓ = 1, …, m, over a compact Ω ⊂ R^d. Objective and
constraints are observed together, with Gaussian noise of known variances λ; "in practice" the variances are
estimated with the GP hyperparameters (§2). Goal under noise: the best expected objective among the points feasible
with probability ≥ 1 − δ (§2). One objective, one level. Several objectives are mentioned only as constrained
reformulations (§1).

**Method (§3; App. A, C).**
- Trust region of TuRBO (one local GP region that moves with the best point, grows after τ_s successes and halves
  after τ_f failures; restart below L_min) (§3; App. C).
- Thompson sampling with constraints (§3): draw one joint posterior sample of f and all c_ℓ on r candidates in the
  trust region. Pick the best sampled-feasible candidate; if none is feasible, pick the one of least total violation
  Σ max(ĉ_ℓ, 0), with ties broken by the objective. A batch repeats the draw q times (§3.1, step 2c).
- Transformations (§3; Fig. 1): a Gaussian copula on the objective; bilog(y) = sgn(y) ln(1 + |y|) on each
  constraint, which stretches values near zero, where feasibility changes.
- Trust-region centre: the best feasible point, else the least total violation; under noise, the posterior mean
  replaces the observation (§3).
- Recommendation under noise: the least posterior mean among the points feasible with probability ≥ 1 − δ (§3.1,
  step 3).
- Settings (App. A, C): Matérn 5/2 with ARD; horseshoe prior on the noise variance; τ_s = max(3, ⌈d/10⌉),
  τ_f = ⌈d/q⌉, L_init = 0.8, L_max = 1.6, L_min = 2^-7; r = min(200d, 5000) candidates. Many constraints: GPs fitted
  as one batch on a GPU (GPyTorch, KeOPS). In App. B, 100 GPs of 8,000 points took about 2 minutes, against
  37 minutes with Cholesky.

**Constraints under noise.** The noisy case is defined (§2) and handled through posterior means and the 1 − δ rule
(§3; §3.1). All benchmarks were noiseless (§4). So the paper gives no evidence on noisy constraints. When no
feasible point is known, the least total violation guides the search (§3).

**Discrete, categorical and subset variables.** None treated. One test rounds two thicknesses to multiples of 0.0625
before evaluation (App. G.2). MOPTA08's 124 variables include materials (§4.6); their treatment is not stated.

**Batches.** q = 1 (§4.1–§4.2), 10 (§4.6), 50 (§4.3–§4.4) and 100 (§4.5). Asynchronous batches are supported (§1;
§3).

**Budget and results.** 30 replications; a Latin hypercube as initial design (§4).
- Four physics problems, 3 to 7 dimensions, 4 to 11 constraints: 100 evaluations, q = 1, 10 initial points. SCBO
  was best or joint best on all four (§4.1, Fig. 2).
- 10D Ackley with 2 constraints, feasible fraction 2.2·10^-5: 200 evaluations, q = 1. SCBO best; one PESC run took
  3 hours, the others minutes (§4.2).
- 12D lunar lander, the mean reward over m terrains, with one constraint per terrain (reward ≥ 200): 1,000
  evaluations, q = 50, 50 initial points. Runs with a feasible controller, SCBO against cEI: 28/30 and 27/30
  (m = 10), 26/30 and 10/30 (m = 30), 27/30 and 8/30 (m = 50) (§4.4, Table 1).
- 60D rover, 15 constraints: 5,000 evaluations, q = 100 (§4.5). 124D MOPTA08, 68 constraints: 2,000 evaluations,
  q = 10, 130 initial points; SCBO feasible in 30/30 runs, COBYLA in 11/30 (§4.6).
- Ablation (§4.7, Fig. 5): the trust region is critical on the 30D and 5D problems; on a smooth 2D problem, global
  BO with EI did better; TS against EI made no visible difference on one problem and favoured TS on another.
- Background claim: BO has traditionally handled "at most 15" variables and a couple of hundred evaluations (§1.1).

**Several objectives.** None.

**Guarantees and limits.** Global consistency for noise-free observations, with restarts, a unique minimiser and a
minimum improvement γ (App. D, Theorem 1). Future work: correlated objective and constraints (§5).

**Software.** GPyTorch and KeOPS (App. A). My check of BoTorch at tag v0.16.1 (`botorch/models/transforms/outcome.py`,
22 Dec 2026): a `Bilog` outcome transform exists; no copula transform is among the outcome transforms listed there.

**For us (my reading).**
- The Q_ε condition, G(x_M, x′_O) ≤ 0 for every x′_O in BR_ε(x_M), has the shape of the lunar-lander problem: one
  constraint per scenario. There, SCBO kept finding feasible points as the scenarios grew to 50, while cEI did not
  (Table 1). This is the only evidence read on many per-scenario constraints.
- No feasible policy yet: the least-total-violation rule (§3) is a simple, tested fallback for the outer search.
  Work 1's Eq. (5) is the EI-based alternative.
- Constraint scaling: bilog emphasises the sign of a constraint (§3). It is in BoTorch 0.16.1 (`Bilog`). The study's
  G may mix very different scales. The search divides each constraint by the standard deviation of its values over the
  policies tried, so the scales do not matter. Bilog would also damp extreme values; it is worth a test in the noise
  pilot.
- Trust regions help in high dimensions (§4.7). The study's knobs are few (record B, item 4), and on a smooth 2D
  problem global BO did better (§4.7). So trust regions are not a priority for the study.
- Noise: defined but not tested here. The 1 − δ recommendation rule matches work 1, §2.5.
- Decision 4: 100 to 200 evaluations sufficed in 3 to 10 dimensions with q = 1 (§4.1–§4.2). These are single-objective
  and noiseless.
- It does not solve the study's problem: one objective, one level, noiseless tests.

### Work 5. Horn, Dagge, Sun and Bischl 2017: first investigations on noisy model-based multi-objective optimisation

**Bibliographic data.** Horn, D., Dagge, M., Sun, X. and Bischl, B. (2017). *First investigations on noisy
model-based multi-objective optimization*. In: Trautmann, H. et al. (eds), Evolutionary Multi-Criterion Optimization
(EMO 2017), Lecture Notes in Computer Science 10173, pp. 298–313. Springer. doi:10.1007/978-3-319-54157-0_21. First
online 19 Feb 2017. Affiliations: TU Dortmund University; LMU Munich (chapter page).

**Evidence basis.** Read in full: the version of record, from the Springer chapter HTML
`https://link.springer.com/chapter/10.1007/978-3-319-54157-0_21` (access through the ETH licence), 22 Dec 2026:
abstract, §1–§6, the note; Tables 1, 4 and 6 from their separate table pages. Not read: Tables 2, 3, 5, 7 and 8 (the
ANOVA and t-test tables; only the text's summary of them), Algorithms 1–2 and the figures (images; captions only),
and the reference list.

**Problem (§1–§3).** Several objectives, observed with noise: y(x) = f(x) + ε(x) (§3). Evaluations are expensive and
the budget is small, so evolutionary methods do not fit (§1). No constraints. One level. Two challenges (§3): noisy
data mislead the search (I); the returned front is too optimistic (II).

**Method (§2–§3).** Four noise strategies, each added to SMS-EGO (one Kriging model per objective; new points by
hypervolume contribution) (§2):
- enlarged: ignore the noise, one evaluation per point (§3.1);
- repeated: every point evaluated k + 1 times, the model fitted to the means (§3.1);
- rolling tide (adapted from an evolutionary method): each iteration adds one new point and re-evaluates the k
  Pareto points with the fewest evaluations; the authors suggest running these k + 1 evaluations as one parallel
  batch (§3.2–§3.3);
- reinforced (new here): enlarged during the search, then k extra evaluations of each final Pareto point (§3.2).
- Models (§3.3): interpolating Kriging cannot fit repeated noisy values, so it is fitted to means; a nugget λ makes
  it approximate the data. The front can be read from the data (the "tune front") or from the model's predictions
  at the Pareto set (the "model front").

**Constraints under noise.** None.

**Discrete, categorical and subset variables.** None: continuous parameters, on a log scale in §5.

**Batches.** Only in the rolling-tide strategy: the new point and its k re-evaluations form one batch (§3.3).

**Budget and results.**
- Artificial test (§4.1): UF1–UF10 (2 or 3 objectives, by the reference points of Fig. 1), d = 5; Gaussian noise
  with covariance σ·I_m, σ ∈ {0, 0.01, 0.1, 1}. Budget 8d + 32d(k + 1) with k = 4: 840 evaluations (Table 1; my
  arithmetic). Table 1 splits it by strategy, for example 8d(k + 1) initial evaluations for the repeated one.
- Results (§4.2): every SMS-EGO variant beat the baselines in nearly all cases. Up to σ = 0.1, the enlarged and
  reinforced variants were best: "ignoring the noise is the best way to handle it". At σ = 1 the noise exceeded the
  range of the trade-offs, and no method clearly beat random search on several functions.
- Optimistic fronts (§4.3, Fig. 2): the enlarged variant's tune front was far from the true front; the reinforced
  one was much closer. A nugget λ = 0.01 kept the hypervolume (Table 5, as summarised in §4.3); larger nuggets
  lowered it. With noise, the enlarged variant's model front was better than its tune front.
- Machine-learning test (§5): two objectives (false-negative and false-positive rates of an SVM), d = 3, one 10 %
  holdout per evaluation, 8 data sets (Table 6). Here the rolling-tide and repeated variants were best; the enlarged
  and reinforced ones were worse than a repeated random search (§5.2).
- Runtime of the method itself (Table 4, averages over the test functions): enlarged SMS-EGO 53,965 s, reinforced
  37,327 s, rolling tide 8,721 s, repeated 699 s.

**Several objectives.** SMS-EGO's hypervolume infill (§2). Quality: hypervolume of the "test front" (the final
Pareto set re-evaluated without noise), and the average Hausdorff distance between the tune front and the test front
(§4.1).

**Guarantees and limits.** No theory. The two tests disagree on the best strategy; the authors give no rule for
choosing (§1; §6). Their explanation (§6): with homogeneous noise, new points pay more than repeats, because the model
smooths the noise; with noise that varies over X, re-evaluations pay more. Their later results favour small nuggets
for every σ (§6).

**Software.** R packages mlrMBO, mlr and BatchExperiments (§4.1).

**For us (my reading).**
- Decision 4 and the noise pilot: the best use of seeds depends on whether the seed noise varies with the knobs (§6).
  The pilot should measure the noise at several knob settings, not at one.
- Search result: a front read from single noisy runs is too optimistic (§3, challenge II; §4.3). Before reporting
  P_ε, the study should re-run its final Pareto policies with extra seeds (the reinforced step) or report the model
  front. The budget must reserve runs for this step.
- Replicates: fitting the model to means of replicates discards the noise information (§3.3). A GP with a noise term
  (BoTorch's default; record D) takes replicates directly.
- Batches: the rolling-tide batch (one new point and k re-evaluations) fits Euler's parallel runs (§3.3).
- Budget: 840 evaluations for d = 5 and about 500 for d = 3 (my arithmetic for §5, which uses the settings of §4), one
  level, no constraints. The study's 300 to 600 runs sit at this scale for a harder problem.
- It does not solve the study's problem: one level, no constraints, an older method (SMS-EGO with Kriging).

### Work 6. Garrido-Merchán and Hernández-Lobato: predictive entropy search for several objectives with constraints (PESMOC, 2019) and its parallel version (PPESMOC, 2020)

**Bibliographic data (found 22 Dec 2026; Crossref and arXiv pages).**
- 6a. Garrido-Merchán, E. C. and Hernández-Lobato, D. (2019). *Predictive entropy search for multi-objective
  Bayesian optimization with constraints*. Neurocomputing 361, 50–68. doi:10.1016/j.neucom.2019.06.025. Preprint
  arXiv:1609.01051: v1 of 5 Sep 2016, v2 of 26 Sep 2016, "6 pages 2 figures" (arXiv comment).
- 6b. Garrido-Merchán, E. C. and Hernández-Lobato, D. (2020). *Parallel predictive entropy search for multi-objective
  Bayesian optimization with constraints*. Preprint arXiv:2004.00601: v1 of 1 Apr 2020, v2 of 1 Jul 2021. A journal
  version with a longer title ("... applied to the tuning of machine learning algorithms") appeared in Expert Systems
  with Applications 215 (2023), 119328, doi:10.1016/j.eswa.2022.119328 (Crossref record only). Affiliation:
  Universidad Autónoma de Madrid.

**Evidence basis.**
- 6a: read in full: arXiv v2, from the HTML `https://arxiv.org/html/1609.01051v2`, 22 Dec 2026: §I–§IV; displayed
  equations skimmed; references not read. This is a 2016 six-page version. Not read: the 19-page journal version of
  2019 (ScienceDirect; see *Needs a download*). Facts below hold for the 2016 version only.
- 6b: read in part: arXiv v2, from the HTML `https://arxiv.org/html/2004.00601v2`, 22 Dec 2026: §1, §2, §3.1, §3.2,
  §3.5, §4, §5 with Tables 1–3, §6. Not read: §3.3–§3.4 (the expectation-propagation approximation) beyond notes on
  noise and cost, the supplement, the references, the journal version of 2023.

**Problem (6a §I; 6b §2).** K objectives and C constraints c_j(x) ≥ 0 over a bounded X ⊂ R^d. Black boxes with i.i.d.
Gaussian noise; independent GPs; all functions evaluated at the same x ("coupled"). Target: the Pareto set within the
feasible set. One level.

**Method.**
- 6a (§II): choose x to maximise the expected reduction of the entropy of the feasible Pareto set. The mutual
  information is rewritten so that only predictive entropies are needed (Eq. 3). Pareto sets are sampled from GP
  posterior samples, optimised on a grid (§II); expectation propagation (EP) approximates the conditional predictive
  distribution (§II-A). The acquisition is a sum over objectives and constraints, which allows a "decoupled"
  evaluation of single functions (§II-B). Cost O(KCq³), with q the number of observations plus the size of a Pareto
  sample, set to 50 (§II-B).
- 6b (§3.2; §5): the same criterion for a batch of B points at once, with exact gradients by automatic
  differentiation; L-BFGS from one random start (§5). Baselines: random batches; "parallel sequential" versions of
  PESMOC and BMOO (a constrained EHVI of Feliot et al.), which fill a batch one point at a time with the posterior
  mean as a fantasy observation (§2.2; §4; §5).

**Constraints under noise.** Constraints are noisy black boxes with their own GPs (6a §II; 6b §2.1). The final
recommendation keeps only points feasible "with high probability", by optimising the GP means on a grid (6b §5).
An infeasible recommended point scores zero hypervolume in the tests (6a §III; 6b §5.1).

**Discrete, categorical and subset variables.** Not treated in the parts read. 6b's real tests include integer
parameters (number of trees, attributes, minimum split size; hidden units and layers) (§5.3); how they are handled is
not stated in the parts read.

**Batches.** 6a: one point per iteration; batches named as future work (§IV). 6b: B = 4, 8, 10, 20 (§5.1); B = 4
(§5.2–§5.3); timings up to B = 50 (Table 1).

**Budget and results.**
- 6a (§III): 100 synthetic problems drawn from GP priors, d = 3, 2 objectives, 2 constraints; 100 evaluations;
  noiseless and noise standard deviation 0.1. Compared only with random search, which it beat (Fig. 1).
- 6b, synthetic (§5.1): d = 4, 2 objectives, 2 constraints; 100 evaluations of each black box; 100 repetitions.
  Noiseless: PPESMOC best. Noisy (variance 0.1): the three BO methods "perform similarly", all better than random.
- 6b, benchmarks (§5.2): six classical constrained problems, noise variance 1 % of each range, B = 4: PPESMOC
  "similar or better" most of the time.
- 6b, real (§5.3): a gradient-boosting ensemble (5 parameters, 2 objectives, 1 constraint), 100 and 200 evaluations,
  B = 4; a neural network (8 parameters, 2 objectives, chip area from a simulator), 60 evaluations, B = 4.
  Hypervolumes (Tables 2–3): at 200 evaluations 0.316 ± 0.006 (PPESMOC) against 0.315 ± 0.008 (PS_PESMOC); at
  60 evaluations 29.23 ± 0.38 against 29.09 ± 0.97. My check: these differences are far inside one standard error,
  although the text says PPESMOC "performs better" (§5.3).
- 6b, time to choose a batch (Table 1, medians): PPESMOC 697 s (B = 4) to 1,274 s (B = 50); parallel-sequential
  PESMOC 191 s to 1,960 s. PPESMOC is cheaper only at B = 50.
- 6b's conclusion (§6): for small batches, the simple parallel-sequential methods are cheap and often as good.

**Several objectives.** Information gain about the feasible Pareto set; quality by hypervolume (6a §III; 6b §5).
6a argues that EHVI is limited to "two or three" objectives (§IV); work 3 later ran qEHVI with 4 objectives (App. F.4).

**Guarantees and limits.** No theory beyond the approximation check of 6b §3.5. Methods need EP approximations and a
grid to sample Pareto sets (6a §II; 6b §3.2).

**Software.** Spearmint (6a §III).

**For us (my reading).**
- Decision 2: entropy search is an alternative to qLogNEHVI with noisy constraints and batches. The evidence does not
  favour switching: under noise, 6b's methods performed similarly (§5.1); work 1 found PESC worse than noisy EI under
  high noise (work 1, §5.2); work 3 found qEHVI better than PESMO (work 3, §5.1).
- Batches: 6b's conclusion supports what BoTorch does: greedy batch filling with pending points is fine for small
  batches (§6). BoTorch integrates over the pending points rather than using the posterior mean (work 3, §4.3).
- Recommendation under noise: "feasible with high probability" plus the GP means (6b §5) matches the 1 − δ rule of
  works 1 and 4.
- Decoupled evaluation (6a §II-B) does not apply: one MATSim run returns all outputs together (record B, lines
  20–21).
- Decision 4: 60 to 400 evaluations in 3 to 8 dimensions, 2 objectives, 1 or 2 constraints, B = 4 (6a §III; 6b §5).
- It does not solve the study's problem: one level, two objectives in every test.

### Work 7. Galuzio, de Vasconcelos Segundo, Coelho and Mariani 2020: MOBOpt, multi-objective Bayesian optimisation

**Bibliographic data.** Galuzio, P. P., de Vasconcelos Segundo, E. H., Coelho, L. dos S. and Mariani, V. C. (2020).
*MOBOpt — multi-objective Bayesian optimization*. SoftwareX 12, 100520. doi:10.1016/j.softx.2020.100520 (README of
the repository). No preprint found (web search, 22 Dec 2026). Code: github.com/ppgaluzio/MOBOpt, MIT licence; the
version described in the paper is release v1.0 (README).

**Evidence basis.**
- The paper: not read. The DOI resolves to ScienceDirect, which closed the connection to a plain request (22 Dec
  2026). See *Needs a download*.
- Read instead, as documentation of the library (not of the paper): the README and the wiki page *Home* (last
  edited 5 Mar 2020), and, in part, the source file `mobopt/_bayes.py` on the branch `master` (last push 14 Apr 2023):
  the docstrings of `MOBayesianOpt`, `maximize` and the objective passed to NSGA-II, and the main loop. The branch
  may differ from release v1.0. Facts below are about this code, not about the paper's tests or results.

**What the code does (`_bayes.py`, `master`; my reading of the code).**
- One scikit-learn Gaussian process per objective; default kernel Matérn ν = 1.5 (lines 169–175). No noise term is
  set; the regressor's default applies (my reading).
- Each iteration (`maximize`, lines 355–427): refit the GPs; run NSGA-II on the GP means to get a model front of
  `n_pts` points (default 100); pick the front point farthest from the evaluated points, mixing distances in objective
  and search space with weight `q` (default 0.5); with probability `prob` (default 0.1), replace one coordinate by a
  random value. One evaluation per iteration.
- Constraints (docstring, lines 55–60; lines 180–184 and 558–568): known inequality functions g(x) ≥ 0 of the
  inputs, added as a penalty of 10^10 times the violation to the GP means. Equality constraints raise an error.
  Constraints on black-box outputs are not supported.
- Variables: continuous bounds only (`pbounds`; wiki *Calling the optimizer*).
- Output: the NSGA-II front of the GP means and its inputs (docstring of `maximize`), plus the non-dominated
  evaluated points (`y_Pareto`, `x_Pareto`).

**Questions of the brief.** Constraints under noise: none (no outcome constraints, no noise model by default).
Discrete or subset variables: none. Batches: none. Budget of the paper's tests: not read.

**For us (my reading).**
- Decision 3: MOBOpt lacks what the study needs: noisy outputs, black-box constraints, batches, mixed knobs. This
  supports BoTorch.
- It fits the setting of Cortina 2023 (record A2): a deterministic simulator and constraints on the inputs only.
  The default output is a model front of GP means, without uncertainty; whether Cortina reported that front or the
  evaluated points is not in record A2's part read here.
- It does not solve the study's problem.

### Work 8. Documentation: the Ax tutorial *Automating Orchestration*; the BoTorch tutorials *multi_objective_bo* and *constrained_multi_objective_bo*

**Sources and evidence basis** (all read as documentation, 22 Dec 2026).
- 8a. Ax tutorial *Automating Orchestration*, `https://ax.dev/docs/tutorials/automating/`, page version "1.3.1".
  Read in full, except the analysis cards of Step 6 (skimmed). Steps are numbered 1, 2, 3, 5, 6 on the page.
- 8b. BoTorch tutorial *multi_objective_bo* (title: "Noisy, Parallel, Multi-Objective BO in BoTorch with qEHVI,
  qNEHVI, and qNParEGO"). 8c. BoTorch tutorial *constrained_multi_objective_bo* ("Constrained, Parallel,
  Multi-Objective BO in BoTorch with qNEHVI, and qParEGO"). Read in full, as the notebooks at tag v0.16.1, the
  study's version: `tutorials/multi_objective_bo/multi_objective_bo.ipynb` and
  `tutorials/constrained_multi_objective_bo/constrained_multi_objective_bo.ipynb` in github.com/pytorch/botorch
  (markdown, code and text outputs; plots not seen). These are the notebooks behind botorch.org/docs/tutorials/.

**8a. Ax: what the orchestration does.**
- The `Client` runs a closed loop with `run_trials`: it deploys trials, polls them, fetches data and generates new
  candidates (introduction). The user writes an `IRunner` (`run_trial`, `poll_trial`, optionally `stop_trial` for
  early stopping) and an `IMetric` (`fetch`) (Step 2).
- `fetch` returns a value or a (mean, SEM) pair, when the external system reports its noise (Step 2).
- `run_trials` settings (Step 5): `max_trials`; `parallelism`, the most trials at once; `tolerated_trial_failure_rate`;
  `initial_seconds_between_polls`. The page warns that optimisation performance often drops as parallelism grows,
  because each new candidate then sees fewer observed trials (Step 5).
- The generation strategy chosen in the example: centre point, then Sobol, then BoTorch; it pauses when 5 trials
  await data (log output of Step 5). The orchestrator fixes the search space and the optimisation config (same log).
- Storage: with a SQL database, the `Client` saves snapshots during `run_trials` and can resume after a failure
  (Step 6). The best parameterisation is reported with the model's mean and variance (Step 6).
- Example size: one objective (Hartmann6), 6 parameters, 30 trials, parallelism 3 (Step 5).

**8b–8c. BoTorch: what the tutorials do (cell numbers of the notebooks).**
- Acquisitions: qNEHVI, qEHVI and qNParEGO (8b); qNEHVI and qParEGO with a constraint (8c). Both "strongly recommend"
  qNEHVI over qEHVI for batches or noise (8b cell 1; 8c cell 1). Neither tutorial uses the log variants (my check of
  the imports, 8b cell 10; 8c cell 10).
- Both recommend Ax "for a simple BO setup like this one" (8b cell 1; 8c cell 1).
- Models: one `SingleTaskGP` per outcome in a `ModelListGP`. With known noise variances passed as `train_yvar`;
  without them, a homoskedastic noise level is inferred (8b cells 7–8; 8c cells 7–8). Models are rebuilt every
  iteration, because not warm-starting the hyperparameters performed better (code comment, 8b cell 16; 8c cell 14).
- Design: 2(d + 1) Sobol points first (8b cell 7; 8c cell 7). Batches q = 4 (8b) and q = 2 (8c), built greedily with
  `sequential=True`; 10 restarts from 512 raw samples; 128 QMC samples; 20 batches (8b cells 9, 15; 8c cells 9, 13).
- qNEHVI: the evaluated designs enter as `X_baseline`; `prune_baseline=True` keeps only those with positive
  probability of being Pareto optimal; cached box decompositions make the cost polynomial in q (8b cell 11).
- Reference point: assumed known; in practice, "slightly worse than the lower bound" of the acceptable values, or a
  dynamic choice (8b cell 9; 8c cell 9). The exact partitioning is "very slow" with many Pareto points and more than
  5 objectives (8b cell 9).
- Constraints (8c): each constraint is a modelled output, with "negative values imply feasibility" (cell 8); it enters
  qNEHVI as a callable on posterior samples, `constraints=[lambda Z: Z[..., -1]]`, and the objectives are selected
  with `IdentityMCMultiOutputObjective` (cell 10). The feasible hypervolume is 0 while no feasible point dominates the
  reference point; in the printed run, qNEHVI stayed at 0.00 for the first two batches (cell 14).
- Noise (8b cell 1): BraninCurrin with noise standard deviations 15.19 and 0.63. The tutorial scores the
  hypervolume on the noiseless values of the evaluated designs (cell 16), which a real study cannot observe.

**For us: what the study's loop should do or check (my reading).**
- Pass the evaluated policies as `X_baseline` with pruning, and runs still on Euler as `X_pending` (record D).
- Constraints G: model them as outputs with the sign convention "negative is feasible" and pass them as callables
  (8c cells 8, 10). The pessimistic outcomes at W_ε are computed from several GP outputs; they can enter the same
  way, as a custom objective on posterior samples. Whether the study's estimate of W_ε can be written as such a
  function is for the search-driver owner to check.
- Reference point: from the municipality's least acceptable value of each objective, slightly worsened (8b cell 9).
- Noise: pass the seed variances of the noise pilot as `train_Yvar`, or let the GP infer one level (8b cell 7). An
  Ax-style (mean, SEM) per run is the format if seeds are replicated (8a Step 2).
- Refit the GPs from scratch at each batch (8b cell 16).
- Do not judge progress by the hypervolume of observed noisy values: the tutorials use true values the study does not
  have. Use model estimates or re-runs with extra seeds (works 1 and 5).
- The study's executor must do what Ax's orchestrator does: a concurrency limit, polling, a tolerated failure rate,
  and resumable storage (8a Steps 5–6). `spec.tex` already asks that a search resumes from recorded evaluations.
- Decision 3 stands: both tutorials point simple setups to Ax, and the study's nested search is not simple (record D
  reached the same conclusion from *Using BoTorch with Ax*).
- None of the three documents addresses a nested or bilevel search.

## Checks by the main session (22 Dec 2026)

- In the code (`zrt.search` at commit f92454928), the search optimises the acquisition on the continuous unit cube
  with `optimize_acqf` and rounds afterwards (`space.py`, `decode`: integers rounded, the largest categorical
  coordinate, zones kept at 0.5), and BoTorch 0.16.1 in the study's environment provides
  `optimize_acqf_mixed_alternating`. In the sources: Daulton et al. 2022, Table 1 (the continuous relaxation with
  rounding) and §6.3 (PR beats every baseline on all benchmark problems, HyBO comparable on Mixed Int F1); Daulton et
  al. 2020, Table 4 (DTLZ2, M = 4: qEHVI exact 459.33 s, approximate ζ = 10⁻³ 9.53 s). All hold.
- Added 29 Dec 2026 for the review of pull request #6 (Jira ZRT-81), checked in work 2 (arXiv v1 HTML) by the agent
  that fixed the review:
  - §6, first paragraph, names the two baselines for the optimisation of the acquisition: the continuous relaxation
    ("Cont. Relax.") and the exact rounding with approximate gradients ("Exact Round", ref. [26], Garrido-Merchán and
    Hernández-Lobato), which evaluates the acquisition at rounded designs.
  - §6.3 shows that PR, or PR with trust regions, beats both. No sentence of the text compares the two baselines with
    each other (my search of §1–§7 and of the appendices; Fig. 2, the plots, not seen).
  - `optimize_acqf_mixed_alternating` is neither baseline, and work 2 does not test it. So the change of `zrt.search`
    to `optimize_acqf_mixed_alternating` (commit f592b0d98, on `ZRT-66-test-game`) rests on the argument of §2, not
    on a measured result of §6.3. §2 argues that the relaxation can overestimate the acquisition and can propose an
    evaluated design again. Evaluating the acquisition at rounded designs avoids both, but leaves large flat regions
    that make the acquisition hard to optimise (§2).
  - The rule of the same commit before the first feasible policy (the policies minimise the expected total violation
    Σ_j E[max(G_j, 0)]: `spec.tex`, *Search driver*, at f592b0d98) comes from a method with one objective. The code
    names SCBO as its source (`zrt/search/players.py`, docstring of `propose`, at f592b0d98): the least total
    violation of work 4, §3. The alternative of *Answer*, item 3, the penalty M of work 1 (Eq. 5), also has one
    objective. No work read tests a rule for this phase with several objectives.

## Answer for the main agent

1. **Solved? No.** All eight are one-level methods or tools; none has a follower, a best response or a nested search
   (works 1–8). The finding of 11 Dec 2026 stands.
2. **Decision 2, acquisition: confirmed.** qLogNEHVI descends from noisy EI (work 1, Eq. 6) and qEHVI (work 3,
   Eq. 5). Integrating over the noisy incumbents beat plug-in heuristics (work 1, Fig. 3). Entropy-search methods with
   constraints and batches were not better under noise (work 6b, §5.1; work 1, §5.2).
3. **Decision 2, constraints G: a gap.** qEHVI weights by feasibility per sample and has no rule for the phase with no
   feasible policy (work 3, App. A.3). Tested rules: the penalty M of work 1 (Eq. 5); SCBO's least total violation
   (work 4, §3). Both come from methods with one objective; no work read tests a rule for this phase with several
   objectives. In BoTorch's constrained tutorial, qNEHVI scored 0 for two batches (work 8c, cell 14).
4. **Decision 1, the Q_ε condition.** "G ≤ 0 for every ε-best response" is one constraint per scenario. SCBO kept
   finding feasible points with up to 50 such constraints (26–28 of 30 runs); constrained EI fell to 10 and 8 of 30
   runs at 30 and 50 constraints (work 4, Table 1). SCBO has one objective, so this informs only a fallback.
5. **Four objectives: a computation-time risk.** Exact box decompositions are very costly at M ≥ 4: 459 s against
   9.5 s with an approximate one (work 3, App. F.4, Table 4). Set BoTorch's approximate partitioning and time it.
   qNParEGO is the cheap fallback with noise and constraints (work 3, App. E.1.2).
6. **Knobs: change the implementation.** As `spec.tex` describes it (zones kept at 0.5, argmax per categorical,
   rounded integers), the encoding is the continuous relaxation that PR, or PR with trust regions, beat on all eight
   test problems (work 2, §6.3). PR also beat the evaluation at rounded designs there; §6.3 does not compare the
   relaxation with the evaluation at rounded designs. The relaxation overestimates the acquisition and can propose
   evaluated designs again (work 2, §2). NEI is zero at evaluated points, and its authors say it does not suit
   discrete problems (work 1, §3.2, §7). The search-driver owner should check whether `zrt.search` optimises over the
   relaxed cube, as the text of `spec.tex` suggests.
7. **Knobs: library route.** BoTorch 0.16.1 has `optimize_acqf_mixed_alternating`: binary, integer and categorical
   dimensions, acquisition evaluated only at rounded designs. PR is not in BoTorch 0.16.1 (my check of the source).
   Work 2 does not test `optimize_acqf_mixed_alternating`: its case against the relaxation is the argument of work 2,
   §2, not a measured result (*Checks by the main session*). At the least, the loop should reject a rounded proposal
   that repeats an evaluated design.
8. **Zone subsets.** One binary per zone is the literature's encoding of a subset (work 2: 50 binaries for feature
   subsets). No method read enforces a contiguous service area.
9. **Decision 3: confirmed.** MOBOpt, Cortina's library, has no noise model, no output constraints, no batches and no
   mixed knobs (work 7, code). The BoTorch tutorials send only simple setups to Ax (work 8b–8c, cell 1).
10. **Executor checklist from Ax** (work 8a, Steps 2, 5, 6): a concurrency limit, polling, a tolerated failure rate,
    resumable storage, and a (mean, SEM) per run when seeds are replicated.
11. **Noise pilot.** The best use of seeds depends on whether the noise varies with the knobs: new points paid with
    homogeneous noise, re-evaluations with knob-dependent noise (work 5, §4.2, §5.2, §6). Measure the noise at several
    knob settings; pass known variances as `train_Yvar` (work 8b, cell 7; work 1, §5).
12. **Search result.** A front read from single noisy runs is too optimistic (work 5, §4.3). Reserve runs to
    re-evaluate the final Pareto policies with extra seeds; select under noisy constraints by a probability of
    feasibility ≥ 1 − δ (work 1, §2.5; work 4, §3.1; work 6b, §5).
13. **Decision 4: not contradicted, not sized.** Budgets read: 50–200 evaluations for one objective in up to 10
    dimensions (works 1, 4; SCBO used 1,000–5,000 in 12 to 124 dimensions); 100 plus the initial points for two
    objectives (work 3, Fig. 2); 60–400 for two objectives with constraints (work 6); 840 for d = 5 with noise
    (work 5). None has four noisy objectives, constraints and a nested search.
14. **Batches.** Greedy batches over pending points are sound (work 3, §4.3; App. B). For small batches, simple
    sequential filling is as good as joint methods (work 6b, §6). Parallelism costs sample efficiency (work 8a,
    Step 5), though qEHVI's efficiency per evaluation held (work 3, Fig. 4b).
15. **Reference point.** The hypervolume is sensitive to it (work 3, App. E.1.1). Use the municipality's least
    acceptable value of each objective, slightly worsened (work 8b, cell 9).

## Leads not read

- Garrido-Merchán, E. C. and Hernández-Lobato, D. (2020). *Dealing with categorical and integer-valued variables in
  Bayesian optimization with Gaussian processes*. Neurocomputing 380, 20–35 (work 2, ref. [26]; §2, §5). Rounding
  before the acquisition is evaluated; bears on the encoding of the knobs.
- Feliot et al. (2017), BMOO, a constrained expected hypervolume improvement for one point at a time (work 3, §2,
  ref. [22]; work 6b, §4, where it is a baseline under noise). Bears on the phase with no feasible policy.
- Binois, M., Huang, J., Gramacy, R. B. and Ludkovski, M. (2017). *Replication or exploration? Sequential design for
  stochastic simulation experiments*. arXiv:1710.03206 (work 1, §7). When replicates beat new points; bears on the
  seeds per run and the noise pilot. Read in full on 30 Dec 2026: record D4, W1.
- Jalali, H., Van Nieuwenhuyse, I. and Picheny, V. (2017). *Comparison of kriging-based algorithms for simulation
  optimization with heterogeneous noise*. European Journal of Operational Research 261(1), 279–301 (work 1, §2.5,
  §7). Choosing the best point, and replication, under heterogeneous noise; bears on the search result. Read in full on
  30 Dec 2026: record D5.
- BoTorch's robust tools at v0.16.1: the tutorial `robust_multi_objective_bo` and the module
  `botorch/acquisition/risk_measures.py` (seen in the source listings). My idea, not from a source: the pessimistic
  outcome over BR_ε(x_M) is a worst case over an uncertain input, which these tools may compute. Bears on the
  implementation of decision 2.
- BoTorch tutorial `scalable_constrained_bo` at v0.16.1 (tutorial listing): SCBO in the study's library; bears on the
  fallback when no feasible policy is known.
- Multiple fidelities, for the fallback on computation time if cheaper MATSim runs are possible (my idea): the BoTorch
  tutorial `Multi_objective_multi_fidelity_BO` (v0.16.1 listing), and *Joint entropy search for multi-objective
  Bayesian optimization with constraints and multiple fidelities*, Neurocomputing 657 (2025), 131674 (a Crossref
  search result while looking up work 6; title only).

## Needs a download

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| Galuzio et al. 2020, MOBOpt, SoftwareX 12, 100520 | https://doi.org/10.1016/j.softx.2020.100520 | unknown: ScienceDirect closed the connection to a plain request (22 Dec 2026) | open access (journal listed in DOAJ, per a search result) | work 7: the paper's tests and budgets; only the code was read. Low priority: decision 3 does not depend on it |
| Garrido-Merchán and Hernández-Lobato 2019, PESMOC, Neurocomputing 361, 50–68 | https://doi.org/10.1016/j.neucom.2019.06.025 | unknown: the DOI gives an Elsevier redirect page (2,701 B) | Elsevier; ETH licence not verified | work 6a: only the 6-page arXiv version of 2016 was read. Low priority |
| Garrido-Merchán and Hernández-Lobato 2023, PPESMOC, Expert Systems with Applications 215, 119328 | https://doi.org/10.1016/j.eswa.2022.119328 | unknown: the DOI gives an Elsevier redirect page (2,763 B) | Elsevier; ETH licence not verified | work 6b: the version of record; the arXiv v2 was read in part. Low priority |
