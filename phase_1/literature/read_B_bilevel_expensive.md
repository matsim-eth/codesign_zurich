# Reading record B: bilevel optimisation with expensive black-box followers

Status: done (11 Dec 2026). Study context read (`scoping.tex`, *Target*; `spec.tex`, *Search driver*, *Search
result*). Six works read in full and entered: Bai et al. 2021; Chew et al. 2025 (BILBO); Ekmekcioglu et al.
2024; Dogan and Prestwich 2024; Sessa et al. 2020; Zare et al. 2020 (work 6, checked against the new target
P_ε). Answer, leads and downloads updated. Next (main agent): check the load-bearing claims against the sources.

- Topic: methods for leader–follower (bilevel, Stackelberg) problems when the follower's problem and the
  environment are expensive, noisy black boxes.
- Questions: how each method approximates the follower's best response (exact, ε-best response, regret);
  how many evaluations it needs; how it scales with the number of decision variables.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks
  my own judgement.

## The study's problem, in the terms of this record

- Leader: the municipality, x_M = (γ, ψ, d, Z). Follower: the operator, x_O = (N, start points, vehicle type, f).
  BR(x_M) = argmax Π(x_M, x_O) over X_O(x_M). Target: the Pareto front P over F (k = 4 objectives) of the
  set Q of Stackelberg equilibria that meet G ≤ 0 (`scoping.tex`, *Target*).
- One query = one MATSim run at a joint strategy (x_M, x_O); it returns Π, F and G together, with noise
  (`scoping.tex`, *Target*, last bullets). So both levels share one expensive, noisy black box.
- The search result must give, for each x_M evaluated, the estimated best response "with its uncertainty",
  and the front "with its uncertainty" (`spec.tex`, *Search result*).
- **Target changed on 11 Dec 2026** (`scoping.tex`, *Target*): BR_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) ≥
  max Π(x_M, ·) − ε}; W_ε(x_M) = {x_O ∈ BR_ε(x_M) : ∄ x′_O ∈ BR_ε(x_M), F(x_M, x_O) ≺ F(x_M, x′_O)}, the answers
  worst for the municipality; Q_ε = {(x_M, x_O) : x_O ∈ W_ε(x_M), G(x_M, x′_O) ≤ 0 ∀ x′_O ∈ BR_ε(x_M)};
  P_ε = the Pareto-minimal points of F over Q_ε. Works 1–5 were read against the earlier target; work 6 is
  checked against P_ε.
- Terms used below. BO: Bayesian optimisation. GP: Gaussian process. UCB / LCB: upper / lower confidence
  bound. UL / LL: upper level (leader) / lower level (follower). ε-best response: a follower action whose
  payoff is within ε of the best one.

## Starting facts from existing records (not read again)

Taken as the records state them, with their locations. Records in
a private folder of earlier reading records (not shared).

- **Sinha, Malo and Deb 2018** (review of bilevel optimisation; arXiv:1705.06270v2; read in full in
  `read_design_games_leader_follower.md`, Source 2):
  - optimistic position (the follower picks the optimum best for the leader) and pessimistic position (worst
    for the leader) (§II-A, §II-B); the pessimistic optimum needs stronger assumptions (§II-B, Theorem 2);
  - evolutionary families: nested; single-level reduction; surrogate models of the follower's reaction or
    value function (§IV);
  - nested methods are "computationally very expensive and not viable for large scale bilevel problems";
    the number of follower problems grows exponentially with the leader's variables (§IV-A);
  - single-level evolutionary methods needed about 100,000 function evaluations for problems with 2 to 5
    variables (§IV-B, on Wang et al.);
  - the exact multiobjective method of Eichfelder is demanding and does not scale (§VI-C); large problems
    need the structure of the follower's reaction or value function (§IX-A); strongly NP-hard (§I).
- **Nnene, Joubert and Zuidgeest 2023** (transit design with MATSim and NSGA-II; read in full, same record,
  Source 3): each candidate is scored by 30 parallel MATSim runs of 80 iterations, averaged (§4.2); stop at 50
  generations when the hypervolume stops rising (§5.1.1); about 15 minutes per experiment on up to 240
  cluster nodes (§5, Fig. 9); results depend on the seed (§5.2). The followers (passengers) are simulated,
  not optimised: no follower best response is computed.
- **Gu and Saberi 2021** (simulation-based toll design, four derivative-free methods; arXiv:2011.11892v1;
  read in full in `read_ostrom_gu_saberi.md`):
  - one run per evaluation, one replication, because the simulator has low stochasticity (p. 11);
  - metaheuristics rejected for their many evaluations (p. 3);
  - regressing kriging (a GP surrogate) is best on the 16-variable problem, with 100 runs per search
    (pp. 23–25); ten kriging runs reach different optima, "mainly" from numerical noise (p. 17); it needs
    re-interpolation to search globally (pp. 1, 28);
  - DIRECT suffers from noise it "cannot" tolerate (p. 25); no convergence guarantee for the simulated
    problem (pp. 21, 26–27). The followers (drivers) are simulated, not optimised: no follower best response.
- **Carvalho et al. 2024** (Nash games among Stackelberg players; read in full in
  `read_equilibrium_problems.md`, Source 2): the optimistic assumption "may be quite restrictive" when the
  followers' problem has several solutions (§3.2); a "no equilibrium" result holds only under it (Remark 2).
- **Leads named by those records, not read**: Dandl et al. 2021 and Ma and Chow 2022 (Nnene et al. §2), and
  Natterer et al. 2025 — read by another agent; Eichfelder 2010 (multiobjective bilevel; read in full in
  record C, source 6, on 11 Dec 2026); Rodriguez-Roman and Ritchie 2018 (surrogate-based multi-objective toll
  design; Gu and Saberi, p. 32).

## Works chosen

Chosen on 11 Dec 2026 from web searches (search results are reconnaissance only). Each is open as HTML.

| # | Work | Why it is chosen |
|---|---|---|
| 1 | Bai, Jin, Wang, Xiong 2021, *Sample-efficient learning of Stackelberg equilibria in general-sum games* (NeurIPS 2021; arXiv:2102.11494) | Our query model (choose a joint action, observe both payoffs with noise); says what a best-response rule can reach under noise (ε, optimistic or pessimistic) and how many samples it needs |
| 2 | Chew, Nguyen, Low 2025, *BILBO: BILevel Bayesian Optimization* (ICML 2025; arXiv:2502.02121v2) | BO with both levels black-box, joint (not nested) queries, a regret bound, and a set of near-optimal follower answers |
| 3 | Ekmekcioglu, Aydin, Branke 2024, *Bayesian Optimization of Bilevel Problems* (arXiv:2412.18518v1) | GPs over the joint space of both levels, compared with a nested baseline: the nested-versus-joint question |
| 4 | Dogan and Prestwich 2024, *Multi-Objective BiLevel Optimization by Bayesian Optimization* (Algorithms 17(4), 146) | A leader with several objectives and a Pareto front, with expensive black-box levels: our target's shape |
| 5 | Sessa, Bogunovic, Kamgarpour, Krause 2020, *Learning to play sequential games versus unknown opponents* (NeurIPS 2020; arXiv:2007.05271) | BO for Stackelberg games with an unknown follower, with a traffic-routing example |
| 6 | Zare, Prokopyev, Sauré 2020, *On bilevel optimization with inexact follower* (Decision Analysis 17(1), 74–95) | a leader that hedges against a follower who may not answer optimally: decision (1); added on 11 Dec 2026 from a local PDF |

## Entries

### Work 1. Bai, Jin, Wang, Xiong 2021: learning Stackelberg equilibria from noisy samples

