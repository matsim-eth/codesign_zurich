# Reading record C: multi-objective bilevel problems

Status: done (11 Dec 2026). Seven works read in full and entered; sources 6–7 (Eichfelder 2010, 2019) checked
against the new target P_ε; answer, leads and downloads updated. Next (main agent): check the load-bearing
claims, above all the two counterexamples on existence (source 6 and source 7, check (c)).

## Question

- How is the Pareto front of Stackelberg equilibria defined when the leader has several objectives and the
  follower has one (profit)?
- What do the optimistic and the pessimistic rules mean there? When does such a front exist?
- Which algorithms compute it, in particular with expensive or noisy evaluations (surrogate-assisted,
  evolutionary, set-based)?

## Our problem, in the notation of `scoping.tex` (section *Target*)

- BR(x_M) = argmax_{x_O ∈ X_O(x_M)} Π(x_M, x_O); Q = {(x_M, x_O) : x_O ∈ BR(x_M), G ≤ 0}; P = the
  Pareto-minimal elements of Q for F = (F_cong, F_em, F_wel, F_PT), k = 4.
- Leader: k = 4 objectives. Follower: one objective, Π. BR(x_M) may hold several x_O.
- My reading: P minimises F jointly over (x_M, x_O) ∈ Q, so for each x_M it keeps the best x_O ∈ BR(x_M)
  for the leader. In the terms below, P is the *optimistic* front.
- **Target changed on 11 Dec 2026** (`scoping.tex`, *Target*): BR_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) ≥
  max Π(x_M, ·) − ε}; W_ε(x_M) = {x_O ∈ BR_ε(x_M) : ∄ x′_O ∈ BR_ε(x_M), F(x_M, x_O) ≺ F(x_M, x′_O)};
  Q_ε = {(x_M, x_O) : x_O ∈ W_ε(x_M), G(x_M, x′_O) ≤ 0 ∀ x′_O ∈ BR_ε(x_M)}; P_ε = the Pareto-minimal points of
  F over Q_ε. Sources 1–5 were checked against the optimistic P above; sources 6–7 against P_ε.

## Works chosen

| # | Work | Why (one line) | Access |
|---|---|---|---|
| 1 | Antoniou, Sinha, Papa 2025, EMO 2025 | exactly our case: k ≥ 2 leader objectives, one follower objective with several optima; defines optimistic and pessimistic fronts | Springer HTML, ETH licence |
| 2 | Sinha, Malo, Frantsev, Deb 2013, arXiv:1307.6250 | our structure: a regulator with two objectives sets taxes; a firm maximises profit | ar5iv HTML |
| 3 | Dogan, Prestwich 2024, Algorithms 17(4) 146 | Bayesian optimisation of the leader's front, with noisy leader objectives | MDPI open access HTML |
| 4 | Pujara, Sinha, arXiv:2511.03448 (v1 2025, v2 2026) | recent review with a section on multiobjective bilevel problems and on Eichfelder's method | arXiv HTML, CC BY 4.0 |
| 5 | Alves, Antunes, Costa 2021, Operational Research 21(4) | first definitions of optimistic and pessimistic Pareto fronts with several leader objectives | Springer HTML, ETH licence |
| 6 | Eichfelder 2010, Mathematical Programming 123 | theory of the optimistic problem with several objectives at both levels; named by source 4 (§5) and by record B | local PDF (Springer, ETH licence) |
| 7 | Eichfelder 2019, Optimization Online preprint 7331 | survey of optimality notions and methods, by the same author | local PDF (open) |

- **Access note.** Sources 1 and 5 are not open access. Their publisher HTML was readable from the ETH
  network under the ETH licence, in memory, with nothing saved. The brief lists "open-access publisher
  pages"; this is a departure, flagged for the main agent.
- **Disk note.** One tool output that exceeded the display limit (about 34,000 characters of source 3,
  CC BY 4.0) was saved automatically by the tool harness to
  a temporary output file of the agent tool (not kept).
  Not deleted, as the brief forbids deletions.

## Entries

"My reading" marks an inference of mine that the source does not state. Quotes are under 15 words.

### Source 1. Antoniou, Sinha, Papa 2025: optimistic and pessimistic Pareto fronts via δ-perturbation

**Bibliographic data.** Antoniou, M., Sinha, A. and Papa, G. (2025). *A study on optimistic and
pessimistic Pareto-fronts in multiobjective bilevel optimization via δ-perturbation*. In: Singh, H. et al.
(eds), Evolutionary Multi-Criterion Optimization (EMO 2025), LNCS 15512, Springer, Singapore, pp. 103–117.
doi:10.1007/978-981-96-3506-1_8. First online 28 Feb 2025. Exclusive licence to Springer Nature (not open
access). Affiliations: Jožef Stefan Institute, Ljubljana (Antoniou, Papa); IIM Ahmedabad (Sinha).

**Evidence basis.** Read in full, 11 Dec 2026, from the Springer HTML under the ETH licence
(`https://link.springer.com/chapter/10.1007/978-981-96-3506-1_8`): abstract, §1–§5, footnote 1, Table 1
(own page `.../tables/1`), references, acknowledgements. Figures 1–3 are images: only captions and the text
that describes them were seen.

**Problem (§2.1, Eq. 1–3).**
- Leader (upper level, UL): x; objectives F = (F_1, …, F_M), "min"; constraints G(x, y) ≤ 0.
- Follower (lower level, LL): y; one objective f(x, y); constraints g(x, y) ≤ 0.
- Ψ(x) = argmin_y {f(x, y) : g(x, y) ≤ 0} may hold several y. Without a position (optimistic or
  pessimistic) the formulation is "ill-posed" (§2.1, last paragraph).
- If Ψ(x) is a singleton, the optimistic and the pessimistic positions coincide (§1, paragraph 4).

**Definitions (§2.2).**
- Optimistic: Ψ^O(x) = argmin_y {F(x, y) : y ∈ Ψ(x)} (vector minimisation). The optimistic front P^O is the
  Pareto front of min_{x,y} F(x, y) s.t. y ∈ Ψ^O(x), G(x, y) ≤ 0.
- Pessimistic: Ψ^P(x) = argmax_y {F(x, y) : y ∈ Ψ(x)} (vector maximisation). The pessimistic front P^P is
  the Pareto front of min_{x,y} F(x, y) s.t. y ∈ Ψ^P(x), G(x, y) ≤ 0.
- In test problem 1, every pessimistic solution is dominated by P^O (§4.2, on Fig. 2a). In general the two
  fronts can share points (source 5, Remark 3).
- P^P "can be regarded as an upper bound" for minimisation (§2.2). For a leader decision taken from P^P, the
  realised point lies between the fronts in the Fig. 1 example; for another decision x^1 no optimistic
  Pareto point corresponds to it (§2.2, last paragraph).
- §1 (paragraph 5) adds that a point of P^P is robust: the realised solution "can never be in the region
  dominated by the frontier". No proof is given. My check: with M ≥ 2, Ψ^P(x) can hold several
  incomparable worst responses; another point of P^P may dominate one of them. The claim then fails unless
  all of F(x, Ψ^P(x)) lies on P^P.
- No existence result: the only theorem is Theorem 1 (searched in the full text).

**Method (§3).**
- δ-perturbation, single objective (Eq. 4–6, from their 2024 paper): replace f by f ± δF with δ > 0 small;
  "+" gives an approximate optimistic solution, "−" an approximate pessimistic one. The LL optimum becomes
  (approximately) unique.
- Theorem 1 (Eq. 7–9): solve min_{x,w,y} F(x, y) s.t. G ≤ 0, y ∈ argmin_y {f ± δ V(w, F(x, y)) : g ≤ 0},
  where V is a scalarisation (weighted sum, weighted Chebyshev, conic, Benson) and the weight vector w is an
  extra UL variable. The proof scalarises the UL for fixed w and applies Eq. 4–6 for every w.
- Solver: m-BLEAQ (Sinha, Malo, Deb, EMO 2015), an evolutionary algorithm for M UL objectives and one LL
  objective. It approximates the LL reaction-set mapping and the LL value-function mapping by local quadratic
  approximations, as BLEAQ-II does (§1, §4.1). It was applied before to transportation policy (Sinha, Malo,
  Deb, CEC 2015) and agricultural policy (§4.1).

**Budget and cost (§4.1).** Population 500 and "generation size" 500 (my reading: 500 generations);
other m-BLEAQ parameters at default; δ = 0.01; weighted sum with w ∈ [0, 1]; 20 independent runs per
problem on a laptop processor (Intel i5-8365U, 16 GB) in MATLAB R2023b. No run time and no count of function
evaluations are reported (searched). My arithmetic: about 500 × 500 = 250,000 UL evaluations per run, if
each individual is evaluated once per generation, plus the LL solves.

