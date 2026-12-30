# Reading record B2: bilevel Bayesian optimisation and learning in simulation-based games

Status: done (22 Dec 2026). Read in full: works 2, 3, 4 and 6 (arXiv HTML); works 7 (two papers) and 9 (the
plain-text renditions of the accepted manuscripts in the CORA repository); works 10 (Dogan, Prestwich, O'Sullivan
2024, pessimistic bilevel BO), 1 (Kim, Pan, Hauser 2021, MO-BBO) and 5 (Fu, He, Tian, Tao 2024), from PDFs, entries
under *Entries from the downloaded PDFs (22 Dec 2026)*. Read in part: work 8 (all prose of §1-§5 and of the
supplementary material; Tables 1, 2 and 4). The main session checked load-bearing claims of works 3, 4 and 10 in the
sources and accepted the reading route of works 7 and 9: section *Checks by the main session (22 Dec 2026)*.
Updated 29 Dec 2026 (Jira ZRT-81, review of pull request #6): work 10 left *Leads not read*; the date of work 9 is
checked and the same in the list of works and in its entry; *Answer*, item 19, counts the Gaussian processes of
work 1 as its entry does (p. 3).

- Jira task ZRT-35, second round. Reading agent B2.
- Topic: bilevel Bayesian optimisation (BO) and learning in simulation-based games, for a leader with several
  objectives and a follower whose best response needs an expensive, noisy simulator.
- Questions for each work: how the follower's best response is approximated (solved exactly, modelled, or learned
  from samples); how noise enters; whether points are evaluated in batches; whether the leader has several
  objectives; which guarantees hold and under which hypotheses; how many evaluations the experiments used.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.
- Terms. BO: Bayesian optimisation. GP: Gaussian process. UL / LL: upper level (leader) / lower level (follower).
  UCB / LCB: upper / lower confidence bound. ε-best response: a follower action whose payoff is within ε of the
  best one. The study's notation (x_M, x_O, Π, F, G, BR_ε, W_ε, Q_ε, P_ε) is that of
  `phase_1/literature/read_B_bilevel_expensive.md`, lines 15-31.

## Works, in the order of reading

1. Kim, Pan, Hauser 2021, *MO-BBO: Multi-objective bilevel Bayesian optimization for robot and behavior
   co-design*, ICRA 2021, 9877-9883, doi:10.1109/ICRA48506.2021.9561846. PDF round: read in full (accepted
   manuscript); a cooperative inner level on a shared GP, several leader objectives.
2. Kanayama, Ito, Tamura, Karasuyama 2025, *Information-theoretic Bayesian optimization for bilevel optimization
   problems*, arXiv:2509.21725.
3. Marchesi, Trovò, Gatti 2020, PAC maximin strategies in simulation-based games with infinite strategy spaces,
   AAMAS 2020.
4. Audet, Dijon, Diouane 2026, *Benchmarking bilevel derivative-free optimization algorithms*, arXiv:2605.30531;
   GERAD G-2026-26.
5. Fu, He, Tian, Tao 2024, *Convergence of Bayesian bilevel optimization*, ICLR 2024. PDF round: read in full
   (proceedings version); regret bounds for one function at both levels, with a convex inner problem solved by SGD.
6. Picheny, Binois, Habbal 2019, *A Bayesian optimization approach to find Nash equilibria*, Journal of Global
   Optimization 73, 171-192.
7. Dogan and Prestwich: their bilevel BO paper at LOD 2023 (ConBaBo), and their workshop paper on noisy
   objectives (BAMBINO, AAAI 2023 workshop).
8. Wang, Singh, Ray 2024, arXiv:2409.03328: a surrogate-assisted method with several objectives at both levels.
9. Added: Dogan, Prestwich, O'Sullivan 2025 (FB-BLO), in the proceedings of ADT 2024, found in the UCC repository
   while locating work 7.
10. Added in the PDF round: Dogan, Prestwich, O'Sullivan 2024, *A hybrid Bayesian approach for pessimistic bilevel
    problems with a new formulation*, MODeM 2024 workshop (in the first round, the first lead of *Leads not read*).
    Read in full; its reformulation does not compute the pessimistic answer.

## Entries

### Work 1. Kim, Pan, Hauser 2021: MO-BBO (not read)

**Bibliographic data.** Kim, Y., Pan, Z. and Hauser, K. (2021). *MO-BBO: Multi-objective bilevel Bayesian
optimization for robot and behavior co-design*. Proceedings of the 2021 IEEE International Conference on Robotics
and Automation (ICRA), 9877-9883. doi:10.1109/ICRA48506.2021.9561846.

**Evidence basis.** Not read (22 Dec 2026). No arXiv version: the arXiv API returned no match for the title, for
"MO-BBO", or for the authors with "Bayesian" or "co-design" (queries of 22 Dec 2026). The full text exists only as
PDF files: the accepted manuscript in the NSF Public Access Repository and the first author's Master's thesis
(University of Illinois, 2021) on the same topic. The IEEE Xplore page answered HTTP 202 with an empty body, a bot
check, to an automated request. Both PDFs are listed under *Needs a download*.

**What is known only from metadata (not evidence).** A search snippet says that the design variables are the
upper level, the behaviour variables the lower level, and that the tests are a gripper design and a robot arm
placement. These statements are not checked against the text and support no claim of this record.

### Work 2. Kanayama, Ito, Tamura, Karasuyama 2025: BLJES, information-theoretic bilevel BO

**Bibliographic data.** Kanayama, T., Ito, Y., Tamura, T. and Karasuyama, M. (2025). *Information-theoretic
Bayesian optimization for bilevel optimization problems*. arXiv:2509.21725, version 3 (9 Jul 2026; v1 26 Sep 2025).
arXiv comment: "Accepted to UAI2026". Licence CC BY 4.0. Affiliation: Nagoya Institute of Technology.

**Evidence basis.** Read in full: arXiv HTML of v3 (`https://arxiv.org/html/2509.21725v3`), fetched 22 Dec 2026:
§1-§7, references, Appendices A-G. Figures 1-18 are images: only their captions seen. So the number of iterations
of each test, which the figures show on their axes, is not known to me.

**Problem (§2, Eq. 1).**
- One upper objective f and one lower objective g, both functions of (x, θ), both "costly black-box functions".
  The leader maximises f(x, θ*(x)), with θ*(x) = argmax_θ g(x, θ).
- The lower optimum is assumed unique for each x, "for simplicity" (§2). No tie rule, no ε-best response.
- Noise: additive Gaussian noise on each observation of f and g, with standard deviations σ_noise^f and σ_noise^g
  (§2).
- **Coupled setting**, the paper's main case: one query (x, θ) returns both y^f and y^g, for example when "a
  common simulator provides both level observations simultaneously" (§1). The decoupled setting, where one query
  returns only one of them, is an extension (§4.1).
- Constraints: extension with N upper constraints c^U_n(x, θ*(x)) ≥ 0 and M lower constraints c^L_m(x, θ) ≥ 0,
  all expensive black boxes with their own GPs (§4.2; Appendix D). The upper constraints depend on the follower's
  optimal answer.

**Method (§3; Algorithm 1).**
- **How the best response is approximated: modelled.** Independent GPs model f and g over the joint space
  (x, θ) (§2, *Gaussian process*). The follower's problem is never solved on the true g. At each iteration, K
  posterior sample paths of f and g are drawn with random Fourier features; on each sample, the white-box bilevel
  problem is solved, which gives one sample of (x*, θ*, f*, g*) (§3.2). The gradient through θ*(x) comes from the
  implicit function theorem (Appendix B).
- **Acquisition (BLJES).** A lower bound of the mutual information between the next observations (y^f, y^g) and
  o* = (f*, g*, x*, θ*) (Eq. 3). The conditional density is replaced by a truncated one: f(x, θ*(x)) ≤ f* at the
  current x only, and g(x*, θ) ≤ g* at the current θ only (Eq. 4). Theorem 3.1 (Eq. 6; proof in Appendix A.1)
  gives this truncated density in closed form. The expectation is a Monte Carlo mean over the K samples (§3.2).
- **One joint point per iteration** (Algorithm 1, lines 8-9). No batch version (my check: the text has no batch
  or parallel acquisition; the words occur only in the titles of cited works).
- Decoupled setting: one lower bound per level (Eqs. 7-8), so the method also chooses which level to observe
  (§4.1).
- Constraints: the truncation is applied only where the constraints hold (§4.2; Appendix D.1-D.2).

**Budget and results (§5; Appendix E).**
- Settings: 5 random initial points; 10 repetitions; K = 30 samples; Gaussian kernel; hyperparameters and noise
  variance fitted by marginal likelihood at every iteration (§5). Baselines: random search and BILBO; also a
  naive expected improvement on f alone (Appendix E.2).
- Domains: finite grids, because BILBO needs them (§5): 100² points for 1 + 1 dimensions; 10⁴ points for
  2 + 2 dimensions (§5.1-§5.2). Test problems: GP sample paths; the bilevel benchmarks SMD01-03; "Energy" (an
  energy market simulator, 2 + 2) and "Chemical" (1 + 3, one upper constraint), both from Chew et al. 2025; a new
  "Material" set with 54 upper and 500 lower candidates (27,000 points) (§5.2).
- Results: BLJES is better than BILBO on most problems, and similar on SMD01 and SMD03 (§5.2). With the GP pair
  (ℓ_U, ℓ_L) = (0.25, 0.50), BILBO reaches zero regret first, "at about 60 iterations" (§5.1). Naive expected
  improvement on f performs like random search (Appendix E.2). Without the truncations, BLJES is "much worse"
  (Appendix E.9).
- Noise: standard deviation 10⁻³ in the main tests (§5); 10⁻¹ in Appendix E.3, with no large change in the ranking
  of the methods. The outputs are first transformed by sign(y)·log(1 + |y|) or by another transform (Appendix
  E.1). So the noise is small relative to the transformed outputs (my reading).
- Dimensions: continuous 4 + 4 gives "reasonable performance"; at 5 + 5 the gain over random search "becomes
  unclear" (Appendix E.8).
- The metric (Eq. 9) is the best value, over the evaluated points, of max(r_f, r_g): r_f is the leader's
  normalised regret at the point, r_g the follower's normalised gap to its own optimum at the same x.
- Constrained tests (SMD09-12, 2 + 2, up to 3 upper and 2 lower constraints): BLJES is faster on SMD09 and SMD11,
  comparable to BILBO on SMD12 (Appendix E.7). The sentence on SMD10 names BLJES twice, so the text does not say
  which method wins there (my check).

**Guarantees, as the source states them.**
- None on convergence or regret. The authors list as open problems the error of the approximation (lower bound,
  random features, Monte Carlo) and the regret analysis (§6; Appendix G).
- What is proved: LB ≤ MI for any variational density (Eq. 3, by the non-negativity of the KL divergence); the
  closed form of the truncated density under the GP model (Theorem 3.1); and, under three independence
  approximations A1-A3, an expression of the MI that BLJES approximates with one inner sample (Appendix F.1).

