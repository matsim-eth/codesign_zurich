# Reading record B3: bilevel optimisation under uncertainty, and exact multi-level transport models

Status: done (22 Dec 2026). Context read: record B, lines 1-32 and 345-426; `search_method_options.md`; the leads of
records A and B. Read in full: works 3 and 4 (arXiv v2 and v1); work 2 (Borrero et al. 2019, PDF with supplement).
Read in part: work 1 (Beck et al. 2023, preprint PDF), pp. 1–29, 32, 36–43. The entries of works 1 and 2 are under
*Entries from the downloaded PDFs*. Not read: works 5 and 6 (closed access; *Needs a download*). The main session
checked work 1's Problem (9) in the source and named the claims that are not load-bearing: section *Checks by the
main session (22 Dec 2026)*. Updated 29 Dec 2026 (Jira ZRT-81, review of pull request #6): *Answer*, item 14, limits
its findings on work 1 to the pages read, as the entry of work 1 does. Updated 30 Dec 2026 (Jira ZRT-35): the question
on the strict ε-set is answered by the records L2 and L3, and two leads are read in record L3.

- Topic: how bilevel and multi-level models treat a follower answer that is not unique, inexact or uncertain; and
  the exact methods of multi-level transport models (MaaS regulation, private roads, bus subsidies).
- Questions for each work: how the follower's answer is treated when it is not unique, inexact or uncertain
  (optimistic, pessimistic, near-optimal, robust or learned); which models of uncertainty are used; what an exact
  method needs (an explicit follower model, convexity, linearity) that the study's simulator cannot give; which
  results bear on the study's ε-rule with the pessimistic tie rule.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.

## The study's problem, in the terms of this record

Carried from record B, lines 15-31 (not read again).

- Leader: the municipality, x_M. Follower: the operator, x_O, with profit Π. BR(x_M) = argmax Π(x_M, x_O) over
  X_O(x_M).
- Target (`scoping.tex`, *Target*, 11 Dec 2026): BR_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) ≥ max Π(x_M, ·) − ε};
  W_ε(x_M), the answers in BR_ε(x_M) worst for the municipality in the vector order of F; Q_ε, the pairs with
  x_O ∈ W_ε(x_M) whose policy meets G ≤ 0 for every x′_O ∈ BR_ε(x_M); P_ε, the Pareto-minimal points of F over Q_ε.
- One query is one MATSim run at a joint strategy (x_M, x_O). It returns Π, F and G together, with noise.
- Terms. ε-best response: a follower action whose payoff is within ε of the best one. Optimistic (pessimistic) rule:
  among several follower optima, the one best (worst) for the leader.

## Works chosen

| # | Work | Why (from the leads) | Result |
|---|---|---|---|
| 1 | Beck, Ljubić, Schmidt 2023, survey on bilevel optimisation under uncertainty, EJOR 311(2) | near-optimal and uncertain followers: decision (1); record B, *Needs a download* | read in part from the preprint PDF (PDF round): pp. 1–29, 32, 36–43 |
| 2 | Borrero, Prokopyev, Sauré 2019, sequential interdiction with incomplete information and learning, Operations Research | a leader who learns the follower's behaviour over repeated play; record B, *Leads not read* | read in full from the PDF (PDF round) |
| 3 | Xi, Aussel, Liu, Waller, Rey 2024, single-leader multi-follower MaaS regulation, EJOR 317(3) | exact method, explicit follower model; record A, *Leads not read* | read in full (arXiv v2) |
| 4 | Yao, Ma, Zhang 2026, MaaS as a multi-leader multi-follower variational inequality, TR-C 188 | same; record A, *Leads not read* | read in full (arXiv v1) |
| 5 | Gu, Cai, Han, Wang 2019, tri-level private road competition, EJOR 273(1) | same; record A, *Leads not read* | not read (closed access) |
| 6 | Mo, Liu, Tan, Yi, Liu 2024, subsidy allocation with a bus frequency setting game, trilevel, Transportation Science 58(3) | same; record A, *Leads not read* | not read (closed access) |

## Entries

### Work 1. Beck, Ljubić, Schmidt 2023: a survey on bilevel optimisation under uncertainty

**Bibliographic data.** Beck, Y., Ljubić, I. and Schmidt, M. (2023). *A survey on bilevel optimization under
uncertainty*. European Journal of Operational Research 311(2), 401–426. doi:10.1016/j.ejor.2023.01.008. Version of
record: open access, licence CC BY (OpenAlex record, 22 Dec 2026). Preprint: Optimization Online, posted 23 Jun 2022,
updated 21 Nov 2022 (`https://optimization-online.org/2022/06/8963/`).

**Evidence basis.** Not read (22 Dec 2026). Its full texts are PDFs only:
- the preprint PDF on Optimization Online (the only full-text link of its page);
- the version of record on ScienceDirect, which answered HTTP 403 to an automated request; not tried again.
- No arXiv version was found (search of arxiv.org, 22 Dec 2026). The arXiv paper 2211.16072 by the same authors,
  *A brief introduction to robust bilevel optimization*, is a different work (by its title and arXiv listing).

**Why it is still needed (metadata only).** The Optimization Online listing names, as topics, stochastic and robust
bilevel problems, limited observability and near-optimal decisions. These bear on decision (1), the best-response
rule. Nothing here is a finding about its content. See *Needs a download*.

### Work 2. Borrero, Prokopyev, Sauré 2019: sequential interdiction with incomplete information and learning

**Bibliographic data.** Borrero, J. S., Prokopyev, O. A. and Sauré, D. (2019). *Sequential interdiction with
incomplete information and learning*. Operations Research 67(1), 72–89. doi:10.1287/opre.2018.1773.

**Evidence basis.** Not read (22 Dec 2026). Its open full text is a PDF only:
- the copy in the NSF Public Access Repository (`https://par.nsf.gov/servlets/purl/10111181`; HTTP HEAD: PDF);
- the publisher's HTML on INFORMS PubsOnline answered HTTP 403 to an automated request; not tried again.
- No arXiv, SSRN or Optimization Online version was found (web search, 22 Dec 2026).

**Why it is still needed (metadata only).** Record B lists it as a leader who learns the follower's behaviour over
repeated play (Zare et al. 2020, §6). The INFORMS abstract describes a leader with partial information who learns
the follower's costs, resources and activities, with greedy and robust policies. This is the "learned" treatment of
the follower in the questions of this record. Nothing here is a finding about its content. See *Needs a download*.