**Results (§4.2–§4.3, Table 1).** Two analytic test problems: one with 1 UL and 2 LL variables; one built
from SMD1 and SMD6. Median over 20 runs of the inverted generational distance (IGD) to the true fronts:
- Test problem 1: IGD_O 2.218e-3, IGD_O+ 2.699e-3, IGD_P 2.652e-3, IGD_P+ 2.653e-3.
- Test problem 2: 6.097e-2, 6.30e-2, 5.930e-2, 6.091e-2.
- Hypervolume is not used: an inaccurate LL solution can give an artificially better UL point (§4.3).
- The two fronts "deviate significantly" in both problems (§4.3).

**Noise.** None: deterministic analytic problems.

**Guarantees and limits, as the source states them.**
- A "proof-of-concept study" on two test problems (abstract; §4).
- The weighted sum worked because these fronts are convex; non-convex fronts need another scalarisation
  (§4.3, last paragraph).
- Error bounds for the multiobjective δ-perturbation are future work (§5).
- Both fronts together do not "completely solve the decision making challenges" (§4.3).
- Most multiobjective methods take the optimistic position, because its front is easier to find (§1).
- The authors know no earlier study that approximates both fronts for this class (§1, paragraph 6).
- Defect (my check, not load-bearing): test problem 2 bounds x_1, x_2, x_3, but x_3 appears nowhere, and
  y_3 appears in F but not in the LL problem (§4.2).

**Software.** m-BLEAQ in MATLAB R2023b (§4.1). The paper does not say where the code is (searched).

**Relevance to our study (my reading).**
- Same class as ours: k = 4 leader objectives, one follower objective Π, possibly several maximisers.
- Our P equals their P^O when G does not depend on x_O. When G depends on x_O, they differ: P^O first keeps
  the leader-best x_O ∈ BR(x_M), then applies G; our Q applies G to every x_O ∈ BR(x_M).
- The δ-perturbation needs no extra run here: Π and F come from the same MATSim run. The operator's
  search would maximise Π − δ V(w, F) (optimistic) or Π + δ V(w, F) (pessimistic).
- With simulation noise, exact ties in Π are not the issue; near-ties within the noise are. The paper treats
  exact multiple optima only; an ε-best-response set is not covered.
- The budget (of the order of 10^5 evaluations) is far beyond ours (one evaluation = one MATSim run).

### Source 2. Sinha, Malo, Frantsev, Deb 2013: a regulator with two objectives and a profit-maximising firm

**Bibliographic data.** Sinha, A., Malo, P., Frantsev, A. and Deb, K. (2013). *Multi-objective Stackelberg
game between a regulating authority and a mining company: a case study in environmental economics*. Proc.
IEEE Congress on Evolutionary Computation (CEC 2013), doi:10.1109/CEC.2013.6557607 (DOI from the arXiv
record). Preprint arXiv:1307.6250v1 [cs.GT], 23 Jul 2013, one version. Affiliation: Aalto University School
of Business. Older than ten years; kept because it is the closest published match to our structure.

**Evidence basis.** Read in full, 11 Dec 2026, from `https://ar5iv.labs.arxiv.org/html/1307.6250` (ar5iv
rendering of v1): abstract, §I–§VIII, Table I, references. Figures 1–9 are images: captions only. The IEEE
version was not read; locations are those of the arXiv version.

**Problem.**
- General form (§II, Eq. 1): max_{(x_u, x_l)} (F_1, F_2) s.t. x_l ∈ argmax_{x_l} {f(x) : g ≥ 0, h = 0},
  G ≥ 0, H = 0, bounds. The LL solution is written x_l*(x_u), "a function of" x_u (§II).
- Basic model (§IV-A, Eq. 2–7): the government (leader) chooses a unit tax τ ≥ 0 and maximises (R, −D),
  with revenue R = τq and damage D = kq. The mine (follower) chooses the quantity q ≥ 0 and maximises its
  profit π(q) = (α − βq)q − (δq² + γq + φ) − τq, with π ≥ 0. Values: α = 100, β = δ = γ = 1, φ = 0.
- Extended model (§IV-B, Eq. 17–21, Table I): T = 5 periods; the leader chooses τ = (τ_1, …, τ_5); the
  follower chooses q = (q_1, …, q_5) and a technology a ∈ {1, 2, 3, 4}, each with its own pollution
  coefficient k(a) and costs. Leader: max (Σ_t τ_t q_t, −Σ_t k(a) q_t). Follower: max Σ_t π_t(q_t, a), with a
  quadratic extraction-rate cost and a piecewise linear extraction cost over 5 strata.
- The extensions add many variables, discreteness (the technology) and non-differentiability (the
  piecewise cost); analytical and classical methods are then "very difficult" to use (§IV-B, opening).

**Definitions.**
- Solution concept: the Pareto-optimal frontier of the leader, over the follower's optimal responses
  (§IV, opening paragraph). The government then chooses one trade-off (a multi-criteria decision, §IV).
- No optimistic or pessimistic position is discussed; the words do not occur (searched). The follower's
  optimum is treated as unique (x_l*(x_u), §II). My check: in the basic model π is strictly concave in q,
  so the best response is unique, q(τ) = (α − γ − τ)/(2(β + δ)) (Eq. 9).
- No existence result.

**Method.**
- Basic model (Eq. 8–16): closed-form best response (Eq. 9); weighted sum of the leader's objectives,
  F = wτq − (1 − w)kq (Eq. 10); then τ*(w) = (α − γ − k)/2 + k/(2w) (Eq. 14) and q*(w) (Eq. 16). The front
  is generated with 0.01 ≤ w ≤ 1, because w < 0.01 gives q < 0 (after Eq. 16).
  My check: Eq. 11–16 are correct; d²F/dτ² = −w/(β + δ) < 0. Along the front, R is concave in D, so the
  weighted sum recovers the whole front here.
- Extended model (§V): H-BLEMO (Deb and Sinha 2010, Evolutionary Computation 18(3)), a nested evolutionary
  algorithm. Each UL member has an LL subpopulation; the LL runs a few generations of evolution, then a local
  search. An archive keeps solutions that are optimal at the LL and non-dominated at the UL.

**Budget and cost.** Not reported: no population sizes, numbers of generations, function evaluations,
repeated runs or run times (searched).

**Results (§VI).**
- Basic model: H-BLEMO converges to the analytical front (Fig. 5, as stated).
- Extended model: an approximate front; its parts come from different technologies (Fig. 6). Each
  technology's front, computed alone, has discontinuities caused by the piecewise linear cost; the combined
  front takes parts of several technology fronts (Fig. 7, §VI).
- The figures show 5-year tax and production plans for a preferred region (Fig. 8–9).
- Defect (my check, not load-bearing): the captions of Fig. 8 and 9 repeat those of Fig. 6 and 7, while
  the text says they show production levels and taxes (§VI).

**Noise.** None: a deterministic analytical model.

**Guarantees and limits, as the source states them.**
- The leader has "complete knowledge" of the follower (§VII; also §III).
- Authorities usually settle for "a satisfying solution" in such problems (§I).
- H-BLEMO is called "computationally fast"; no measurement supports this in the paper (§V; my check).
- Future work: a third player, such as tourism companies or the local community (§VII).

**Software.** H-BLEMO; no code, language or library is named (searched).

**Relevance to our study (my reading).**
- Same structure: the leader taxes the firm and trades revenue against environmental damage; the firm
  maximises profit and also picks a discrete technology, as our operator picks a vehicle type.
- A discrete follower choice can split the front: one front per technology, and the joint front takes
  parts of several (Fig. 6–7). Our front may also be disconnected (vehicle type; integer fleet size).
- The follower is closed form and the leader is deterministic; no budget is reported. The paper shows the
  structure of the answer, not a method for an expensive, noisy follower.

### Source 3. Dogan, Prestwich 2024: batch Bayesian optimisation of the leader's front, with noisy objectives

**Bibliographic data.** Dogan, V. and Prestwich, S. (2024). *Multi-objective bilevel optimization by
Bayesian optimization*. Algorithms 17(4), 146. doi:10.3390/a17040146. Published 30 Mar 2024. Open access,
CC BY 4.0. Affiliation: Insight Centre for Data Analytics, University College Cork. It extends the
authors' workshop paper on noisy objectives (its reference [32]; not read).

**Evidence basis.** Read in full, 11 Dec 2026, from `https://www.mdpi.com/1999-4893/17/4/146` (MDPI HTML):
abstract, §1–§6 (with §5.1 *Limitations* and *Future Work*), Algorithms 1–2, Tables 1–7, back matter,
references. Figures 1–5 are images: captions only. The formulas were read as MathML tokens.