**Software.** BoTorch's SingleTaskGP for the GPs (Appendix E.1). No code link in the text (my check).

**For us (my reading).**
- The coupled setting is our query: one MATSim run at (x_M, x_O) returns Π (the follower's g) and F, G (the
  leader's f and constraints) together. BLJES is the second method read, after BILBO, that chooses the joint
  point (x_M, x_O) with both levels in one criterion.
- It does not solve the study's problem: one leader objective; a unique follower optimum (no BR_ε, no pessimistic
  rule); one query per iteration, no batch; no guarantee; tests up to 4 + 4 continuous dimensions.
- Decision (1), best response: no input. BLJES conditions on the exact follower optimum (§2); record B, item 1
  (Bai et al. 2021, Theorem 1), shows that an exact best response cannot be learned from noisy runs in general.
- Decision (2), method: it compares only with random search and BILBO, another joint method, so it does not test
  record B's finding that joint models beat nested searches. It adds that an information criterion beat BILBO's
  confidence-bound rule on most tests, on grids of up to 10⁴ points and a 27,000-point set (§5.2). It gives no
  multi-objective or batch version, and no ε-version of its truncation.
- Decision (3), libraries: built on BoTorch GPs, like our choice.
- Decision (4), budget: initial design of 5 points only; the iteration counts are in the figures, not read.
  Its test noise (10⁻³ to 10⁻¹ on transformed outputs) is not known to be comparable to MATSim's seed noise.

### Work 3. Marchesi, Trovò, Gatti 2020: PAC maximin strategies in simulation-based games

**Bibliographic data.** Marchesi, A., Trovò, F. and Gatti, N. (2020). *Learning probably approximately correct
maximin strategies in simulation-based games with infinite strategy spaces*. AAMAS 2020. arXiv:1911.07755,
version 2 (25 Feb 2020; v1 18 Nov 2019). Affiliation: Politecnico di Milano.

**Evidence basis.** Read in full: arXiv HTML of v2 (`https://arxiv.org/html/1911.07755v2`), fetched 22 Dec 2026:
§1-§8, references, Appendices A-E, Table 1. Figures 1-3 and the figures of Appendix E are images: only captions
seen. I did not compare the arXiv text with the AAMAS version of record.

**Problem (§3; §3.1).**
- Two players, zero-sum: the first player's utility is u(x, y), the second player's is −u (§3). Strategy sets
  X, Y ⊂ [0, 1] in the text; the extension to compact convex subsets of R^d is called "straightforward" (§3).
- The target is a maximin strategy: x* ∈ argmax_x u(x, y*(x)), with y*(x) ∈ argmin_y u(x, y). The second player
  moves after seeing x, as a Stackelberg follower (§3, footnote 3).
- Simulation-based game (SBG): a query at a profile (x, y) returns u(x, y) + e_t, with e_t ~ N(0, λ) i.i.d.
  (§3.1). One leader objective; no constraints.
- The goal is δ-PAC (probably approximately correct): P(|u(π*) − u(x̄, y*(x̄))| ≤ ε) ≥ 1 − δ, with as few
  queries as possible (Eq. 1). Learning is pure exploration: no reward is collected during the queries (§2).

**Method (§4-§6).**
- **How the best response is approximated: learned from samples.** One GP models u over the joint space of
  profiles, with a known kernel and a known noise variance λ (§3.2, Eqs. 2-7). The follower's best response to x
  is computed on the lower confidence bound: γ_t(x) = argmin_y L_t(x, y) (§4).
- **M-GP-LUCB, fixed confidence (Algorithm 2).** At each step it queries two profiles: the current maximin
  candidate (x̄_t, γ_t(x̄_t)), and the other leader strategy with the largest upper bound at its pessimistic
  response (Eqs. 8-9). It stops when L_t of the first exceeds U_t of the second minus ε (§4).
- **GP-SE, fixed budget (Algorithm 3).** Successive elimination: the budget T is split into P − 1 phases
  (P = number of profiles); each phase queries every remaining profile the same number of times, then removes one
  profile (Eqs. 12-14).
- **Infinite strategy sets (§6).** Run either algorithm on a grid of K_ε equally spaced points per player
  (Theorem 6.1), or on any finite set of points (Theorem 6.4).
- Batches: no batch method. M-GP-LUCB chooses two queries at a time (Algorithm 2, line 4); GP-SE fixes all
  queries of a phase in advance (Algorithm 3, line 3). So both could run their queries in parallel (my reading).

**Guarantees, with their hypotheses.** Common hypotheses: u is a sample of GP(0, k) with k(π, π) = σ² ≤ 1; the
algorithm knows k and λ; the noise is i.i.d. N(0, λ) (§3.1-§3.2; Lemma A.1, from Srinivas et al. 2010, Lemma 5.1).
- **Theorem 4.1 (finite game, n × m profiles, ε = 0).** Extra hypothesis: the maximin value and the second-best
  maximin value differ (footnote 6). With b_t = 2 log(n m π² t² / (6δ)), M-GP-LUCB returns a maximin profile with
  probability ≥ 1 − δ and stops after T_δ ≤ 64 H*(u) λ [log(64 H*(u) λ π √(nm/(6δ))) + 2 log log(...)] rounds,
  if 64 λ π √(nm/(6δ)) > 4.85 (Eq. 11). H*(u) is a sum over profiles of inverse squared gaps (§4). The bound is
  linear in λ and logarithmic in nm (§4).
- **Theorem 5.1 (finite game, ε = 0, budget T).** GP-SE returns a maximin profile with probability
  ≥ 1 − δ_T, δ_T = 2P(n + m − 2) exp(−(T − P) / (8 λ loḡ(P) H_2)), with H_2 = max_i i Δ_(i)⁻² (Eq. 15).
- **Theorem 6.1 (infinite game).** Extra hypothesis, Assumption 1: P(sup |∂u/∂x| > L) ≤ a e^{−L²/b²}, and the same
  for ∂u/∂y, for some a, b > 0 (Eqs. 16-17); it holds for the squared exponential kernel and for Matérn with
  ν > 2 (§6.1). Then, for ε > 0 and δ ∈ (0, 2), a maximin profile π̄ of the grid game with at least
  K_ε = ⌈(b/(2ε)) √log(4a/δ)⌉ + 1 points per player satisfies P(|u(π*) − u(π̄)| ≤ ε) ≥ 1 − δ/2 (Eq. 18).
- **Corollaries 6.2-6.3** combine Theorem 6.1 with Theorems 4.1 and 5.1 by a union bound (Appendix C).
- **Theorem 6.4 (any finite set of points).** |u(π*) − u(π̄)| ≤ b √log(4a/δ) · max{d_x^max, d_y^max} with
  probability ≥ 1 − δ/2, where d^max is the largest distance from a strategy to the nearest chosen point.
- **My check of Corollary 6.2.** Theorem 6.1 bounds u(π̄), the value against the grid best response. The
  corollary states the bound for u(x̄, y*(x̄)), the value against the true best response. The proof (Appendix C)
  uses only Theorem 6.1. The missing step, Lipschitz continuity in y (Eq. 58), costs a second L/(2h). So the
  argument given proves 2ε, not ε, unless the grid is twice as fine.
- **My check of Table 1.** With δ = 0.1, M-GP-LUCB stops in 100 % of the runs on the Matérn ν = 1.5, l = 0.1
  instances, but finds the maximin profile in 66.66 % of them; Theorem 4.1 promises at least 90 %. The text does
  not discuss this. It does not say which b_t the tests used, nor whether those instances have tied maximin
  values (§7.1).

**Budget and results (§7; Table 1).**
- Random games drawn from GPs (squared exponential and Matérn ν ∈ {1.5, 2.5}, length scales 0.1 and 2); 30
  instances per kernel setting; δ = 0.1; round limits T of 30,000 and 100,000; 100 runs per setting (§7.1).
- Average queries until the stopping rule fires (T_δ, Table 1): M-GP-LUCB 172 to 5,657; the baseline M-LUCB, which
  ignores correlations, 10,674 to 49,199. M-GP-LUCB stops before the limit in 76.66 % to 100 % of the runs. GP-SE
  identifies the maximin profile in 93.23 % to 100 % of the runs.
- Infinite games: the empirical ε̂ stays below the ε of Theorem 6.1 in all instances (§7.1, Figure 1). In a
  missile-and-flare security game, whose noise is not Gaussian (Appendix D, Algorithm 4), ε̂ is below ε "in most
  of the cases" (§7.2).
- One variable per player: the text treats strategy sets that are intervals of [0, 1] (§3), the infinite games
  use 100-point grids (§7.1), and the security game has one angle and one position (Appendix D). The text does
  not state n and m of the finite random games of Table 1; my reading is that they use the same grids.

**For us (my reading).**
- It does not solve the study's problem: zero-sum, one leader objective, no constraints, one variable per player
  in the tests.
- The link to our target: a zero-sum follower is the pessimistic rule with ε so large that BR_ε(x_M) is all of
  X_O(x_M). Then, for k = 1, W_ε(x_M) holds the municipality's worst outcomes over all operator strategies: a
  maximin problem. For a finite ε, the operator's set comes from Π, not from F, and the game is not zero-sum.
- Decision (1), best response: it shows how to compute a pessimistic response under uncertainty, on the
  confidence bound of a GP (γ_t, §4). The same device fits W_ε: take the worst F over the operator points whose
  profit is plausibly within ε of the best.
- Decision (2), method: the best-arm-identification view (one GP over the joint space; query the leader candidate
  and its strongest rival; stop on a confidence test) is an alternative to a fixed budget. It gives a stopping
  rule with a confidence level.
- Decision (4), budget: its δ-PAC bounds grow linearly with the noise variance λ (Eq. 11; Eq. 15). With one
  variable per player, the tests used 172 to 5,657 queries on average (Table 1), and GP-SE used budgets of 30,000
  or 100,000. My reading: a certified answer of this kind is out of reach at 300 to 600 MATSim runs; the theory
  supports measuring the seed noise first.

### Work 4. Audet, Dijon, Diouane 2026: benchmarking bilevel derivative-free optimisation algorithms

**Bibliographic data.** Audet, C., Dijon, V. and Diouane, Y. (2026). *Benchmarking bilevel derivative-free
optimization algorithms*. arXiv:2605.30531, version 2 (20 Oct 2026; v1 28 May 2026); arXiv comment "23 pages, 6
figures". Affiliation: GERAD and Polytechnique Montréal. The GERAD report number G-2026-26 comes from record B; the
text does not state it (my check).

**Evidence basis.** Read in full: arXiv HTML of v2 (`https://arxiv.org/html/2605.30531v2`), fetched 22 Dec 2026:
§1-§5, Table 1, the tables of Figure 2, references. Figures 1 and 3-6 are images: only captions and the text
about them seen.

**Problem (§1, Eq. 1).**
- The general optimistic bilevel problem: upper objective F and coupling constraints G(x, y) ≤ 0; lower objective
  f and constraints g(x, y) ≤ 0. One objective per level. No noise: the word does not occur except in cited
  titles (my check).