### Work 3. Xi, Aussel, Liu, Waller, Rey 2024: single-leader multi-follower games for two-sided MaaS markets

**Bibliographic data.** Xi, H., Aussel, D., Liu, W., Waller, S. T. and Rey, D. (2024). *Single-leader multi-follower
games for the regulation of two-sided Mobility-as-a-Service markets*. European Journal of Operational Research
317(3), 718–736. Preprint arXiv:2106.02151, v1 3 Jun 2021, v2 17 Sep 2021 (the latest version on arXiv).

**Evidence basis.** Read in full in the arXiv HTML of v2 (`https://arxiv.org/html/2106.02151v2`), 22 Dec 2026:
abstract, §1–§6, Appendices 7–13, Tables 1–6 (rows rebuilt from the HTML cells). Exceptions: Figures 1–10 are images
(captions only); the reference list was searched only for the entries named below; the formula blocks of the
dual problems and of the sub-problems (Appendices 11.2 and 12) were skimmed. The version of record (EJOR 2024) was
not read: its differences from v2 are not known.

**Problem (§2–§3).** "MaaS" is Mobility-as-a-Service: one platform sells trips made of several modes.
- Leader: the MaaS regulator, who runs the platform. It sets two threshold prices (p for travellers, q for transport
  service providers, TSPs), accepts or rejects each bidder (binaries u_i, w_mn), and allocates mode times l_i^m
  (§2.3.1). One objective: its profit, revenue from travellers minus payments to TSPs (Eq. M.1).
- Followers: two groups. Each traveller i chooses its share x_i ∈ [0, 1] of demand bought on the platform, to
  minimise its cost (Eqs. T.1–T.4). Each TSP mn chooses its share y_mn ∈ [0, 1] of capacity supplied, to maximise
  its profit (Eqs. P.1–P.4).
- Coupling: the supply–demand gap Δ (Eq. 1), a leader variable tied to the followers' choices by (M.10). Waiting
  and idle times are linear (Eqs. 4a–4b) or quadratic (Eqs. 5a–5b) functions of Δ.
- The followers' problems depend only on leader variables, so the lower-level game splits into independent problems
  (Proposition 3.1).
- Deterministic. The regulator solves the game given the submitted bids (§2.2), and the network capacity is assumed
  known (§2.1). The model has no random parameter (my reading of §3). The instances are drawn at random (Appendix
  13.1), but each instance is solved as a deterministic problem.

**How a non-unique follower answer is treated.**
- Optimistic: the inner "max" in (M.1) picks, among the followers' optimal answers, the one best for the leader
  (§3.1.2, after Eq. M.1). Other rules are left to Aussel and Svensson (2018; 2019b; 2020) (same place).
- Linear case (SLMFG-L): the followers' optimal set does not depend on Δ (Proposition 3.2; proof in Appendix 8.1),
  and it may contain several answers (my reading: the follower objectives are linear in x_i and y_mn).
- Quadratic case (SLMFG-Q): each follower problem has a unique solution, by strict convexity (Proposition 3.3; proof
  in Appendix 8.2). Then no tie rule is needed.
- The algorithm accepts a follower as optimal when its objective is within ε = 10^-4 of the optimum (§4.2.1,
  Algorithm 1). My reading: a numerical tolerance, not a model of near-optimal followers; together with the
  optimistic objective, it lets the leader pick among answers within 10^-4 of the best.

**Method (§4).**
- Single-level reformulations: KKT conditions with complementarity (MPEC-L, MPEC-Q; Models 2.1–2.2) and strong
  duality (SD-L exact; SD-Q a relaxation, with McCormick envelopes for the products Δ·x_i and Δ·y_mn) (§4.1).
- Equivalence of the bilevel problem and its MPEC (Theorems 4.1–4.2). Hypotheses: linear or quadratic follower
  functions; for part b), b_i ≥ p_min for all travellers and β_mn ≤ q_max for all TSPs. The proof checks the
  hypotheses of Aussel and Svensson (2020, Theorems 3.3.8 and 3.3.11): differentiable and convex follower
  objectives, joint convexity of the follower constraints, a joint Slater condition and Guignard's condition
  (Appendix 10). The paper notes that such an equivalence usually fails without convexity and strong
  qualification conditions (§4.1.1, before Theorem 4.1).
- SD-B&B: a branch and bound that branches on the accept/reject binaries of sub-optimal followers, with three
  branching rules (SD-BP, SD-Diffob, SD-Wi) (§4.2, Algorithms 1–3). Benchmark: Bard and Moore (1990), which branches
  on complementarity conditions.

**Budget and results (§5, Tables 1–2, 6).**
- 20 groups of 20 random instances each, from 10 travellers and 5 TSPs to 200 travellers and 10 TSPs (Appendix
  13.1). Time limit 3 hours; CPLEX through Python (§5).
- SD-BP closed every reported instance to a gap of 0 or below 10^-6; its longest time was 7,572 s (MaaS-200-10,
  linear case, instance 2; Table 1). Bard and Moore found no feasible bilevel solution within 3 hours from 80 (linear)
  or 70 (quadratic) travellers on, in most reported instances (Tables 1, 2, 6).
- The paper states that SD-BP is 10 to 100 times faster than the benchmark (Observation 2; §6). My check: in Table 1,
  MaaS-200-10, instance 2, the ratio is at least 10,800/7,572 ≈ 1.4, since the benchmark stopped at the time limit.
  The claim holds for many rows, not for all.

**Several objectives.** None: one leader objective (Eq. M.1).

**Uncertainty.** None in the model. The paper names stochastic formulations of the uncertainty in supply and demand
as future research (§6).

**Software.** Python 3.7.4 and the CPLEX Python API (§5). No code link found in v2.

**For us (my reading).**
- Decision (1): the work uses the optimistic rule and needs no rule in its quadratic case, where answers are unique.
  It gives no evidence for or against the pessimistic ε-rule. Its tolerance of 10^-4 is numerical, not a modelling
  choice.
- Decision (2): the exact method needs an explicit follower model with linear constraints and linear or strictly
  convex objectives, so that the KKT or duality conditions characterise the follower's optimum (Theorems 4.1–4.2).
  The study's operator is a MATSim run: no explicit constraints, no gradients, no convexity. The method does not
  transfer.