**Problem (§2, Eq. 1).** General form: M_u leader objectives and M_l follower objectives, with constraints
at both levels. The test problems have two follower objectives; the gold-mining case (Table 6) has one, the
basic model of source 2.

**Definitions.**
- Leader's Pareto set P* = {f(x) : ∄ x′ ∈ X, f(x′) ≻ f(x)} (§2). Defect (my check, not load-bearing): the
  printed dominance uses ≻ in every component and again in one; the first should be ⪰.
- Position on follower ties (§3.1): the authors "considered the optimistic" problem, but they pick the
  follower's decision "randomly" from the follower's Pareto front, restricted to leader-feasible points
  (§3.1; uniform choice, §4.1.1; §4.2.2). My reading: a random choice is neither the optimistic nor the
  pessimistic rule.
- No existence result.

**Method (§3, Algorithms 1–2).**
- The leader's problem is a black box. Each leader objective gets a Gaussian process (GP) trained on
  (x_u, F_i(x_u, x_l*)), where x_l* is the follower response found for x_u (§3.1). So the surrogate models
  x_u ↦ F(x_u, x_l*(x_u)).
- Noise-free: batch acquisition qEHVI (q-expected hypervolume improvement) and qParEGO (§3.1).
- Noisy: F_i = f(x_u, x_l) + ξ_i, ξ_i ~ N(0, Σ_i), on the leader's objectives only (Eq. 3); acquisition
  qNEHVI, which integrates the hypervolume improvement over the posterior of the observed front (Eq. 4–5).
- Follower: NSGA-II (non-dominated sorting genetic algorithm) on every proposed leader point.
- Settings: 2(d + 1) Sobol initial points (d = number of variables); Matérn kernel (Matérn 5/2 with
  independent GPs fitted by marginal likelihood in the noisy case); 50 iterations; batch size q ∈ {1, 2, 4,
  8}; acquisition optimised by L-BFGS-B from num_restarts = 10 and raw_samples = 512 (§4.1.1, §4.2.2).
  NSGA-II: population 50 and 50 generations (noise-free); population 100 and 200 generations (noisy).
- Runs: noise-free, "10 times" (§4.1.1) but "21 runs" for the standard deviations (§4.1.4), an
  inconsistency (my check); noisy, 21 runs, medians (§4.2.2).

**Budget and cost.**
- Leader evaluations are counted as FE = N_initial + q × N_iter × N_restarts (§4.2.4).
- Table 7 (noisy, q = 8): FE 4,022–4,042 for the proposed method; m-BLEAQ 6,464–36,439; H-BLEMO
  39,818–216,083. My check: 4,032 = 32 + 8 × 50 × 10, with N_initial = 2(15 + 1) and N_restarts =
  num_restarts = 10. So the count includes the 10 restarts of the acquisition optimiser per candidate. The
  true leader evaluations are N_initial + q × N_iter, for example 32 + 400 = 432 (my arithmetic).
- Table 7 gives no follower evaluations. My arithmetic: NSGA-II with 100 × 200 uses about 20,000 follower
  evaluations per leader point. The table does not say whether the m-BLEAQ and H-BLEMO counts are
  leader-only. They are: the table quotes both methods from Sinha et al. 2016, medians of runs without noise
  (record C4, *Checks by the main session*; added 30 Dec 2026).
- Table 2 (noise-free): leader FE 1,575–18,500 and follower FE 14,580–216,000 for q = 1 to 8, against
  DBMA (12,028–22,229 leader; 312,500 follower) and H-BLEMO (14,163–18,733; 319,499–700,634). My check: these
  counts are not monotone in q for problem 3 (2,675; 1,575; 6,575; 3,125), and I could not reproduce them
  from the stated settings.
- §5 quotes savings of 64 % (leader) and 91 % (follower) against DBMA "for the batch size of 4". My check:
  these match q = 2 in Table 2 (4,300 against 12,028; 28,620 against 312,500), not q = 4.
- No run times are reported (searched).

**Results.**
- Table 7 (noisy, q = 8), inverted generational distance (IGD), proposed / m-BLEAQ / H-BLEMO: Example 1,
  15 variables: 0.0044 / 0.0013 / 0.0046; Example 2, 10 variables: 0.0051 / 0.0069 / 0.0134; Example 3,
  10 variables: 0.0076 / 0.0079 / 0.0134; Example 2, 20 variables: 0.1032 / 0.0435 / 0.1106; Example 3,
  20 variables: 0.0924 / 0.0623 / 0.1321.
- My check: the text calls the IGD of Examples 2 and 3 the best (§4.2.4). This holds at 10 variables only;
  at 20 variables m-BLEAQ is better. m-BLEAQ also has the better IGD in Example 1 (15 variables).
- The m-BLEAQ and H-BLEMO values of Table 7 come from runs without noise. The 0.0134 of H-BLEMO in Example 2 with
  10 variables is a slip of the table: its source has 0.0121 (record C4, *Checks by the main session*; added
  30 Dec 2026).
- Gold mining with noisy leader objectives (Table 6: noise mean (1, 1), covariance diag(0.25, 0.25)):
  IGD 0.0494 (q = 1), 0.0033 (q = 2), 0.0021 (q = 4) after 50 iterations (§4.2.4).
- No batch size is best for all problems (§5).

**Noise.** Gaussian noise on the leader's objectives only (Eq. 3; Tables 5–6). The follower's problem is
noise-free.

**Guarantees and limits, as the source states them (§5.1).**
- No convergence or optimality guarantee is stated; all evidence is empirical (read in full).
- Bayesian optimisation lacks "success" in high-dimensional search spaces (§5.1).
- The acquisition optimisation can lack performance (§5.1).
- The test problems are "relatively simple" (§5).

**Software.** Python; BoTorch (qEHVI, qParEGO, qNEHVI, Sobol quasi-Monte Carlo sampler, Matérn kernel);
pymoo (NSGA-II) (§4.1.1, §4.2.2). No code repository is given (read in full).

**Relevance to our study (my reading).**
- The closest method found: a GP surrogate of x_M ↦ F(x_M, BR(x_M)), a batch acquisition (q runs in
  parallel, as on Euler) and qNEHVI for noisy objectives, all in BoTorch.
- Main mismatch: the follower is cheap here (thousands of follower evaluations per leader point); ours is
  the expensive part, since each operator strategy needs a MATSim run.
- Second mismatch: noise is only on the leader; our Π is noisy too, so the best response is uncertain.
- Scale: leader dimension 1 to 10 and about 420 to 440 true leader evaluations at q = 8. Our leader
  dimension is likely higher (taxes, subsidy, incentives, zones).

### Source 4. Pujara, Sinha 2025: a review of bilevel optimisation, with a section on multiobjective problems

**Bibliographic data.** Pujara, D. and Sinha, A. *A review of bilevel optimization: methods, emerging
applications, and recent advancements*. arXiv:2511.03448v2 [math.OC], 27 Sep 2026 (v1 5 Nov 2025); 37
pages. Licence CC BY 4.0 (HTML header). The arXiv record gives no journal reference: as far as the record
shows, not peer-reviewed.

**Evidence basis.** Read in full, 11 Dec 2026: v1 from `https://arxiv.org/html/2511.03448v1` (abstract,
§1–§7, Tables 1–2, Algorithm 1); v2 through an in-memory line diff against v1 and a direct reading of its
§2 and §5. The two versions differ only in wording, in a new paragraph on coupling constraints, in the
singleton notes of §2.1–§2.2 and in Theorem 2; the references are the same. Locations below are those of
v2. Figures 1–4 are images: captions only. The reference list was consulted for the works cited in §2,
§5 and §6.

**Definitions (§2).**
- Bilevel problem with one leader objective F and one follower objective f (Definition 1, Eq. 1–3);
  Ψ(x) = argmin_y {f(x, y) : g(x, y) ≤ 0} (Definition 2, Eq. 4–7). The quotes in "min" mark the ambiguity
  when Ψ(x) holds several points (§2, after Eq. 7).
- Optimistic choice function ψ^o(x) = argmin_y {F(x, y) : y ∈ Ψ(x)} (Eq. 8); pessimistic
  ψ^p(x) = argmax_y {F(x, y) : y ∈ Ψ(x)} (Eq. 12). Both are assumed singletons; otherwise one must "clarify
  how the choice function picks up the solution" (§2.1, §2.2, v2).
- Coupling constraints (§2, paragraph after Definition 1, v2): with several follower optima, an upper-level
  constraint on (x, y) can keep some optima feasible and not others. This makes the problem hard to define;
  such constraints "are often avoided in the literature".