- Subject: how to compare bilevel derivative-free optimisation (BL-DFO) algorithms, which propose an upper-level x
  and then solve the lower level inexactly (§1).
- **ε-rational and ε-admissible (Definition 1).** (x, y_ε) is ε-rational if f(x, y_ε) ≤ f(x, y) + ε for all
  y ∈ Y(x); ε-admissible if it is also feasible. This is our BR_ε, written for minimisation.
- Motivating example (§1.2, Eq. 2): a lower-level solver that returns a non-optimal y makes the leader's value
  look better than the true optimum (F(0, 2) = −2 against F(0, 0) = 0).

**Method (§3).**
- **Referee (Definition 2).** For a claimed point (x, y), a referee re-solves the lower level at x and gets y^r.
  If (x, y^r) is feasible and f(x, y^r) < f(x, y) − ε, the ε-admissibility of (x, y) is revoked. A referee "does
  not certify" admissibility; it only challenges it (§3.1).
- Three strategies (§3.1): End-Point (challenge the last point; if revoked, discard the whole run); Complete
  (challenge every point); Reverse (challenge backwards from the last point until one survives). Several referees
  combine by intersection of the kept histories (Eq. 5).
- Settings that change the outcome (§3.2): the referee's starting point (the algorithm's own start, the challenged
  y, or the instance's nominal start), its budget, and its parameters. They must be the same for all algorithms.
- **Effort (§3.3).** N = λ N_UL + N_LL (Eq. 6) or N = N_UL + λ⁻¹ N_LL (Eq. 7), with λ the cost ratio of the two
  levels, for example the ratio of CPU times. Data profiles use groups of (n_x + 1)(n_y + 1) evaluations.
- **How the best response is approximated:** this is the paper's subject. The algorithms solve it inexactly;
  the referee tests it after the run with another solver.
- Batches, several leader objectives, noise: none.

**Review of bilevel BO methods (§2.2; Table 1).** BILBAO (Ekmekcioglu et al.): GPs at both levels, inexact lower
level. Kieffer et al. 2017 and Dogan and Prestwich, LOD 2023: lower confidence bound at the upper level, lower
level solved by sequential least squares programming (SLSQP), "claimed exact". Dogan and Prestwich, AICS 2022
(published 2023): a multi-objective acquisition at the upper level; the effort counts upper-level evaluations only.
BILBO (Chew et al.): lower-level responses "supposedly computed exactly". §2.3: even "claimed exact" lower-level
solvers may miss the global optimum.

**Budget and results (§4).**
- 67 analytic instances of the BOLIB library, ported to Julia (BOLIB.jl, github.com/Vanadjy/BOLIB.jl). Budgets:
  300 upper-level and 100 n_y lower-level evaluations; ε = 10⁻⁹ (§4.1-§4.2). Solvers are anonymous (Algo1-3).
- With λ = 100, counting only upper-level evaluations favours Algo1, counting only lower-level ones favours Algo2;
  the scaled effort makes them equal (§4.2, Figure 3).
- An external referee revokes many points of Algo1 and Algo2; Algo3 then dominates (§4.3). An internal referee
  reveals the order of the lower-level subsolvers, which was hidden without refereeing; the End-Point referee
  overestimates the weakest one (§4.4).
- Refereeing cost less CPU time than the original runs in these tests (§4.5, Figure 6).

**Guarantees.** None: it is a benchmarking method. A referee can revoke a point but never certify it (§3.1).

**For us (my reading).**
- It does not solve the study's problem. It is a method to judge results, not to compute them.
- Decision (1), best response: Definition 1 is our BR_ε. The referee is a falsification test of a claimed
  ε-best response: search the operator's space again at the same x_M, and revoke the claim if a point with profit
  more than ε higher is found. The example of §1.2 repeats record C's finding: an inexact follower answer flatters
  the leader.
- For our result file: each policy on the front could carry the outcome of such a challenge, as one measure of the
  uncertainty of its estimated W_ε (`spec.tex`, *Search result*). A challenge costs MATSim runs, so an End-Point
  check of the final front is the affordable strategy.
- Decision (4), budget: count the effort in one unit. In our study one MATSim run serves both levels at once, so
  the count of runs is the effort (λ plays no role) (my inference).

### Work 5. Fu, He, Tian, Tao 2024: convergence of Bayesian bilevel optimisation (not read)

**Bibliographic data.** Fu, S., He, F., Tian, X. and Tao, D. (2024). *Convergence of Bayesian bilevel
optimization*. International Conference on Learning Representations (ICLR 2024), 16767-16792 (pages as cited by
Kanayama et al., work 2, references).

**Evidence basis.** Not read (22 Dec 2026). No arXiv version: the arXiv API returned no match for the title or for
the first author with "bilevel" (queries of 22 Dec 2026). The full text exists only as PDF files: the ICLR
proceedings PDF (open) and the OpenReview PDF (HTTP 403 to a header request). Listed under *Needs a download*.

**What other works read here say about it (carriage, not a reading of the work).** Kanayama et al. (work 2, §1)
cite it as an example of bilevel methods that assume "the gradient of the lower-level problem". Record B lists the
same point from BILBO §2 and Ekmekcioglu et al. §1.1. A search snippet describes BO at the outer level and
stochastic gradient descent (SGD) at the inner level, with the inner excess risk treated as outer noise; this is
metadata, not evidence. My reading: if this holds, its regret bounds need a differentiable inner problem solved by
SGD, which a MATSim operator search is not.

### Work 6. Picheny, Binois, Habbal 2019: Bayesian optimisation to find Nash equilibria

**Bibliographic data.** Picheny, V., Binois, M. and Habbal, A. (2019). *A Bayesian optimization approach to find
Nash equilibria*. Journal of Global Optimization 73, 171-192. arXiv:1611.02440, version 2 (27 Feb 2018; v1 8 Nov
2016). Affiliations: INRA Toulouse; Chicago Booth; Université Côte d'Azur and Inria.

**Evidence basis.** Read in full: arXiv HTML of v2 (`https://arxiv.org/html/1611.02440v2`), fetched 22 Dec 2026:
§1-§5, Appendices A-D, Tables 1-3, references. Figures 1-5 are images: only captions seen. I did not compare the
preprint with the journal version.

**Problem (§2.1).**
- A Nash equilibrium problem (NEP): p ≥ 2 players; player i minimises its cost y_i(x_i, x_−i) over its own
  strategies (Definitions 1-2). Moves are simultaneous: there is no leader.
- Random games: each player minimises the expected cost; with additive noise this is the same NEP (Definitions
  3-4; §2.1.3).
- Working hypotheses (§2.1.3): expensive costs, possibly non-convex; noisy evaluations; a finite strategy set, or
  a "representative discretization", with full-factorial structure X = X_1 × ... × X_p. Pure equilibria only. An
  equilibrium need not exist or be unique.
- Noise: additive, independent, Gaussian: f_i(x) = y_i(x) + ε_i, ε_i ~ N(0, τ_i²) (Eq. 5).
- No constraints. Generalised NEPs, with shared constraints, are future work (§5).

**Method (§3; Algorithm 1).**
- **How the best responses are approximated: modelled.** One independent GP per player's cost over the joint
  space (Eq. 8). Each player's best response is computed on the GP, over the finite strategy set.
- **Probability of equilibrium P_E (§3.1, Eqs. 11-14).** The probability that x is a NE: the product over
  players of the probability that x_i minimises Y_i given x_−i. Each factor is a multivariate Gaussian CDF of
  dimension m_i − 1, or a Monte Carlo estimate from posterior draws when m_i is large (§3.1).
- **Stepwise uncertainty reduction (SUR) (§3.2, Eqs. 15-17).** Choose the point that most reduces the expected
  determinant of the covariance of the equilibrium's outcome. It is estimated from M conditional GP draws and K
  fantasised observations; on each draw the NE is found by exhaustive search (Algorithm 3, Appendix C); draws are
  updated fast with the FOXY formulas (Appendix A).
- Cost control: the candidate sets are cut by cheap scores (C_target, C_box, C_P; §3.2.3; Appendix B). The final
  estimate is the design with the largest P_E (§3.2.3); Algorithm 1, line 17, prints argmin, a typo (my check).
- Stopping: a fixed budget; alternatives are max P_E ≥ 1 − ε or min J ≤ ε (§3.2.4).
- Batches: one point per iteration. SUR is "well-suited" to batches, as future work (§5). Only the NE searches on
  the draws run in parallel (§3.2.3).

**Guarantees.** None for the method. Convergence on continuous domains is named as future work (§5). The only
theorem (Theorem 1, §4.3.1) is Habbal and Kallel's existence and uniqueness of the NE of the test PDE problem.

**Budget and results (§4; Tables 1-3).**
- P1, two players, one variable each, 31 × 31 grid: 9-10 evaluations (P_E) and 8-14 (SUR), 5 of 5 runs
  successful, from 6 initial points; a fixed-point method needed 200-1,000 evaluations and succeeded 3 times of 5
  (Table 1).
- Differential game, 4 players, 17⁴ = 83,521 candidate profiles: d = 8 needs 81-95 evaluations, d = 16 needs
  196-232, from 80 or 160 initial points; fixed point 3,000-7,000 (Table 2). Every run of every method reached the
  same point, which the authors take as the NE (§4.2).
- PDE data completion, d = 16, 10⁶ candidates, heteroscedastic noise with coefficients of variation from 5 % to
  over 100 %: each point is run 5 times to estimate the noise variance, and the mean is the observation; 200
  points, so 1,000 model runs. All 5 runs reach a similar estimate after 350 runs, but do not converge finely for
  y_2 (§4.3.3-§4.3.4).
- Time per iteration, without the simulator: 4 to 82 s (Table 3).

**Software.** R package GPGame on CRAN, built on DiceKriging (abstract; §4).

**For us (my reading).**
- It does not solve the study's problem: Nash, not Stackelberg; no leader objectives; no constraints.
- Decision (1), best response: P_E is a tool to report "the estimated best response with its uncertainty"
  (`spec.tex`, *Search result*). On a finite catalogue of operator points, the same conditional
  draws of the GP of Π give, for each x_O, the probability that it lies in BR_ε(x_M), and a distribution of
  W_ε(x_M), as Ψ is computed on each draw (Appendix C).
- Decision (2), method: if a second operator is added (the reason record A2 listed this lead), the lower level
  becomes a Nash game between operators, and this method estimates it. Its tests needed 81 to 232 evaluations in
  8 to 16 dimensions, on fully discretised spaces (Table 2).
- Decision (3), libraries: R, not BoTorch. P_E needs only posterior draws, which BoTorch provides.
- Decision (4), budget and noise: with strong heteroscedastic noise, the authors repeat each point 5 times
  (§4.3.3). Our noise pilot could use the same repeated-seed design to estimate the noise per point.

### Work 7. Dogan and Prestwich 2023: ConBaBo (LOD 2023) and BAMBINO (AAAI 2023 workshop)