**Bibliographic data.** Bai, Y., Jin, C., Wang, H. and Xiong, C. (2021). *Sample-efficient learning of Stackelberg
equilibria in general-sum games*. Advances in Neural Information Processing Systems 34 (NeurIPS 2021), pp.
25799–25811 (proceedings page metadata, 11 Dec 2026). Read: arXiv:2102.11494v3 [cs.LG], 3 Nov 2021 (v1 23 Feb
2021); licence: arXiv.org perpetual non-exclusive licence. Affiliations: Salesforce Research (Bai, Wang, Xiong);
Princeton University (Jin). I did not compare v3 with the proceedings text; locations are those of v3.

**Evidence basis.** Read in full: arXiv HTML v3 (`https://arxiv.org/html/2102.11494v3`), fetched and converted to
text in memory, 11 Dec 2026: abstract, §1–§6, Appendices A–G (all proofs), references. Figure 1 is an image: only
its caption was seen. In the HTML the lemma "Gap can be Ω(1)" is numbered C.0; the text calls it Lemma C.1.

**Problem.**
- Two players, one leader and one follower, general-sum (§2, *Bandit games*). Leader actions 𝒜 (A of them),
  follower actions ℬ (B of them), finite.
- Query model ("bandit feedback"): the algorithm chooses a pair (a, b) and observes one noisy sample of both rewards
  (r₁(a, b), r₂(a, b)) ∈ [0, 1]; the means μ₁, μ₂ are unknown (§2, *Sample-efficient learning with bandit
  feedback*).
- Best response BR₀(a) = argmax_b μ₂(a, b) (Eq. 1). The leader's value uses pessimistic tie-breaking:
  φ₀(a) = min over b ∈ BR₀(a) of μ₁(a, b) (Eq. 2). Target: a* ∈ argmax φ₀ (Eq. 3). Optimistic tie-breaking is
  treated in Appendix A.
- One objective per player. No constraints.
- Extensions: the leader's action fixes a Markov decision process for the follower (§4, "bandit-RL games");
  rewards linear in a d-dimensional feature map, with 1-sub-Gaussian noise (§5, Eq. 8).

**Method.**
- **The exact target cannot be learned.** For any number of samples n and any algorithm, some game with A = B = 2
  forces an error of at least 1/2 in φ₀ with probability at least 1/3 (Theorem 1, §3.1). The cause is "a
  hardness of determining the best response" exactly from samples (§3.1). Proof: two games that differ only in a
  near-tie of the follower's rewards (Appendix C.1, Table 2).
- **The relaxed target.** ε-best-response set BR_ε(a) = {b : μ₂(a, b) ≥ max μ₂(a, ·) − ε}; pessimistic value
  φ_ε(a) = min over BR_ε(a) of μ₁(a, b); gap_ε = max φ₀ − max φ_ε ≥ 0 (Eq. 5). gap_ε is discontinuous in ε and
  can be Θ(1) for every ε > 0 (§3.2; Appendix C.2).
- **When the gap vanishes.** If, for every a, the follower's best action beats the second best by at least ε₀,
  then gap_ε = 0 for ε < ε₀ (§3.2, *Implications*). gap_ε = 0 in zero-sum games and gap_ε ≤ ε in cooperative
  games (Appendix C.6).
- **Algorithm 1 (§3.2).** Query every pair (a, b) N = C log(AB/δ)/ε² times (C not given); average; build the
  empirical set of 3ε/4-best responses for every a; choose the a whose worst leader value over that set is best;
  return b̂ as the worst follower answer in the set. The proof shows BR_{ε/2}(a) ⊆ estimated set ⊆ BR_ε(a) for
  all a, with probability 1 − δ (Appendix C.3).
- My reading: the method is nested and non-adaptive. It estimates the follower's whole near-optimal set for every
  leader action, then searches the leader's actions. It does not adapt the samples to promising pairs.

**Budget and cost** (samples = queries of one pair).

| Setting | Guarantee | Samples | Location |
|---|---|---|---|
| Bandit game, pessimistic | φ₀(â) ≥ max φ₀ − gap_ε − ε, and b̂ ∈ BR_ε(â) | Õ(AB/ε²) | Theorem 2 |
| Lower bound, any algorithm (A, B ≥ 3) | error g + ε with probability ≥ 1/3, for any gap g | if N ≤ c·AB/ε²; the proof uses N ≤ AB/(864 ε²) | Theorem 3; Appendix C.4 |
| Bandit game, optimistic | same form, with another gap, g̃ap_ε | Õ(AB/ε²) | Theorem A.1 |
| Bandit-RL game (H steps, S states) | same form | Õ(H⁵S²AB/ε² + H⁷S⁴AB/ε), for ε ≤ O(1/H²S²) | Theorem 4 |
| Linear bandit game (dimension d) | same form | Õ(d²/ε²); lower bound Ω(d/ε²) | Theorem 5; Theorem E.1 |

- Õ hides log factors. The guarantees hold with probability at least 1 − δ.
- Computation: Algorithm 1 runs in Õ(AB/ε²) time (Theorem 2). For simultaneous matrix games with a mixed leader
  strategy, the pessimistic version may need time exponential in B (2^B subsets, Appendix B, *Runtime*, footnote
  5); the optimistic version is polynomial, by linear programming (Appendix B.2, *Efficient runtime*).
- No experiments: the paper is theoretical (whole text).

**Noise.** Rewards are bounded in [0, 1] (Hoeffding bounds, Appendix C.3), or 1-sub-Gaussian in the linear case
(Eq. 8). Noise is the reason the exact best response cannot be identified (Theorem 1). Repetition with the
sample mean is the only noise treatment.

**Several objectives.** None: one leader reward, one follower reward.

**Guarantees and limits, as the source states them.**
- The (gap_ε + ε) target is "a sensible learning goal", because every algorithm suffers it on some game (after
  Theorem 3). The result is a "best-effort" positive result (§3.2, *Implications*).
- The optimistic gap g̃ap_ε arises because, with few samples, BR_ε(a) "is indistinguishable from" BR₀(a)
  (Appendix A.1, *Intuitions about new gap*).
- Stackelberg versus Nash: the Stackelberg value is unique; Nash values can be several; Nash-finding algorithms
  "cannot pre-specify which Nash to output" (§3.2, *Irreducibility to Nash-finding algorithms*; Appendix B).
- StackelUCB (Sessa et al. 2020) assumes noise in the action space, not in the reward, so it is "a different
  noisy feedback model" (§1.1).
- Open: the optimal sample complexity for bandit-RL and linear games; which games have a small gap (§6).

**Software.** None named.

**Relevance to our study (my reading).**
- Same query model: one MATSim run at (x_M, x_O) returns noisy samples of the leader's and the follower's payoffs
  together. Different: our actions are continuous and high-dimensional, the leader has four objectives and
  constraints, and our noise is not bounded in [0, 1] (it can be rescaled).
- Decision (1). An exact best response (argmax Π) cannot be identified from noisy runs when two operator
  strategies have near-equal profit but different effects on F (Theorem 1). A defined target is an ε-best-response
  set plus a tie-breaking rule. With the pessimistic rule, the guarantee has a clean form (Theorem 2). The
  optimistic rule has the same sample cost but a gap measured on the near-optimal leader actions (Theorem A.1).
  The spec's "best response, with its uncertainty" maps onto the estimated ε-best-response set of each x_M.