- Optimistic problems are more tractable: under convexity and regularity they reduce to one level through
  a variational inequality. The pessimistic problem "effectively" has three levels (§2.2). Perturbed
  optimistic problems can approximate pessimistic ones, as in Antoniou et al. 2024 (§2.2, ref. [45]).
- Existence, one leader objective only:
  - Theorem 1 (§2.1): F, f, G, g smooth; constraint region Φ non-empty and compact; the
    Mangasarian–Fromovitz constraint qualification at all points; a feasible point exists ⟹ an optimistic
    optimum exists.
  - Theorem 2 (§2.2, v2): smooth; Φ non-empty and compact; Ψ lower semicontinuous at every x ⟹ a pessimistic
    optimum exists. (v1 required lower semicontinuity of ψ^p instead.)
  - Neither theorem is proved or attributed to one source; §2 points to the literature ([38]–[44];
    [2], [44], [46]–[51]).
- No existence result for several leader objectives (searched "exist" in the full text).

**Multiobjective problems (§5).**
- Definition 3 (Eq. 34–36): F : ℝ^n × ℝ^m → ℝ^s and f : ℝ^n × ℝ^m → ℝ^t.
- The class "has received very scant treatment", because of computational and decision-making complexity
  (§5, paragraph 2; again in §7).
- Eichfelder (2007 preprint; Mathematical Programming 2010): a numerical method for the follower and an
  "adaptive exhaustive search" for the leader; "time-consuming and less effective" for large problems (§5).
  The review gives no theorem or location of Eichfelder's results.
- Other routes named (§5): an ε-constraint method at both levels with a KKT reformulation (Shi and Xia
  2001); for a multiobjective follower, scalarisation weights λ moved into the leader's variables (Lv and Wan
  2014; for both levels, Gupta and Ong 2015).
- Evolutionary methods (§5): nested genetic algorithm for transport planning (Yin); nested particle swarm
  (Halter and Mostaghim 2006); evolutionary and hybrid methods of Sinha et al. and Deb and Sinha;
  approximation of the set-valued follower mapping (Sinha, Malo, Deb 2017).
- Most of these take the optimistic position, which "may not be an actual scenario" in practice. Works on
  optimistic and pessimistic Pareto frontiers (§5): source 1; Deb et al. 2022 (IEEE TEVC 27(3), expected
  deviation caused by the follower); Alves, Antunes, Costa 2021 (source 5); Sinha, Malo, Deb 2016 (book
  chapter); Sinha, Malo, Deb, Korhonen, Wallenius (IEEE TEVC 20(2), follower decision uncertainty). The last one is
  read in full in record C4: it has no pessimistic front (added 30 Dec 2026).
- Defect (my check, not load-bearing): §5 cites [99] for Yin's multiobjective transport model, but [99] is
  Yin's 2000 genetic-algorithm paper; the multiobjective paper is [184] (Yin 2002).
- Latest survey: Mejía-de-Dios, Rodríguez-Molina, Mezura-Montes 2023 (§5, ref. [168]; not read).

**Method (§3, general).** Classical reductions (KKT, duality, value function), descent, penalty and
trust-region methods need well-behaved problems (§3, opening). Evolutionary methods are nested, single-level
reductions, or metamodel-based: they approximate the follower's reaction mapping Ψ or its value function φ,
often locally and iteratively (§3.7).

**Budget and cost.** No evaluation counts for multiobjective methods.

**Noise.** The words "simulation", "noise" and "noisy" do not occur; "Bayesian" occurs only in §6.2, on
neural architecture search (searched).

**Guarantees and limits, as the source states them.** NP-hardness of bilevel problems; no polynomial
algorithm for linear bilevel problems (§1, after Deng). Discrete and multiobjective bilevel problems have
"received limited attention"; distributed computing has "potential" for large problems (§7).

**Software.** None named for multiobjective problems.

**Relevance to our study (my reading).**
- It confirms the optimistic and pessimistic choice functions and gives existence only for one leader
  objective. It has nothing on noisy or simulation-based multiobjective bilevel problems.