**Bibliographic data.**
- 7a. Dogan, V. and Prestwich, S. (2024). *Bilevel optimization by conditional Bayesian optimization*. In
  Nicosia, G. et al. (eds), Machine Learning, Optimization, and Data Science, LOD 2023, Revised Selected Papers,
  Part I, LNCS 14505, 243-258. Springer. doi:10.1007/978-3-031-53969-5_19. Accepted manuscript in the University
  College Cork (UCC) repository CORA, `https://hdl.handle.net/10468/15780`, CC BY.
- 7b. Dogan, V. and Prestwich, S. D. (2023). *A batch Bayesian approach for bilevel multi-objective decision making
  under uncertainty*. 1st AAAI Workshop on Uncertainty Reasoning and Quantification in Decision Making, AAAI-23,
  Washington DC, 7-14 Feb 2023, 5 pages. Accepted version in CORA, `https://hdl.handle.net/10468/14711`, CC BY.
  The method is named BAMBINO. This is the workshop paper that record B, work 4 (Dogan and Prestwich 2024),
  extends.

**Evidence basis.** Both read in full, 22 Dec 2026, in the plain-text rendition that the CORA repository makes of
each accepted-manuscript PDF (its "TEXT" bundle, served as text/plain): 7a at
`https://cora.ucc.ie/server/api/core/bitstreams/d0e21b3c-1465-4500-b738-9550f18af9cb/content` (45,630 B); 7b at
`https://cora.ucc.ie/server/api/core/bitstreams/b86dcd1e-621d-4cff-b6c0-f71abca0441b/content` (24,999 B). The
rendition keeps the words and the tables but breaks the layout of the formulas; the plots of the figures cannot be
read. I did not see the versions of record. These are not PDFs but text files from a repository; the main session
accepted this reading route (*Checks by the main session (22 Dec 2026)*).

**7a. ConBaBo (conditional Bayesian optimisation for bilevel problems).**
- Problem (§3, Eq. 1): one leader objective F, one follower objective f, constraints at both levels.
  Deterministic: the GP setting is "exact_feval=True" (§5, *Parameters*). No noise, no batch, one leader
  objective.
- **How the best response is approximated: solved.** For each leader candidate, a local gradient solver,
  sequential least squares programming (SLSQP), solves the follower's problem; the answer is taken as optimal
  (Algorithm 1, lines 1 and 8).
- Leader search: a GP over (x_u, x_l*) → F; the acquisition is a lower confidence bound "conditioned" on the
  follower's answer, with weight w = 2 (Eqs. 9-10). Software GPyOpt; 5 Sobol initial points; RBF kernel; 31 runs,
  medians (§5).
- **My check of Eq. 10.** The conditional mean adds Σ(x_u, x_l*) Σ(x_l*, x_l*)⁻¹ (x_l* − µ(x_l*)): it subtracts a
  mean of the function from a decision vector. The text does not say which GP quantities these are, so the
  acquisition is not defined as printed.
- Stopping rule: within 10⁻⁶ of "the best result of compared algorithms" (§5). So the evaluation counts use a
  known target, which a real search does not have (my reading).
- Results: test problems TP1-TP10 (3 to 10 variables, mostly constrained) and SMD1-SMD6 (4 variables).
  Median upper-level evaluations 8 to 24, lower-level 111 to 3,690 on TP (Table 2); upper 10 to 24, lower 258 to
  905 on SMD (Tables 4-5). The text claims a better leader value on 7 TP problems including TP7 (§5.1); Table 1
  gives BLEAQ a better TP7 value (−1.9538 against −1.9001, minimisation), so the count is 6 (my check). The values
  of Table 2 have decimals (for example 18.1333), which a median of 31 integer counts cannot have (my check).
  ConBaBo uses more lower-level evaluations than BOBP on TP4, TP6, TP9 and TP10 (Table 2, my check).
- Guarantees: none (my check of the whole text).

**7b. BAMBINO (batch Bayesian approach for multi-objective bilevel problems with noisy objectives).**
- Problem (Eqs. 1-2): p leader objectives and q follower objectives; the follower "is free to choose any feasible
  solution from a Pareto-optimal set" (*Introduction*). Noise: ξ ~ N(0, Σ) on the leader's objectives (Eq. 2).
  In the rendition, the formulas of Examples 2 and 3 (Eqs. 6-7) also add ξ to the follower's objectives; the text
  does not discuss a noisy follower (my check).
- **How the best response is approximated: solved.** NSGA-II (population 100, 200 generations) solves the
  follower's problem for each leader point, and one point of its Pareto set is taken at random (*Parameters*;
  Algorithm 1). So the tie rule is random: neither optimistic nor pessimistic.
- Leader search: independent GPs (Matérn 5/2); batches of q ∈ {1, 2, 4, 8} points by qNEHVI; 50 iterations;
  2(d + 1) Sobol initial points; BoTorch; 21 runs. The hypervolume reference point is set from the extreme points
  of the true front, assumed known (*Method*).
- Budget (Table 1): FE = N_initial + q · N_iter · N_restarts gives 4,022 to 4,042 leader evaluations; this equals
  2(d + 1) + 8 · 50 · 10, so the 10 acquisition restarts are counted as evaluations (my arithmetic). The follower's
  NSGA-II evaluations, about 100 · 200 = 20,000 per leader point, are not counted (my arithmetic).
- Results: q = 8 gives the best hypervolume curves in all examples (*Results*; Figure 1, read from the text only).
  The text claims the best IGD (inverted generational distance) on Examples 2 and 3; Table 1 gives m-BLEAQ a
  better IGD at 20 variables (0.0435 against 0.1032; 0.0623 against 0.0924) (my check). The percentage savings in
  FE match Table 1 (my arithmetic).
- **Same data as the journal paper.** The FE and IGD values of Table 1 are those that record B, work 4, reports
  from Table 7 of Dogan and Prestwich 2024, with the same overclaims. The workshop paper adds no evidence beyond
  that entry (my check against record B, lines 377-381 and 402-404). The m-BLEAQ values are medians of runs without
  noise, from Sinha et al. 2016 (record C4, *Checks by the main session*; added 30 Dec 2026).
- Guarantees: none.

**For us (my reading).**
- Neither solves the study's problem. Both solve the follower anew for each leader point with a cheap solver
  (SLSQP: up to 3,690 follower evaluations per search; NSGA-II: about 20,000 per leader point). With MATSim each
  follower evaluation is a run.
- Decision (1): ConBaBo takes one local optimum as the best response; BAMBINO takes a random point of the
  follower's Pareto set. Neither has an ε-set or a pessimistic rule. Audet et al. (work 4, Table 1) classify
  ConBaBo's follower as "claimed exact", which their referee test would challenge.
- Decision (2): the leader layer of BAMBINO (batch qNEHVI) is the one record B already describes; ConBaBo's
  conditional acquisition is not defined well enough to reuse (Eq. 10).
- Decision (4): BAMBINO reports leader evaluations that include acquisition restarts; its real leader count is
  2(d + 1) + 8 · 50 = 422 to 442 (my arithmetic), close to our 300 to 600 runs, but each with a free follower.

### Work 8. Wang, Singh, Ray 2024: Pareto set prediction for bilevel multi-objective optimisation (PSP-BLEMO)

**Bibliographic data.** Wang, B., Singh, H. K. and Ray, T. (2024). *Pareto set prediction assisted bilevel
multi-objective optimization*. arXiv:2409.03328, version 1 (5 Sep 2024), the only version. The title page calls it
the "author submitted version" under peer review. Affiliation: UNSW Canberra.

**Evidence basis.** Read in part: arXiv HTML of v1 (`https://arxiv.org/html/2409.03328v1`), fetched 22 Dec 2026.
Read: all prose of §1-§5 and of the supplementary material; Tables 1, 2 and 4 (the raw evaluation counts of
PSP-BLEMO). Tables 3, 5, 7, 8 and the supplementary tables: only the values the text quotes. Figures are images.

**Problem (§1, Eq. 1).** M leader objectives and N follower objectives, constraints at both levels; the study is
limited to two objectives per level (§1; §2). Deterministic analytic test problems (DS1-DS5, TP1-TP2, with
deceptive variants; Table 1): the words noise and noisy do not occur (my check). Tie rule: the authors note that
most works assume the optimistic version (§1); PSP-BLEMO evaluates each leader point with the follower's whole
Pareto set and keeps the leader's non-dominated results (Algorithm 1, lines 4 and 15), so it is optimistic (my
reading).

**Method (§2-§3).**
- Evolutionary search at both levels (differential evolution and polynomial mutation; §4).
- **How the best response is approximated: learned, then predicted.** A feedforward neural network maps
  (x_u, r) to a point of the follower's Pareto set, where the helper variable r ∈ [0, 1] orders the Pareto points
  by the first follower objective (§2, Figure 2). Once 5,000 data points exist, the follower's search runs only
  every γ = 10 generations, seeded by the prediction; in between, the prediction replaces it (Algorithm 1, lines
  9-13; §4.1).
- The helper variable works only for two follower objectives (§2; §5).
- Stopping: a stagnation test on the ideal point, the nadir point and IGD, "without guaranteeing convergence to
  the true optimum" (§3.5).
- Batches: whole populations are evaluated per generation (my reading); no BO.

**Guarantees.** None (my check of the text).

**Budget and results (§4; Table 4).**
- Population 20 at both levels; 21 runs (§4). Median leader evaluations 10,974 (TP1) to 1,620,794 (DS5); median
  follower evaluations 228,868 (TP2) to 1,262,412 (DS3D) (Table 4).
- Against six evolutionary methods, PSP-BLEMO has the lowest mean IGD on 5 of 10 problems; cG-BLEMO is
  significantly better on 4 but uses about 7 to 40 times more leader evaluations (§4.2).
- On deceptive problems a sub-optimal follower answer can make leader points appear to dominate the true front,
  so a high hypervolume can mislead; the authors therefore rank by IGD (§3.5).

**For us (my reading).**
- Not usable: it needs 10⁴ to 10⁶ leader evaluations and 10⁵ to 10⁶ follower evaluations (Table 4), with no noise.
- Decision (1): a third source, after record C (Alves et al.) and work 4 (Audet et al., §1.2), for the same
  finding: an inexact follower answer flatters the leader's front (§3.5).
- Decision (2): the idea of learning the map from a leader point to the follower's answer set, and reusing it
  for new leader points, is what our shared GP of Π does at our budget; a neural network needs thousands of
  follower searches.

### Work 9 (added). Dogan, Prestwich, O'Sullivan 2025: FB-BLO, a fully Bayesian approach to bilevel problems

Not in my list. Found on 22 Dec 2026 in the UCC repository while locating work 7, and read because it bears on
decision (2): it models the follower with a GP shared by all leader points.