- Decision (4). A table design needs Õ(AB/ε²) runs, and this order is tight (Theorems 2–3). Example (my
  arithmetic): A = B = 10 and ε = 0.1 of the payoff range give AB/ε² = 10,000, about 20,000 run-hours at 2 h per
  run, before the unknown constant C and the log factor. The bounds fix the order of growth, not a budget: with
  the explicit constant 1/864 of the proof (Appendix C.4), the proven lower bound for this example is only about
  12 runs. Structure helps: with a linear model the cost depends on the feature dimension, Õ(d²/ε²), not on A
  and B (Theorem 5).
- It does not say how to search continuous spaces or how to treat several leader objectives.

### Work 2. Chew, Nguyen, Low 2025: BILBO, bilevel Bayesian optimisation

**Bibliographic data.** Chew, R. W. T., Nguyen, Q. P. and Low, B. K. H. (2025). *BILBO: BILevel Bayesian
Optimization*. Proceedings of the 42nd International Conference on Machine Learning (ICML), PMLR 267,
10249–10268 (PMLR page metadata, 11 Dec 2026). Read: arXiv:2502.02121v2 [cs.LG], 28 May 2025 (v1 4 Feb 2025);
licence CC BY 4.0. Affiliations: National University of Singapore (Chew, Low); Amazon, Australia (Nguyen). Code:
`https://github.com/chewwt/bilbo/` (§1). I did not compare v2 with the PMLR text.

**Evidence basis.** Read in full: arXiv HTML v2 (`https://arxiv.org/html/2502.02121v2`), in memory, 11 Dec 2026:
abstract, §1–§7, impact statement, references, Appendices A–E. Figures 1–7 are images: only captions seen. The
regret curves (Fig. 4, 5e–f, 7) were not seen, so the query counts below are only those the text states.

**Problem (§3).**
- max over x ∈ 𝒳 and z ∈ 𝒫(x) of F(x, z), subject to upper-level constraints C(x, z) ≥ 0 (Eq. 3.1–3.2);
  𝒫(x) = argmax_z f(x, z) subject to lower-level constraints (Eq. 3.3). 𝒳 and 𝒵 "are assumed to be finite".
- Every function h (F, f and each constraint) is a black box observed with Gaussian noise N(0, σ_n²) (§3).
  "Decoupled setting": each step queries one chosen function at one point (§3).
- One objective per level. My reading: maximising F jointly over x and z ∈ 𝒫(x) is the optimistic position; the
  paper does not name it.

**Method (§4, Algorithm 1).**
- One GP per function, over the joint space (x, z) (§3, *Gaussian process*). Confidence bounds u, l with
  β_t = 2 log(|ℱ||𝒳||𝒵| t² π²/(6δ)) (Definition 4.1).
- Trusted set of feasible points S⁺_t: u_c ≥ 0 for every constraint (Definition 4.3). If it is empty, the
  algorithm declares the problem infeasible (Algorithm 1, lines 4–5).
- **How the best response is approximated.** Trusted set of optimal lower-level solutions P⁺_t: the points where
  u_f(x, z) ≥ l_f(x, z̄_t(x)), with z̄_t(x) the maximiser of u_f at x (Definition 4.5, Eq. 4.4–4.5). It "allows
  multiple lower-level solutions to correspond to an upper-level variable" (§4.1). Their lower-level regret is
  bounded by confidence widths (Lemma 4.6).
- **ε-best responses.** A variant P^ε_t keeps ε-optimal lower-level solutions; the bound gains + ε (§4.1,
  *ε-optimal lower-level solutions*). Reasons given: real agents act suboptimally, noise, query cost.
- Query point: argmax of u_F over S⁺_t ∩ P⁺_t (Eq. 4.6). Function to query: the one with the largest estimated
  regret, that is, the most uncertain function there (Definition 4.7). If f is chosen, z may be moved to z̄_t(x)
  to explore the follower's problem (Eq. 4.8). No lower-level optimisation is repeated (abstract; §4).

**Guarantees (§4.4).**
- Instantaneous regret r_t ≤ 4 β_t^{1/2} max_h σ_{h,t−1}(x_t, z_t) (Lemma 4.8). The bilevel regret is the maximum
  of the upper-level regret, the lower-level regret and the constraint violations (Eq. 3.4–3.7).
- Cumulative regret R_T ≤ √(4T|ℱ| β_T max_h C_h γ_{h,T}), with C_h = 8/log(1 + σ_h⁻²) and γ the maximum
  information gain (Theorem 4.9); sublinear for squared-exponential and Matérn kernels. Simple regret ≤
  √(4|ℱ| β_T max_h C_h γ_{h,T}/T) (Lemma 4.10).
- γ grows with d = d_𝒳 + d_𝒵: O(log^{d+1} T) for the squared-exponential kernel; O(T^{d/(2ν+d)} log^{2ν/(2ν+d)} T)
  for Matérn with ν > 1/2 (Appendix B.2, carried from Vakili et al. 2021).
- Extension to continuous domains: "minor modifications to β_t and additional assumptions" (§6); not done.

**Budget and cost.**

| Problem | d_𝒳 + d_𝒵 | Grid points per dimension | Result stated in the text | Location |
|---|---|---|---|---|
| Branin-Hoo + Goldstein-Price | 1 + 1 | 100 | converges to the bilevel optimum "within 150 queries" | §5.1; Table 1 |
| SMD2 / SMD6 | 2 + 3 | 25 | SMD6: smallest regret "after around 250 steps" | §5.1; Table 1 |
| SMD12 (3 active constraints per level, 8 functions) | 2 + 3 | 16 | faster than TrustedRand | §5.1; Table 1 |
| Energy market (PyPSA simulator) | 2 + 2 | 15 | best of the three; a plateau of regret | §5.2; Table 1 |
| Chemical process (COCO simulator) | 1 + 3 | 10 | better than TrustedRand | §5.2; Table 1 |

- Setup (§5; Appendix D.2): 3 initial observations per function; noise σ_n = 0.01 on outputs normalised to
  mean 0 and standard deviation 1; uniform grid; 5 repetitions; Matérn 5/2 kernel, hyperparameters by maximum
  likelihood at each step.
- Baselines (§5; Appendix D.1): *Nested* (BO with UCB on the leader; SLSQP, a gradient method with approximated
  gradients, solved to convergence at each leader query); *TrustedRand* (random points from the trusted sets).
  Nested cannot handle constraints and "predicts only one lower-level solution" per leader point, so it fails on
  multiple follower optima (SMD6, §5.1).
- Computation (Appendix E.1): GP O(n³); trusted sets and queries O(|ℱ|c) with c = m^d grid points, so "dimensionality
  d exponentially affects computational complexity". 0.131 s per iteration on the 2-D problem, 26 times slower
  than Nested per iteration (Appendix E.2); BILBO targets expensive evaluations (Appendix E.2).

**Noise.** GP likelihood with Gaussian noise; confidence bounds absorb it (Corollary 4.2). In the energy case, a
discontinuity at the follower's optimum gave a suboptimal follower estimate and "an empirical asymptotic regret",
"compounded by noisy observations" (§5.2).

**Several objectives.** None. Constraints at both levels: yes.

**Limits, as the source states them.** Scalability to high dimensions is "a key direction for future work" (§6).
Modelling F over 𝒳 × 𝒵 is memory inefficient; modelling F(x, z*(x)) directly would need the follower's
optimality uncertainty inside the leader's uncertainty (§6). One query per iteration; no batch version (my check
of the whole text).

**Software.** GPyTorch (§5). Own code (§1). Simulators PyPSA and COCO in the examples (§5.2).