- The coupling-constraint remark applies to us: G (for example the municipality's budget B = T − S − I)
  depends on x_O. Our Q keeps (x_M, x_O) when some best response meets G, which is an optimistic reading of
  the constraints. A pessimistic reading would require every best response to meet G.
- Leads for transport (§6, item 1): Wang, Ehrgott, Dirks, Gupta 2014 (multiobjective road pricing,
  ref. [176]); Sinha, Malo, Deb 2015 (transportation policy as a multiobjective bilevel problem,
  ref. [177]); Yin 2002 (ref. [184]). Not read.

### Source 5. Alves, Antunes, Costa 2021: optimistic, pessimistic and moderate solutions; optimistic and pessimistic Pareto fronts

**Bibliographic data.** Alves, M. J., Antunes, C. H. and Costa, J. P. (2021). *New concepts and an
algorithm for multiobjective bilevel programming: optimistic, pessimistic and moderate solutions*.
Operational Research 21(4), 2593–2626. doi:10.1007/s12351-019-00534-9. Online 18 Nov 2019. Not open
access. Affiliations: University of Coimbra (CeBER, Faculty of Economics; DEEC) and INESC Coimbra.

**Evidence basis.** Read in full, 11 Dec 2026, from the Springer HTML under the ETH licence
(`https://link.springer.com/article/10.1007/s12351-019-00534-9`): abstract, §1–§7, Definitions 1–12,
Remarks 1–3, Examples 1–4, Tables 1–2 (own pages `.../tables/1`, `.../tables/2`), references. Figures 1–15
and Algorithms 1–2 are images: only captions and the text that describes them were seen.

**Problem (§2).** Leader: k ≥ 2 objectives (or k = 1), maximised. Follower: m ≥ 2 objectives. Leader
constraints G(x) ≤ 0 depend on x only (§2, after the formulation): no coupling constraints. Y(x) ≠ ∅ for all
x ∈ X. Ψ_Ef(x) is the follower's efficient set (Definition 1); the induced region is
IR = {(x, y) : x ∈ X, y ∈ Ψ_Ef(x)}. Our case is the special case of one follower objective, with Ψ_Ef(x)
replaced by the follower's optimal set (my reading).

**Definitions, one leader objective (§3–§4).**
- Optimistic solution: max_{x,y} F s.t. G(x) ≤ 0, y ∈ Ψ_Ef(x) (Definition 2). Pessimistic solution:
  max_x min_y F over the same sets (Definition 3), "if it exists".
- Existence: the pessimistic solution needs "more restrictive assumptions" (§3, after Definition 3, citing
  Lucchetti et al. 1987 and Dassanayaka 2010). Fig. 1 shows a case where it does not exist; points close to
  it exist and can serve in practice (§3).
- Deceiving solution: the leader plays the optimistic x^o; the follower answers worst (Definition 4).
  Rewarding solution: the leader plays the pessimistic x^p; the follower answers best (Definition 5).
  Optimistic and pessimistic frontiers Of and Pf (Definitions 6–7).
- Remark 1: F at the deceiving solution is never better than F at the pessimistic solution.
- Example 1 (linear, maximisation): F^o = 15, F^d = 6, F^p = 10, F^r = 14 (§3). The optimistic choice
  carries a high risk here.
- Moderate solution (Definition 8): with an optimism index p_1 ∈ [0, 1], maximise F subject to
  F(x, y) ≤ p_1 F(x, y′) + (1 − p_1) F(x, y″), y′ ∈ O(x), y″ ∈ P(x) (problem EVP). In Example 1 the best
  decision is x^o for p_1 ≥ 0.8 and x^p below (§4, Fig. 4); in Example 2 it moves continuously from x^o to x^p
  (§4, Fig. 6).

**Definitions, several leader objectives (§5).**
- Optimistic F-efficient solution: (x′, y′) ∈ IR that no (x, y) ∈ IR dominates in F (Definition 9). The
  optimistic Pareto front (OPF) is the set of all of them. It assumes the leader "can take any solution of
  IR" (§5).
- Pessimistic concepts are "more difficult to define" and "may not be consensual" in problems with several
  objectives at both levels (§5; the scope was checked on 11 Dec 2026). The proposed rule:
  for each x, the worst responses are the "most dominated" ones, Ψ_Ef-worstF(x) = {y′ ∈ Ψ_Ef(x) : ∄ y ∈
  Ψ_Ef(x), F(x, y) ≺ F(x, y′)} (Definitions 10–11), where a ≺ b means that b dominates a. The pessimistic
  Pareto front (PPF) is the set of points of IR_worstF that no point of IR_worstF dominates (Definition 12).
  First proposed in this paper (§1, second-to-last paragraph).
- My check: this is the same rule as source 1's Ψ^P(x) = argmax_y {F : y ∈ Ψ(x)}, written for maximisation.
- Remark 2: a point non-dominated within one Ψ_Ef(x) need not be efficient for the leader (§5, Example 3).
- Remark 3: OPF and PPF can share points. In Example 4 the PPF is the segment [BA], which contains part of the
  OPF (§5, Fig. 13–14). Decisions in the overlap "have associated low risk" (§5, last paragraph).
- The PPF "may be very difficult to compute, even more than the OPF" (§5).

**Method (§6).** A differential evolution (DE) algorithm for one leader objective only: three
subpopulations aim at Of, Pf and the moderate frontier; DE/rand/1/bin at the upper level and DE/best/1/bin
at the lower level, F = 0.7, CR = 0.9; a lower-level routine with two phases and an archive of efficient
follower solutions. No algorithm for the OPF or PPF: "further work" (§7).

**Budget and cost (§6.1).** N_u = 50, T_u = 50, N_l = 100, T_l = 100 per phase, archive size L = 100; 30
runs for each p_1 ∈ {0.25, 0.5, 0.75}; implemented in Delphi. No evaluation counts or run times
(searched). My arithmetic: about 2,550 leader points × 2 × 100 × 100 follower evaluations, that is about
5 × 10^7 follower evaluations per run.

**Results (Tables 1–2, Example 2, minimisation).** Mean F over 30 runs against the exact value: optimistic
0.49832 (0.5); deceiving 1.24924 (1.25); pessimistic 0.99445 (1); rewarding 0.99047 (1); moderate 0.94432
(0.95), 0.82923 (0.83333), 0.67586 (0.67857) for p_1 = 0.25, 0.5, 0.75. All seven means lie below the
exact values, so they look better for the leader than the true solutions.

**Noise.** None: deterministic examples.

**Guarantees and limits, as the source states them.**
- The paper offers concepts, not existence or optimality conditions (§1, last paragraph but one).
- The pitfall (§6.1): the best optimistic solution has F = 0.49729, better than the exact 0.5, because its
  follower point is not efficient, so it is infeasible. "A better Pareto front does not imply a better
  performance of the algorithm" when follower solutions are not truly efficient (§6.1). Approximate points
  on Pf can also look better because they are not the follower's worst response (§6.1).
- This issue "has been completely disregarded" when algorithms are compared (§6.1).
- Remedy where possible: a metaheuristic for the leader with an exact solver for the follower (§7).

**Software.** Own DE code in Delphi (§6.1). No library.

**Relevance to our study (my reading).**
- The OPF, with one follower objective, is our P. The PPF gives the pessimistic alternative, set-based for
  k = 4: for each x_M keep the worst best responses in F, then take the front.
- The pitfall applies to us: an inexact best response (not truly profit-maximising, or ranked by a noisy
  Π) makes the municipality's front look better than it is. With an ε-best response, BR(x_M) ⊆ BR_ε(x_M),
  so Q ⊆ Q_ε. For finitely many evaluated points, every point of P is then weakly dominated by a point of
  P_ε: relaxing the best response can only flatter the optimistic front. With one leader objective, the
  pessimistic value can only get worse.
- Our front should therefore be reported with the operator's optimality gap per point, and two methods
  should not be compared on the front alone.

### Source 6. Eichfelder 2010: the optimistic problem with several objectives at both levels

**Bibliographic data.** Eichfelder, G. (2010). *Multiobjective bilevel optimization*. Math. Program., Ser. A
123, 419–449 (PDF header). doi:10.1007/s10107-008-0259-0. Received 5 Dec 2006, accepted 3 Nov 2008, online
19 Dec 2008; © Springer-Verlag 2008, not open access. Affiliation: University of Erlangen-Nürnberg.

**Evidence basis.** Read in full, 11 Dec 2026, from the local PDF
`data/literature/eichfelder2010/eichfelder2010_multiobjective_bilevel.pdf` (31 pages): the text layer of every
page, references included; pp. 421–446 also rendered at 120 dpi and read as images, because the text layer
garbles the formulas. Figures 1–6 seen; Figures 7–8 (p. 447): captions only.

**Notation of the source.** x is the follower's variable and y the leader's: f, m1, K¹ belong to the follower;
F, m2, K² to the leader (§3, pp. 424–425). Below, the source's symbols are kept.

**Problem (§3, pp. 424–425).**
- Follower (3.1): min_x f(x, y) s.t. (x, y) ∈ G, with f : ℝ^{n1} × ℝ^{n2} → ℝ^{m1}; G(y) = {x : (x, y) ∈ G}
  (3.2); Ψ(y) = argmin_x {f(x, y) : (x, y) ∈ G}.
- Leader (3.3): "min"_y F(x(y), y) s.t. x(y) ∈ Ψ(y), y ∈ G̃, with F : ℝ^{n1} × ℝ^{n2} → ℝ^{m2}, G̃ ⊂ ℝ^{n2} compact.
- The leader's constraint is "uncoupled" from x; a constraint y ∈ G̃(x) is excluded: "what we will not
  consider here" (p. 424). The follower's set G(y) depends on y.
- m1, m2 ≥ 2 (p. 424). Orders: closed pointed convex cones K¹ ⊂ ℝ^{m1}, K² ⊂ ℝ^{m2} (p. 425).
- Standing assumption: for every y ∈ G̃ the follower's problem has a minimal solution (p. 425).

**Definitions.**
- K-minimal (Definition 2.1, p. 421): x̄ ∈ Ω with (f(x̄) − K) ∩ f(Ω) = {f(x̄)}; weakly K-minimal:
  (f(x̄) − int K) ∩ f(Ω) = ∅. Sets 𝓜(f(Ω), K) and 𝓜^w(f(Ω), K); efficient set ℰ = f(𝓜) (pp. 421–422).
- ε-EP-minimal (Definition 2.3, p. 422): let ε ∈ ℝ^m, ε_i > 0; x̄ ∈ Ω such that ∄ x ∈ Ω with
  f_i(x) + ε_i ≤ f_i(x̄) ∀ i and f_j(x) + ε_j < f_j(x̄) for some j. Used only at the leader's level, to keep
  points "close to the efficient set" (§5, p. 438).
- Optimistic approach (p. 425): φ_0(y) = min_x {F(x, y) : x ∈ Ψ(y)}; for scalar F, min_{y ∈ G̃} φ_0(y) is
  equivalent, for global solutions, to (3.4): min_{x,y} F(x, y) s.t. x ∈ Ψ(y), y ∈ G̃. The paper takes (3.4)
  "also for a vector-valued" F and considers "the optimistic approach only" (p. 425; abstract; §7).
- Induced set (p. 426): Ω = {(x, y) : x ∈ 𝓜_y(f(G), K¹), y ∈ G̃}. Solution set of the bilevel problem:
  𝓜(F(Ω), K²) (Theorem 5.1, p. 437).
- Theorem 4.1 (pp. 426–427): Ω = the K̂-minimal points of f̂(x, y) = (f(x, y), y) over (x, y) ∈ G, y ∈ G̃,
  with K̂ = K¹ × {0_{n2}}. The zero cone on y compares only points with the same y.
- The word "pessimistic" does not occur (searched).

**Method (§2, §4–§5).**
- Pascoletti–Serafini scalarisation (2.3): min t s.t. a + t r − f(x) ∈ K, x ∈ Ω. Every K-minimal point solves
  it for suitable a, r; every solution is weakly K-minimal (Theorem 2.4); a can be restricted to a hyperplane
  (Theorem 2.5, p. 423). The weighted sum cannot reach all EP-minimal points of non-convex problems (p. 423).
- Theorem 4.2 (p. 428): a solution of the follower's scalarisation at y = ã gives a solution of the
  scalarisation of (4.2), with explicit Lagrange multipliers (4.4).
- Sensitivity (Theorems 4.3–4.4, pp. 431–433; Theorem 5.2, p. 439): f, g twice continuously differentiable,
  active gradients linearly independent, a second-order condition ⟹ locally unique, Lipschitz solutions with
  a first-order expansion; directional derivatives in the degenerate case.
- Algorithm 1 (p. 436): m1 = 2, n2 = 1, G̃ = [c, d]. A grid of step β on G̃; for each grid value y^k, points of
  the follower's efficient set with spacing about α, by moving a with step λ̄ = α/‖(M⁻¹Nṽ)|_x‖ (5.2).
- Algorithm 2 (p. 441): keep the points non-dominated in F (a Pareto filter or the Jahn–Graef–Younes method);
  refine around them with spacing γ^i by Theorem 5.2 ((5.5)–(5.6)); Lemma 2.2 lets the filter use only the old
  non-dominated points and the new points (5.7). Stop when the approximation is "sufficient".
- Non-convex problems need a global solver for every scalar problem (p. 421; §7).

**Convergence and existence.**
- Theorem 5.1 (pp. 436–437). Let A⁰(α, β) be the output of Algorithm 1 and M⁰(α, β) = 𝓜(F(A⁰(α, β)), K²).
  Assume Theorem 4.4's assumptions; 𝓜^w = 𝓜 at both levels ((5.3)); y ↦ G(y) continuous and uniformly
  compact; F continuous on G; f injective on G; Ω nonempty and compact. Then M⁰ is upper semicontinuous at
  (0, 0); if F is injective on Ω, also lower semicontinuous.
- Lemma 2.2 (p. 422): A = A⁰ ∪ A¹, Ã = 𝓜(f(A⁰), ℝ^m_+) ∪ A¹, f(A⁰) compact ⟹ 𝓜(f(A), ℝ^m_+) =
  𝓜(f(Ã), ℝ^m_+). The proof uses: f(A⁰) compact ⟹ 𝓜(f(A⁰), ℝ^m_+) ≠ ∅ and f(A⁰) ⊂ ℰ(f(A⁰), ℝ^m_+) + ℝ^m_+
  (Sawaragi, Nakayama, Tanino 1985, Theorems 3.2.3 and 3.2.10, as cited; not read).
- No existence theorem for the bilevel problem (read in full): existence enters as assumptions (p. 425;
  Theorem 5.1).
- My check (not load-bearing): "f injective on G" cannot hold, taken literally, when G has an interior point
  and m1 < n1 + n2, since no continuous injection maps an open set of ℝ^n into ℝ^m with m < n (invariance of
  domain). The test problem (§6.1) has m1 = 2 < 3 = n1 + n2 and interior points, for example (0.5, 1, 1). The
  proof uses the assumption only for the lower semicontinuity of y ↦ Ψ(y) (p. 437).

**Budget and cost (§6).**
- Test problem (§6.1, pp. 442–444): n1 = 2, n2 = 1, m1 = m2 = 2, K¹ = K² = ℝ²_+, y ∈ [0, 10]; β = 0.6 (my
  arithmetic: 17 grid values), α = 0.6; refinements γ⁰ = 0.3 with n^D = 2, then γ¹ = 0.21 and "γ³ = 0.12" (p. 443;
  my reading: γ², since Figs. 4–5 show A² and A³). Stopped after "only small improvements" (p. 444).
- Application (§6.2, pp. 444–446): configuration of coils in medical engineering; n1 = 14, n2 = 1, y ∈ [0, π],
  β = π/8, α = 0.2, γ⁰ = 1/35, n^D = 3, γ¹ = 1/50, γ² = 1/70; the matrix V is "randomly chosen" (p. 445).
- No counts of evaluations or of scalar problems solved, and no run times (searched).

**Results.** Figures only: the sets A⁰ to A³ and their images under F (Figs. 2–5, 6–8). No accuracy measure.

**Noise.** None: deterministic, twice differentiable problems.

**Guarantees and limits, as the source states them.**
- The algorithm is given "for the first time", restricted to two objectives at both levels and a
  one-dimensional leader variable (abstract; §7). More leader variables need a grid of a box around G̃ (p. 436).
- The leader's filter works for any m2, because it compares finitely many points (p. 438).
- No KKT reformulation of the follower's problem is needed (§7).

**Software.** A MATLAB implementation of SQP (p. 442). No code.

**Relevance to our study (my reading).**
- The method needs the follower's whole optimal set for every leader value on a grid, derivatives and a global
  solver. With one MATSim run per evaluation it is out of reach.
- The example of §1 (p. 420) is a transport case: public authorities set the bus ticket price to cut losses
  and to move people from cars to buses; the public reacts with its own objectives. Our people are simulated,
  not optimised.
- Refining only near the current non-dominated points, with a target spacing, is an idea a surrogate method
  could reuse to choose where to run (my inference).

**Check of our target (`scoping.tex`, *Target*, 11 Dec 2026).**
- (a) Worst answers in the vector sense. Source: "the optimistic approach only" (p. 425); no pessimistic notion
  (searched). My reading: no support and no contradiction. With K = ℝ^k_+ (Definition 2.1),
  W_ε(x_M) = 𝓜(−F(x_M, BR_ε(x_M)), ℝ^k_+), the maximal points.
- BR_ε. Source: Definition 2.3 (p. 422). My reading: with m = 1 and f = −Π(x_M, ·), ε-EP-minimality reads
  Π(x_M, x_O) ≥ sup Π(x_M, ·) − ε, that is, our BR_ε with sup in place of max.
- (b) Constraints for every ε-best response. Source: the leader's constraint may not depend on the follower's
  variable (p. 424). My reading: X_O(x_M) is covered by G(y); our G(x_M, x_O) ≤ 0 is outside the paper.
- (c) Existence. Source: none proved; nonempty compact Ω is assumed (Theorem 5.1), and a compact image has a
  nonempty minimal set (p. 422, as cited). My reading: the same argument gives P_ε ≠ ∅ when Q_ε ≠ ∅ and F(Q_ε)
  is compact. It does not apply when Q_ε is not closed, which the pessimistic rule allows.
- My check (counterexample to existence). Let k = 1, h = 0, ε ≥ 0, X_M = [0, 1], X_O(x_M) = [0, 2],
  Π(x_M, x_O) = −ε min(x_O, 1) − x_M max(x_O − 1, 0), F(x_M, x_O) = x_M + x_O. Then max Π(x_M, ·) = 0;
  BR_ε(0) = [0, 2] and BR_ε(x_M) = [0, 1] for x_M > 0; W_ε(0) = {2} and W_ε(x_M) = {1} for x_M > 0;
  F(Q_ε) = (1, 2], so P_ε = ∅. With k = 4, take F = (x_M + x_O, 0, 0, 0). The cause: x_M ↦ BR_ε(x_M) is not
  lower semicontinuous at 0.

### Source 7. Eichfelder 2019: a survey of optimality notions and methods for multiobjective bilevel problems

**Bibliographic data.** Eichfelder, G. *Methods for multiobjective bilevel optimization*. Preprint, dated
12 Aug 2019 on its title page; Optimization Online no. 7331 (file name and the lead's landing page); 24 pages.
Affiliation: Institute for Mathematics, TU Ilmenau. The PDF names no journal or book and no licence (read in
full): as far as the PDF shows, not peer-reviewed.

**Evidence basis.** Read in full, 11 Dec 2026, from the local PDF
`data/literature/eichfelder2019/eichfelder2019_preprint_7331.pdf`: the UTF-8 text layer of all 24 pages,
references included; pp. 9–18 also rendered at 100 dpi and read as images (formulas, Examples 5.2–5.4).
Figure 1 seen; Figures 2–5: captions only. Locations are sections and page numbers of the preprint.

**Notation of the source.** As in source 6: x is the follower's variable, y the leader's (§5, p. 10).

**Problem (§5, pp. 10–12).** Follower (8): min_x f(x, y) s.t. (x, y) ∈ G, f : ℝ^{n1} × ℝ^{n2} → ℝ^{m1}; Ψ(y) its
solution set. Leader (10): "min"_y F(x(y), y) s.t. x(y) ∈ Ψ(y), y ∈ G̃, G̃ compact, F → ℝ^{m2}. With m1 ≥ 2,
whether Ψ(y) holds the efficient or the weakly efficient points "has to be clarified" (p. 11).

**Definitions.**
- K-minimal (efficient) and weakly K-minimal points (Definition 2.1, p. 3); ε-EP-minimal points (Definition 2.3,
  p. 5), the same as in source 6. Example 2.4 (p. 5): with ε_i = 1/4, x̄ = (5/8, 5/8) is ε-EP-minimal but not
  efficient.
- Two ways to treat several follower optima (p. 11): "a possible approach is to study the set-valued map"
  y ↦ {F(x, y) : x ∈ Ψ(y)}; or the optimistic approach (11): min_{x,y} F(x, y) s.t. x ∈ Ψ(y), y ∈ G̃. The paper
  then considers "the optimistic approach only" (p. 11).
- The optimistic approach assumes the follower lets the leader use any efficient solution, "which might not be
  realistic" (pp. 11–12, citing Sinha, Malo, Deb 2015 and 2018).
- Bilevel and set optimisation are closely related "whenever the optimal solution set on the lower level is not
  unique" (§2, p. 5, citing Pilecka 2016, a dissertation; not read).
- Induced set Ω and Theorem 5.1 (pp. 12–13): Ω = the (K¹ × {0})-minimal points of (f(x, y), y), as Theorem 4.1
  of source 6.
- The word "pessimistic" does not occur (searched).

**Examples (§5).**
- Example 5.2 (pp. 13–14, from Pilecka 2016, Ex. 4.14): follower min_x {max{0, −xy} : x ≤ 1}, so Ψ(0) = ]−∞, 1]
  and Ψ(y) = [0, 1] for y ∈ ]0, 1]; leader F(x, y) = (x − y − 1, y − max{0, x}), y ∈ [0, 1]. No point (x̂, 1) is
  optimistic-optimal: (x, 0) with x ≤ −1 gives F(x, 0) = (x − 1, 0), which dominates F(x̂, 1) = (x̂ − 2, 1 − x̂).
  Comparing only the non-dominated elements of the sets F̃(y) = ⋃_{x ∈ Ψ(y)} F(x, y), a set optimisation problem
  (Pilecka 2016, p. 60), gives solutions with ŷ = 1 as well (p. 14). My check: the domination holds for every
  x̂ ∈ [0, 1].