**Bibliographic data.** Dogan, V., Prestwich, S. and O'Sullivan, B. (2025). *A fully Bayesian approach to bilevel
problems*. In Freeman, R. and Mattei, N. (eds), Algorithmic Decision Theory, ADT 2024, LNAI 15248, 144-159.
Springer. doi:10.1007/978-3-031-73903-3_10. Accepted manuscript in CORA, `https://hdl.handle.net/10468/16681`,
CC BY. Date (checked 29 Dec 2026): the first page of the text read prints the year 2025, in its copyright line and
in its citation line (ADT 2024, LNAI 15248, pp. 144–159, 2025); a copy of that text is in `data/literature/`, which
git ignores. The Crossref record (metadata) gives online publication on 16 Oct 2024 and print in 2025. The
publisher's page could not be opened on 29 Dec 2026 (HTTP 404, "Application Unavailable").

**Evidence basis.** Read in full, 22 Dec 2026, in the CORA plain-text rendition of the accepted manuscript
(`https://cora.ucc.ie/server/api/core/bitstreams/13f08116-0d2a-4c2c-98f8-426486cab333/content`, 44,731 B), with the
limits stated for work 7. Figures 1-2 are images. The supplementary material it cites (§4.1) was not seen.

**Problem (§1, Eq. 1).** One leader objective F, one follower objective f, constraints at both levels. The method
"is developed for optimistic BOPs and tested only with continuous variables" (end of §3). Deterministic: the GP
setting is "exact_feval=True" (§4.1). No noise, no batch rule, one leader objective.

**Method (§3; Algorithm 1).**
- **How the best response is approximated: modelled, by a shared GP.** GP_l models f over (x_u, x_l) from all
  past evaluations; for each leader candidate, BO on GP_l chooses the follower point (Algorithm 1, lines 9-11).
  GP_u models F over (x_u, x_l*); a lower confidence bound (Eq. 4) chooses the next leader point. Both GPs use the
  same data set (§3).
- Initial design: Latin hypercube sampling in §3, "n Sobol points" in §4.1 (my check: the two disagree).
- Stopping: accuracy 10⁻⁶ "for each level" (§4.1), where accuracy is the distance to the true optimum (§4.2). So
  the stopping rule knows the optimum (my reading), as in work 7a.
- Software: GPyOpt; RBF kernel; LCB weight 2; 31 runs, medians (§4.1).

**Budget and results (§4.2; Tables 1-2).**
- Test problems TP1-TP10 and SMD1-SMD6 (3 to 10 variables). Medians: 20 to 82 leader evaluations and 42 to 264
  follower evaluations (Table 2); totals 62 (TP8) to 306 (TP10) (my arithmetic).
- The text says FB-BLO needs "the minimum number of function evaluations for all problems" (§4.2). Table 2 does
  not support this for leader evaluations: ConBaBo needs fewer on every problem (for example TP6: 8 against 43),
  and BOBP on TP4, TP6, TP9 and TP10. In total evaluations, ConBaBo needs fewer on TP3 (121 against 149) (my
  check). The 91.7 % saving on TP10 matches Table 2 (my arithmetic).
- Accuracy is not the best on several problems, for example TP1 (0.465 against 0.000001 for BL-CMA-ES) and TP5
  (0.944, second worst of the seven methods, against 0.000349 for NBLEA) (Table 1, my check).
- §4.1 describes ConBaBo's follower solver as an evolutionary algorithm; work 7a itself uses SLSQP (my check).

**Guarantees.** None. §1 promises "the theoretical development" of the method; the text has no theorem and no
convergence or regret result (my check of the whole text).

**For us (my reading).**
- It does not solve the study's problem: one leader objective, deterministic, optimistic, a unique best response.
- Decision (2): it is a published instance of our design, a nested search with one GP of the follower's objective
  over the joint space, shared by all leader points. Its totals of 62 to 306 evaluations on deterministic problems
  with up to 10 variables (Table 2) are in the range of our 300 to 600 runs, but with a stopping rule that knows
  the optimum. It gives no evidence on noise or on several leader objectives.
- Decision (1): no ε-set; the follower's answer is the GP's optimum, optimistic ties.
- Decision (3): GPyOpt, not BoTorch.

## Entries from the downloaded PDFs (22 Dec 2026)

The PDFs were approved by the user and downloaded on 22 Dec 2026 into
`data/literature/<folder>/` of the repository. Text extracted with `pdftotext -layout`; pages with garbled
formulas or tables rendered with `pdftoppm` and read as images. Locations give the page numbers of the PDF. Order
of reading: work 10, work 1, work 5.

### Work 10 (PDF round). Dogan, Prestwich, O'Sullivan 2024: pessimistic bilevel Bayesian optimisation

The first lead of *Leads not read* (first round).

**Bibliographic data.** Dogan, V., Prestwich, S. and O'Sullivan, B. (2024). *A hybrid Bayesian approach for
pessimistic bilevel problems with a new formulation*. Short paper, 5 pages. MODeM 2024 workshop (multi-objective
decision making), paper 21. The PDF prints no venue and no DOI: the venue comes from the file's address on the
workshop site, and the UCC repository record (CORA, `https://hdl.handle.net/10468/16596`, found by a search of
22 Dec 2026) names ECAI 2024. Affiliation: Insight Centre for Data Analytics, University College Cork (p. 1). The
acknowledgements give a CC BY licence for any accepted manuscript (p. 5).

**Evidence basis.** Read in full, 22 Dec 2026: the workshop PDF, downloaded on 22 Dec 2026 from
`https://modem2024.vub.ac.be/papers/MODeM2024_paper_21.pdf` (238,492 B; local copy in `data/literature/dogan2024/`),
pp. 1-5 with the references. Version: the workshop paper as posted; no arXiv version known. Pages 2-4 rendered as
images to read Definitions 1-2, Eqs. 1-7, Algorithm 1 and Tables 1-2.

**Problem (§2-§3.1, pp. 2-3).**
- Definition 2 (Eq. 2, p. 2), the pessimistic problem: min over x_u of the max over x_l of F(x_u, x_l), with x_l in
  the follower's set of optimal solutions; one leader objective F, one follower objective f; leader constraints
  G_k(x_u, x_l) ≤ 0 and follower constraints g_j ≤ 0. The text does not say whether G_k must hold for every follower
  optimum (my check).
- Definition 1 (Eq. 1, p. 2), the optimistic problem, minimises over x_u only: the choice among several follower
  optima does not appear in the formula (my check).
- **The "new formulation"** (§3.1, Eq. 3, p. 3): the inner max is replaced by a second leader objective, the
  follower's objective with the opposite sign: min over x_u of {F(x_u, x_l), −f(x_u, x_l)}. As printed, Eq. 3 keeps
  the leader constraints and drops the follower's optimality constraint (my check). Eq. 4 (p. 3) extends it to M_u
  leader and M_l follower objectives, with x_l in the follower's Pareto set.
- The leader then takes one point of the Pareto front of Eq. 3: "we made a random selection at each step" (§3.1,
  p. 3).
- Deterministic: the words noise and noisy do not occur (my check of the whole text).

**How the best response is approximated: solved, per leader point.** For each leader candidate, sequential least
squares programming (SLSQP), a local gradient method, solves the follower's problem (§3.2, p. 3; Algorithm 1,
line 7). The paper calls it an exact algorithm (§1, p. 2; §6, p. 4). The start point of SLSQP is not stated (my
check).

**Ties and near-optimal answers (my derivation from Eqs. 2-4).**
- With one follower objective, f takes the same value, min f(x_u, ·), at every follower optimum. So −f cannot tell
  the follower's optima apart at a given x_u. It only ranks leader points x_u by the follower's optimal value.
- So Eq. 3 does not compute the max over the follower's optimal set of Eq. 2. The local solver decides which
  optimum is used.
- On the test problem (Eq. 7) both follower optima have f = 0 for every x_u, so −f is 0 at every follower answer
  and adds no information (my check with the script `checks/check_dogan_eq7.py`).
- In all 30 runs the follower's answer is the lower root, x_l ≈ 0.29 (Table 2, p. 4); at x_u = 0 it is the
  pessimistic answer. So the pessimistic result comes from the solver's choice of root, not from the reformulation
  (my inference; with the upper root the same search would return the optimistic solution).
- No ε-best response and no explicit tie rule.

**Method (§3.2, Algorithm 1, Eqs. 5-6, p. 3).**
- N_u Sobol initial leader points (value not given). A "multi-objective Gaussian model" over x_u of the outputs
  {F_i, −f_i} at the follower's answer (Eqs. 5-6). Acquisition qEHVI, cited to Daulton et al. 2020 (ref. [11]).
  50 iterations (§3.2).
- Batches: q leader points per iteration (Algorithm 1, lines 5-9); the value of q used in §4 is not given (my
  check).
- The hypervolume reference point is an input of Algorithm 1; its value is not given.
- Constraints: the random choice from the front considers "the lower level constraints", to avoid leader
  constraint violation (§3.2, p. 3); the mechanism is not described (my reading).
- Slips (my check): Algorithm 1, line 10 stores f where lines 1 and 3 and Eq. 5 store −f; line 12 returns one
  decision, while §3.1 picks one at random from a front; §3.1 says Eq. 4 equals Eq. 3 "when M_u and M_u are both
  equal to 1", where M_l is meant.
- Software: qEHVI is cited; no library is named and no code is linked (my check).

**Several leader objectives.** Eq. 4 allows M_u leader objectives, but the only test has one leader objective plus
the added −f (Eq. 7, p. 4). The case of several leader objectives is not tested (my check).

**Budget and results (§4, Tables 1-2, p. 4).**
- One test problem, mb_1_1_17 from Wiesemann et al. 2013 (ref. [33]): one leader variable in [0, 1], one follower
  variable in [0, 3] (Eq. 7). Its follower problem has "multiple global optima" (§4): two for each x_u, at
  x_l = 1 + x_u/10 ± √((1 + x_u)/2) (my check).
- Table 1: optimistic optimum (0.2106, 1.799, F = −1.755); pessimistic optimum (0, 0.2929, F = −0.2929). My script
  confirms both (F = −1.7547 at x_u = 0.2107; F = −0.2929 at x_u = 0).
- 30 runs on a single core; Table 2: x_u = 0.0 in every run, x_l from 0.2801 to 0.3067; about 9 seconds per run
  (§4).
- **Evaluation counts: not reported.** The abstract claims fewer function evaluations (p. 1); §4 gives only
  runtimes (my check).
- The comparison with Antoniou and Papa 2021 (ref. [4]), "4.4 times faster with 100 times better accuracy" (§4),
  gives no numbers for ref. [4] (my check).
- My checks of Table 2 (arithmetic over its 30 rows):
  - The row "Median" holds the means: x_l 0.293125 and runtime 9.211 s are the means; the medians are 0.2917 and
    8.98 s.
  - The claimed accuracy of 0.0002 (§4) is the error of that mean (0.293125 against 0.292893). Single runs err by up
    to 0.0138 in F (run 20).
  - In 13 of 30 runs, x_l lies above the true pessimistic answer, so F is better than the true pessimistic optimum
    (best −0.3067 against −0.2929). The follower's answers are not exact: f = 3.3 × 10⁻⁴ and 3.8 × 10⁻⁴ at the two
    extremes, against the optimal value 0. An inexact follower answer flatters the leader, as works 4 and 8 and
    record C (Alves et al.) found.

