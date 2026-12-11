# Search method: options from the literature

Status: written 11 Dec 2026 from the reading records A to D of this folder. The main session checked the
load-bearing claims of each record against its sources on 11 Dec 2026. The four decisions of the Jira epic
*Search method* are open: the best-response rule, the method, the libraries and the budget.

Notation as in `phase_1/scoping.tex`, *Target*: municipality x_M, operator x_O, profit Π, objectives F (k = 4),
constraints G, best responses BR, equilibria Q, front P.

## Is the problem already solved?

- No, in the works read. None combines a leader with several objectives, an operator whose best response needs
  the expensive, noisy simulator, and constraints (record A, *Answer*; B, item 10; C, *Is it solved?*).
- The closest works:

| Work | What it has | What it lacks | Record |
|---|---|---|---|
| Dandl et al. 2021 | regulator, operator and travellers; agent-based model; nested Bayesian optimisation | one weighted welfare; no noise model; no MATSim | A, entry 1 |
| He et al. 2026b | Zurich; municipality, two operators, travellers; ε-stationary operator equilibrium | one weighted objective; network model, no simulator; names the multi-objective municipality as open (§VI) | A, entry 2 |
| Dogan and Prestwich 2024 | several leader objectives; noisy leader; qNEHVI in BoTorch | cheap, exact follower, solved anew for every leader point | B, work 4; C, source 3 |

- Not yet read: four works that exist only as PDFs (section *Downloads*). The answer above holds for the works
  read.

## Decision 1: the best-response rule

| Fact | Source (record) |
|---|---|
| The exact best response cannot be learned from noisy runs: an error of 1/2 in the leader's value remains for any sample size | Bai et al. 2021, Theorem 1 (B) |
| The set of operator strategies within ε of the best profit, with a tie rule, can be learned with Õ(AB/ε²) samples; the order is tight; the pessimistic and the optimistic rules cost the same | Bai et al. 2021, Theorems 2–3, A.1 (B) |
| Our Q takes any best response that meets G: the optimistic reading, also of the constraints, which depend on x_O | `scoping.tex`, *Target* (C) |
| With several leader objectives, the pessimistic front keeps, for each x_M, the follower answers worst for the leader in the vector sense; it can differ "significantly" from the optimistic front | Antoniou et al. 2025, §2.2, §4.3; Alves et al. 2021, Definitions 10–12 (C) |
| An inexact follower answer flatters the leader's front | Alves et al. 2021, Tables 1–2, §6.1 (C) |
| Practice: the best operator point evaluated (Dandl et al., §6.5.4); an ε-stationary equilibrium with residual ≤ 0.03 and optimistic ties (He et al. 2026b, §II-E, §IV) | A |

Options:
- **ε-rule, pessimistic.** BR_ε(x_M) is the set of operator strategies within ε of the best profit; for each
  policy, the front counts the outcomes worst for the municipality. A guaranteed outcome for each policy.
- **ε-rule, optimistic.** The same set; the front takes the outcome best for the municipality. The usual choice;
  the front looks better than any single operator answer guarantees.
- **Best evaluated point.** As Dandl et al.: no ε and no tie rule; no guarantee.

## Decision 2: the method

| Option | How | Evidence | Limits |
|---|---|---|---|
| Nested search with one shared profit model | outer: multi-objective Bayesian optimisation (qLogNEHVI) over policies, on F at the estimated best responses; inner: operator search on one Gaussian process of Π over (x_M, x_O), shared by all policies | Dandl et al. 2021, §4, §6.5.4 (A); joint models beat separate ones: BILBO, Ekmekcioglu et al. 2024 (B) | no tested multi-objective version; the outer and inner budgets must be split |
| Joint bilevel Bayesian optimisation | one model per run output over (x_M, x_O); a confidence set of ε-best responses; one acquisition for the front | BILBO, §4.1, Theorem 4.9 (B) | single objective, grids only, ≤ 5 dimensions, very small noise in the tests; research code |
| Space-filling design, then surrogates | a Sobol design over the joint space; Gaussian processes fitted to all outputs; BR_ε and the front computed from the models | He et al. 2026b grid, Table II (A) | not adaptive: the budget grows quickly with the number of knobs |
| Nested evolutionary search | NSGA-II and similar at both levels | C | 6,000 to 5 × 10^7 evaluations per run: out of reach |

Common to every option (records B and D):
- Reduce the knobs to a few parameters: every test read has at most about 10 dimensions (B, item 4).
- The service area must become a small catalogue of areas or a parameter: no library has a type for a subset of
  zones (D, *Mixed knobs*).
- Model the raw outputs of a run and compute the money flows by the formulas of `scoping.tex` (Sessa et al. 2020,
  §4.2; B, item 8).
- Measure the seed noise in the pilots before fixing ε and the budget (B, item 7).

## Decision 3: the libraries

| Library | What it offers | Record |
|---|---|---|
| BoTorch (MIT licence) | Gaussian processes, qLogNEHVI and qLogNParEGO, noisy constraints, batches, runs in progress as pending points, mixed-variable models; no job management | D |
| Ax (MIT licence) | an Orchestrator that sends trials to an external system through a user Runner and Metric; storage; only linear parameter constraints | D |
| pymoo (Apache 2.0) | evolutionary methods only, no noise model or surrogate on the pages read | D |

- The study's run builder and run executor already submit runs to Euler (`spec.tex`, *Components*). An Ax
  Orchestrator would duplicate them (my reading).
- BoTorch's documentation advises its own loop for structured design spaces (D, *Libraries*).

## Decision 4: the budget

| Work | Budget | Record |
|---|---|---|
| Dandl et al. 2021 | at least 1,632 runs of an aggregated 3-hour model | A |
| BILBO | 150 to 250 queries, 2 to 5 dimensions, one objective | B |
| Dogan and Prestwich 2024 | about 430 leader evaluations, cheap follower | C |
| qNEHVI paper | 224 evaluations, batches up to 32, up to 8 dimensions | D |

- Our cost: one run takes 1.5 to 2 hours on 48 cores. If the public share's limit of 48 cores holds per user, at
  most 12 to 16 runs end per day: 300 runs take about 19 to 25 days, 600 runs about 38 to 50 days (my arithmetic;
  `spec.tex`, *Using Euler*).
- A group share with several runs at a time divides these times by the number of parallel runs.

## Downloads (PDF only; each needs the user's yes)

| Work | Source | Size | Why |
|---|---|---|---|
| Shanahan 2025, welfare effects of market structure in automated mobility | spatialeconomics.nl | 2,933,404 bytes | a search summary says MATSim computes each operator's best-response fleet (A) |
| Liu et al. 2024, Cities 146, 104742 | ScienceDirect, ETH licence | not checked | a multi-objective bilevel model solved by Bayesian optimisation (A); the publisher blocks automated requests |
| Eichfelder 2010, Mathematical Programming 123(2) | Springer, ETH licence | 918,630 bytes | the theory of multiobjective bilevel problems (C) |
| Eichfelder 2019 preprint | Optimization Online 7331 | 445,941 bytes | later results of the same line (C) |
| Cortina 2023 and Hryhoryeva 2024, PhD theses | theses.hal.science | 17,148,734 and 14,595,618 bytes | regulation of on-demand mobility; competing operators; lower priority (A) |