- Decisions (3) and (4): nothing.
- Knobs and metrics: the leader here is a platform with prices and acceptance decisions, and one profit objective.
  It is not a municipality with several objectives.
- It does not solve the study's problem.

### Work 4. Yao, Ma, Zhang 2026: a MaaS system as a multi-leader multi-follower game, solved as one variational inequality

**Bibliographic data.** Yao, R., Ma, X. and Zhang, K. (2026). *Mobility-as-a-service (MaaS) system as a
multi-leader-multi-follower game: A single-level variational inequality (VI) formulation*. Transportation Research
Part C 188, 105703 (journal data from a TRID listing seen in a web search, 22 Dec 2026; record A gives the same; DOI
not checked). Preprint arXiv:2601.19880v1, 27 Jan 2026, the only version on arXiv. Affiliations: Technion and EPFL.
Funded by the Swiss National Science Foundation (Acknowledgments).

**Evidence basis.** Read in full in the arXiv HTML of v1 (`https://arxiv.org/html/2601.19880v1`), 22 Dec 2026:
abstract, §1–§6, Appendix A, Tables 1–5 (rows rebuilt from the HTML cells). Figures 1–12 are images (captions only).
The reference list was not read. The version of record (TR-C 2026) was not read; its differences from v1 are not
known.

**Problem (§2–§3).**
- Leaders: the MaaS platform (profit from origin–destination fares minus wholesale payments, Eq. 17), the service
  operators (fare revenue plus wholesale payments, Eq. 19a; capacities fixed), and a "virtual traffic operator" who
  sets link travel times so that link supply meets demand (Eq. 12; §3.2). Each leader has one objective.
- Followers: travellers, who choose mode (MaaS, non-MaaS, driving) and route by the perturbed utility Markovian
  choice model (PUMCM) (§3.1). Total demand is fixed (§3; §6).
- The wholesale capacity price c is exogenous: negotiated, then studied by sensitivity analysis (§3; §5.1.4).
- No regulator and no public objective. Traveller welfare and social welfare are reported as outputs only
  (Tables 2–3).

**How a non-unique or uncertain answer is treated.**
- Followers: the perturbation term makes each traveller's best response unique, with continuous sensitivities
  (Lemma 1, from Yao and Zhang 2025; Lemma 2, Eq. 7; the note after Eq. 11). The randomness of choice is the perturbation itself, an
  "unknown stochasticity in choice behaviors" (§3.1). So no tie rule is needed at the lower level.
- Leaders: each leader's problem is replaced by its first-order VI condition (Eqs. 18, 20). The paper states that
  (17) and (18) are not equivalent, because (17) is non-convex; every solution of (17) satisfies (18) (§3.3, after
  Eq. 18). So the equilibrium is a stationarity concept, not a guarantee that each leader optimises (my reading).
- Equilibria: one exists for every wholesale price c (Proposition 2). Hypotheses: travel times bounded
  (Assumption 1); a price bound M_p at which demand elasticities are approximately zero (Assumption 2). The proof uses
  continuity of the VI map G and a convex compact feasible set (Nagurney 2008, Theorem 1).
- The equilibrium is not unique in general, because G is non-monotone (§4.1, after Proposition 2). Local uniqueness
  is checked numerically: 150 runs from initial points shifted by 1 %, 5 % or 10 % ended within 2 × 10^-4 (ℓ2 norm)
  of the baseline equilibrium (§5.1.2, Figure 5). Equilibrium selection is left to future work (§6).
- Uncertainty in demand or supply: none. Elastic and heterogeneous demand is future work (§6).

**Method (§4.2, Algorithm 1).** The extragradient method of Korpelevich on the single VI (Eqs. 24–25). Each
iteration solves the travellers' PUMCM twice and uses closed-form link flows and their sensitivities (Eqs. 8–11).
Convergence is proven only for (pseudo)monotone VIs; here the step size is tuned by trial (§4.2).

**Budget and results (§5).**
- Small network (8 nodes, 11 road links, 2 transit lines, 3 origin–destination pairs, 1,000 trips): the residual
  falls below 10^-2 within 500 iterations and below 10^-6 after 2,800 iterations (§5.1.2, Figure 4).
- Sioux Falls network extended with 3 transit lines: 76 base links become 11,018 links in the multi-modal network
  (§2). No computing time is reported for it (my search of the text). The abstract and §6 still say that the case
  validates "the scalability" of the algorithm; §5 says it "aims to demonstrate" it.
- Findings: MaaS lowers the share of driving (by 1.2 points on the small network, by 8.2 points on Sioux Falls) and
  raises operator profits (Tables 2–3). On the small network, all operators gain against the case without MaaS for
  c ≥ 1.2, read graphically from Figure 7 (§5.1.4).
- My check: §5.1.2 defines the residual as the ℓ2 norm of the change of the leaders' variables between iterations;
  Appendix A defines it as ‖y − P_Ω(y − αF(y))‖. The two differ.

**Several objectives.** Several leaders, each with one objective. The "Pareto-improving regime" is a range of the one
exogenous parameter c in which every operator gains against the case without MaaS, found by a sweep (§5.1.4). It is
not a Pareto front of a decision-maker.

**Software.** Python and PyTorch 2.1, with GPU support (§5). No code link found in v1.

**For us (my reading).**
- Decision (1): the work avoids ties at the lower level by a perturbed (random-utility) response, which is unique.
  Our follower is one profit-maximising operator whose profit we only observe through noisy runs; the device does
  not apply to it. The work offers no tie rule and no pessimistic concept for its leaders.
- Decision (2): the method needs an explicit network model with closed-form, differentiable flows and
  sensitivities. MATSim gives neither. The method does not transfer.
- Decisions (3) and (4): nothing.
- Knobs and metrics: one idea transfers as a question, not as a method: whether the municipality's constraints G
  should include "no stakeholder worse off than without robotaxis", as in the regime of §5.1.4.
- It does not solve the study's problem.

### Work 5. Gu, Cai, Han, Wang 2019: a tri-level model of private road competition with traffic equilibrium

**Bibliographic data.** Gu, Y., Cai, X., Han, D. and Wang, D. Z. W. (2019). *A tri-level optimization model for a
private road competition problem with traffic equilibrium constraints*. European Journal of Operational Research
273(1), 190–197. doi:10.1016/j.ejor.2018.07.041. Online 2 Aug 2018.