**Guarantees.** None (my check of the whole text). §5 (p. 4) lists the limits: BO in high dimensions; a problem made
multi-objective is harder to optimise; the choice of a candidate from the front in pessimistic problems.
§6 (p. 4) names a tax policy against a mining company and simulation-based optimisation as future applications;
none is tested.

**For us (my reading).**
- It does not solve the study's problem: one leader objective in the only test, a cheap follower solved anew for
  each leader point by a local solver, no noise, no ε, no constraint over all follower answers (our Q_ε).
- Decision (1): it gives no method for W_ε. The analogue for us, −Π added to F, is equal on every exact best
  response and varies by at most ε on BR_ε(x_M). So it cannot pick the vector-worst answers W_ε(x_M); it would make
  the municipality prefer policies where the operator earns less, which is a different target (my inference). The
  decision of 11 Dec 2026 stands.
- With this paper read, no work in this record has a Bayesian method for a pessimistic ε-set, with one leader
  objective or several. The only worst-case follower rule under noise in this record stays that of Marchesi et al.
  (work 3), for a zero-sum game.
- Decision (2): the leader layer is batch qEHVI over leader points, as in record B, work 4. Nothing new for the
  shared profit model.
- Decision (4): no evaluation count, so no evidence for the budget.
- For our result file: Table 2 shows an inexact best response moving the reported leader value to both sides of
  the truth. This supports reporting the uncertainty of W_ε (`spec.tex`, *Search result*).

### Work 1 (PDF round). Kim, Pan, Hauser 2021: MO-BBO

The entry *Work 1 (not read)* above is from the first round.

**Bibliographic data.** Kim, Y., Pan, Z. and Hauser, K. (2021). *MO-BBO: Multi-objective bilevel Bayesian
optimization for robot and behavior co-design*. ICRA 2021, 9877-9883. doi:10.1109/ICRA48506.2021.9561846 (venue,
pages and DOI from the first-round entry; the PDF prints none of them). Affiliation: University of Illinois at
Urbana-Champaign (p. 1). Funded in part by an NSF grant (p. 1, footnote).

**Evidence basis.** Read in full, 22 Dec 2026: the accepted manuscript from the NSF Public Access Repository,
downloaded on 22 Dec 2026 from `https://par.nsf.gov/servlets/purl/10286883` (5,284,564 B; local copy in
`data/literature/kim2021/`), pp. 1-7 with the references. Version: accepted manuscript (the repository's copy); I did
not see the version of record. Pages 1-6 rendered as images to read Eqs. 1-11, Algorithm 1, Tables I-III and the
figures.

**Problem (§III, pp. 2-3).**
- A designer chooses a design d ∈ D, continuous in §III-A (the gripper test also has an integer parameter, the
  number of fingers); for each environment e of a finite set E, the robot chooses a behaviour θ ∈ Θ. N design
  measures f_n(d) and M behaviour measures g_m(d, e, θ), all to be maximised (§III-A, p. 2).
- **The lower level is cooperative.** For each design, environment and measure, the behaviour maximises that same
  measure: θ*_{d,e,m} = argmax_θ g_m(d, e, θ) (Eq. 1, p. 2). So each measure gets its own optimal behaviour, and the
  "follower" pursues the designer's own metric. It is not a second player with its own objective (my reading).
- A designer-defined weight matrix W (P rows, |E| columns) averages the behaviour measures over environments
  (Eqs. 2-3, p. 2). The design metric f(d) has R = N + PM components (Definition 3.1, p. 3). Pareto dominance in
  the usual sense (Definition 3.2, p. 3).
- Definition 3.1 (p. 3) notes that suboptimal behaviours make the metric vector an underestimate.
- No constraints at either level (my check of §III).

**How the best response is approximated: modelled, on a GP shared by all designs (§IV, pp. 3-4).**
- One GP per design measure over d (Eq. 4) and one GP per behaviour measure and environment over the joint input
  [d, θ] (Eq. 5): N + M|E| GPs (p. 3).
- The behaviour for a candidate design maximises the upper confidence bound of its GP, μ + κσ with κ ≥ 0 (Eq. 9,
  p. 3), "a surrogate optimization of Eqn. 1". It is found on the surrogate by uniform random sampling or by
  DIRECT, a gradient-free global method (§IV-C, p. 4).
- Each iteration evaluates one design: the design measures and, for each environment and measure, one simulation at
  the chosen behaviour (Algorithm 1, lines 9 and 12, p. 4). The front is built from these evaluated values (line 10).
- Ties: since the follower maximises the leader's own measure, all its optima give the same value; no tie rule is
  needed (my reading). An inexact behaviour lowers the measured value (Definition 3.1).

**Method, leader level (§IV-B to §IV-E, pp. 3-4).**
- Acquisition: the likelihood of Pareto expansion (LPE), a Monte Carlo estimate, from K posterior samples, of the
  probability that the design is not dominated by the current front (Eq. 8, p. 3). The metric vector is treated as
  Gaussian with a diagonal covariance (p. 3).
- The leader's search is restricted to S designs drawn uniformly at random in each iteration (Algorithm 1, line 4;
  §IV-C). The bilevel acquisition problem is Eq. 10 (p. 4).
- Post-processing: a greedy p-dispersion heuristic picks a few spread designs from the front (§IV-E, p. 4).
- Cost analysis: per iteration O((N + M|E|)(KtS + C + t³) + SM|E|J), with C the cost of one metric evaluation and J
  the cost of one DIRECT run; the inner optimisation "tends to dominate complexity" (§IV-D, p. 4).
- My check of p. 3: the variance of an averaged metric is given as W_j[σ²_{m,e_1}, ..., σ²_{m,e_|E|}]ᵀ, linear in the
  weights. For independent GPs the variance of a weighted sum has the squared weights; with weights 1/|E| the
  printed variance is |E| times too large (13 times in the gripper test).

**Noise.** Not modelled. Eqs. 6-7 (p. 3) are the noise-free GP posterior: no noise term in the kernel matrix. The
word noise occurs only in a reference title (my check). Table II averages four trials "to account for some
randomness" (§V-A, p. 5); the text does not say whether the simulator is random.

**Batches.** None: one design per iteration (Algorithm 1, line 8).

**Several leader objectives.** Yes: 2 objectives in the gripper test (mass and the average time an object stays
held, Eq. 11, p. 5) and 5 in the arm test (reachability in 5 scenarios, W = I, p. 5). Quality measured by the
hypervolume (HV, reference point (0, 0)) and the metric spread (MS) (§V, p. 4; Table II caption, p. 5).

**Guarantees.** None. §IV-D gives a running time, not a convergence result (my check of the whole text).

**Budget and results (§V, pp. 4-6).**
- Gripper (§V-A): 3 design parameters, 3 behaviour angles, 13 objects as environments, each grasp simulated
  (pp. 4-5). Fig. 1e shows 200 designs, 16 on the front (p. 1, caption); with 13 objects per design, that is about
  2,600 grasp simulations (my arithmetic). The number of iterations T and the size of the initial design are not
  stated (my check). Each optimisation takes 1.5 to 3 hours (p. 5).
- Arm (§V-B): 3 design parameters, 6 joint angles as behaviour, 5 scenarios; 100 iterations after an initial design
  of unstated size; 56 designs on the front (p. 6). At least 500 scenario evaluations (my arithmetic).
- Table II (p. 5), four trials per setting, no spread reported:
  - κ = 0, the behaviour chosen by the posterior mean, gives the highest HV of the table (2.784 / 2.871, uniform /
    DIRECT); HV falls as κ grows, to 2.438 / 2.543 at κ = 10.
  - DIRECT gives a higher HV than uniform sampling in all 11 settings (my check); the text says "slightly better"
    (p. 5).
  - The text says that changing max f "does not affect the Pareto front significantly" (p. 5). Table II gives
    HV 2.502 / 2.553 at max f = 10 against 2.703 / 2.746 at the baseline, the second-lowest of the table (my check).
    max f is not defined; from its column title, "#func. evals.", my reading is the budget of the inner optimiser
    on the surrogate.

**For us (my reading).**
- It does not solve the study's problem: the lower level is the designer's own behaviour, not an operator with its
  own profit; no noise, no constraints, no batches, no guarantee.
- Decision (2): it is a second published instance of our design, now with several leader objectives: the inner
  answer is chosen on one GP of the inner objective over the joint space, shared by all leader points, and each
  leader point costs only the runs at the chosen inner answer. FB-BLO (work 9) is the single-objective instance.
- Decision (2): Table II suggests choosing the inner answer by the posterior mean (κ = 0) rather than by an
  optimistic bound when the front is built from the evaluated values. Four trials, no spread, and a cooperative
  follower: a hint, not evidence for our case.
- Decision (1): no tie rule; with a cooperative follower the question does not arise. For us the operator's Π
  differs from F, so its answer can move F either way. Definition 3.1's underestimate holds only for a cooperative
  follower.
- Decision (4): about 2,600 simulations, 1.5 to 3 hours in all, for a 2-objective front with 3 + 3 variables. Not
  comparable to 300 to 600 MATSim runs of 1.5 to 2 hours each (`search_method_options.md`, *Decision 4*).
- Decision (3): no library is named as used. §IV-D cites GPyTorch (ref. [10]) only as a way to cut the cost of
  refitting the GPs (my check).

### Work 5 (PDF round). Fu, He, Tian, Tao 2024: convergence of Bayesian bilevel optimisation

The entry *Work 5 (not read)* above is from the first round.

**Bibliographic data.** Fu, S., He, F., Tian, X. and Tao, D. (2024). *Convergence of Bayesian bilevel
optimization*. ICLR 2024; pp. 16767-16792 of the proceedings, as cited by Kanayama et al. (work 2). Header of every
page: "Published as a conference paper at ICLR 2024". Affiliations: University of Science and Technology of China,
University of Edinburgh, Nanyang Technological University (p. 1). No DOI printed.

**Evidence basis.** Read in full, 22 Dec 2026: the proceedings PDF, downloaded on 22 Dec 2026 from
`https://proceedings.iclr.cc/paper_files/paper/2024/file/480150047ecb2187a3a8b8dccfd8f2de-Paper-Conference.pdf`
(368,465 B; local copy in `data/literature/fu2024/`), 26 pages: §1-§6 (pp. 1-9), references (pp. 10-13),
Appendices A-F (pp. 14-26). Version: the conference version as published in the ICLR proceedings. The text layer loses
the Greek letters, so pp. 3-9, 14, 19, 22 and 23 were rendered and read as images, and pp. 17, 21, 24 and 25 in part
(Term 4 before Eq. B.8, Lemma 15, the statements of Theorems 18-19 and Eq. F.2). The rest of pp. 1-2, 10-13, 15-18,
20-21 and 24-26 (prose, references, the proofs of Theorem 1, Lemmas 12-15 and Theorem 19) was read in the text layer
only.