**Relevance to our study (my reading).**
- Closest method in structure: black boxes at both levels, constraints at both levels (our G; X_O(x_M) can be a
  follower constraint), noise, joint queries at (x, z) = (x_M, x_O), no inner optimisation per policy.
- Decision (1): the trusted set P⁺_t (or P^ε_t) is a confidence-based ε-best-response set per policy, which fits
  the spec's "best response, with its uncertainty". But the selection is optimistic, both in the bilevel sense
  and in the UCB sense; a pessimistic variant is not treated (my check).
- Decision (2) and (4): one MATSim run returns Π, F and G together (coupled), while the theory is for decoupled
  queries; TrustedRand already queries all functions at once (§5). Tested up to 5 dimensions on grids; our joint
  space is larger (four municipality knobs, some vectors or zone sets, plus four operator knobs), so the grid of
  m^d points is not usable as is. At 2 h per run, the 150 and 250 queries of §5.1 mean about 300 and 500
  run-hours, run one after the other.
- Decision (3): code exists (GPyTorch based), discrete grids only; one leader objective, so it does not give a
  Pareto front.

### Work 3. Ekmekcioglu, Aydin, Branke 2024: BILBAO, joint GPs with multi-task acquisition

**Bibliographic data.** Ekmekcioglu, O., Aydin, N. and Branke, J. (2024). *Bayesian optimization of bilevel
problems*. arXiv:2412.18518v1 [cs.LG], 24 Dec 2024 (one version); licence CC BY-NC-ND 4.0. Affiliation: Warwick
Business School, University of Warwick (all three). The arXiv record has no journal reference, and a Crossref
query by title and authors found no published version (11 Dec 2026): as far as the records show, it is not
peer-reviewed. BILBO (work 2, §2) calls it "a very recent parallel work".

**Evidence basis.** Read in full: arXiv HTML v1 (`https://arxiv.org/html/2412.18518`), in memory, 11 Dec 2026:
abstract, §1–§5, references, appendix (§6). Figures 1–6 are images: only captions seen; the convergence plots were
not seen, so results below are those the text states.

**Problem (§2.1).** max over x_u, x_l of F(x_u, x_l) with x_l ∈ argmax_z f(x_u, z); only box constraints in this
paper. Both F and f are expensive black boxes, evaluated separately (§1.2; §4). One objective per level. My
reading: the formulation, taken from Sinha et al. 2018, is the optimistic one; ties at the lower level are not
discussed.

**Method (§3, Algorithm 2).**
- Two GPs, each over the joint space (x_u, x_l): GP_U for F and GP_L for f (§3). The joint model allows
  "knowledge transfer between different sub-problems" (abstract).
- **How the best response is approximated.** A response map Φ(x_u) = argmax over x_l of the posterior mean of
  GP_L at x_u, computed with L-BFGS-B and 30 restarts on a discretised set of leader points (§3; §4). It is one
  point per leader decision, with no ε and no set.
- Leader step: Thompson sampling on the "restricted" sample path F(x_u, Φ(x_u)); F is then evaluated at
  (x_u, Φ(x_u)) (Algorithm 2, lines 8–12).
- Follower step: the next follower query (x_u, x_l) maximises REVI, a multi-task knowledge-gradient
  acquisition (Pearce and Branke 2018), averaged over k leader points drawn by Thompson sampling, the likely
  leader choices (Eq. 2–5). A cheaper variant, REVITS, uses Thompson sampling on GP_L restricted to these points
  (§3). Effect: the follower model is refined only where the leader is likely to go (§3; appendix).
- **Nested baseline (§3.1, Algorithm 3, after Wang et al. 2021).** For each leader query, a new GP solves the
  follower's problem from scratch with M evaluations. Total evaluations (I_u + N)(I_l + M + 1), with I_u, I_l the
  initial designs and N leader iterations. It "could get stuck at a sub-optimal solution" when the inner loop does
  not solve the follower's problem to optimality (§3.1).

**Budget and cost** (evaluations of F and f counted alike; §4).

| Test | Leader + follower dimensions | Total evaluations | Split | Result stated in the text |
|---|---|---|---|---|
| Six-Hump Camel / Branin; Dixon-Price / Branin | 1 + 1 | 180 | 10 + 10 initial; 80 of F; 80 of f | optimum found "around iteration 50" (Camel–Branin, REVITS, §4.1); the caption of Figure 2 calls it the 50th evaluation |
| Nested baselines, 2D (BO with EI at both levels) | 1 + 1 | 180 | (3+20)(3+4+1) = 184 and (3+27)(3+2+1) = 180 (my arithmetic) | slower; Benchmark 2 "quite poor" when the inner loop is inaccurate (§4.1) |
| SMD1–SMD4 | 2 + 2 | 240 | 20 + 20 initial; 100 of F; 100 of f | both variants converge faster than the baselines (§4.2) |
| Nested baselines, 4D | 2 + 2 | 240 | (5+10)(5+10+1) = 240 and (5+17)(5+5+1) = 242 (my arithmetic) | stuck at a follower local optimum on SMD4 (§4.2) |

- Ten repetitions; the inner discretisation uses 150 (2D) or 250 (4D) Sobol points; Thompson sampling uses 1024
  or 2048 points; k = 10 leader points (§4, §4.1, §4.2).
- REVI "can become computationally expensive" in higher dimensions; this motivates REVITS, which is cheaper but
  worse over long runs (§3; §4.1).

**Noise.** The GP has a noise term (§2.2). The experiments mention no observation noise (my check of §4).

**Several objectives.** None.

**Guarantees and limits.** No theoretical guarantee is stated (my check of the whole text; BILBO §2 says the
same). The response map is learned only where it matters: the action gap over the whole leader domain "does not
fully converge", and even at the true optimum the decrease is "not fully confirmed" (appendix, Figures 5–6).

**Software.** BoTorch for the GPs and acquisitions; own REVI implementation with discrete knowledge gradient
(§4). No code link (my check); BILBO did not compare with it because "code is not provided" (BILBO §5).

**Relevance to our study (my reading).**
- Evidence on nested versus joint: with the same budget (180 or 240 evaluations), joint GPs over (x_u, x_l)
  beat a nested BO that re-solves the follower's problem per leader point; the nested result depends strongly on
  how the budget is split between levels (§4.1–§4.2). Small problems only (2 and 4 dimensions), noise-free, one
  group's preprint.
- Our runs return F and Π together, so the split "one evaluation of F, one of f" does not apply: every run feeds
  both GPs. This helps the joint approach further (my inference).
- Decision (1): Φ is a point estimate from the posterior mean, with no uncertainty and no tie rule. The spec asks
  for the best response "with its uncertainty"; this method would need a change for that.
- Decision (3): built on BoTorch, a library the study can reuse; the REVI code is not public.

### Work 4. Dogan and Prestwich 2024: multi-objective bilevel optimisation by batch Bayesian optimisation

**Bibliographic data.** Dogan, V. and Prestwich, S. (2024). *Multi-objective bilevel optimization by Bayesian
optimization*. Algorithms 17(4), 146, published 30 Mar 2024, 22 pages. doi:10.3390/a17040146. Licence CC BY 4.0
(article page). Affiliation: Insight Centre for Data Analytics, University College Cork. It extends a workshop
paper of the same authors (§1, reference [32]).