- Example 5.3 (p. 15): min_{x,y} x + 2y s.t. x ∈ Ψ(y) = argmin {(xy, 1 − x) : x ∈ [0, 1]}, y ∈ [0, 1]. Then
  Ψ(0) = {1}, Ψ(y) = [0, 1] for y > 0, and the problem "has no optimal solution" (value 1 at y = 0, 2y for
  y > 0). With the weakly efficient set Ψ^w(y) = [0, 1], the optimum is (0, 0) with value 0. My check: correct.
- Properly efficient follower solutions (a subset of the efficient ones) give upper bounds on the optimal
  values and solutions feasible for the original problem (Gebhardt and Jahn 2009; p. 15).

**Coupled constraints (§5, pp. 15–17).**
- Problem (15): min_{x,y} F(x, y) s.t. x ∈ 𝓔_y(f(G), K¹), (x, y) ∈ G̃ ⊂ ℝ^{n1} × ℝ^{n2}; induced set
  Ω′ = {(x, y) : x ∈ 𝓔_y(f(G), K¹), (x, y) ∈ G̃}. The constraint is checked at the chosen x only.
- The upper-level constraint "cannot just be moved to the lower level" (p. 16, citing Eichfelder 2008, Example
  7.4). Its feasibility "is restricted after the determination of the minimal solution of the lower level"; it
  is "an implicit constraint" (p. 16, citing Dempe).