**Problem (§3, pp. 3-5).**
- Hyperparameter tuning as a bilevel problem with **one function at both levels**: λ* = argmin_λ L(λ, θ*_λ) with
  θ*_λ = argmin_θ L(λ, θ), where L(λ, θ) = E_{z∼D} ℓ(λ, θ, z) is the expected loss (Eq. 3.1, p. 3). The inner level
  trains model parameters θ; the outer level tunes hyperparameters λ.
- Not a game: the inner level pursues the leader's own objective (my reading).
- One outer objective; no constraints; one point per iteration (Algorithms 1-2, p. 14).

**How the best response is approximated: solved approximately, per leader point.** For each λ_t, N steps of
stochastic gradient descent (SGD) on the training set, from a start point that is not stated (Algorithm 1,
lines 2-4, p. 14). The outer GP models only the value λ ↦ L(λ, θ*_λ) (§3.2.2, p. 5); no model of the inner problem
is shared across leader points. The inner error is treated as observation noise of the outer search (Remark 2,
p. 6). This confirms the first-round reading of the snippet and of Kanayama et al.: the inner problem needs
gradients.

**Ties and near-optimal answers.** Ties are harmless by construction: L(λ, θ*_λ) has one value even when the inner
argmin is a set (§3.2, p. 4). A near-optimal inner answer θ^N_λ enters the regret through the term
L(λ_t⁺, θ^N) − L(λ_t⁺, θ*) (proof sketch, p. 6; D.1, p. 20). No ε and no tie rule.

**Noise.** The GP likelihood assumes independent N(0, σ²) noise (§3.2.2, p. 5). The analysis bounds the actual noise
ε_t = L^val(λ_t, θ^N_{λ_t}, S^val) − L(λ_t, θ*_{λ_t}): the inner excess risk plus the validation sampling error. Its
conditional mean is not zero and it is not a martingale difference sequence (p. 7). No simulator noise.

**Several leader objectives, batches.** Neither.

**Guarantees, with all hypotheses.** Notation (pp. 3-6): training set S^tr of n points and validation set S^val of m
points, both drawn from D; y_t = L^val(λ_t, θ^N_{λ_t}, S^val), the validation loss; GP prior GP_Λ(0, k) with
k(x, x) ≤ 1; γ_T, the maximum information gain (Definition 2, p. 6); regret
r_t = L(λ_t⁺, θ^N_{λ_t⁺}) − L(λ*, θ*_{λ*}) and R_T = Σ_{t≤T} r_t (p. 6; D.1). Standing hypotheses:
- (H1) ℓ(λ, ·, z) is K-Lipschitz, γ-smooth and convex in θ, and |ℓ| ≤ M (Definition 1, p. 4; Theorem 1).
- (H2) SGD with a constant step η ≍ N^{-1/2} ≤ 2/γ, and N ≍ n ≍ m (Theorem 1, p. 5).
- (H3) Λ compact; λ ↦ L(λ, θ*_λ) lies in the RKHS H_k(Λ) with norm ≤ B (§3.2.1, p. 4).

The results:
- **Theorem 1** (p. 5), inner excess risk. Under (H1)-(H2), for one fixed λ, with probability ≥ 1 − δ:
  L^val(λ, θ^N_λ, S^val) − L(λ, θ*_λ) ≤ φ(N) N^{-1/2}, with
  φ(N) = O(K² log N log(1/δ) + M √log(1/δ) + M √log(2/δ) + log^{3/2}(N/δ)).
- **Lemma 2** (p. 6). Under (H3), and (H1)-(H2) through φ(N), with probability ≥ 1 − δ, for all λ ∈ Λ and t ≥ 1:
  |μ_t(λ) − L(λ, θ*_λ)| ≤ β_t σ_t(λ), with β_t = √(B² + σ^{-2} t φ²(N) N^{-1}).
- **Theorem 3** (p. 6; proof pp. 20-23), expected improvement (EI). Under (H1)-(H3), Algorithm 1 (incumbent
  μ_t⁺ = min of the posterior mean over the queried points; it returns λ_t⁺, the queried point of least posterior
  mean), with probability ≥ 1 − δ: R_T = O(β_T² √(T γ_T) / (τ(β_T) − β_T) + T N^{-1/2}), where
  τ(z) = zΦ(z) + ϕ(z), Φ and ϕ the standard normal distribution and density. With N ≍ T: R_T = O(√(T γ_T)) (D.9).
- **Theorem 4** (pp. 7-8; proof pp. 23-24), upper confidence bound (UCB). Under (H1)-(H3), Algorithm 2 with the
  β_t of Lemma 2, with probability ≥ 1 − δ: R_T = O(√((B² + T N^{-1}) T γ_T) + T N^{-1/2}). With N ≍ T:
  O(√(T γ_T)). With N = O(√T): O(T^{3/4} √γ_T), sublinear for the squared exponential kernel, and for Matérn-ν
  when 2ν > d (p. 8).
- γ_T = O(log^{d+1} T) for the squared exponential kernel and Õ(T^{d/(2ν+d)}) for Matérn-ν (p. 6, citing
  Srinivas et al. 2010 and Vakili et al. 2021).
- **Theorem 18** (p. 24), non-convex inner loss. (H1) without convexity, plus a per-sample gradient-dominance
  condition ½‖∇_θ ℓ(λ, θ, z)‖² ≥ μ(ℓ(λ, θ, z) − ℓ(λ, θ*_λ, z)), μ > 0; steps η_j = (2j + 1)/(2μ(j + 1)²);
  γ ≤ Nμ/4; N ≍ n ≍ m. With probability ≥ 1 − δ, the excess risk is O((N^{-1/2} μ^{-1/2} + N^{-1/4} μ^{-3/4}) log N).
  The text then sets N ≍ T² for R_T = O(√(T γ_T)) (p. 24); this is not stated as a theorem.
- **Theorem 19** (p. 25), non-smooth inner loss. ℓ K-Lipschitz, convex, |ℓ| ≤ M; p > ½; η ≍ N^{-p}; N ≍ n ≍ m.
  Excess risk O(N^{1/2−p} log N + N^{-p} log N + N^{-1/2} log N); with an α-Hölder gradient (Definition 4),
  O(N^{1−p/(1−α)} log N + N^{-p} log N + N^{-1/2} log N); with smoothness, O(N^{-p} log N + N^{-1/2} log N).

**My checks of the guarantees.**
- p. 3 defines r_t = L(λ*, θ*_{λ*}) − L(λ_t⁺, θ^N_{λ_t⁺}), which is never positive; the proofs use the opposite
  sign (p. 6; D.1).
- The EI factor β_T²/(τ(β_T) − β_T) explodes with β_T: about 4.7 × 10² at β_T = 2, 2.4 × 10⁴ at 3, 2.2 × 10⁶ at 4
  (my computation). Since β_T ≥ B, the bound is very large unless B is small. With N ≍ T, β_T² = B² + σ^{-2} φ²(T),
  and φ² grows like log³ T (Theorem 1). Then 1/(τ(β_T) − β_T) ≈ √(2π) β_T² e^{β_T²/2} grows faster than any power of
  T. So "N ≍ T gives O(√(T γ_T))" for EI holds only if the logarithmic factors of φ are treated as constants; keeping
  β_T bounded needs about N ≍ T log³ T (my derivation). D.9 (p. 23) drops the factor without comment. For UCB the
  same growth costs only a polylogarithmic factor.
- Lemma 2's proof (C.8, p. 19) needs |ε_i| ≤ φ(N) N^{-1/2} for all i ≤ t at once. It applies Theorem 1, a statement
  for one fixed λ, without a union bound. The points λ_t are chosen from earlier results on the same validation set,
  while the bound behind Theorem 1 (B.8, p. 17) assumes S^val independent of the evaluated point (my reading).
- Lemma 15 holds with probability ≥ 1 − 2δ (p. 21); Theorem 3 states 1 − δ without the union of its lemmas.
- Theorem 18's proof (F.2, p. 24) carries a factor δ^{-1/2} that the statement hides in the O.
- Theorem 19, Hölder case: the exponent 1 − p/(1 − α) is positive when α < 1 − p, so that bound grows with N there;
  it is undefined at α = 1.
- Algorithm 2 needs B, σ and φ(N) to set β_t (Theorem 4); φ is known only up to its O (my reading).

**Budget and results (§5, pp. 8-9).** A convolutional network (two convolutional layers, one fully connected) on
MNIST. Outer BO with T = 20, 40, 60 steps; inner SGD with N = 100 to 6,000 steps; hyperparameters "like the learning
rate" (p. 9). The measure is called performance and described as a loss; its definition, the exact hyperparameters
and the number of repetitions behind each mean ± spread are not given (my check). With EI the lowest loss is at
N = 2,000, 3,000 and 4,000 for T = 20, 40 and 60; with UCB the loss still falls at the largest N in two of the three
settings. Many neighbouring values lie within one spread, for example EI, T = 40: 2.42 ± 0.23, 2.44 ± 0.55,
2.39 ± 0.09 (my check).

**For us (my reading).**
- It does not solve the study's problem: one function at both levels, a convex inner problem solved by SGD, one
  leader objective, no constraints, no batches.
- Decision (2): no guarantee transfers. The hypotheses (H1)-(H2) need gradients and convexity in the inner
  variables; the operator's MATSim search has neither. Its inner problem is re-solved per leader point, with no
  shared inner model.
- Decisions (2) and (4), a structural lesson: the inner error is biased noise for the outer search. With an inner
  effort N per leader point that does not grow with the planned number T of outer iterations, the term T N^{-1/2}
  makes the bound grow linearly in T: no convergence. The paper sets N ≍ T (N ≍ T² in the case of Theorem 18). For
  us, a number of operator runs per policy that does not grow with the number of policies gives no guarantee of
  this kind. Our shared profit model is the way to make the operator's accuracy grow with the total number of runs;
  no work read proves that it does.
- Decision (4): no usable budget. The bounds are asymptotic, their constants unknown, and the EI factor alone is
  about 2.4 × 10⁴ at β_T = 3.
- Decision (1): nothing. There is no follower with its own objective, so no tie rule is needed.

## Checks by the main session (22 Dec 2026)

- In the sources: Audet et al. v2, Definition 1 (ε-rational: f(x, y_ε) ≤ f(x, y) + ε for all y ∈ Y(x), non-strict)
  and the refereeing procedure (abstract); Marchesi et al. v2, Table 1 (T_δ of M-GP-LUCB from 171.62 to 5,656.77).
  Both hold.
- The text-rendition route of works 7 and 9 is accepted as a reading route: equations and tables taken from it are
  marked as such, and a claim that rests on them is checked in the PDF before it is used.
- The claimed defects of Marchesi et al., ConBaBo and FB-BLO are this agent's checks, not checked by the main session.
- PDF round: Dogan, Prestwich, O'Sullivan 2024, §3.1, Eq. 3: the upper level minimises F and −f together. Since every
  follower optimum has the same value of f, −f cannot select the follower answer that is worst for the leader. Holds.

