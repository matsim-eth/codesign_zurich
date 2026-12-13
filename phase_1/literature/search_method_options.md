# Search method: options from the literature

Status: written 11 Dec 2026 from the reading records A, A2, B, C and D of this folder, including the eight works
read from local PDFs on 11 Dec 2026. The main session checked the load-bearing claims of each record against its
sources on 11 Dec 2026. The decisions of the Jira epic *Search method* were taken on 11 Dec 2026 (section
*Decisions taken*).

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

- No, in the works read. None combines a leader with several objectives, an operator whose best response needs
  the expensive, noisy simulator, and constraints (record A, *Answer*; A2, *Answer*; B, item 10; C, *Is it
  solved?*).
- The closest works:

| Work | What it has | What it lacks | Record |
|---|---|---|---|
| Dandl et al. 2021 | regulator, operator and travellers; agent-based model; nested Bayesian optimisation | one weighted welfare; no noise model; no MATSim | A, entry 1 |
| He et al. 2026b | Zurich; municipality, two operators, travellers; ε-stationary operator equilibrium | one weighted objective; network model, no simulator; names the multi-objective municipality as open (§VI) | A, entry 2 |
| Cortina 2023 | regulator prices searched by multi-objective Bayesian optimisation over an agent-based simulator (MnMS); fronts with 2 or 3 objectives | the operator keeps a fixed fleet and fixed fares: no best response; deterministic mode choice | A2 |
| Liu et al. 2024 | a bilevel model with two objectives solved by multi-objective Bayesian optimisation | the planner sets the robotaxi fare: no operator optimises; deterministic land-use and transport model | A, entry 6 |
| Dogan and Prestwich 2024 | several leader objectives; noisy leader; qNEHVI in BoTorch | cheap, exact follower, solved anew for every leader point | B, work 4; C, source 3 |

- Two MATSim works alternate one optimisation step with one simulation run. Ma and Chow 2022 converge in 10
  iterations for one planner with one objective. In Shanahan 2025, a Master's thesis, the optimiser did not find
  the operators' best responses (p. 110). Neither has a regulator with several objectives (A, entries 5 and 7).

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
| Practice: the best operator point evaluated (Dandl et al., §6.5.4); an ε-stationary equilibrium with residual ≤ 0.03 and optimistic ties (He et al. 2026b, §II-E, §IV) | A |

Options considered:
- **ε-rule, pessimistic** (chosen, with the front of policies). For each policy, the front of worst outcomes over
  the operator strategies within ε of the best profit.
- **ε-rule, optimistic.** The same set; the outcome best for the municipality. The usual choice; the front looks
  better than any single operator answer guarantees.
- **Best evaluated point** (the fallback). As Dandl et al.: no ε and no tie rule; no guarantee.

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

## Works read from local PDFs

All are stored in `data/literature/`, which git ignores, one folder per work.

| Work | Record |
|---|---|
| Shanahan 2025, Master's thesis, VU Amsterdam | A, entry 5 |
| Liu et al. 2024, Cities 146, 104742 | A, entry 6 |
| Ma and Chow 2022, Transportation Research Record 2676(4) | A, entry 7 |
| Cortina 2023 and Hryhoryeva 2024, PhD theses (read in part; chapters listed in the record) | A2 |
| Zare, Prokopyev and Sauré 2020, Decision Analysis 17(1) | B, work 6 |
| Eichfelder 2010, Mathematical Programming 123(2); Eichfelder 2019, preprint | C, sources 6 and 7 |

## Leads not read

- Zhou and Chow 2021: a robotaxi service area found by surrogate-based optimisation, which bears on the knob Z
  (A, *Leads not read*).
- Kaddoura, Kickhöfer, Neumann and Tirachini 2015: agent-based optimisation of public-transport supply and
  pricing, and the impact of simulation randomness (title only; A, *Leads not read*).
- Pilecka 2016: set orders for non-unique follower answers (C, source 7).