**Evidence basis.** Not read (22 Dec 2026). No open full text was found:
- OpenAlex marks it closed access; its only other location, the NTU repository (DR-NTU, handle 10356/141180), lists
  a submitted version but shows no file on its page (fetched 22 Dec 2026).
- A Kyoto University repository link (`.../dspace/bitstream/2433/231819/1/2027-04.pdf`), seen in a web search, now
  answers with a short HTML page without content. Its relation to this paper is unknown.
- The version of record is on ScienceDirect, which refuses automated requests (HTTP 403 for work 1); not tried.

**Why it is listed (metadata only).** Record A carries it from He et al. 2026b (§I-A) as an exact method with an
explicit follower model. The abstract, seen through search results, describes three levels: a government that sets
a toll for social welfare, private firms that choose capacity and tolls, and users in deterministic user
equilibrium, solved by a heuristic. Nothing here is a finding about its content. See *Needs a download*.

### Work 6. Mo, Liu, Tan, Yi, Liu 2024: subsidy allocation with a bus frequency setting game, trilevel

**Bibliographic data.** Mo, P., Liu, Z., Tan, Z., Yi, W. and Liu, P. (2024). *Subsidy allocation problem with bus
frequency setting game: A trilevel formulation and exact algorithm*. Transportation Science 58(3), 639–663.
doi:10.1287/trsc.2023.0037. Online 29 Mar 2024 (OpenAlex record, 22 Dec 2026).

**Evidence basis.** Not read (22 Dec 2026). No open full text was found:
- OpenAlex marks it closed access, with the publisher's page as its only location.
- The PolyU research portal answered HTTP 403 to an automated request; INFORMS PubsOnline did the same for work 2.
- No arXiv, SSRN or Optimization Online version was found (web search, 22 Dec 2026).

**Why it is listed (metadata only).** Record A lists it among the works that cite Dandl et al. 2021 (OpenAlex). The
abstract, seen through search results, describes three levels: a government that allocates subsidies, bus
operators that set frequencies for profit, and passengers who choose routes; the model becomes a mixed-integer
program with quadratic constraints, solved exactly, with a case study of Suzhou. Nothing here is a finding about
its content. See *Needs a download*.

## Entries from the downloaded PDFs (22 Dec 2026)

The PDFs were approved by the user and downloaded on 22 Dec 2026, one folder per work in `data/literature/`. Read from
their text layers (`pdftotext -layout`); pages were rendered where the text layer garbles a formula. Page numbers are
those of the PDF file.

### Work 1 (PDF round). Beck, Ljubić, Schmidt 2023: a survey on bilevel optimisation under uncertainty

**Bibliographic data.** As in the entry *Work 1* above. The file read is the Optimization Online preprint
`bilevel-under-uncertainty-survey-preprint-2.pdf` (707,100 bytes, 56 pages), dated "November 19, 2022" on p. 1. My
reading: this is the update of 21 Nov 2022. The version of record (EJOR 311(2), 2023) was not read; its differences
from the preprint are not known.

**Evidence basis.** Read in part, 22 Dec 2026:
- read in full: pp. 1–29 (abstract; §1; §2, the problem with data and decision uncertainty; §3.1–§3.5: stochastic,
  robust, near-optimal followers, limited observability, solution concepts between optimistic and pessimistic);
  p. 32 (opening of §4.2); pp. 36–43 (§4.2.2, §4.2.3, §4.3, §5);
- read for structure only (headings, and a search for "pessimis", "near-optimal", "existence", "multi-objective",
  "learn", "toll", "transport", "simulat"): §4.1 (energy, pp. 29–32) and §4.2.1 (stochastic interdiction, pp. 32–36);
- references (pp. 43–56): searched only for the entries named below;
- Figures 1–6: text layer only. Page 9 rendered to check Problem (9).

**Problem (§2, Eqs. (1)–(2), p. 4).** A survey. Leader: min_{x∈X} F(x, y) s.t. G(x, y) ≥ 0, y ∈ S(x). Follower:
min_{y∈Y} f(x, y) s.t. g(x, y) ≥ 0, with solution set S(x). Constraints are written "≥ 0"; the study writes G ≤ 0.
One leader objective throughout. Two kinds of uncertainty (§2.1–§2.2): data uncertainty (uncertain parameters) and
decision uncertainty (the leader is unsure of the follower's answer, or the follower cannot observe the leader's
decision exactly).

**How a follower answer that is not unique, inexact or uncertain is treated.**
- ε-optimal follower (§2.2, p. 9; §3.3, p. 22): S(x, ε) = {y ∈ Y : g(x, y) ≥ 0, f(x, y) ≤ φ(x) + ε}, ε > 0, with
  φ(x) = min_{y∈Y} {f(x, y) : g(x, y) ≥ 0}. The inequality is non-strict, as in the study's BR_ε.
- Pessimistic ε-rule with protected constraints, Problem (9) (p. 9):

      min_{x∈X} max_{y∈S(x,ε)} F(x, y)   s.t.   G(x, ŷ) ≥ 0  ∀ŷ ∈ S(x, ε).

  The survey states that (9) "can be reformulated as a specific instance" of the pessimistic problem of Wiesemann
  et al. 2013 (p. 9). It gives no result on (9).
- Near-optimality robustness (§3.3, p. 22): Besançon et al. 2019 keep the objective at an optimal answer
  z ∈ S(x, 0) and protect only the constraints, min{G(x, y) : y ∈ S(x, ε)} ≥ 0. KKT reformulation for a convex
  follower; a method for the linear case; 1,200 random linear instances with up to 20 variables and 20 constraints
  per level. Besançon et al. 2021: "under suitable assumptions", the robust version stays in the complexity class
  of the problem without uncertainty (p. 22). Record C2 (S2) reads the 2024 version of the first paper.
- α-pessimistic problem (§3.3, pp. 22–23), Zare, Özaltın, Prokopyev 2018: S_α(x) = {y ∈ Y : f(x, y) ≤ αφ(x) +
  (1 − α)U, g(x, y) ≥ 0}, with U an upper bound of the follower's objective and α ∈ [0, 1], and
  min_{x∈X} max_{y∈S_α(x)} F(x, y). α = 1 gives the standard pessimistic problem; α = 0 the min-max problem.
  Hypotheses: no coupling constraints; F, f and g affine; integer leader variables allowed. My reading: an ε-rule
  with the x-dependent tolerance ε(x) = (1 − α)(U − φ(x)).