**Evidence basis.** Read in full: the MDPI HTML (`https://www.mdpi.com/1999-4893/17/4/146`), in memory, 11 Dec
2026: abstract, §1–§6, back matter, references, Tables 1–7 (read from the page's table elements). Figures 1–5
are images: only captions seen.

**Problem (§2, Eq. 1).** M_u leader objectives and M_l follower objectives, with constraints at both levels. The
leader's objectives are black boxes (§3). Optimistic position: "we considered the optimistic multi-objective
bilevel problems" (§3.1). In the noisy setting, Gaussian noise ξ ~ N(0, Σ) is added to the leader's objectives
only (§3.2, Eq. 3); the follower's problem has no noise.

**Method (§3, Algorithms 1–2).**
- **Nested.** For each leader candidate x_u, NSGA-II (a genetic algorithm) solves the follower's problem; the
  follower's decision is drawn at random from the follower's Pareto set, with the leader's constraints taken into
  account (§3.1; §4.1.1). The follower's problem is evaluated directly, not modelled.
- **Leader search.** A multi-output GP on (x_u, F(x_u, x_l*)) (§3.1). Batch acquisitions from BoTorch: qEHVI and
  qParEGO without noise (§3.1); qNEHVI, the noisy expected hypervolume improvement, with noise (§3.2, Eq. 5). Each
  iteration proposes q leader points at once (§1; Algorithms 1–2). The front is the non-dominated set of the
  evaluated leader points (Algorithms 1–2, last line).
- Settings: 50 BO iterations; 2(d + 1) Sobol initial points; Matérn kernel; independent GPs fitted by marginal
  likelihood; acquisition with 10 restarts and 512 raw samples; NSGA-II with population 50 and 50 generations
  (noise-free) or 100 and 200 (noisy) (§4.1.1; §4.2.2).

**Budget and cost.**
- Noise-free tests (Table 2): leader evaluations 1,575 to 18,500 and follower evaluations 14,580 to 216,000 per
  run, against 12,028 to 22,229 (leader) and 312,500 to 700,634 (follower) for the evolutionary methods DBMA and
  H-BLEMO. "most computational effort is spent on the lower-level problem" (§4.1.4).
- Noisy tests (Table 7, q = 8): 4,022 to 4,042 leader evaluations, against 6,464 to 36,439 (m-BLEAQ) and 39,818
  to 216,083 (H-BLEMO). The paper counts FE = N_initial + q·N_iter·N_restarts (§4.2.4). My check: the values
  equal 2(d + 1) + 8·50·10, so N_restarts = 10, the acquisition restarts of §4.1.1, not the 2(d + 1) stated in
  §4.2.4. The paper does not explain why acquisition restarts count as evaluations. Without that factor, the
  leader evaluations would be 2(d + 1) + 8·50, that is 422 to 442 for d = 10 to 20 (my arithmetic).
- I could not derive the counts of Table 2 from the stated settings (my check).
- Dimensions: leader 1 or 2 variables in the noise-free tests (Table 1; CEO case, Eq. 6); in the noisy tests,
  1 leader + K follower variables with K = 14 or 19 (Example 1), and K + K with K = 5 or 10 (Examples 2–3)
  (Table 5; §4.2.3; Table 7). Two leader objectives in every test.
- Batch size: "there is no single optimum batch number for all problems" (§5); q = 8 was best on Examples 1–3
  (§4.2.4). Larger batches allow parallel runs and cut execution time (§4.2.4, Kuusamo case).

**Noise.** qNEHVI integrates over the posterior of the noisy observations (§3.2, Eq. 5). Noise covariance in the
tests: diag(0.01, 0.01), diag(0.25, 0.16), diag(0.09, 0.09) (Table 5); diag(0.25, 0.25) with mean (1, 1) in the
Kuusamo case (Table 6).

**Several objectives.** The core of the paper: the leader's Pareto front by hypervolume-based batch acquisitions.
Quality is measured by hypervolume (HV), with a reference point that the authors assume the leader knows (§3.2),
and by IGD, the inverted generational distance to the true front (§4.1.2; §4.2.1).

**Guarantees and limits, as the source states them.**
- No theoretical guarantee (my check of the whole text). Evidence is empirical, on analytic test problems.
- Limits (§5.1): BO's "lack of success" in high-dimensional search spaces; possible weak performance of the
  acquisition optimisation.
- My checks of the claims against the tables:
  - Table 7: m-BLEAQ has a lower (better) IGD than the proposed method in Example 1 (15 variables: 0.0013 against
    0.0044) and in Examples 2–3 with 20 variables (0.0435 against 0.1032; 0.0623 against 0.0924). The text's
    "best IGD" claims for Examples 2–3 (§4.2.4) hold only at 10 variables.
  - §5 claims better HV and IGD "for all theoretical problems"; Table 3 shows H-BLEMO with a better IGD on Problem 1
    at every q, and §4.1.4 says so itself.
  - §5 gives 64 % and 91 % fewer evaluations than DBMA on Problem 2 "for the batch size of 4"; Table 2 gives these
    reductions for q = 2 (q = 4 gives 40 % and 88 %).
  - §4.1.1 says 10 runs per test; §4.1.4 reports standard deviations "of 21 runs".
- The FE improvements stated in §4.2.4 (38 % to 98 %) match Table 7 (my arithmetic).

**Software.** BoTorch (qEHVI, qParEGO, qNEHVI, SobolQMCNormalSampler); PyMOO for NSGA-II (§4.1.1; §4.2.2). No code
link; the data statement says the contributions are in the article.

**Relevance to our study (my reading).**
- Closest target shape: a leader with several objectives, a Pareto front, noisy leader objectives, batch
  proposals. Its Kuusamo case is a regulator who sets a per-unit tax on a profit-maximising firm, with two leader
  objectives (tax revenue, environmental damage) (Table 6): our structure in miniature (1 + 1 variables, analytic).
- Not usable as is for the follower: it solves the follower's problem by NSGA-II with thousands to hundreds of
  thousands of follower evaluations (Table 2; §4.2.2). Each follower evaluation is a MATSim run for us.
- Decision (2): the leader layer (batch qNEHVI over the leader's objectives) is reusable on top of a cheaper
  best-response estimate, for example a surrogate of Π as in works 2–3 (my inference).
- Decision (3): BoTorch provides qNEHVI and batch acquisitions; batches fit Euler, where runs go in parallel.
- Decision (1): the follower's choice among its optima is random, and noise in the follower's problem is not
  treated. Neither fits a noisy profit-maximising operator.

### Work 5. Sessa, Bogunovic, Kamgarpour, Krause 2020: StackelUCB, playing against an unknown follower

**Bibliographic data.** Sessa, P. G., Bogunovic, I., Kamgarpour, M. and Krause, A. (2020). *Learning to play
sequential games versus unknown opponents*. Advances in Neural Information Processing Systems 33 (NeurIPS 2020),
pp. 8971–8981 (proceedings page metadata, 11 Dec 2026). Read: arXiv:2007.05271v1 [cs.LG], 10 Jul 2020 (one
version); licence arXiv.org perpetual non-exclusive licence. All authors at ETH Zürich. A code repository appears
in search results only; the text read gives no link.

**Evidence basis.** Read in full: arXiv HTML v1 (`https://arxiv.org/html/2007.05271`), in memory, 11 Dec 2026:
abstract, §1–§5, broader impact, references, Appendices A–F. Figures 1–3 are images: I saw the captions and the
small table inside Figure 1; the regret curves were not seen.

**Problem (§2).**
- A repeated game. Each round, the learner (leader) draws x_t from a finite set 𝒳 ⊂ ℝ^d; an opponent of type θ_t
  answers y_t = b(x_t, θ_t); the learner observes θ_t and a noisy y_t (σ-sub-Gaussian noise, §3) and gets
  r(x_t, y_t). Types may be chosen by an adaptive adversary (§2).
- The learner knows its own reward r (values in [0, 1], L_r-Lipschitz); the response function b is unknown, with a
  bounded norm in a known kernel space (RKHS) (§2). Goal: low regret against the best fixed action (Eq. 1).
- In the Stackelberg case, b(x, θ) = argmax_y U_θ(x, y), ties broken "in an arbitrary but consistent manner" so
  that b is single-valued (§3.3, after Balcan et al. 2015).

**Method (§3, Algorithm 1).**
- A GP (kernel ridge regression) of the response b, with confidence bounds lcb, ucb (Eq. 2–4).
- **How the best response is approximated.** The follower's response is observed, not computed; it is learned
  as a function of (x, θ). The learner scores each action by an optimistic reward: the best r(x, y) over y in
  [lcb, ucb] (Eq. 6). With many types, multiplicative weights (Hedge) over 𝒳 (Algorithm 1). With one type, simply
  x_t = argmax of the optimistic reward (Eq. 8), "reminiscent of" GP-UCB (§3.2).
- Learning b and plugging it into the known r beat GP-UCB on the composed function r(x, b(x)) (§3.2; §4.2;
  Appendix F.2).

**Guarantees.**
- Many types: R(T) ≤ √(½T log|𝒳|) + √(½T log(1/δ)) + 4L_r β_T √(Tλγ_T), with probability 1 − 2δ (Theorem 1).
- One type: R(T) ≤ 4L_r β_T √(Tλγ_T) (Corollary 2), a factor L_r worse than single-level GP bandits (§3.2).
- Mixed leader strategies over n_l actions: a grid of (L_r(1 + L_b)√(n_l T))^{n_l} points gives sublinear regret
  (Corollary 3); the method is "computationally inefficient" because this number is exponential in n_l (§3.3).
- γ_T ≤ O(log(T)^{d+1}) for the squared-exponential kernel and O(d log T) for the linear kernel (§3).

**Budget and cost.**
- Traffic routing (§4.1; Appendix E): Sioux Falls network, 24 nodes and 76 edges; an operator routes 300 units
  with 41 possible plans; other users' demand on 552 origin–destination pairs, randomly scaled each round; users
  pick the faster of two routes; congestion by the BPR formula; scalar response (mean congestion) with noise
  σ = 5. Mean congestion: 15.97 (all units on the shortest route), 1.03 (none routed), 3.51 (StackelUCB);
  cumulative reward 21,645.4, −813.5 and 25,330.5 (table in Figure 1). The number of rounds is not in the text.
- Wildlife protection (§4.2; Appendix F): 25 cells, 525 candidate strategies, Matérn kernel; the optimal patrol is
  found after about 60 rounds, over 10 runs.
- Practice: β_t = 0.5, because theory-based values "are overly conservative" (§4.1); kernel hyperparameters
  fitted offline on 100 random points (§4.1; Appendix F.2).

**Noise.** Noise on the observed response, in the action space, not on the reward (§3); the confidence bounds
carry it (Lemma 4, Appendix A). Bai et al. call this "a different noisy feedback model" (work 1, §1.1).

**Several objectives.** None; vector-valued responses are allowed (Appendix A.1). In the routing case, two goals
are merged by a fixed weight κ = 10 (§4.1; Appendix E).

**Limits, as the source states them.** Finite leader action sets; exponential grids for mixed strategies (§3.3).
Future work: bounded-rationality models of the opponent (§5).

**Software.** None named; GP regression in closed form (Eq. 2–3).

**Relevance to our study (my reading).**
- Different query model: here the follower is an outside agent whose answer is observed; in our study we choose
  x_O ourselves and must compute the operator's best response. So it does not answer decision (1) directly.
- It does fit the third level: people react through MATSim. Learning the simulator's response (vector-valued,
  Appendix A.1) and computing the known reward from it beat learning the composed reward (§4.2; Appendix F.2).
  For us: model raw run outputs (for example ridership and vehicle-km) and compute Π, T, S, I by the known
  money-flow templates of `scoping.tex` (my inference; not tested in the source).
- Its traffic example is small and analytic (BPR travel times, two routes per pair), not an agent-based
  simulator.

### Work 6. Zare, Prokopyev, Sauré 2020: bilevel optimisation with an inexact follower

**Bibliographic data.** Zare, M. H., Prokopyev, O. A. and Sauré, D. (2020). *On bilevel optimization with
inexact follower*. Decision Analysis 17(1), 74–95 (journal reference from the lead; the PDF has no journal
header). Affiliations: University of Pittsburgh (Zare, Prokopyev); University of Chile (Sauré) (p. 1). The PDF
read is an author manuscript of 36 pages that thanks the Associate Editor and the reviewers (p. 26). Locations
are its page numbers; I did not compare it with the journal version.

**Evidence basis.** Read in full, 11 Dec 2026, from the local PDF
`data/literature/zare2020/zare2020_bilevel_inexact_follower.pdf`: the UTF-8 text layer of all 36 pages (main
text, references, Figures 1–3 on pp. 31–33, proofs on pp. 34–36); pp. 6, 8–10, 12–14 and 31–34 also rendered and
read as images. Bar heights in the figures are read from the images, so they are approximate.

**Problem (§2, pp. 5–8).**
- BMIP (1): min_{y ∈ Y} f(y, x) = g(y)ᵀx + t(y) s.t. x ∈ R(y) = argmax {c(y)ᵀx̂ : x̂ ∈ X(y)}; mixed-integer at both
  levels; one objective per level; Y does not depend on x.
- Several follower optima: a "collaborative" or an "adversarial" follower gives the optimistic or the pessimistic
  formulation (p. 6).
- Assumption A1: BMIP has an optimal solution, because the inducible region "may be a non-compact set" (p. 6,
  after Vicente et al. 1996). Pure binary problems with a non-empty joint set have one (same place).
- Inexact follower (§2.1): the follower uses one algorithm h of a known finite set H; h maps y to a unique
  x^h(y) ∈ X(y) (Definition 1, p. 8). The leader does not know which (Assumption A2, p. 8). h is exact if
  x^h(y) ∈ R(y) ∀ y, otherwise inexact (p. 8).
- Example 1 (p. 7): against a greedy follower the leader's best decision changes; ignoring the greedy rule costs
  the leader M + 1, with M arbitrarily large.

**Method (§2.2–§4).**
- RBP (3): z*_H = min_{y ∈ Y} max_{h ∈ H} f(y, x^h(y)). With H = {h} for the most favourable exact algorithm, or
  H = {h′} for the least favourable one, it is the optimistic or the pessimistic bilevel problem (p. 8).
- Γ-RBP (4)–(5): let Γ ∈ {1, …, |H|}; the leader minimises the Γ-th smallest value of f(y, x^h(y)) over h ∈ H,
  after Bertsimas and Sim (p. 9). Proposition 1: z*_Γ is nondecreasing in Γ; Corollary 1: z*_Γ ≤ z*_{|H|} = z*_H
  (pp. 9–10).
- PBP (6): let p_h be known probabilities; z*_p = min_y Σ_{h ∈ H} p_h f(y, x^h(y)) (p. 10). It contains the
  strong–weak bilevel problem, a convex combination of the optimistic and the pessimistic values (p. 11).
  Proposition 2: z*_p ≤ z*_H. Assumption A3: RBP, Γ-RBP and PBP have optimal solutions (p. 11).
- Leader's loss (§3). Let y^h ∈ argmin_y f(y, x^h(y)) and f*_h = f(y^h, x^h(y^h)). Δ_h(y) = f(y, x^h(y)) − f*_h
  (Definition 2, (7)); Δ_{hh′} = Δ_{h′}(y^h); ex-post loss Δ^A_{hh′} = max{f(y^h, x^{h′}(y^h)) − f*_h, 0}
  (Definition 3, (9)). PBP minimises the expected loss ((8)). A zero ex-post loss does not imply a zero loss
  (Lemma 2, Example 5, pp. 13–14). Propositions 3–4 bound z*_H and z*_p for |H| = 2 (pp. 13–14).
- Bilevel knapsack problem (§4): NP-hard for any follower algorithm that meets Assumption A5 (Proposition 5);
  an exact follower: a cutting-plane algorithm with finite convergence (Algorithm 1, Proposition 6, pp. 16–17);
  a greedy follower with lexicographic ratings: a single-level MIP (Proposition 7, pp. 18–20). With Y non-empty
  and bounded (Assumption A4), these give A1 and A3 for this class (pp. 14, 17, 20).

**Budget and cost (§5, pp. 21–25).** Defender–attacker instances with |I| = 15 facilities and |H| = 3 (exact h1;
greedy h2 with ratings (c_i, w_i); greedy h3 with (c_i/w_i, w_i)); 30 random instances; CPLEX 12.4 on a 3.7 GHz
Intel Xeon PC with 32 GB RAM. No run times are reported (searched).

**Results.**
- Example 2 (p. 10): z*_{Γ=1} = 1, z*_{Γ=2} = 5, z*_{Γ=3} = z*_H = 15.5. My check: the values of Examples 2–5
  (Table 1, the matrices Δ and Δ^A, z*_p = 13.7) are correct.
- Figure 2a (30 instances): planning for the wrong algorithm gives mean loss ratios Δ_h(y)/f*_h of about 0.12 to
  0.25; RBP (Γ = 3) gives about 0.07 to 0.12 (read from the bars). The text: the Γ = 3 loss ratio is "among the
  smallest" for every attacker method (p. 24).
- Figure 3 (§5.2.3): PBP has the smallest expected loss when the probabilities are known.

**Noise.** None: deterministic problems; the uncertainty is the follower's algorithm (searched "noise",
"stochastic").

