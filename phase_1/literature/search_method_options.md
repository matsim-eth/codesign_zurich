# Search method: options from the literature

Status: written 11 Dec 2026 from the reading records A, A2, B, C and D of this folder, including the eight works
read from local PDFs on 11 Dec 2026. The main session checked the load-bearing claims of each record against its
sources on 11 Dec 2026. The decisions of the Jira epic *Search method* were taken on 11 Dec 2026 (section
*Decisions taken*). On 22 Dec 2026, the sections *Is the problem already solved?*, *Works read from local PDFs* and
*Leads not read* were updated from the second-round records A3, A4, A5, B2, B3, C2, C3, D2 and L1. Each of them
names, in its section *Checks by the main session (22 Dec 2026)*, the claims that the main session checked. On
29 Dec 2026 (Jira ZRT-81, review of pull request #6), the section *Is the problem already solved?* was corrected:
it states the assumption (A); the row of MO-BBO follows record B2; the line on one leader objective says that B3
read its source in part. On 30 Dec 2026 (Jira ZRT-35), the third round added twenty works on the pessimistic rule,
the uncertainty about the follower, the margin of the constraints, the noise of a run and the pricing of congestion
(records C4, L2, L3, L4, L5, D3, D4, D5, A6 and A7). It updated *Is the problem already solved?*, *Decision 1*, *Works
read from local PDFs* and *Leads not read*, and added *The noise of a run*.

Notation as in `phase_1/scoping.tex`, *Target*: municipality x_M, operator x_O, profit Π, objectives F (k = 4),
constraints G, ε-best responses BR_ε, worst answers W_ε, fronts of worst outcomes O_ε, feasible policies Q_ε, front
of policies P_ε.

## Decisions taken (Lorenzo, 11 Dec 2026)

- **Best response:** the ε-rule with the pessimistic tie rule. The target is the Pareto front of policies: each
  policy is judged by its front of worst outcomes O_ε(x_M), and policies are compared in the worst-case set order
  (`scoping.tex`, *Target*).
- **Method:** a nested search with one shared profit model (`spec.tex`, *Search driver*).
- **Libraries:** BoTorch, in our own loop.
- **Budget:** 300 to 600 runs planned; the number is fixed after the noise pilot.
- **Fallbacks:** if the expected computation time is too large, the best response becomes the best evaluated
  operator point, and the method a backup strategy (Jira task *Computation time of the search: estimate, with
  fallbacks*).

## Is the problem already solved?

- No, in the works read up to 30 Dec 2026. None combines a leader with several objectives, an operator whose best
  response needs the expensive, noisy simulator, and constraints (record A, *Answer*; A2, *Answer*; B, item 10; C,
  *Is it solved?*). The second round confirms it: no work read in it has a leader with several objectives, an
  operator that answers within ε of its best profit, the pessimistic rule over those answers, expensive noisy runs
  and a Bayesian search together (A3, item 1; A4, A5, C2 and C3, first bullet; B2, items 1, 6 and 16; B3, item 1;
  D2, item 1). Nor does a work of the third round: none compares sets of worst outcomes of a follower's near-best
  responses (L2, *Answer*, (f); L3, *Answer*, (d); L4, *Answer*, item 7; L5, *Answer*, (e); C4, *Answer*), and the three
  Bayesian searches have one objective (D3, W6 and W7; A6). Lou, Yin and Lawphongpanich 2010 compare worst outcomes over
  near-best answers, for one objective (A7).
- For one leader objective, the rule is published: the worst objective over the ε-optimal answers, with the
  constraints at every such answer (Beck, Ljubić, Schmidt 2023, Problem (9), p. 9: B3, work 1; C-NRB of Besançon,
  Anjos, Brotcorne 2024, Eq. (4): C2, S2). Wiesemann et al. 2013 (p. 365: L2, W1) have the constraints at every
  ε-best response, with the strict ε-set. The non-strict ε-set is older: Loridan and Morgan 1996 (p. 264: L4, W1) name a
  work of 1973 for it. Zare et al. 2018 (Eq. 6, p. 97: L5, W1) use a tolerance that grows with the follower's best value.
  In transport, the nearest forerunner read is Lou, Yin and Lawphongpanich 2010: road tolls that minimise the travel
  time of the worst flow among travellers who accept near-best routes, without a constraint on the outcome (RTP-1,
  p. 23: A7).
  No work read extends the rule to several leader objectives (B3, item 14; C2, *Answer*). B3 read the survey of Beck et
  al. 2023 in part (pp. 1–29, 32, 36–43), so its item 14 holds for those pages only.
- The closest works:

| Work | What it has | What it lacks | Record |
|---|---|---|---|
| Dandl et al. 2021 | regulator, operator and travellers; agent-based model; nested Bayesian optimisation | one weighted welfare; no noise model; no MATSim | A, entry 1 |
| He et al. 2026b | Zurich; municipality, two operators, travellers; ε-stationary operator equilibrium | one weighted objective; network model, no simulator; names the multi-objective municipality as open (§VI) | A, entry 2 |
| Cortina 2023 | regulator prices searched by multi-objective Bayesian optimisation over an agent-based simulator (MnMS); fronts with 2 or 3 objectives | the operator keeps a fixed fleet and fixed fares: no best response; deterministic mode choice | A2 |
| Liu et al. 2024 | a bilevel model with two objectives solved by multi-objective Bayesian optimisation | the planner sets the robotaxi fare: no operator optimises; deterministic land-use and transport model | A, entry 6 |
| Dogan and Prestwich 2024 | several leader objectives; noisy leader; qNEHVI in BoTorch | cheap, exact follower, solved anew for every leader point | B, work 4; C, source 3 |
| Kim, Pan, Hauser 2021 (MO-BBO) | 2 to 5 leader objectives; one Gaussian process per design measure (N of them), over the design, and one per behaviour measure (M) and environment (set E), over the joint input (design, behaviour), shared by all designs: N + M\|E\| in all; each inner answer is chosen on its Gaussian process over the joint input | an inner level with its own objective: it maximises the leader's own measures; no noise model, no constraints, no batches | B2, work 1, PDF round (Eqs. 4–5 and 9, p. 3; Algorithm 1); not checked by the main session |
| Dogan, Prestwich, O'Sullivan 2025 (FB-BLO) | a nested Bayesian optimisation with one Gaussian process of the follower's objective over the joint space, shared by all leader points | several leader objectives | B2, work 9 (§3); not checked by the main session |
| Dogan, Prestwich, O'Sullivan 2024 | the only pessimistic bilevel Bayesian optimisation found: −f, the follower's objective with the opposite sign, as a second leader objective | the pessimistic answer: −f is equal on all follower optima, so it cannot select the worst one | B2, work 10 (§3.1, Eq. 3) |
| Sinha, Malo, Deb, Korhonen and Wallenius 2016 | several leader objectives; a leader who does not know the follower's preferences; a set of likely outcomes for policies of the front | the worst case and ε: policies are ranked by the answer under the mean preferences; noise and expensive runs | C4, W1 |

- Two MATSim works alternate one optimisation step with one simulation run. Ma and Chow 2022 converge in 10
  iterations for one planner with one objective. In Shanahan 2025, a Master's thesis, the optimiser did not find
  the operators' best responses (p. 110). Neither has a regulator with several objectives (A, entries 5 and 7).
- Existence. Let (A) be the assumption of `scoping.tex`, *Target*: ∀x_M ∈ X_M, X_O(x_M) is non-empty and compact, and
  Π(x_M, ·) and F(x_M, ·) are continuous. Under (A), P_ε can be empty, even with k = 1 (C2, *My checks*, item 2; checked
  by the main session).
  - *Strict set* {Π > max Π − ε}, ε > 0: a solution exists for k = 1 when all sets are compact, all functions are
    continuous, X_O does not depend on x_M and one policy is feasible (Wiesemann et al. 2013, Proposition 3.1, p. 365:
    L2, W1). Without G, the same result is in Caruso et al. 2020, Proposition 3.1 (a), p. 22 (L3, W3). For k > 1, it is our
    own derivation (L2, *My checks*, item 10).
  - *Non-strict set*, the study's: the theorems read also need a strictly quasiconcave profit on a convex set of
    responses (Loridan and Morgan 1996, Proposition 7, p. 271: L4, W1; Caruso et al. 2020, Proposition 3.1 (b), p. 22:
    L3, W3). The study cannot assume it. Without it, a published example with continuous data on [0, 1]², k = 1 and no G
    has no best policy for any ε ∈ (0, ¼) (Lignola and Morgan 2017, Example 4.1, p. 199: L4, W2). So the target keeps
    the non-strict set, and the tolerance δ gives existence (next bullet).
- Existence with tolerances. Let δ ∈ ℝ^k, δ > 0, e_i the i-th unit vector, 𝒜 <_δ ℬ ⟺ ∃i : 𝒜 + δ_i e_i ⊑ ℬ, and
  P_{ε,δ} = {x_M ∈ Q_ε : ∄x′_M ∈ Q_ε, O_ε(x′_M) <_δ O_ε(x_M)} (L1, *The claim*). Then
  (A) ∧ Q_ε ≠ ∅ ∧ inf F_j > −∞ ∀j ⟹ (i) P_{ε,δ} ≠ ∅; (ii) ∀x_M ∈ Q_ε ∖ P_{ε,δ} ∃x′_M ∈ P_{ε,δ} :
  O_ε(x′_M) <_δ O_ε(x_M); (iii) P_ε ⊆ P_{ε,δ} (L1, *My checks*, items 1–4). Without (A), BR_ε(x_M) can be empty,
  and (i)–(iii) fail (L1, *The claim*). When outcome sets are not singletons, P_{ε,δ} need not shrink to P_ε as
  δ → 0 (L1, *My checks*, item 7). Since 30 Dec 2026, `scoping.tex` uses the wider relation ⊏_δ; (i)–(iii) hold for it
  too (L1, *The claim*; proof checked in Lean, `phase_1/lean-audit/target-existence/`).
- The published result behind it: (i) and (ii) are a direct corollary of Qiu's pre-order principle
  (arXiv:1311.4951v1, Theorem 2.1; journal version J. Math. Anal. Appl. 419, 2014, not read), with η = Σ_j s_j/δ_j
  and s_j(x_M) = max_{x_O ∈ BR_ε(x_M)} F_j(x_M, x_O): each <_δ step lowers η by at least 1 (L1, W6). The main session
  checked Theorem 2.1 and this use of it in the source. (iii) follows from <_δ ⊆ ⊏ (L1, *My checks*, item 1).
- The proposition itself is not found published: no work read states (i)–(iii) for the order ⊑ with per-objective
  thresholds (L1, *Answer*: seven works read in part; the likeliest sources need a download). L1 advises to state it
  as a fact with citations, not as a new theorem: Qiu, Theorem 2.1, for (i)–(ii); Köbis, Köbis, Qin 2020, Definition
  6(c), for the notion (not checked by the main session).

## Decision 1: the best-response rule

| Fact | Source (record) |
|---|---|
| The exact best response cannot be learned from noisy runs: an error of 1/2 in the leader's value remains for any sample size | Bai et al. 2021, Theorem 1 (B) |
| The set of operator strategies within ε of the best profit, with a tie rule, can be learned with Õ(AB/ε²) samples; the order is tight; the pessimistic and the optimistic rules cost the same | Bai et al. 2021, Theorems 2–3, A.1 (B) |
| With a constraint that depends on the follower's choice and several follower optima, the problem is hard to define; such constraints are often avoided | Pujara and Sinha, §2, v2 (C) |
| With several leader objectives, the pessimistic front keeps, for each x_M, the follower answers worst for the leader in the vector sense; it can differ "significantly" from the optimistic front | Antoniou et al. 2025, §2.2, §4.3; Alves et al. 2021, Definitions 10–12 (C) |
| Non-unique follower answers can be treated as a set-valued leader objective; comparing whole sets changes the solutions | Eichfelder 2019, p. 11, Example 5.2 (C) |
| A pessimistic front over pairs (x_M, x_O) can be empty with compact domains and continuous functions; with several objectives, a pair on it does not guarantee its policy's outcome | main session's check of the agent's counterexample (C, source 6, check (c)) |
| A pessimistic leader over a known set of follower rules, for one leader objective; a follower's profit gap can cost the leader an arbitrarily large amount | Zare et al. 2020 (B, work 6) |
| An inexact follower answer flatters the leader's front | Alves et al. 2021, Tables 1–2, §6.1 (C) |
| ε has two readings: the leader knows the follower's problem only in part, or the follower does not optimise exactly | Wiesemann et al. 2013, p. 365 (L2, W1) |
| A leader who does not know the follower's preferences: each policy is judged by the answer under the mean preferences, and some policies get a set of likely outcomes. Not advised here: it needs a distribution of the operator's goals and gives no worst case | Sinha et al. 2016, Definitions 4–5, pp. 205–206 (C4, W1) |
| A rule between the optimistic and the pessimistic one: an index β weighs the best and the worst of the follower's exact best answers. It has no tolerance, so it does not replace ε | Cao and Leung 2002, Eq. 4, p. 137 (L5, W2) |
| No published bound chooses ε. An error of at most η in the profit model is covered by ε ≥ 2η | the works of L2 to L5; own derivation (L2, *My checks*, items 5, 6 and 8) |
| A tolerance can also be a share of the follower's best value. For the study, one ε in CHF for all policies is better: a share of the best profit falls below 2η where the best profit is small | Zare et al. 2018, Eq. 6, p. 97 (L5, W1); own derivation (L5, *Answer*, (b)) |
| A tolerance fixed before the search as a share of a value without policy, the same for all policies: at most 20 % of the travel time without toll. The size is a choice of the tests, not a measured one | Lou et al. 2010, p. 20; Eq. 8, p. 17 (A7) |
| The order of two policies can change with the tolerance: on a road network of three links, a toll is the best one for tolerance 0, and worse than no toll for tolerance 3 | Lou et al. 2010, p. 23; own check (A7, *My checks*, item 1) |
| With one ε in CHF, "no service" is an ε-best response exactly for the policies whose best profit is at most ε | own derivation, if the operator may choose N = 0 (L5, *Answer*, (b)) |
| A very small error in the follower's problem can change the leader's result by an amount that does not depend on it | Beck, Bienstock, Schmidt, Thürauf 2023, Result 6, pp. 6–7 (L3, W2) |
| As ε → 0, the values converge to the exact pessimistic value, for k = 1 and without G. But the limit of the best policies can be the worst policy of all under the exact rule | Loridan and Morgan 1996, Proposition 5, pp. 269–270 (L4, W1); Caruso et al. 2020, Proposition 3.2, p. 23, and Example 3.2, pp. 26–27 (L3, W3); own check (L4, W2, *My checks*, item 4) |
| For k ≥ 2, the front for ε → 0 need not tend to the front for ε = 0. So each front is reported with its ε | own derivation (L4, W1, *My checks*, item 7) |
| The componentwise maximum of the worst outcomes, which the search uses to choose policies, is often too conservative. A policy that is best by it lies in P_{ε,δ}; the search finds the others only by chance | Hamel, Löhne 2018, p. 20 (L3, W4); own derivation (L3, *Consequences for the study*, item 4) |
| The margin of the constraints (probability 0.95 over joint draws of the models) is a case of a published general form, the joint probabilistic performance levels | Paulson, Shao, Mesbah 2021, Definition 1, Eq. 18, p. 3636 (D3, W6) |
| Designs that passed a margin under the model can break a constraint in new runs: in 200 new runs of each of three designs, a constraint broke in about 2 % of the runs of the first one, in 0.5 % for the second one and in none for the third one | Kudva et al. 2022, §6.2, pp. 17–18 (D3, W7) |
| Practice: the best operator point evaluated (Dandl et al., §6.5.4); an ε-stationary equilibrium with residual ≤ 0.03 and optimistic ties (He et al. 2026b, §II-E, §IV) | A |

Options considered:
- **ε-rule, pessimistic** (chosen, with the front of policies). For each policy, the front of worst outcomes over
  the operator strategies within ε of the best profit.
- **ε-rule, optimistic.** The same set; the outcome best for the municipality. The usual choice; the front looks
  better than any single operator answer guarantees.
- **Best evaluated point** (the fallback). As Dandl et al.: no ε and no tie rule; no guarantee.

What follows for the reports of the experiments (30 Dec 2026; L2, *Answer*, (b) and (c); L3, *Consequences for the
study*; L5, *Answer*, (b) and (c)):
- give ε in CHF per day, one number for all policies, at least twice the error of the profit model near its maximum;
- show the front for two values of ε, each with its ε, and the worst outcomes of each policy at both values (A7);
- show, for each policy, the range of F and G over its estimated ε-best responses, and ε as a share of its best profit;
- compute the worst outcomes of the final policies again with a longer list of the operator's strategies, and give the
  change: in the test game, a list 26 times as long raised the largest value of some objective by δ or more for 65 of
  the 92 feasible policies (A7, *Checks by the main session*).

## Decision 2: the method

| Option | How | Evidence | Limits |
|---|---|---|---|
| Nested search with one shared profit model (chosen) | outer: multi-objective Bayesian optimisation (qLogNEHVI) over policies, on the outcomes at the estimated W_ε(x_M); inner: operator search on one Gaussian process of Π over (x_M, x_O), shared by all policies | Dandl et al. 2021, §4, §6.5.4 (A); joint models beat separate ones: BILBO, Ekmekcioglu et al. 2024 (B); a large initial design (100 of 200 runs) beat a small one (6): Cortina 2023, Fig. 5.7 (A2) | no tested multi-objective version; the outer and inner budgets must be split |
| Joint bilevel Bayesian optimisation | one model per run output over (x_M, x_O); a confidence set of ε-best responses; one acquisition for the front | BILBO, §4.1, Theorem 4.9 (B) | single objective, grids only, ≤ 5 dimensions, very small noise in the tests; research code |
| Space-filling design, then surrogates | a Sobol design over the joint space; Gaussian processes fitted to all outputs; BR_ε and the front computed from the models | He et al. 2026b grid, Table II (A) | not adaptive: the budget grows quickly with the number of knobs |
| Alternating loop | one optimisation step, then one simulation run, until the decisions stop changing | Ma and Chow 2022; Shanahan 2025 (A) | one point, not a front; Shanahan's loop did not find best responses |
| Nested evolutionary search | NSGA-II and similar at both levels | C | 6,000 to 5 × 10^7 evaluations per run: out of reach |

Common to every option (records A, B and D):
- Reduce the knobs to a few parameters: every test read has at most about 10 dimensions (B, item 4).
- The service area must become a small catalogue of areas or a parameter: no library has a type for a subset of
  zones (D, *Mixed knobs*).
- Model the raw outputs of a run and compute the money flows by the formulas of `scoping.tex` (Sessa et al. 2020,
  §4.2; B, item 8). Keep a cost per vehicle in the operating costs: without it, a fleet ran to its cap
  (Shanahan 2025, pp. 70–71; A, entry 5, my reading).
- Measure the seed noise and the response of demand to the fare in the pilots before fixing ε and the budget
  (B, item 7; A, entry 5).

## Decision 3: the libraries

| Library | What it offers | Record |
|---|---|---|
| BoTorch (MIT licence; chosen) | Gaussian processes, qLogNEHVI and qLogNParEGO, noisy constraints, batches, runs in progress as pending points, mixed-variable models; no job management | D |
| Ax (MIT licence) | an Orchestrator that sends trials to an external system through a user Runner and Metric; storage; only linear parameter constraints | D |
| pymoo (Apache 2.0) | evolutionary methods only, no noise model or surrogate on the pages read | D |

- The study's run builder and run executor already submit runs to Euler (`spec.tex`, *Components*). An Ax
  Orchestrator would duplicate them (my reading).
- BoTorch's documentation advises its own loop for structured design spaces (D, *Libraries*).

## Decision 4: the budget

| Work | Budget | Record |
|---|---|---|
| Dandl et al. 2021 | at least 1,632 runs of an aggregated 3-hour model | A |
| Cortina 2023 | 200 to 400 runs for fronts with 2 or 3 objectives and 2 to 6 prices, on a deterministic agent-based simulator | A2 |
| Liu et al. 2024 | about 65 runs of an 11.6-minute model, 2 knobs, 2 objectives (769 minutes in total, p. 10) | A, entry 6 |
| BILBO | 150 to 250 queries, 2 to 5 dimensions, one objective | B |
| Dogan and Prestwich 2024 | about 430 leader evaluations, cheap follower | C |
| qNEHVI paper | 224 evaluations, batches up to 32, up to 8 dimensions | D |
| Ma and Chow 2022 | 10 iterations of a loop with MATSim-NYC | A, entry 7 |

- Our cost: one run takes 1.5 to 2 hours on 48 cores. If the public share's limit of 48 cores holds per user, at
  most 12 to 16 runs end per day: 300 runs take about 19 to 25 days, 600 runs about 38 to 50 days (my arithmetic;
  `spec.tex`, *Using Euler*).
- A group share with several runs at a time divides these times by the number of parallel runs.

## The noise of a run

Records D4, D5 and A6 (30 Dec 2026). They bear on the noise pilot and on the models of the search.

- **Again the same point, or a new one?** Run the best old point again if this lowers the mean prediction variance over
  the whole domain at least as much as every new point (Binois et al. 2019, Proposition 3.1, Eq. 8, p. 9). With a
  constant noise, replicates pay mostly at the edges of the domain (p. 9). This criterion wants a good map of the whole
  domain. It is not a rule for the check of the final policies.
- **How many replicates?** No work read gives a minimum number. In an example of Ankenman et al. 2008, 10 replicates
  raise the mean-square error by at most about 6 % (Fig. 1, p. 366). In their queue example, 20 replicates gave a
  variance of about 15 where the true one is 34 (Fig. 3, p. 369).
- **Size of the noise in MATSim** (Horni et al. 2011: car traffic of Zurich, 10 % sample, 10 seeds, no mode choice). The
  standard deviation is 0.127 % of the mean for the mean score of all agents (p. 10), and 9 to 13 % for the volume of one
  link in one hour (median, Fig. 4, p. 14). So a metric over few people or few hours can be very noisy.
- **One run per strategy is not enough to learn the noise** (own calculation, D4, C2; repeated by the main session with a
  separate script). With 60 single runs and 6 inputs, the profit model of the search finds 9 to 75 % of the true standard
  deviation of the noise. A bound that claims 95 % then holds at 56 to 88 % of the strategies already run. With the
  noise given by a pilot, it holds at 91 to 95 %.
- **What heavy noise does to a search** (Jalali et al. 2017: six searches, one objective, at least 2 runs per point; D5,
  W1). With heavy noise and 6 inputs, the median final point lies 39 to 87 % of the range above the optimum (Fig. 8,
  p. 289). One random point lies at 88 % (own calculation). For one run in our searches, light noise is about 3 to 24 %
  of the range of the output, and heavy noise about 33 to 240 % (rough own conversion; D5, *Use for the study*).
- **Replicates during the search, or after it?** During the search, they do not help in general. To choose the final
  point, the estimate of the model is almost always better than the sample mean. Then new runs compare the best
  candidates; the paper leaves their number open (Jalali et al. 2017, §4.3, p. 292: D5, W1). The reserve of the search
  follows this advice.
- **More runs at policies already tried: tested on the test game, no gain** (own test, 30 Dec 2026; `spec.tex`,
  *Experiments*, *Test game: more runs at earlier policies*). The search gives its runs to new policies, and only the
  reserve goes back to policies, those of the front. In the test, each search had 150 runs, and the 40 runs before the
  reserve went to the policies whose place on the front, or whose best response, was the most uncertain. In 40 pairs of
  searches, no variant raised the hypervolume share by more than about half of the standard error of the mean
  difference. The runs at the most uncertain best responses gave the worst fronts: a mean share of 0.48 in place of
  0.65 (standard error of the difference 0.13, five pairs, sample size 0.1). One explanation (own): a good front needs
  several different good policies, and such runs find no new one. Runs of the follower at the likely choices of the
  leader are published for one objective and no constraint (Ekmekcioglu et al. 2024, §3: B, work 3).
- **More runs in all: tested on the test game, the target is not reached** (own test, 31 Dec 2026; `spec.tex`,
  *Experiments*, *Test game: 300 runs at s = 0.1*). With 300 runs in place of 150, the hypervolume share goes from 0.65
  to 0.72 and the best-response share from 67 to 81 % (means of five searches; target 90 % for each). More runs give
  better policies, not a better judgement: a perfect judgement of the policies tried would give 0.95. After 300 runs,
  the searches refuse 36 % of the truly feasible policies that they tried, most often those near the bound. So twice
  the budget does not reach the target in the game. Its noise and its numbers are invented: the budget of the study
  needs the noise pilot.
- **The noise term of the models also protects the arithmetic.** Without it, a Gaussian process gives wrong estimates
  when points lie very near each other (Huo et al. 2023, §4, pp. 6–9: A6). The models of the search have a noise term of
  at least 10⁻⁴, so they do not have this problem (own check). The joint draws behind the verdict on a constraint have no
  noise term. The library adds a constant to their matrix. Its default depends on the unit of the constraint: the draws
  of a share with small values are too wide, and a feasible policy can count as infeasible. The search sets the constant
  to 10⁻⁸ times the variance of the outcome, so the verdict does not depend on the unit. The choice of the next policies
  does not depend on it either: it uses each constraint divided by its standard deviation (own checks; A6, *Answer*,
  items 4 and 5).
- **Advice for the noise pilot** (own judgement; D4, *Answer*, (c); D5, *Answer*, (d)): 6 strategies with 5 seeds each,
  three with spare and three with scarce capacity. In each group, one strategy looks good or lies near a limit. Add 10
  runs with other random numbers in the mode choice and 5 more reference runs: 45 runs in all, at least 70 hours on 48
  cores. Report the noise of each output over its range. Then give the measured noise to the models of the search.

## Works read from local PDFs

All are stored in `data/literature/`, which git ignores, one folder per work. The rows from Huo et al. 2025 on were
read in the second round (22 Dec 2026), and the rows from Wiesemann et al. 2013 on in the third round (30 Dec 2026); all
of them in full, unless the row says otherwise.

| Work | Record |
|---|---|
| Shanahan 2025, Master's thesis, VU Amsterdam | A, entry 5 |
| Liu et al. 2024, Cities 146, 104742 | A, entry 6 |
| Ma and Chow 2022, Transportation Research Record 2676(4) | A, entry 7 |
| Cortina 2023 and Hryhoryeva 2024, PhD theses (read in part; chapters listed in the record) | A2 |
| Zare, Prokopyev and Sauré 2020, Decision Analysis 17(1) | B, work 6 |
| Eichfelder 2010, Mathematical Programming 123(2); Eichfelder 2019, preprint | C, sources 6 and 7 |
| Huo, Gu, Liu, Wang and Laporte 2025, Transportation Science 59(6) (accepted manuscript) | A3, work 2 |
| Räth, Balac, Hörl and Axhausen 2023, Journal of Urban Mobility 3, 100038 | A4, work 2b |
| Bösch, Ciari and Axhausen 2018, Transportation Research Record 2672(8) (submitted version) | A4, work 3 |
| Kaddoura, Bischoff and Nagel, VSP working paper of 10 Feb 2020 (the journal version, TR-A 136, not read) | A4, work 4 |
| Ke, Zhu, Yang and He 2021, TR-E 148, 102236 (accepted manuscript) | A5, work 7 |
| Anzenhofer, Schmidbaur, Klein and Steinhardt 2025, TR-A 192, 104360 | A5, work 9 |
| Paithankar, Jayashankar, Gurumurthy and Kockelman, TRB 2026 paper (the TR-A 214 article not seen) | A5, work 10 |
| Kim, Pan and Hauser 2021, ICRA 2021 (accepted manuscript) | B2, work 1 |
| Fu, He, Tian and Tao 2024, ICLR 2024 | B2, work 5 |
| Dogan, Prestwich and O'Sullivan 2024, MODeM 2024 workshop | B2, work 10 |
| Beck, Ljubić and Schmidt 2023, EJOR 311(2) (preprint; read in part: pp. 1–29, 32, 36–43) | B3, work 1 |
| Borrero, Prokopyev and Sauré 2019, Operations Research 67(1) (copy of the NSF repository) | B3, work 2 |
| Deb et al. 2023, IEEE TEVC 27(3) (authors' preprint) | C2, work 3 |
| Wang, Ehrgott, Dirks and Gupta 2014, Transportation Research Procedia 3 (authors' manuscript) | C3, work 4 |
| Wiesemann, Tsoukalas, Kleniati and Rustem 2013, SIAM Journal on Optimization 23(1) (repository copy) | L2, W1 |
| Antoniou, Sinha and Papa 2024, Operations Research Perspectives 13, 100315 | L2, W2 |
| Zemkoho 2016, Set-Valued and Variational Analysis 24(3) (preprint) | L2, W3 |
| Beck, Ljubić and Schmidt 2023, *A brief introduction to robust bilevel optimization*, arXiv:2211.16072 | L3, W1 |
| Beck, Bienstock, Schmidt and Thürauf 2023, arXiv:2202.01033 | L3, W2 |
| Caruso, Lignola and Morgan 2020, in *Bilevel Optimization*, Springer (working paper CSEF 541) | L3, W3 |
| Hamel and Löhne 2018, Mathematical Methods of Operations Research 88(3) (preprint) | L3, W4 |
| Paulson, Shao and Mesbah 2021, probabilistically robust Bayesian optimisation (PRBO; repository copy) | D3, W6 |
| Kudva et al. 2022, constrained adversarially robust Bayesian optimisation (CARBO; repository copy) | D3, W7 |
| Binois, Huang, Gramacy and Ludkovski 2019, Technometrics 61(1) (preprint) | D4, W1 |
| Ankenman, Nelson and Staum 2008, Winter Simulation Conference (the journal version of 2010 not read) | D4, W2 |
| Horni, Charypar and Axhausen 2011, Swiss Transport Research Conference | D4, W3 |
| Sinha, Malo, Deb, Korhonen and Wallenius 2016, IEEE Transactions on Evolutionary Computation 20(2) | C4, W1 |
| Loridan and Morgan 1996, Journal of Global Optimization 8 | L4, W1 |
| Lignola and Morgan 2017, Journal of Optimization Theory and Applications 173 | L4, W2 |
| Zare, Özaltın and Prokopyev 2018, Journal of Global Optimization 71 | L5, W1 |
| Cao and Leung 2002, European Journal of Operational Research 140(1) | L5, W2 |
| Jalali, Van Nieuwenhuyse and Picheny 2017, European Journal of Operational Research 261(1) | D5, W1 |
| Huo, Liu, Chen, Cheng and Meng 2023, Transportation Research Part B 169 | A6 |
| Lou, Yin and Lawphongpanich 2010, Transportation Research Part B 44 | A7 |

## Leads not read

Read in the second round (22 Dec 2026): Kaddoura, Kickhöfer, Neumann and Tirachini 2015 (record A4, work 5, read in
full).

- Zhou and Chow 2021: a robotaxi service area found by surrogate-based optimisation, which bears on the knob Z
  (A, *Leads not read*). Record A4, work 6 (22 Dec 2026): not located.
- Pilecka 2016: set orders for non-unique follower answers (C, source 7). Record C2, work 1 (22 Dec 2026): not read,
  a print thesis with no repository copy; a substitute (S1) read instead; listed under its *Needs a download*.
- No open copy found on 30 Dec 2026; each needs the ETH licence or the authors:

| Work | DOI | Why it may matter |
|---|---|---|
| Di, Liu and Ban 2016, Transp. Res. B 83, 74–90 | 10.1016/j.trb.2015.11.002 | by its abstract, the question of Lou, Yin and Lawphongpanich 2010 (record A7), with the best and the worst flow |
| Dogan, Prestwich and O'Sullivan 2025, LNCS 16468, 235–249 | 10.1007/978-3-032-21480-5_16 | a risk-averse leader with several objectives |
| Boesel, Nelson and Kim 2003, Oper. Res. 51(5), 814–825 | 10.1287/opre.51.5.814.16751 | a last comparison of the best points of a search: it may give the size of the reserve |
| Ankenman, Nelson and Staum 2010, Oper. Res. 58(2), 371–382 | 10.1287/opre.1090.0754 | the journal version of the conference paper of 2008 |
| Gu, Li, Saberi and Liu 2024, Transp. Sci. 58(4), 860–875 | 10.1287/trsc.2023.0485 | noise that changes with the point, in transport simulation |

- Open copies found on 30 Dec 2026, not read:

| Work | Open copy | Why it may matter |
|---|---|---|
| Picheny, Wagner and Ginsbourger 2013, Struct. Multidiscip. Optim. 48(3), 607–626 | https://hal.science/hal-00658212v1/file/benchmarkArticle.pdf | searches under noise with one run per visit, as in the study (D5) |
| Eikenbroek, Still, van Berkum and Kern 2018, Transp. Res. B 107, 1–17 | https://ris.utwente.nl/ws/files/19523723/boundedly.pdf | when a best toll exists if travellers choose near-best routes (A6) |
| Aboussoror and Loridan 1995, Serdica Math. J. 21(2), 151–170 | https://core.ac.uk/download/62658477.pdf | weights of the best and the worst answer together with a tolerance ε (L5) |

- The records C4, L2, L3, L4, L5, D4, D5, A6 and A7 end with the other leads of the third round. Two of them are Loridan
  and Morgan 1992 (L3: the original existence result for the strict ε-set) and a MATSim working paper of August 2011 on
  the variability of its results (D4; open access).