- Inexact follower (§3.3, pp. 23–24): Zare, Prokopyev, Sauré 2020 (record B, work 6): a known finite set H of
  follower methods; the worst case min_{x∈X} max_{h∈H} F(x, y_h), a Γ-robust variant, and the expected value
  Σ_{h∈H} p_h F(x, y_h). Shi et al. 2020: a k-optimal follower (local optima) gives lower and upper bounds.
- ε-feasible followers (§3.1.4, p. 17; §3.3, p. 23): ε-feasible bilevel solutions "can be arbitrarily far away" from
  the exact optimal solution (Beck, Schmidt et al. 2022, p. 23). With a convex black-box chance constraint in the
  lower level, met only up to a tolerance ε > 0, nothing seems provable about the leader's value (Heitsch et al.
  2022, p. 17).
- Security games (§3.3, p. 23; §3.4, pp. 24–25): Pita et al. 2008–2010 let each follower type play an ε-optimal
  strategy; the leader takes the worst case, with a prior over the types and with limited observability.
- Rules between optimistic and pessimistic (§3.5, pp. 26–29): the strong-weak problem
  min_{x∈X̄} [β min_{y∈S(x)} F(x, y) + (1 − β) max_{y∈S(x)} F(x, y)], β ∈ [0, 1] (p. 27); weights p_j(x) over a finite
  S(x), or a measure μ_x on S(x) (Mallozzi and Morgan 1996, p. 27); a decision-dependent β(x) (Jia, Wan et al. 2011)
  and the leaders' beliefs (Salas and Svensson 2020) (p. 28); side payments (Jia and Zheng 2013, pp. 28–29). Such
  concepts exist only without coupling constraints (§3.5, p. 27; §5 (vii), p. 42), and methods only for linear
  problems (§3.5, p. 28; §5 (vii), p. 43).
- Learned follower (§3.2, p. 20; §3.4, p. 26; §4.2.3, p. 38): Borrero et al. 2016, 2019, 2022: repeated games in
  which the leader learns the follower's unknown costs from observed responses, with bounds on "time stability".
  Molan and Schmidt 2022: the leader does not know the follower's problem and learns the best-response function by
  a neural network from past data of the same game.
- Limited observability (§2.2, p. 9; §3.4, pp. 24–26): the follower perceives x̄ ∈ 𝒳(x) and answers robustly. My
  reading: not the study's case, because the operator observes the policy.

**Existence results.** The survey states no theorem with its hypotheses. In the parts read:
- Loridan and Morgan 1989 use ε "as a regularization parameter" to prove existence (§3.3, p. 22). The survey does
  not say whether their ε-set is strict. It means *ε-regularized two-level optimization problems* (reference list). For
  the ε-sets, Caruso et al. 2020 (p. 15) credit two other papers of the same authors: one of 1989 for the non-strict
  set and one of 1992 for the strict set (record L3, W3; added 30 Dec 2026).
- Aboussoror and Loridan 1995: sufficient conditions for existence of strong-weak solutions in finite dimensions; a
  sequence of ε-optimal solutions converges to an optimal solution, under sufficient conditions (§3.5, pp. 27–28).
  Aboussoror, Adly et al. 2017: infinite dimensions, without convexity (p. 28).