**Several objectives.** None: one objective per level.

**Guarantees and limits, as the source states them.**
- Existence is assumed (A1, A3) and shown only for the bilevel knapsack class (pp. 6, 11, 17, 20).
- The literature on "inexact" followers is "scant" (p. 4).
- Future work: other single-level reformulations; repeated play, in which the leader learns the follower's
  method from his answers (§6, p. 26).
- Defect (my check): Corollary 2 (p. 13, stated without proof) is false as printed. Its hypothesis
  Δ^A_{hh′} ≥ 0, Δ^A_{h′h} ≥ 0 always holds (Definition 3). In Example 2 with H = {h1, h3}, z*_H = 15 (attained at
  y = (0, 0, 0, 10); f*_{h3} = 15 is a lower bound), while f*_{h1} + Δ_{h3h1} = 1 + 10 = 11. A correct form, from
  the proof of Proposition 3: f(y^h, x^{h′}(y^h)) ≥ f*_h ⟹ z*_H ≤ f*_{h′} + Δ_{hh′}.

**Software.** CPLEX 12.4 (§5.1). No code.

**Relevance to our study (my reading).**
- Decision (1): a non-optimal follower is modelled by a known set of response rules; the leader hedges by the
  worst case (RBP), the Γ-th smallest value (Γ-RBP) or the expected value (PBP).