- Theorem 5.1 does not extend: Ω′ ⊂ Ê′ holds (citing Eichfelder 2008, Theorem 7.5), but Example 5.4 gives
  (−1/2, −1/2, 1) ∈ Ê′ ∖ Ω′ (pp. 16–17), where Ê′ is the (ℝ²_+ × {0})-minimal set of (x, y) over G ∩ G̃.

**Method (§3–§4, §6).**
- Weighted sums characterise the weakly efficient points only when f(Ω) + K is convex (Theorem 3.1, p. 6); with
  weights in K# some efficient points are missed (Example 3.2, p. 6). Pascoletti–Serafini ((2), p. 7) reaches
  every efficient point (Theorems 3.3–3.4, p. 8). KKT conditions: Theorems 3.5–3.6 (pp. 8–9).
- Weighted-sum reformulation of a convex multiobjective follower, with the weight w as a leader variable (Lv and
  Wan 2014; p. 14). Locally optimal solutions of the reformulation need not be locally optimal for the original
  problem (Dempe and Mehlitz 2019; p. 14).
- A bilevel problem equals a multiobjective problem only under "a very special order relation" (Fliege and
  Vicente 2006); the tractable cone of (6)–(7) gives a sufficient condition only (Theorem 4.1, pp. 9–10).
- The method of source 6 "is suitable for low dimensions of the upper level variable only" (§6, p. 18).
  Gebhardt and Jahn 2009: subdivision with random points in shrinking boxes; for few variables, but able to
  find global solutions of highly nonlinear problems (p. 20). Test problems of Deb and Sinha use the optimistic
  approach (p. 21).

**Budget and cost.** None reported: a survey; Example 6.1 repeats source 6, §6.1 (pp. 18–20).

**Noise.** None (searched "noise", "stochastic"; "uncertainties" occurs only for the follower's value
function, p. 12).

**Guarantees and limits, as the source states them.** No existence theorem (read in full). Multiple objectives
at both levels make the problem "quite challenging"; several leader objectives alone make it "quite difficult",
and non-unique follower optima make it harder still (p. 13).

**Software.** None named.

**Relevance to our study (my reading).**
- Adding Π as a fifth objective to a standard multi-objective search does not give Q_ε: a bilevel problem is a
  multiobjective problem only under a special order (§4).
- A weighted sum of F misses non-convex parts of the front (Theorem 3.1, Example 3.2); Chebyshev-type or
  Pascoletti–Serafini scalarisations do not (Theorem 3.3).

**Check of our target (`scoping.tex`, *Target*, 11 Dec 2026).**
- (a) Worst answers in the vector sense. Source: the follower's non-uniqueness makes the leader's objective
  set-valued, y ↦ F(x, Ψ(y)) (p. 11; §2, p. 5); comparing whole sets changes the solutions (Example 5.2). No
  pessimistic rule is defined. My reading: W_ε and a pointwise front are one way to reduce the sets
  F(x_M, BR_ε(x_M)) to points; a set order is the other. They differ for k ≥ 2: P_ε keeps (x_M, x_O) even when
  another x′_O ∈ W_ε(x_M) gives an incomparable outcome, so a point of P_ε is not a guarantee for its policy.
  The source defines no set order; it points to Pilecka 2016, p. 60, for the set approach (not read).
- (b) Constraints. Source: coupled constraints are imposed at the chosen follower solution, (15), and act as
  implicit constraints that cannot be moved into the follower's problem (p. 16). My reading: (15) is the "some
  best response meets G" reading (our earlier Q). Our Q_ε demands G at every x′_O ∈ BR_ε(x_M), so G becomes a
  condition on x_M alone; consistent with the source's warning, and not treated there.
- (c) Existence. Source: an optimistic problem with compact sets and continuous functions can have no optimal
  solution, because Ψ jumps at y = 0 (Example 5.3). My reading: W_ε is a maximal-point map, as Ψ is an
  efficient-point map; its graph need not be closed even when BR_ε is continuous. My check: let k = 2, Π ≡ 0,
  X_M = X_O = [0, 1], F = (x_M x_O, −x_O). Then BR_ε ≡ [0, 1], W_ε(0) = {0}, W_ε(x_M) = [0, 1] for x_M > 0;
  P_ε = {(x_M, 0) : x_M ∈ [0, 1]} with F = (0, 0), while (1/2, 1) ∈ Q_ε, with F = (1/2, −1), is dominated by no
  point of P_ε. So P_ε can exist and still miss outcomes.

## Answer for the main agent

- **Our target is the pessimistic ε-front.** `scoping.tex` (11 Dec 2026) defines P_ε. For ε = 0 and G
  depending on x_M only, P_0 is the pessimistic front of source 1 (§2.2: Ψ^P(x) = argmax_y {F : y ∈ Ψ(x)}) and
  of source 5 (Definitions 10–12) (my check). Source 1 applies G to the worst responses only; Q_ε applies it to
  every ε-best response. Sources 6 and 7 treat the optimistic front only (source 6, p. 425; source 7, p. 11).
  No work read defines the front with ε-best responses. The optimistic and the pessimistic fronts can differ
  "significantly" (source 1, §4.3) and can share points (source 5, Remark 3).
- **A point of P_ε is not a guarantee for its policy when k ≥ 2.** W_ε(x_M) can hold incomparable worst
  outcomes, and P_ε keeps each one that no point of Q_ε dominates (my check, under source 1). Source 7 treats
  non-unique follower answers as a set-valued leader objective, here x_M ↦ F(x_M, BR_ε(x_M)); comparing whole
  sets changes the solutions (p. 11; Example 5.2). My reading: report all of F(x_M, W_ε(x_M)) for each policy on
  the front, or rank policies by a set order (Pilecka 2016, not read).
- **Decision 1, tie rule.** Most methods take the optimistic position because its front is easier to
  compute (source 1, §1; source 4, §2.2 and §5; source 5, §1); sources 6 and 7 use it only. Source 7 calls its
  assumption possibly not "realistic" (pp. 11–12). Source 5 says pessimistic concepts "may not be consensual"
  when both levels have several objectives (§5); our follower has one objective (checked on 11 Dec 2026, main
  session). A δ-perturbation makes the follower's answer unique for either rule: the follower optimises
  f ± δ V(w, F), with the weight w as a leader variable (source 1, Theorem 1); error bounds are open (§5). My
  reading: its proof is a short sketch, and for us the rule costs no extra run.