- Stochastic problems: existence through continuity and compactness. Christiansen et al. 2001 use inf-compactness
  (lower semicontinuity and bounded level sets of the leader's objective) (§3.1.1, pp. 12–13). Ivanov 2018: a lower
  semicontinuous loss, so a solution exists if the leader's feasible set is non-empty and bounded (p. 15).
  Claus 2021c: the sufficient conditions are the same for the optimistic and the pessimistic problem, unlike the
  deterministic case (§3.1.3, p. 16). Claus 2021b and Burtscheidt, Claus, Conti et al. 2021: continuity results that
  also cover the pessimistic case, then existence under "classic compactness assumptions" (pp. 16–17).
- No existence result for Problem (9), or for a pessimistic problem with coupling constraints (my search of the parts
  read).

**Results on tolerances.** At the follower: S(x, ε) (pp. 9, 22) and S_α(x) (p. 23). At the leader: only the
ε-optimal sequences of Aboussoror and Loridan (p. 28). Example 3 (p. 10; Figure 5 left, p. 11; ε = 0.5): the
ε-optimal follower shifts the leader's constraints and shrinks the bilevel feasible set.

**Several objectives.** None in the parts read. "multi-objective" appears once, for a supply-chain problem with
stochastic demand (Roghanian et al. 2007; §4.3, p. 41), without detail. No set order is discussed.

**Uncertainty and timing.** Most stochastic works take the timing leader → uncertainty → follower, a risk-neutral
leader and no coupling constraints (§2.1, p. 5; §5 (i), (ii), (viii), pp. 41–43). The timing leader → follower →
uncertainty, (17) on p. 14, "still is a rather open field" (§5 (viii), p. 43).

**Budget and results.** None of its own. No work in the parts read has a simulator or a noisy black box at the lower
level. The nearest is Heitsch et al. 2022: a convex black-box constraint with function and gradient oracles, solved
by outer approximation (p. 17).

**For us (my reading).**
- Decision (1): Problem (9) is the study's rule for k = 1. Take f = −Π and the constraints −G ≥ 0. Then
  S(x_M, ε) = BR_ε(x_M), the objective is the worst F over BR_ε(x_M), and G must hold on all of BR_ε(x_M). The
  survey ties (9) to Wiesemann et al. 2013 (p. 9). This agrees with record C2 (S2: C-NRB with δ = ε; S3).
- Decision (1): the pessimistic ε-rule is established in two literatures: near-optimality robustness (Besançon et
  al.) and α-pessimistic or ε-optimal follower types (Zare, Özaltın, Prokopyev 2018; Pita et al. in security games)
  (pp. 22–23). None of them has several leader objectives.
- Decision (1), fallback: an inexact or ε-feasible follower answer can mislead the leader without bound (p. 23;
  p. 17). This is the risk of the fallback "best evaluated operator point". It agrees with Zare et al. 2020 (record B,
  work 6).
- Decision (1), variants: every rule between optimistic and pessimistic reported here (strong-weak β, weights on
  S(x)) lacks coupling constraints and has methods only for linear problems (p. 27; pp. 42–43). The study's G depends
  on x_O, so such a variant would be new.
- Existence: no theorem for (9). The survey points to Loridan and Morgan 1989 (p. 22), already a lead of record C2.
  The question of C2, whether the strict set {Π > max Π − ε} is needed, is answered since 30 Dec 2026: the strict set
  gives existence for k = 1 without convexity, while the theorem read for the non-strict set also needs a strictly
  quasiconcave profit (Caruso et al. 2020, Proposition 3.1, p. 22: record L3; Wiesemann et al. 2013, Proposition 3.1,
  p. 365: record L2).
- Noise: in the study, Π, F and G are expectations over the seed, and the operator answers the expected profit. In
  the survey's terms this is the timing (17) with risk-neutral players, which reduces to a deterministic bilevel
  problem in the expected functions. The study's difficulty is to estimate these functions from noisy runs; the
  survey reports no such case. The learning works (Borrero et al.; Molan and Schmidt 2022) are the nearest.
- Decisions (2)–(4): nothing. Every method surveyed needs an explicit model (KKT conditions, duality, mixed-integer
  reformulations, decomposition).
- It does not solve the study's problem.

### Work 2 (PDF round). Borrero, Prokopyev, Sauré 2019: sequential interdiction with incomplete information and learning

**Bibliographic data.** As in the entry *Work 2* above. The file read is the copy of the NSF Public Access Repository
(604,868 bytes, 42 pages): the main text (pp. 1–30) and the online supplement as Appendix A (pp. 31–42). My reading:
an author's manuscript after peer review, because p. 28 thanks the associate editor and two referees, and the file has
no journal layout. The version of record (Operations Research 67(1), 2019) was not read.

**Evidence basis.** Read in full, 22 Dec 2026: pp. 1–42 (abstract; §1–§8; references; Appendix A with the proofs of
Lemmas 1–2 and Propositions 2 and 6, the semi-oracle algorithm, and the MIP for the policies). Tables 1–4 read from the
text layer. Page 17 rendered: the text layer drops the tildes and the signs "≠" and "∉" in Lemma 1 and Theorem 2.

**Problem (§2, Eqs. (1)–(2), pp. 5–7).**
- Leader (the interdictor): resource levels x ∈ X = {x ∈ ℤ^k_+ × ℝ^{|I|−k}_+ : Hx ≤ h}. Follower: y(x) ∈
  argmin{cᵀy : y ∈ Y(x)}, with Y(x) = {y ∈ ℤ^b_+ × ℝ^{|A|−b}_+ : Fy + Lx ≤ f} (Eq. (1)).
- Full-information problem (Eq. (2)): z* = max_{x,y} cᵀy s.t. Hx ≤ h, y ∈ argmin{cᵀy′ : y′ ∈ Y(x)}. A max–min
  (zero-sum) interdiction problem: the leader's one objective is the follower's cost. No leader constraint on y.
- Repeated play over the periods 𝒯 = {0, 1, …, T} (p. 6). The follower knows his problem and answers optimally in
  every period. The leader knows only some activities A^t, resources I^t and constraints, and knows the cost vector
  only through a polyhedron 𝒰^t = {ĉ : G^t ĉ ≤ g^t} (Assumptions A1–A2, p. 7). A3: H, h ≥ 0. A4: Lx ≤ f ∀x ∈ X, so
  the follower's problem is never trivially infeasible (p. 7).
- §4 (pp. 19–22), the "matrix model": c known, the constraint matrix F uncertain in a polyhedron.
- Deterministic: no noise in the follower's answer or in the feedback (my search of the text).

**Feedback (Definitions 2–3, pp. 12–13).** Standard: the leader observes the follower's total cost z^t, the activities
he performs, and their constraints. Value-Perfect: also the costs c_a of the activities performed. Response-Perfect:
also their levels y_a^t. Note: Beck et al. 2023 (p. 38) describe standard feedback as the objective value only.

**The leader's criterion (§2.1, pp. 9–11).** Time-stability: τ^π(D⁰, D) := min{t ∈ 𝒯 : z^{s,π} = z* ∀s ≥ t} (p. 10).
A policy π* is weakly optimal if π* ∈ argmin_{π∈Π} max_{(D⁰,D)∈𝒢_s} τ^π(D⁰, D) for every instance size s = (n, n⁰)
(Eq. (4), p. 10). Remark 1 (p. 11): R^π_t ≤ U τ^π, with U ≥ z* − z^{s,π}, so a bound on time-stability bounds the
regret.

**How the uncertain follower is treated.**
- Greedy and robust policies Λ (Definition 4, p. 14): for t ≤ ξ^λ, x^{t,λ} ∈ argmax{z^t_R(x) : x ∈ X^t}, with
  z^t_R(x) := min_{y∈Y^t(x)} max_{ĉ∈𝒰^t} ĉᵀy (p. 13), the follower's cost in his worst case. ξ^λ is the first period in
  which the observed cost equals z^{t,*}_R = max_x z^t_R(x); from then on the policy repeats its solution.
- My reading: in this zero-sum game the worst case for the follower is the best case for the leader. So the "robust"
  policy is optimism under uncertainty, as in upper-confidence-bound methods. The 2016 paper called these policies
  "greedy and pessimistic" (p. 14), pessimistic from the follower's side.
- Non-unique follower answers: no tie rule. The results hold for whichever optimal y^t the follower implements (p. 7).
  My reading: the leader's payoff is the follower's optimal value, the same for every optimal y^t.

**Results, with their hypotheses.**
- Theorem 1 (p. 15), standard feedback, λ ∈ Λ: z^{t,λ} ≤ z* ≤ z^{t,*}_R and τ^λ ≤ ξ^λ. So the observed equality
  z^{t,λ} = z^{t,*}_R certifies that the current solution is optimal for the full-information problem, "in real-time"
  (p. 16). If z^{t,λ} < z^{t,*}_R, standard feedback alone gives no conclusion (p. 16).
- Proposition 1 (p. 16): if 𝒰^t = {c^t} and y^t_a = 0 ∀a ∉ A^t, then ξ^λ ≤ t, hence τ^λ ≤ t.
- Lemma 1 and Theorem 2 (p. 17), Value-Perfect: if z^{t,λ} < z^{t,*}_R, then Ã^{t+1} ∖ Ã^t ≠ ∅, with Ã^t the
  activities whose cost is known; and τ^λ ≤ ξ^λ ≤ |A ∖ Ã⁰|. Proposition 2 (p. 18; proof pp. 31–32): for every size
  s = (n, n⁰), max_{(D⁰,D)∈𝒢_s} τ^λ(D⁰, D) ≤ n, and λ is weakly optimal: for every policy π some instance of size s has
  τ^π ≥ n.
- Lemma 2, Theorem 3 (p. 18) and Proposition 3 (p. 19), Response-Perfect: with no new activity, dim(𝒰^{t+1}) <
  dim(𝒰^t); τ^λ ≤ ξ^λ ≤ dim(𝒰⁰) + |A ∖ A⁰|; weak optimality as above.
- Matrix model: Propositions 4–5 (p. 21) carry over Theorem 1, Proposition 1 and Theorem 2. Under Response-Perfect
  feedback a bound needs more: all lower-level constraints are equalities, or the leader observes a slack
  (Proposition 6, p. 22; proof pp. 33–36).
- "exploitation always implies exploration" while the leader decides robustly (p. 17; §7, p. 28). Another treatment
  of the uncertainty may reveal nothing new (p. 17).
- Limits stated by the authors (§7, p. 28): in general bilevel programs, not max–min, Theorem 1 and Lemmas 1–2 fail
  for these policies. Then there is no certificate, and a mismatch between expected and observed cost need not reveal
  new information.
- Existence: not studied. Lemma 9 assumes that z^t_R(x) has an optimal solution ∀x ∈ X^t (p. 40).
- Tolerances: none. Time-stability needs the exact equality z^{s,π} = z* (p. 10).

**Method (Appendix A.3, pp. 40–42; §5).** Each period, x^{t,λ} solves a single-level MIP: the robust LP counterpart by
duality, then the KKT conditions linearised with big-M constants (Lemma 9). With discrete leader variables, a
strong-duality MILP is used in §6 (p. 42). Problem (6) is NP-hard in general (p. 24). A "semi-oracle", which knows
everything but uses only revealed resources, gives a lower bound on time-stability: problem (12), NP-hard, solved as a
MIP (§5, pp. 22–23; Appendix A.2, pp. 36–40).

**Budget and results (§6, pp. 23–27).**
- Instances: knapsack attacker–defender problems; 15 assets; the attacker disables at most 3 per period; two follower
  budget constraints; hypercube or simplex uncertainty sets on profits, constraints or both; 5, 10 or 15 activities
  known at the start; T = 20 periods; 30 random instances per configuration (pp. 24–25).
- Mean time-stability (Tables 1–4, p. 26): policies Λ 1.17 to 7.80 periods; analytical-centre benchmark 2.53 to
  19.33; random benchmarks often near 21, the value given when no optimum is found by T; semi-oracle 0 to 1.47.
- Value-Perfect feedback gave faster learning than Response-Perfect; the initial information had no significant
  effect here (p. 27).
- My check: p. 25 sets τ^π = T + 1 = 21 with T = 20; p. 27 writes "τ^π = T = 21". A slip of notation only.

**Several objectives.** None: one leader objective, the follower's cost.

**For us (my reading).**
- Decision (1): the work treats an uncertain follower by learning his data, not by a tie rule or a tolerance. The
  follower answers exactly, without noise. It says nothing on the pessimistic ε-rule, on existence or on set orders.
- Decision (2): the nearest idea to the study's inner search. The leader learns the follower's problem from observed
  responses, and an optimistic estimate both guides the choice and certifies optimality (Theorem 1, p. 15). The
  study's inner search learns Π(x_M, ·) from noisy runs with a Gaussian process (record B). With noise, an observed
  equality cannot certify; a confidence bound must replace it.
- The guarantees rest on the zero-sum structure; the authors state that they fail for general bilevel programs (§7,
  p. 28). The municipality's objectives F differ from the operator's profit Π, so the results do not transfer.
- Decisions (3) and (4): nothing. Its periods are exact responses of a linear follower, not noisy simulation runs.
- It does not solve the study's problem.

## Checks by the main session (22 Dec 2026)

- PDF round: Beck, Ljubić, Schmidt 2023, p. 9, Problem (9): min over x of the max of F over S(x, ε), subject to
  G(x, ŷ) ≤ 0 for all ŷ in S(x, ε): the study's rule for one leader objective. Holds.
- The lead arXiv:1908.04040 (Besançon, Anjos, Brotcorne) is read in record C2 (source S2) and checked there.
- Works 3 and 4 change no decision, so no claim of theirs is load-bearing; their claimed defects (the speed-up of Xi
  et al., the two residuals of Yao et al.) are this agent's checks, not checked by the main session.

## Answer for the main agent

1. No work read solves the study's problem. Works 3 and 4 (read in full) are deterministic equilibrium models with
   explicit follower models and one objective per leader. Neither has a noisy simulator, a leader with several
   objectives, or leader constraints that must hold over a set of follower answers.
2. Two of the six works could not be read: works 5 and 6 are closed access, in *Needs a download*. (PDF round) Works
   1 and 2 were read from the downloaded PDFs: work 1 in part (pp. 1–29, 32, 36–43), work 2 in full.
3. Decision (1), tie rule: work 3 uses the optimistic rule for non-unique follower answers (§3.1.2, after Eq. M.1).
   In its quadratic case, strict convexity makes each answer unique, so no rule is needed (Proposition 3.3). This is
   the usual default. It gives no argument against the pessimistic rule.
4. Decision (1), near-optimal answers: no work read models near-optimal followers. Work 3 accepts a follower within
   10^-4 of its optimum (§4.2.1). With the optimistic objective, this is an optimistic ε-rule with a numerical ε, not
   a modelling choice (my reading).
5. Decision (1), uncertainty: work 4 makes the lower level unique by a random-utility perturbation of the travellers'
   choices (Lemmas 1–2). It does not treat a follower known only through noisy runs, as our operator is.
6. Work 4's equilibria are stationary points of non-convex leader problems (§3.3, after Eq. 18). They are not
   unique in general (§4.1); local uniqueness is shown only numerically (§5.1.2). Record A reports an ε-stationary
   equilibrium for He et al. 2026b; if that concept is also a first-order one, the same caveat applies (my reading;
   not checked in He et al.).
7. Decision (2): the exact methods need explicit follower models. Work 3 needs linear constraints and linear or
   strictly convex quadratic objectives, so that the KKT or duality conditions characterise the follower's optimum
   (Theorems 4.1–4.2). Work 4 needs closed-form, differentiable flows and sensitivities (Eqs. 7–11). MATSim gives
   neither. This confirms the surrogate-based nested search.
8. Work 3 states that a bilevel game and its KKT reformulation usually have different solutions without convexity
   and strong qualification conditions (§4.1.1, before Theorem 4.1). This closes a KKT or gradient route for us.
9. Decisions (3) and (4): nothing new. The budgets of the exact methods (at most 7,572 s of CPLEX for 210
   followers, work 3, Table 1; 2,800 extragradient iterations, work 4, §5.1.2) do not compare with simulation runs.
10. A question for the owners of the constraints G (my reading): work 4 finds the range of one exogenous price in
    which every stakeholder gains against the case without MaaS (§5.1.4). The municipality could ask the same of
    robotaxis, as a constraint in G. This is a modelling choice, not a finding.
11. The decisions of 11 Dec 2026 stand: nothing read changes them.
12. Decision (1): Besançon, Anjos, Brotcorne, arXiv:1908.04040, keeps the leader's solution feasible when the
    follower deviates slightly from its optimum: the constraint rule of Q_ε (G ≤ 0 for every x′_O ∈ BR_ε(x_M)).
    Record C2 reads it as source S2 (in part; constraint (3e), "near-optimality robustness"), and the main session
    checked it there (*Checks by the main session (22 Dec 2026)*).
13. (PDF round) Works 5 and 6 are low priority: by their abstracts, they are exact methods with explicit models, like
    works 3 and 4.
14. (PDF round) Work 1 confirms decision (1). Its Problem (9) (p. 9) is the study's rule for k = 1: the worst
    objective over the ε-optimal answers S(x, ε) = {y : g(x, y) ≥ 0, f(x, y) ≤ φ(x) + ε}, and the leader's
    constraints for every answer in S(x, ε). The survey ties (9) to Wiesemann et al. 2013. The pessimistic ε-rule is
    also used in the α-pessimistic problem (Zare, Özaltın, Prokopyev 2018) and in security games (Pita et al.)
    (pp. 22–23). In the pages read, the survey reports no work with several leader objectives, and no existence
    theorem for (9); the records L1, L2 and L3 hold the results on existence. Inexact or ε-feasible follower answers can
    mislead the leader without bound (p. 23): the risk of the fallback "best evaluated operator point". Rules between
    optimistic and pessimistic exist only without coupling constraints (p. 27; §5 (vii), p. 42), so they do not cover
    the study's G.
15. (PDF round) Work 2 changes no decision. Its leader learns the follower's unknown costs from exact responses in a
    repeated zero-sum game. Her robust estimate is optimistic for her: it guides the choice, forces new information,
    and certifies optimality when the observed cost meets it (Theorems 1–2, pp. 15–17). This takes at most |A| periods
    in the worst case, and 1.17 to 7.80 periods on average in its tests with 15 activities (Tables 1–4, p. 26). The
    authors state that these guarantees fail for general bilevel programs (§7, p. 28), and the paper has no noise. My
    reading: the same principle, optimism under uncertainty, drives the upper-confidence-bound searches of record B;
    work 2 adds no evidence for noisy or non-zero-sum games.

## Leads not read

Read in the second round (22 Dec 2026): Besançon, Anjos, Brotcorne, *Robust bilevel optimization for near-optimal
lower-level solutions*, arXiv:1908.04040 (record C2, source S2, read in part: abstract, §1, §2, §6, §7, from the
arXiv HTML of v11; checked there by the main session). Read on 30 Dec 2026, both in full, in record L3: Beck, Ljubić,
Schmidt, *A brief introduction to robust bilevel optimization*, arXiv:2211.16072 (W1); Beck, Bienstock, Schmidt,
Thürauf, *On a computationally ill-behaved bilevel problem with a continuous and nonconvex lower level*,
arXiv:2202.01033 (W2).

Only leads that bear on a decision. Metadata only; nothing below is a finding.

| Lead | Where seen | Why it may matter | Access |
|---|---|---|---|
| (PDF round) Borrero, J. S., Prokopyev, O. A., Sauré, D. (2022), *Learning in sequential bilevel linear programming*, doi:10.1287/ijoo.2021.0063 | work 1, §3.2 (p. 20) and §4.2.3 (p. 38); its reference list names INFORMS Journal on Computing, but the DOI prefix "ijoo" points to INFORMS Journal on Optimization (my reading) | work 1 describes a leader who learns the follower's objective coefficients from responses in optimistic linear bilevel problems, not only max–min ones (p. 20). Work 2 leaves exactly this case open (§7, p. 28): learning BR_ε from runs, decisions (1) and (2) | INFORMS; not tried |
| (PDF round) Molan, I., Schmidt, M. (2022), *Using neural networks to solve linear bilevel problems with unknown lower level*, technical report, Optimization Online (2022/07/8972) | work 1, §3.4 (p. 26) and reference list | a leader who does not know the follower's problem and learns the best-response function from past data of the game (p. 26): the study's situation with an exact, not noisy, follower; decision (2) | Optimization Online; format not checked |
| (PDF round) Zare, M. H., Özaltın, O. Y., Prokopyev, O. A. (2018), *On a class of bilevel linear mixed-integer programs in adversarial settings*, J. Glob. Optim. 71, 91–113, doi:10.1007/s10898-017-0549-2 | work 1, §3.3 (pp. 22–23) | the α-pessimistic problem: a tolerance relative to the follower's range, f ≤ αφ + (1 − α)U; a variant of the study's ε, decision (1) | Springer; no open copy found on 30 Dec 2026 |

## Needs a download

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| Work 5. Gu, Cai, Han, Wang 2019, tri-level private road competition | https://doi.org/10.1016/j.ejor.2018.07.041 | not known: ScienceDirect refuses automated requests | closed access; ETH licence not checked | low priority: by its abstract, an explicit-model method; only to confirm that it gives nothing to the decisions |
| Work 6. Mo, Liu, Tan, Yi, Liu 2024, subsidy allocation with a bus frequency setting game | https://doi.org/10.1287/trsc.2023.0037 | not known: INFORMS PubsOnline refuses automated requests | closed access; ETH licence not checked | low priority, as work 5 |