- Every operator rule h with Π(x_M, x^h(x_M)) ≥ max Π(x_M, ·) − ε ∀ x_M answers inside BR_ε(x_M). So, for k = 1,
  min_{x_M} max_{x_O ∈ BR_ε(x_M)} F is an upper bound on z*_H for any set H of such rules. A rule whose profit
  gap exceeds ε is not covered; a greedy rule can be arbitrarily far from optimal (footnote 2, p. 7).
- Example 1 for us: a policy tuned to an exact profit maximiser can be arbitrarily bad against a rule-based
  operator. A small catalogue of plausible operator rules (fleet sizing, fares) could be added as H beside BR_ε.
- The losses Δ_h(y) give a way to report, per policy, the cost of a wrong operator model. Lemma 2: a result
  better than predicted does not show that the policy was right.

**Check of our target (`scoping.tex`, *Target*, 11 Dec 2026).**
- (a) Worst answers. Source: RBP takes the worst answer over H and contains the pessimistic bilevel problem
  (p. 8); one leader objective only. My reading: support for the pessimistic rule with k = 1; Γ-RBP and PBP are
  less conservative refinements, scalar only. Nothing on worst answers in the vector sense.
- BR_ε. Source: no ε-optimal answer set; inexactness is a set of algorithms (searched "ε"; "approximation"
  occurs only for algorithms, for example pp. 2 and 7). My reading: BR_ε is the set-based counterpart, and the
  more conservative choice for ε-accurate rules.
- (b) Constraints. Source: Y does not depend on the follower's answer ((1), (11b), (18)); coupled constraints are
  not treated; Mersha and Dempe 2006 is cited for existence only (p. 6). My reading: "G at every ε-best
  response" is RBP applied to the constraints; consistent with the paper's logic, not covered by it.
- (c) Existence. Source: assumed (A1, A3), because the inducible region may be non-compact (p. 6); shown for the
  knapsack class with Y non-empty and bounded (Proposition 6; p. 20). My reading: the same gap as for P_ε
  (record C, source 6, check (c)); finite catalogues and grids close it.

## Answer for the main agent

1. **An exact best response cannot be learned from noisy runs.** For any sample size and any algorithm, some game
   with two actions per player forces a leader-value error of at least 1/2 with probability at least 1/3; the cause
   is a near-tie in the follower's payoff (Bai et al. 2021, Theorem 1, §3.1). Decision (1): define the best
   response as an ε-best-response set plus a tie rule, not as argmax Π. `scoping.tex` did so on 11 Dec 2026:
   BR_ε with the pessimistic rule.
2. **The ε-rule has a known price.** With pessimistic ties, Õ(AB/ε²) samples give a leader value within gap_ε + ε
   of the exact one, and this order is tight (Theorems 2–3); optimistic ties cost the same with another gap
   (Theorem A.1). gap_ε can be Θ(1) for every ε (Appendix C.2) and is 0 when the follower's best action is
   separated by more than ε (§3.2). With linear features: Õ(d²/ε²) (Theorem 5). The estimated set B̂ satisfies
   BR_{ε/2}(a) ⊆ B̂(a) ⊆ BR_ε(a) with probability 1 − δ (Appendix C.3); my reading: for k = 1 the computed worst
   value then lies between the pessimistic values for ε/2 and ε. A missed member of BR_ε makes a policy look
   better than it is.
3. **Joint surrogates beat nested ones in the tests read.** BILBO models every function over (x, z), keeps a
   confidence set of near-optimal follower answers (also an ε-version), and has a sublinear regret bound (§4.1;
   Theorem 4.9); the nested baseline fails with several follower optima (§5.1). Ekmekcioglu et al. find the same
   with 180 and 240 evaluations, and show that the nested result depends on the budget split (§4.1–§4.2;
   preprint, noise-free tests).
4. **The tested scale is small.** BILBO: at most 5 dimensions, on grids whose cost grows as m^d (Table 1;
   Appendix E.1). Ekmekcioglu et al.: 4 dimensions (§4.2). Dogan and Prestwich: at most 10 leader variables
   (Table 5), and they name BO's weakness in high dimensions (§5.1). Decision (2): reduce the knobs to few
   parameters before a search (my inference).