- **Decision 1, ε.** Sources 6 and 7 define ε-EP-minimal points (Definition 2.3 in both) but use them at the
  leader's level only; with one follower objective, the definition gives our BR_ε with sup in place of max (my
  check). No work defines ε-best responses with several leader objectives. An inexact follower answer flatters
  the front: all seven DE means beat the exact values (source 5, Tables 1–2, §6.1); source 1 drops hypervolume
  for this reason (§4.3). My reading: under the pessimistic rule, the risk is an estimate of BR_ε(x_M) that
  misses members, since the worst outcome then looks too good. A larger ε is conservative: G must hold for more
  responses, and for k = 1, max F over BR_ε(x_M) is nondecreasing in ε. Each front point should carry the
  operator's optimality gap.
- **Coupling constraints.** Q_ε requires G at every x′_O ∈ BR_ε(x_M), so G becomes a condition on x_M alone.
  Source 7's coupled problem (15) imposes G at the chosen follower answer only; such a constraint is "implicit"
  and "cannot just be moved to the lower level" (p. 16); the induced-set result fails with it (Example 5.4).
  Source 6 excludes coupled leader constraints (p. 424); source 4 says they "are often avoided" (§2, v2);
  source 5 assumes G(x) (§2). No work read treats the "for every response" form; our budget B = T − S − I
  depends on x_O.
- **Existence.** No work gives an existence result for several leader objectives (all seven read in full).
  One leader objective: the optimistic optimum exists under smoothness, a non-empty compact Φ and the
  Mangasarian–Fromovitz condition (source 4, Theorem 1); the pessimistic one needs Ψ lower semicontinuous
  (source 4, Theorem 2, v2) and can fail to exist (source 5, §3, Fig. 1). An optimistic problem with compact
  sets and continuous functions can have no solution (source 7, Example 5.3). My check: P_ε = ∅ can occur with
  X_M, X_O compact, Π and F continuous and h = 0 (source 6, check (c)); a non-empty P_ε can miss outcomes of
  Q_ε (source 7, check (c)). Causes: x_M ↦ BR_ε(x_M) not lower semicontinuous; the graph of W_ε not closed.
  My reading: with X_M, X_O compact, Π, F, G continuous, BR_ε lower semicontinuous and the graph of W_ε closed,
  Q_ε is compact and P_ε ≠ ∅ whenever Q_ε ≠ ∅ (a compact set has Pareto-minimal points; source 6, p. 422, as
  cited). With finite catalogues and grids, Q_ε is finite and the same holds. `scoping.tex` should state one of
  the two.
- **Decision 2, method.** The only multiobjective bilevel method for an expensive, noisy leader found:
  batch Bayesian optimisation with one Gaussian process per leader objective on x ↦ F(x, y*(x)), the qNEHVI
  acquisition, q ≤ 8 points per batch and 50 iterations (source 3, §3.2, §4.2.2). Noise is on the leader
  only; the follower is solved by NSGA-II at about 20,000 follower evaluations per leader point (§4.2.2; my
  arithmetic). At 20 variables m-BLEAQ reaches a better IGD, in runs without noise (source 3, Table 7; record C4).
- **Decision 2, evolutionary and exact methods.** m-BLEAQ, H-BLEMO and DE use from about 6,000 to about
  5 × 10^7 evaluations per run (source 1, §4.1; source 3, Tables 2 and 7; source 5, §6.1; partly my
  arithmetic). Source 6's exact method needs derivatives, global scalar solvers and the follower's whole optimal
  set on a grid of leader values; it suits "low dimensions of the upper level variable only" (source 7, p. 18).
  At 1.5–2 h per run, all are out of reach.
- **Decision 2, formulation.** A bilevel problem is a multiobjective problem only under "a very special order
  relation" (source 7, §4, after Fliege and Vicente 2006). My reading: a multi-objective search over (F, −Π) on
  the joint space does not return Q_ε. Weighted sums of F miss non-convex parts of the front (source 7,
  Theorem 3.1, Example 3.2; source 1, §4.3); the Pascoletti–Serafini scalarisation does not (source 6,
  Theorem 2.4; source 7, Theorem 3.3).
- **Decision 3, libraries.** BoTorch (qEHVI, qParEGO, qNEHVI) and pymoo (NSGA-II) are the only libraries
  named (source 3, §4.1.1, §4.2.2). m-BLEAQ runs in MATLAB; the paper gives no code location (source 1,
  §4.1). No library treats multiobjective bilevel problems as such.
- **Decision 4, budget.** The smallest budget reported is about 430 true leader evaluations for leader
  dimension 1 to 10, with a cheap exact follower (source 3, Table 7, my check: its FE count includes 10
  acquisition restarts per point). No work reports a budget with an expensive follower; sources 6 and 7 report
  no evaluation counts. My reading: our cost is (leader points) × (operator runs per best response).
- **Is it solved?** No. None of the seven works treats several leader objectives together with a follower
  whose best response needs an expensive, noisy simulator. The closest are source 3 (expensive noisy
  leader, cheap exact follower) and source 1 (both fronts, analytic problems). The regulator–firm structure
  appears in source 2 (closed-form follower). Sources 6 and 7 are exact, deterministic and low-dimensional.
  Source 4 calls the multiobjective class "very scant" in treatment (§5).

## Leads not read

Read in the second round (22 Dec 2026): Sinha, Malo, Deb 2015, IEEE CEC 2015 (record C3, work 1, read in full); Deb
et al. 2022 (record C2, work 3, dated 2023 there: read in full from the authors' preprint); the BAMBINO workshop paper
of Dogan and Prestwich (record B2, work 7b, read in full in the repository's plain-text rendition of the accepted
version); Kim, Pan, Hauser 2021 (record B2, work 1, read in full: the accepted manuscript); Wang, Ehrgott, Dirks,
Gupta 2014 (record C3, work 4, read in full: the authors' manuscript); Wang, Singh, Ray 2024 (record B2, work 8, read
in part: the prose of §1–§5 and of the supplementary material, Tables 1, 2 and 4); Liu, Li, Li 2020 (record C3, work
5, read in full).

- **Pilecka 2016**, *Set-valued optimization and its application to bilevel optimization*, dissertation, TU
  Bergakademie Freiberg: the set approach to non-unique follower answers (source 7, p. 5; Example 5.2, citing
  its p. 60 and Ex. 4.14). Candidate set order for our pessimistic rule. Not tried here. Record C2, work 1
  (22 Dec 2026): not read, a print thesis with no repository copy; a substitute (S1) read instead; listed under its
  *Needs a download* (a loan through the ETH library).
- **Eichfelder 2008**, *Adaptive Scalarization Methods in Multiobjective Optimization*, Springer, Chapter 7:
  coupled leader constraints (source 7, p. 16: Example 7.4, Theorem 7.5). Not tried here. Record C2, work 7
  (22 Dec 2026): not read, the chapter is a PDF under the ETH licence; listed under its *Needs a download*.
- **Gebhardt and Jahn 2009**, Pac. J. Optim. 5(3), 387–401: properly efficient follower answers give upper
  bounds and feasible solutions; a subdivision solver for few variables (source 7, pp. 15, 20). Not tried here.
  Record C2, work 8 (22 Dec 2026): not read, the publisher's site has an invalid certificate and no open copy was
  found; listed under its *Needs a download*.
- **Mejía-de-Dios, Rodríguez-Molina, Mezura-Montes 2023**, IEEE Trans. Syst. Man Cybern. Syst. 53(9),
  5478–5490, doi:10.1109/TSMC.2023.3271125: the latest survey (source 4, §5). IEEE; not tried here. The IEEE page
  may show the full text in the browser pane under the ETH licence. Record C2, work 2 (22 Dec 2026): not read, the
  browser pane refused the site; listed under its *Needs a download*.
- **Sinha, Malo, Deb 2015**, EMO 2015, LNCS 9018, 426–443: m-BLEAQ, several leader objectives and one
  follower objective. Source 7 adds that it treats a follower who decides through a value function on its
  objectives (p. 12, ref. [45]). Springer; not tried here. Record C3, work 2 (22 Dec 2026): not read, the full text
  is a PDF only; listed under its *Needs a download*.
- **Antoniou, Sinha, Papa 2024**, Operations Research Perspectives 13, 100315: error bounds of the
  δ-perturbation, one leader objective. Open access on ScienceDirect, which blocks automated access; not
  tried here. Read in full on 30 Dec 2026 from the open copy in the repository EconStor: record L2, W2. Its printed
  error bound, Eq. (29) (p. 6), is false in general (record L2, *My checks*, item 4).

## Needs a download

- None now: the two Eichfelder PDFs are in `data/literature/` and were read in full (sources 6 and 7).
- If the target moves to a set order (*Answer*, second bullet), Pilecka 2016 is the first work to obtain; its
  size was not checked. Record C2, work 1 (22 Dec 2026): not read, a print thesis (ix + 123 pp.) with no repository
  copy; listed under its *Needs a download* (a loan through the ETH library).