## Answer for the main agent

1. **Not solved, in the works read** (works 1-10; works 1, 5 and 10 from the downloaded PDFs, item 16). None
   combines several leader objectives, a follower whose best response needs the same expensive noisy simulator,
   constraints and a pessimistic ε-rule. The finding of 11 Dec 2026 stands.
2. **Decision (2) has a published single-objective instance.** FB-BLO (work 9) is a nested BO with one GP of the
   follower's objective over the joint space, shared by all leader points. It used 62 to 306 evaluations on
   deterministic problems with up to 10 variables (Table 2). Limits: one leader objective, no noise, optimistic,
   a stopping rule that knows the optimum, and claims that its Table 2 does not support (my check).
3. **A joint-point alternative exists.** BLJES (work 2) picks (x_M, x_O) by one information criterion over both
   levels, in the "coupled" setting where one simulator returns both levels' outputs, as MATSim does. It beat
   BILBO on most tests (§5.2). Limits: one leader objective, a unique follower optimum, one point per iteration,
   no guarantee, useful up to 4 + 4 dimensions (Appendix E.8).
4. **Decision (1), definition confirmed.** Audet et al. (work 4, Definition 1) define ε-rational follower answers
   exactly as our BR_ε. Their "referee" re-optimises the follower at the same leader point and revokes a claim
   when it finds a gain above ε. An End-Point check of the final front is the affordable form for us (my
   inference).
5. **Decision (1), the risk confirmed twice more.** An inexact follower answer makes the leader look better
   (work 4, §1.2, Eq. 2; work 8, §3.5), as record C found for Alves et al. 2021.
6. **Decision (1), pessimistic answers under uncertainty.** Marchesi et al. (work 3, §4) compute the follower's
   worst-case response on the GP's lower confidence bound and stop on a confidence test. A zero-sum maximin equals
   our pessimistic rule when BR_ε(x_M) is the whole operator set and k = 1 (my inference). No work read has a
   pessimistic ε-set with several leader objectives. The pessimistic bilevel BO of Dogan, Prestwich and O'Sullivan
   (2024), work 10, does not compute pessimistic answers (item 17; *Entries from the downloaded PDFs (22 Dec 2026)*).
7. **Reporting the uncertainty of W_ε** (`spec.tex`, *Search result*). Picheny et al.'s probability of
   equilibrium and their exact solve on each conditional GP draw (work 6, Eqs. 11-14; Appendix C) give, on a
   finite catalogue of operator points, P(x_O ∈ BR_ε(x_M)) and a distribution of W_ε (my inference). BoTorch
   posterior samples suffice.
8. **Decision (4), certified answers are out of reach.** δ-PAC bounds grow linearly with the noise variance
   (work 3, Eqs. 11 and 15); the tests used 172 to 5,657 queries on games with one variable per player (Table 1;
   §3 and §7.1, my reading).
   Uncertified searches used 62 to 306 (work 9), 81 to 232 (work 6, 8 to 16 variables, discretised) and 422 to
   442 leader runs with a free follower (work 7b, my arithmetic). The plan of 300 to 600 runs fits uncertified
   searches only (my reading).
9. **Decision (4), noise pilot.** With strong heteroscedastic noise, Picheny et al. run each point 5 times and use
   the mean (work 6, §4.3.3). This repeated-seed design fits our pilot and confirms "measure the noise first".
10. **Effort in one unit.** Audet et al. count both levels' evaluations (work 4, Eq. 6). In our study one MATSim
    run serves both levels, so the number of runs is the effort, inner and outer searches together (my inference).
11. **Decision (3) confirmed.** BLJES uses BoTorch's SingleTaskGP and BAMBINO BoTorch's qNEHVI; FB-BLO and
    ConBaBo use GPyOpt; Picheny et al. the R package GPGame. None offers a multi-objective bilevel tool.
12. **Re-solving the follower per leader point is excluded again.** ConBaBo (SLSQP, up to 3,690 follower
    evaluations per search), BAMBINO (NSGA-II, about 20,000 per leader point) and PSP-BLEMO (10⁵ to 10⁶) need a
    cheap follower.
13. **BAMBINO adds nothing new.** Its Table 1 holds the same values as Table 7 of Dogan and Prestwich 2024
    (record B, work 4), with the same overclaims; its evaluation count includes 10 acquisition restarts per point.
14. **Do not cite these claims as printed (my checks).** Work 3: the proof of Corollary 6.2 gives 2ε, not ε; in
    Table 1, 66.66 % correct identifications where Theorem 4.1 promises at least 90 %. Work 7a: Eq. 10 is not
    defined as printed; the "7 problems" claim is 6. Work 7b: "best IGD" fails at 20 variables. Work 9:
    "minimum number of function evaluations for all problems" fails for leader evaluations and on TP3.
15. **Evidence route, accepted by the main session.** Works 7a, 7b and 9 were read in the plain-text renditions that
    the UCC repository makes of the accepted-manuscript PDFs (served as text/plain), not in the PDFs. A claim that
    rests on equations or tables taken from them is checked in the PDF before it is used (*Checks by the main
    session (22 Dec 2026)*).
16. **(PDF round) Still not solved.** Works 10, 1 and 5, read in full from the PDFs, do not solve the study's
    problem. None has an operator with its own objective whose best response needs the expensive noisy simulator,
    together with several leader objectives and a pessimistic ε-rule. The finding of 11 Dec 2026 stands.
17. **(PDF round) Decision (1): the pessimistic bilevel BO does not compute pessimistic answers.** Work 10 adds −f,
    the follower's objective with the opposite sign, as a leader objective (Eq. 3). With one follower objective, −f
    is equal on all follower optima, so it cannot pick the worst one. On the only test, −f is 0 at every follower
    answer, and the pessimistic result comes from the local solver's choice of root (my check, with a script). For
    us, −Π is equal on all exact best responses and varies by at most ε on BR_ε(x_M): it cannot give W_ε. The
    decision of 11 Dec 2026 stands. No work in this record has a Bayesian method for a pessimistic ε-set.
18. **(PDF round) Decision (1): the risk of inexact answers, a fourth time.** In work 10, Table 2, 13 of 30 runs
    report a leader value better than the true pessimistic optimum, because the follower's answers are not exact
    (f up to 3.8 × 10⁻⁴ against the optimal 0) (my arithmetic). Works 4 and 8 and record C found the same risk.
19. **(PDF round) Decision (2): a multi-objective instance of the shared inner model.** MO-BBO (work 1) picks each
    inner answer on a GP over the joint (design, behaviour) space, one per behaviour measure and environment, shared
    by all designs (with the GPs of the design measures, N + M|E| GPs; Eqs. 4-5, p. 3). It runs the simulator only at
    that answer (Eq. 9; Algorithm 1). It handles 2 to 5 leader objectives with the likelihood of Pareto expansion
    (Eq. 8). Limits: a cooperative inner level (it maximises the leader's own measures), no noise model, no
    constraints, no batches, no guarantee. In its Table II the inner answer chosen by the posterior mean (κ = 0) gave
    the highest hypervolume (four trials, no spread): a hint to choose the operator's answer by the posterior mean of
    Π, not by an optimistic bound (my reading).
20. **(PDF round) Decisions (2) and (4): the only guarantee needs a convex inner problem.** Fu et al. (work 5) prove
    a regret O(√(T γ_T)) for UCB and EI when the inner effort N ≍ T (Theorems 3-4). Hypotheses: one function at
    both levels; a convex, Lipschitz, smooth, bounded inner loss solved by SGD; the outer value in an RKHS with norm
    ≤ B; one point per iteration; one objective. None holds for the operator's MATSim search. What transfers: the
    inner error is biased noise for the outer search, and with a fixed inner effort per leader point the bound grows
    linearly in T (the term T N^{-1/2}). No usable budget follows (my reading).
21. **(PDF round) Do not cite these claims as printed (my checks).** Work 10: the "Median" row of Table 2 holds
    means; the accuracy 0.0002 is that of the mean, and single runs err by up to 0.0138; the abstract claims fewer
    evaluations, but no count is given. Work 1: the variance of an averaged metric is |E| times too large (p. 3);
    "max f does not affect the front significantly" fails at max f = 10. Work 5: the regret on p. 3 has the wrong
    sign; the EI bound hides a factor β_T²/(τ(β_T) − β_T), 2.4 × 10⁴ at β_T = 3, which grows faster than any power
    of T under N ≍ T; the proof of Lemma 2 lacks a union bound over the observations.

## Leads not read

Only leads that bear on a decision; titles and records only.

Read in the PDF round (22 Dec 2026), and therefore not listed below: Dogan, Prestwich, O'Sullivan 2024, *A hybrid
Bayesian approach for pessimistic bilevel problems with a new formulation*, MODeM 2024 workshop (work 10, read in
full: its entry under *Entries from the downloaded PDFs (22 Dec 2026)*).

| Lead | Where seen | Why it may matter | Access |
|---|---|---|---|
| Dogan 2023, *Bayesian bilevel optimization*, PhD thesis, University College Cork | CORA search, `https://hdl.handle.net/10468/16364` | decision (2): may hold the full noisy and multi-objective versions of work 7 and of record B, work 4 | PDF in CORA (6,315,898 B); text rendition HTTP 401; access not confirmed |
| Ishikura and Karasuyama 2025, *Pareto-frontier entropy search with variational lower bound maximization*, ICML 2025 | work 2, §3.1 and references | decision (2): the lower-bound technique of BLJES for several objectives; the nearest route to a multi-objective joint criterion (my inference) | not tried |
| Diouane, Kungurtsev, Rinaldi, Zeffiro 2024, *Inexact direct-search methods for bilevel optimization problems*, Computational Optimization and Applications 88(2), 469-490 | work 4, §2.2 and Table 1, ref. [18] | decision (1): convergence of a bilevel search with an inexact follower oracle | not tried |

## Needs a download

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| Works 7a, 7b and 9 as PDFs, to check a claim that rests on equations or tables of the text rendition (the route is accepted: *Checks by the main session (22 Dec 2026)*) | CORA bitstreams `5ada5467-9d23-4362-b595-53bd4a0049ad` (7a), `66820b01-ca57-4734-8576-408a970d9d92` (7b), `2dcf6400-3d6d-4574-b394-8d9c76cb3ea9` (9), each at `https://cora.ucc.ie/server/api/core/bitstreams/<id>/content` | 567,043 B; 308,914 B; 549,829 B (repository records) | open (CC BY accepted manuscripts) | to check the formulas and figures that the text rendition breaks |

PDF round (22 Dec 2026): works 1, 5 and 10 were read and left this table. Two conditional rows left it too: Kim's
Master's thesis (work 1 states its method in full, Algorithm 1 and Eqs. 1-10) and Dogan's PhD thesis as a source for
work 10 (work 10 does not cite it, references [1]-[36]). The thesis stays under *Leads not read* for decision (2).