5. **Budgets reported.** BILBO: optimum within 150 queries in 2-D; smallest regret after about 250 in 5-D
   (§5.1). Ekmekcioglu et al.: 180 and 240 evaluations (§4.1–§4.2). Dogan and Prestwich: 50 iterations with
   batches of up to 8 (§4.2.2; §4.2.4). At 2 h per run, 150 to 250 runs are 300 to 500 run-hours in sequence (my
   arithmetic). Decision (4).
6. **A Pareto front over the leader's objectives** is treated only by Dogan and Prestwich: batch BO with qNEHVI
   in BoTorch (§3.2; §4.2.2). But their follower is solved by NSGA-II with 14,580 to 216,000 follower evaluations
   per search (Table 2), impossible with MATSim. Their leader layer could run on top of a surrogate best response
   (my inference).
7. **Coupled noisy queries are not what the theory covers.** BILBO's analysis queries one function per step
   (§3), and its tests use noise of 0.01 standard deviations on normalised outputs (§5). One MATSim run returns
   Π, F and G together, and its seed noise is not yet measured. Decision (4): measure the seed noise in the
   pilots before fixing ε and the budget (my inference).
8. **Model the simulator's outputs, not the composed reward.** Learning the response and computing the known
   reward from it beat learning the composed reward (Sessa et al. 2020, §4.2; Appendix F.2). For us: model raw
   run outputs and compute Π, T, S, I by the money-flow templates of `scoping.tex` (my inference).
9. **Libraries.** BoTorch (qEHVI, qParEGO, qNEHVI, batches; Dogan and Prestwich §4.1.1; Ekmekcioglu et al. §4);
   GPyTorch with BILBO's own code, discrete grids only (BILBO §1, §5); PyMOO for NSGA-II (Dogan and Prestwich
   §4.1.1). None of the six works offers a library for a multi-objective leader with a noisy black-box follower
   (my check). Decision (3).
10. **Not solved in the works read.** None combines several leader objectives, a follower whose best response
    must be computed through the same expensive noisy simulator, and constraints. Closest parts: BILBO (one
    leader objective; joint, noisy, constrained) and Dogan and Prestwich (several leader objectives; cheap
    follower). Dandl et al. 2021 (BO with an agent-based model, Munich) is read by another agent.
11. **An operator that does not maximise profit.** Zare et al. 2020 model a non-optimal follower by a known set H
    of response rules; the leader hedges by the worst case (RBP), the Γ-th smallest value (Γ-RBP) or the expected
    value under known probabilities (PBP) ((3)–(6), §2.2). RBP contains the pessimistic bilevel problem (p. 8).
    Ignoring a heuristic follower can cost the leader an arbitrarily large amount (Example 1, p. 7). One leader
    objective, deterministic, exact MIPs; existence is assumed (A1, A3). My reading: for k = 1, our W_ε is RBP
    over BR_ε(x_M), and its value is an upper bound on z*_H for every set H of ε-accurate operator rules; rules
    with a larger profit gap are not covered. Decision (1): a small catalogue of plausible operator rules could
    be added as H beside BR_ε, with the loss Δ_h (Definition 2) reported per policy (my inference). Defect: its
    Corollary 2 is false as printed (work 6, my check).

## Leads not read

Seen in search results or in the reference lists of the works read; titles and records only.

| Lead | Where seen | Why it may matter | Access |
|---|---|---|---|
| Kanayama, Ito, Tamura, Karasuyama 2025, *Information-theoretic Bayesian optimization for bilevel optimization problems*, arXiv:2509.21725 | web search, 11 Dec 2026; authors from the arXiv record | expensive black boxes at both levels; one criterion for both levels (arXiv abstract) | arXiv HTML exists (HTTP 200) |
| Audet, Dijon, Diouane 2026, *Benchmarking bilevel derivative-free optimization algorithms*, arXiv:2605.30531; GERAD G-2026-26 | web search; authors from the arXiv record | how to count the effort of both levels, and a "refereeing procedure" that discards non-admissible points (arXiv abstract) | arXiv HTML exists (HTTP 200) |
| Fu, He, Tian, Tao 2024, *Convergence of Bayesian bilevel optimization*, ICLR 2024 | BILBO §2; Ekmekcioglu et al. §1.1 | guarantees for nested BO, but with gradients at the lower level | OpenReview PDF; HTTP 403 to a header request |
| Beck, Ljubić, Schmidt 2023, *A survey on bilevel optimization under uncertainty*, EJOR 311(2), 401–426 | Ekmekcioglu et al., references | uncertainty and near-optimal followers: decision (1) | ScienceDirect; not tried |
| Alves, Antunes, Costa 2021, *New concepts and an algorithm for multiobjective bilevel programming: optimistic, pessimistic and moderate solutions*, Operational Research 21 | Dogan and Prestwich, ref. [38] | tie rules when objectives are several: decision (1) | not tried |
| Mejía-De-Dios et al. 2023, *Multiobjective bilevel optimization: a survey*, IEEE TSMC Systems 53, 5478–5490 | Dogan and Prestwich, ref. [29] | survey of multi-objective bilevel methods | not tried |
| Kim, Pan, Hauser 2021, *MO-BBO*, ICRA 2021 | Dogan and Prestwich §1, ref. [30] | multi-objective bilevel BO in co-design | not tried |
| Wang, Singh, Ray 2021 (CEC 2021); Islam, Singh, Ray 2018 (CEC 2018); Kieffer et al. 2017 (GECCO companion); Dogan and Prestwich 2023 (LOD 2023) | BILBO §2; Ekmekcioglu et al. §1.1 | the nested and conditional BO methods that works 2–3 compare against | not tried |
| Marchesi, Trovò, Gatti 2020, PAC maximin strategies in simulation-based games with infinite strategy spaces, AAMAS 2020 | Bai et al. §1.1 | sample complexity for simulation-based games with continuous strategies | not tried |
| Sinha, Malo, Frantsev, Deb 2013, regulator–mining-company Stackelberg game, CEC 2013; arXiv:1307.6250 | Dogan and Prestwich, ref. [46]; web search | the Kuusamo case: a regulator taxing a firm, two leader objectives | not tried |
| Daulton, Balandat, Bakshy 2021, parallel BO of multiple noisy objectives (qNEHVI), NeurIPS 2021 | Dogan and Prestwich, ref. [39] | the acquisition for a noisy Pareto front in BoTorch: decision (3) | not tried |
| Rodriguez-Roman and Ritchie 2018 | existing records (see *Starting facts*) | surrogate multi-objective toll design | see the existing records |
| Mersha and Dempe 2006, *Linear bilevel programming with upper level constraints depending on the lower level solution*, Applied Mathematics and Computation 180(1), 247–254 | Zare et al., p. 6 and references | leader constraints that depend on the follower's answer, as our G: the target's constraint rule | not tried |
| Cao and Leung 2002, *A partial cooperation model for non-unique linear two-level decision problems*, EJOR 140(1), 134–141 | Zare et al., pp. 4, 11 | between the optimistic and the pessimistic rule: decision (1) | not tried |
| Borrero, Prokopyev, Sauré 2019, *Sequential interdiction with incomplete information and learning*, Operations Research (to appear in the source) | Zare et al., §6 | a leader who learns the follower's behaviour over repeated play | not tried |

## Needs a download

- Works 1–5 were read as HTML. Work 6 (Zare et al. 2020) was read from the local PDF in `data/literature/`.
- No lead above is needed for the four decisions now. If decision (1) needs more theory of near-optimal
  followers, Beck et al. 2023 is the first to obtain; it was not tried, so its size is not known.
- Eichfelder 2010 (named under *Starting facts*) is read in record C, source 6.
