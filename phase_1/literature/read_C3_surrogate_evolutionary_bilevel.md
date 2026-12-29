# Reading record C3: surrogate and evolutionary methods for multi-objective bilevel problems, and transport applications

Status: done (22 Dec 2026). Read in full: works 1, 3, 5, 6a and 6b; work 4 (Wang et al. 2014, from the authors'
manuscript, a PDF; entry under *Entries from the downloaded PDFs (22 Dec 2026)*). Not read: work 2 (PDF only; under
*Needs a download*); work 6c (bot check, restricted preprint; under *Needs a download*); work 7 (not found); work 8
(website closed; under *Needs a download*). The main session checked load-bearing claims of work 3 in the source:
section *Checks by the main session (22 Dec 2026)*.

- Jira task ZRT-35, second round. Reading agent C3.
- Leads from: `phase_1/literature/read_C_multiobjective_bilevel.md`, `read_B_bilevel_expensive.md`,
  `read_A_regulator_operator_games.md` and `read_A2_regulation_theses.md` (sections *Leads not read*).
- Study's problem: as in `read_B_bilevel_expensive.md`, lines 15-31 (leader: the municipality, objectives F with
  k = 4, constraints G; follower: the operator, profit Π; target P_ε with BR_ε, W_ε and Q_ε). One query is one MATSim
  run, noisy, 1.5 to 2 hours; budget 300 to 600 runs (`search_method_options.md`).
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.
- Terms. MOBO: multi-objective Bayesian optimisation. GP: Gaussian process. UL / LL: upper level (leader) / lower
  level (follower). EA: evolutionary algorithm. FE: function evaluations. HV: hypervolume. IGD: inverted generational
  distance. NSGA-II: non-dominated sorting genetic algorithm II. SQP: sequential quadratic programming. SMD: the
  bilevel test suite of Sinha, Malo and Deb.

## Works

1. Sinha, Malo, Deb 2015, IEEE CEC 2015: transportation policy as a multiobjective bilevel problem, m-BLEAQ.
2. Sinha, Malo, Deb 2015, EMO 2015, LNCS 9018, 426-443: m-BLEAQ.
3. Natterer, Engelhardt, Hörl, Bogenberger 2024, arXiv:2408.06762: a graph neural network as a surrogate of MATSim.
4. Wang, Ehrgott, Dirks, Gupta 2014, Transportation Research Procedia 3, 393-402: multiobjective road pricing. Read
   in full in the PDF round (authors' manuscript; entry under *Entries from the downloaded PDFs*).
5. Liu, Li, Li 2020, PLOS ONE 15(12), e0243926: surrogate-assisted evolutionary method, several objectives at both
   levels.
6. Wang, Singh, Ray 2021 (CEC 2021); Islam, Singh, Ray 2018 (CEC 2018); Kieffer et al. 2017 (GECCO companion).
7. Cortina, Khalesian, Leclercq 2024, TRB 103rd Annual Meeting poster.
8. DIT4TraM Deliverable D5.2 (2024).

## Entries

### Work 1. Sinha, Malo, Deb 2015 (CEC 2015): transportation policy as a multi-objective bilevel problem

**Bibliographic data.** Sinha, A., Malo, P. and Deb, K. (2015). *Transportation policy formulation as a
multi-objective bilevel optimization problem*. 2015 IEEE Congress on Evolutionary Computation (CEC), Sendai, Japan,
25–28 May 2015. doi:10.1109/CEC.2015.7257085. Pages 1651–1658 (from citing works; the IEEE page read does not show
them). Version of record, IEEE Xplore HTML, `https://ieeexplore.ieee.org/document/7257085`, access under the ETH
licence (the page shows "Access provided by: ETH BIBLIOTHEK ZURICH"), read in the browser pane, 22 Dec 2026.

**Evidence basis.** Read in full: abstract, §I–§VII, Tables I–V (images, read at full size), Fig. 5 (flowchart of
m-BLEAQ), the reference list (IEEE shows 30 entries; refs. [31] and [32] are not listed). Figures 1–4 and 6–10:
captions only. The first reading was in a browser tab that other agents may have shared; every read there showed the
URL of this paper. The section headings, the quoted phrases and Table V were checked again in a tab of my own
(22 Dec 2026).

**Problem.**
- Leader: a government that manages a road network. Objectives: maximise toll revenue (F1) and minimise pollution
  (F2) (§I; §IV; Tables I–III).
- Follower: the road users. Objectives: travel cost (f1) and travel time (f2) (§IV).
- The follower picks one point of its own Pareto set through a value function V(f1, …, fq; ω), assumed known to the
  leader. So the follower's problem has one objective and returns a singleton (§III, Definition 1). In every model,
  V = (f1 − e1)² + (f2 − e2)² (Tables I–III).
- §II: taking the whole follower front as feasible gives "an overly optimistic estimate" of the leader's front.
- Three models, all analytic: the objectives are linear in the road distances for fixed tolls, and the revenue is
  bilinear in tolls and distances (Tables I–III):
  - an example with 1 toll and 2 roads, solved analytically; the leader's front has τ ∈ [0.5, √5/2], and higher
    tolls give less revenue and more pollution (§IV, Fig. 4);
  - Model 1: 5 tolls (leader), 9 road distances (follower), linear equality constraints at the follower's level
    (Table II);
  - Model 2: the same network with 4 user classes in proportions p_j; 4 independent follower problems, 36 follower
    variables; the leader's objectives are p_j-weighted sums (Table III).
- Leader constraints: only minimum tolls, τ′_i ≤ τ_i (Tables I–III). No leader constraint depends on the follower's
  answer.
- No simulator and no noise: closed-form functions (Tables I–IV).

**Method.**
- m-BLEAQ (multi-objective bilevel evolutionary algorithm based on quadratic approximations), from the authors'
  refs. [28] and [29] (§V). An evolutionary search at the upper level.
- It estimates the follower's decision for a new leader vector by a quadratic approximation, fitted to the follower
  decisions already known for nearby leader vectors. This cuts the calls of the follower's optimisation (§V).
- Flowchart (Fig. 5): one follower optimisation per initial leader member. An offspring gets its follower decision
  from the quadratic approximation when at least N/2 members are tagged successful and the approximation's mean
  squared error is below a threshold e0. Otherwise the follower's problem is solved.
- The follower's problem is solved by sequential quadratic programming (SQP), not by a genetic algorithm (§V).
- Several leader objectives: the evolutionary search keeps the leader's non-dominated set (§VI, Model 1).
- Check of the results: a nested method (NSGA-II at the upper level, SQP at the lower level) with the same number of
  leader evaluations; "negligible difference in hypervolumes" (§VI, Model 1). No hypervolume values are given (my
  check of the text and tables).

**Budget and results (Table V).**

| Model | Method | Leader FE (fixed) | Follower FE, mean | Follower FE, std |
|---|---|---|---|---|
| 1 (5 + 9 variables) | m-BLEAQ | 20,000 | 212,124 | 23,414 |
| 1 | nested | 20,000 | 1,104,253 | 62,536 |
| 2 (5 + 36 variables) | m-BLEAQ | 20,000 | 1,835,435 | 63,654 |
| 2 | nested | 20,000 | 11,457,534 | 189,615 |

- m-BLEAQ needs about 19 % (Model 1) and 16 % (Model 2) of the nested method's follower evaluations (my
  arithmetic).
- The number of repeated runs behind the means is not stated (my check of the text).
- §VII: m-BLEAQ "requires a large number of function evaluations at the lower level".

**For us (my reading).**
- Solves the study's problem: no. The functions are analytic and exact, the follower is the travellers (in our
  study they are inside MATSim), and the budget is 20,000 leader evaluations plus 2 × 10^5 to 1.8 × 10^6 follower
  evaluations.
- Decision 1 (best-response rule): the paper removes the follower's non-unique answers by a known value function.
  Our operator has one objective, Π, so this device does not apply. Its §II remark supports the view that ignoring
  the follower's choice makes the leader's front too optimistic.
- Decision 2 (method): confirms the row "Nested evolutionary search: out of reach". The quadratic map from the
  leader's decision to the follower's decision is a learned best-response map. Our shared profit model learns Π
  instead, from which the best response is computed.
- Decision 4 (budget): no evidence that bears on 300 to 600 runs. The follower counts alone are about 350 to 3,100
  times a budget of 600 runs (my arithmetic).
- Knobs and metrics: a toll per road, with revenue and pollution as leader objectives, and user classes in fixed
  proportions. Close in spirit to our charges γ and to an emission objective; not a source for values.

### Work 2. Sinha, Malo, Deb 2015 (EMO 2015): m-BLEAQ

**Bibliographic data.** Sinha, A., Malo, P. and Deb, K. (2015). *Towards understanding bilevel multi-objective
optimization with deterministic lower level decisions*. In: Evolutionary Multi-Criterion Optimization (EMO 2015),
Lecture Notes in Computer Science 9018, pp. 426–443. Springer. doi:10.1007/978-3-319-15934-8_29. Landing page
`https://link.springer.com/chapter/10.1007/978-3-319-15934-8_29` (checked in the browser pane, 22 Dec 2026).

**Evidence basis.** Not read. The Springer page offers the full text only as a PDF ("Download to read the full
chapter text"), under the ETH licence. No HTML version and no open preprint were found (web searches, 22 Dec 2026).
The PDF is listed under *Needs a download*.

**What is known without the full text.** Only from work 1, which uses it: m-BLEAQ handles several leader objectives
and a follower whose several objectives are reduced to one by a known value function; it approximates the follower's
decision by quadratic maps of the leader's decision (work 1, §III and §V). The budgets of work 1 (Table V) and of
record B, work 4 (Table 7: 6,464 to 36,439 leader evaluations of m-BLEAQ in noisy tests) already place m-BLEAQ out of
our reach (my reading).

**For us (my reading).** Low priority. Work 1 gives the method's principle and its cost on a transport problem.
Reading this paper would not change a decision of 11 Dec 2026.

### Work 3. Natterer, Engelhardt, Hörl, Bogenberger 2024: a graph neural network as a surrogate of MATSim

**Bibliographic data.** Natterer, E., Engelhardt, R., Hörl, S. and Bogenberger, K. (2024). *Graph Neural Network
Approach to Predict the Effects of Road Capacity Reduction Policies: A Case Study for Paris, France*.
arXiv:2408.06762v1 [cs.CE], 13 Aug 2024 (the only version), licence CC BY-NC-SA 4.0. Submitted to the 104th Annual
Meeting of the Transportation Research Board (TRB), January 2025 (title note). Affiliations: Technical University of
Munich; IRT SystemX, Paris. Code: `https://github.com/enatterer/gnn_predicting_effects_of_traffic_policies`
(footnote 1).

**Evidence basis.** Read in full: arXiv HTML v1 (`https://arxiv.org/html/2408.06762`), fetched 22 Dec 2026 and
converted to text (the text copy is not kept): abstract, §1–§8, Eqs. (1)–(7), Tables 1–3, references [1]–[44].
Figures 1–6 are images: captions only.

**Problem.**
- No optimisation and no bilevel problem. A proof of concept: can a graph neural network (GNN) learn the change of car
  volume on each road edge caused by a policy, from MATSim outputs? (§1; abstract).
- Policy: capacity of "primary", "secondary" and "tertiary" roads cut by 50 % inside a zone (§4; §4.2).
- Zones: connected sets of Paris's 20 districts (arrondissements), built by a depth-first search on the
  neighbourhood graph. There are 368,048 connected subsets (§4.2).
- Simulator: MATSim for Paris, from the open eqasim pipeline (refs. [31], [33]), with a discrete-choice mode choice
  model (§4.1). Down-sampled to 0.1 % of households with scaled capacities; one run takes about 20 minutes on a
  standard machine (§4.1). Network: about 31,000 edges and 20,000 nodes (§4.1).
- Noise: one random seed per policy scenario, so the training data carry the seed noise of a 0.1 % sample (§4.2;
  §6). Fifty seeds of the status quo give a mean baseline volume per edge (§4.2). The paper does not report the size
  of the seed noise (my check of §4–§5).

**Method.**
- The GNN works on the line graph of the street network: one node per road segment (§3.1).
- Edge features: base car volume, base capacity, road class, position, capacity reduction (§4.3).
- Architecture: a PointNet convolution followed by graph attention layers; 833,411 parameters (§4.3).
- Loss: mean squared error (MSE) of the volume change; also R² (Eqs. (1)–(5)); baseline: predict the mean change
  (Eq. (6)).

**Budget and results.**
- Runs: 4,900 random connected subsets plus the 20 single districts, one run each, plus 50 status-quo runs
  (§4.2). Split 80 % / 15 % / 5 % for training, validation and test (§4.2); 245 test observations (Table 2).
- Training: up to 2,000 epochs; it converged after 880 epochs, in 26 hours on one NVIDIA RTX A5000 GPU (§4.3.1).
- Test set, all roads: MSE 2.36 against a baseline of 4.00, R² = 0.41 (Table 2). Primary roads: R² = 0.48
  (Table 2). The text gives the baseline as 3.94 (§4.3.1) and the model MSE as 2.35 (§5.1; §6): small mismatches
  with Table 2.
- Small zones fail. Zone 1 (37 km of cut roads) and Zone 2 (83 km): R² over all Paris roads −0.87 and −1.23
  (Table 3). Zone 3 (234 km): R² = 0.45 over Paris and 0.53 inside the zone (Table 3).
- The authors explain the failure by a weak policy signal: small effects, low variance across edges (§3.2.4; §5.2.2).
  They expect more data and larger samples than 0.1 % to help (§6).
- §2 cites Bayesian optimisation as a way to limit the number of simulation runs (refs. [25] Huo et al. 2023, [26]
  Dandl et al. 2021). §6 names the coupling to an optimiser, and policies such as road tolls, as future work.

**For us (my reading).**
- Solves the study's problem: no. It builds a surrogate of one policy family; it optimises nothing.
- Decision 2 (method): a learned surrogate of MATSim at edge level needed about 4,970 runs of a 20-minute, 0.1 %
  model and still reached only R² = 0.41. Our budget is 300 to 600 runs of 1.5 to 2 hours. This supports the
  choice to model a few aggregate outputs of a run (Π, F, G) with Gaussian processes, not a network-wide field.
- Decision 4 (budget) and noise: one seed per scenario at a small sample size gave noise large enough to hide the
  effect of small policies (§5.2.2; §6). It supports the plan to measure the seed noise against the effect size of
  the knobs in the pilots, before fixing ε and the budget.
- Knob Z (service area): connected sets of 20 districts already number 368,048 (§4.2). A service area as a free set
  of zones is too large a space for our budget; a small catalogue of areas, as record D advises, stays the realistic
  option. The same depth-first enumeration could list the connected candidates of a catalogue.
- Same simulator family as ours (eqasim on MATSim, with discrete mode choice; §4.1).

### Work 4. Wang, Ehrgott, Dirks, Gupta 2014: multi-objective road pricing

**Bibliographic data.** Wang, J. Y. T., Ehrgott, M., Dirks, K. N. and Gupta, A. (2014). *A bilevel multi-objective
road pricing model for economic, environmental and health sustainability*. Transportation Research Procedia 3,
393–402 (17th Meeting of the EURO Working Group on Transportation, Sevilla, 2–4 July 2014).
doi:10.1016/j.trpro.2014.10.020; ScienceDirect PII S2352146514001835. Open access under a Creative Commons licence
(White Rose repository page, `https://eprints.whiterose.ac.uk/id/eprint/82493/`, checked 22 Dec 2026).

**Evidence basis.** Not read. ScienceDirect answered the article URL with a CAPTCHA ("Are you a robot?") in the
browser pane, 22 Dec 2026; I did not try to pass it. The White Rose repository holds a PDF only. The Lancaster
repository page did not answer in time. The PDF is listed under *Needs a download*.

**What is known without the full text.** Work 1 cites it as a multi-objective bilevel model of "economic,
environment and health aspects" of road pricing (work 1, §I, ref. [11]). The rest is metadata only: the repository
abstract names three leader objectives (travel time, emissions, health) and a bi-objective user equilibrium at the
lower level. Metadata, not content: no claim is made here.

**For us (my reading).** Medium priority. It may give a precedent for a leader with three objectives over a
traffic model, and a solution budget. Its follower is the travellers, like work 1, not an operator, so it is
unlikely to change a decision of 11 Dec 2026.

### Work 5. Liu, Li, Li 2020: an evolutionary algorithm with surrogate models of the follower's answer

**Bibliographic data.** Liu, Y., Li, H. and Li, H. (2020). *Evolutionary algorithm using surrogate models for
solving bilevel multiobjective programming problems*. PLoS ONE 15(12): e0243926, published 17 Dec 2020.
doi:10.1371/journal.pone.0243926; PMC7746194. Licence CC BY. Data on Dryad (doi:10.5061/dryad.dfn2z3504). Version
of record.

**Evidence basis.** Read in full, 22 Dec 2026: the PLOS ONE HTML
(`https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0243926`) for the text, and the PubMed Central
HTML (`https://pmc.ncbi.nlm.nih.gov/articles/PMC7746194/`) for the equations, the 20 test problems and Tables 1–8,
which PLOS shows only as images. Abstract, Introduction, Basic notions, Algorithm design (Eqs. (1)–(17), Steps 0–9),
Simulation results, Conclusion. Figures 1–16: captions only. The peer-review letters that PMC appends: not read.

**Problem.**
- General bilevel problem with q leader objectives F and p follower objectives f, leader constraints G and follower
  constraints g (Eq. (2)). No application, no simulator, no noise: 20 analytic test problems (Examples F01–F20).
- Non-unique answers: the leader's front is taken over all pairs (x, y) with y in the follower's Pareto set O_x
  (Introduction; Definitions 0.2–0.3; Eq. (3)). So the leader may pick the follower's answer: the optimistic
  position (my reading; the paper does not name it).
- The leader's constraints G are also placed inside each follower problem (Eq. (15)).
- Assumptions: the follower can always answer (A1); F is differentiable in x, and f and g are differentiable and
  convex in y (A2).
- Test sizes (PMC equations of F01–F20): 1 to 13 leader variables and 1 to 14 follower variables; two leader
  objectives in F01–F13; one or two follower objectives; F14–F20 have one objective at each level.

**Method (SMEA, surrogate-model-based evolutionary algorithm).**
- Follower objectives: a weighted sum with v uniformly designed weight vectors (good-lattice-point method,
  Eqs. (4)–(13)). Each weight vector gives one single-objective follower problem (Eqs. (14)–(15)).
- Surrogate: for each weight vector ℓ, an interpolation ψ_ℓ(x) of the follower's optimal answer y*(x) (Eqs. (16)–
  (17)): cubic splines when x has one dimension, linear interpolation otherwise ("Surrogate models").
- Exact follower solves: for every initial leader point (Step 2), and for every non-dominated offspring, whose exact
  answers then refine the interpolation (Step 6). Other offspring get the interpolated answer (Step 5).
- Several leader objectives: MOEA/D (a decomposition-based multi-objective evolutionary algorithm) on the leader's
  problem, an archive of non-dominated points pruned by crowding distance as in NSGA-II (Steps 2, 6–7).
- A crossover along a random convex combination of the leader objectives' negative gradients (Step 3).
- Settings: population 15, v = 10 weight vectors, crossover rate 0.6, mutation probability 0.05, 300 generations,
  10 independent runs (*Parameter setting*; *Simulation results*). MATLAB, on an Intel Core i5-8250U processor
  (*Simulation results*).

**Budget and results.**
- The paper reports no count of function evaluations (my check of the text and Tables 2–8). It reports CPU time:
  184 to 838 s per run on F01–F10, against 256 to 1,653 s for the weighted-sum and Tchebycheff methods of its
  ref. [26]; 7 to 13 s on F14–F20 (Table 7).
- My estimate: 15 points, 10 weight vectors and 300 generations mean tens of thousands of leader evaluations, with
  an exact follower solve for each non-dominated offspring. Not stated in the paper.
- Quality: hypervolume (HV) larger than the weighted-sum and Tchebycheff methods of ref. [26] on F01–F10, and larger
  than NSGA-II on 6 of 10 (Table 2). NSGA-II has the larger HV on F01, F06, F08 and F10 (Table 2). Close to the analytical fronts
  on F11–F13 (IGD 8.3 × 10^-4 to 4.6 × 10^-3; Table 3).
- My checks of the tables:
  - In Table 2, the three comparators have the same HV on F01 and F10 (3.7641, 3.5249, 24.36), two problems of very
    different size (1 + 2 and 13 + 13 variables). This looks like a copying error.
  - Table 2 defines "+" as the comparator being better, but the row "10/0/0" counts the problems where SMEA is
    better (text below Table 2).

**For us (my reading).**
- Solves the study's problem: no. Analytic test functions, exact follower solves, gradients of the leader's
  objectives, no noise, and an optimistic semantics of non-unique answers.
- Decision 1 (best-response rule): the paper is optimistic by construction; it gives nothing for the pessimistic
  ε-rule. Its weight vectors play the role of known follower preferences, like work 1's value function; our
  operator has one objective, so this does not apply.
- Decision 2 (method): its surrogate learns the follower's answer map x ↦ y*(x) and refines it with exact solves
  where the leader's front lies. This is the same idea as work 1's quadratic map. Our shared profit model learns Π
  instead, which also gives the ε-best-response set, not only one answer. The evaluation counts stay far above our
  300 to 600 runs: confirms the row "Nested evolutionary search: out of reach".
- No bearing on the knobs, the metrics or the budget.

### Work 6. The nested surrogate methods that BILBO and Ekmekcioglu et al. compare against

Exact references, from the reference lists of BILBO (arXiv:2502.02121v2) and Ekmekcioglu et al. (arXiv:2412.18518v1),
read 22 Dec 2026:
- 6a. Wang, B., Singh, H. K. and Ray, T. (2021), CEC 2021, pp. 1635–1642.
- 6b. Islam, M. M., Singh, H. K. and Ray, T. (2018), CEC 2018, pp. 1–8.
- 6c. Kieffer, E., Danoy, G., Bouvry, P. and Nagih, A. (2017), GECCO '17 Companion, pp. 1614–1621.

Ekmekcioglu et al. call 6a the framework "most similar to our work, with black-box functions at both levels" (their
§1.1, as read in the HTML on 22 Dec 2026).

#### Work 6a. Wang, Singh, Ray 2021: expected improvement against Kriging believer in a nested search

**Bibliographic data.** Wang, B., Singh, H. K. and Ray, T. (2021). *Comparing expected improvement and kriging
believer for expensive bilevel optimization*. 2021 IEEE Congress on Evolutionary Computation (CEC), Kraków,
28 June – 1 July 2021, pp. 1635–1642. doi:10.1109/CEC45853.2021.9504815. Version of record, IEEE Xplore HTML
(`https://ieeexplore.ieee.org/document/9504815`), access under the ETH licence, read in my own browser tab,
22 Dec 2026. MATLAB code: "available from the authors' website" (§IV).

**Evidence basis.** Read in full: §I–§V, Eqs. (1)–(2), the Appendix (the four new test problems), Tables I and II
(images, read at full size). Read in part: 12 of the 30 entries of the reference list. Table III, Algorithms 1–2 and
Figures 1–4: captions and the text that describes them only.

**Problem.**
- One objective at each level, no constraints: Eq. (2) and §III ("we consider only unconstrained BLPs").
- Twelve analytic test problems: SMD1–SMD8 and four new ones with a multimodal follower (SMD4m, SMD6m, SMD7m,
  SMD8m; Appendix). Two leader and three follower variables (§IV-A). No simulator and no noise.
- Black-box assumption: the leader's value is computed at the best follower answer found, not the true optimum
  (§III).

**Method.**
- Nested: for each leader point, a separate follower search; each level has its own Kriging (Gaussian process)
  model, built with the DACE (design and analysis of computer experiments) toolbox (§III; §IV-C).
- Steady state: one true evaluation at a time, the model rebuilt after each (§I; §III).
- Two infill rules compared: expected improvement (EI, Eq. (1)) and Kriging believer (KB: minimise the predicted
  mean) (§II).
- Two optional steps (§III): a local search (SQP) after each follower search; and a "re-evaluation" of the final
  leader point with a thorough follower search (an evolutionary algorithm with 20 × 50 evaluations, then SQP with at
  most 200; §IV-C).
- Why the re-evaluation: a poor follower answer can give the leader a value "even better than the theoretical UL
  optimum" (§III). In SMD4, the leader's value improved during the run, but the re-evaluation showed it was
  "significantly worse" (§IV-D, about Fig. 4).

**Budget and results.**
- Leader: 20 Latin hypercube points, 100 true evaluations in total. Follower: 20 initial points, 60 true
  evaluations per leader point (§III; §IV-C). 21 runs per case (§IV-B).
- Follower evaluations in the median run (Table II): 6,000 without the optional steps (S1); 7,004 to 7,077 with the
  re-evaluation (S2); 8,895 to 16,103 with local search and re-evaluation (S3).
- Accuracy (Table I, median leader error): with 6,000 follower evaluations (S1), errors stay large on several
  problems (for example SMD8: 40.3 with EI, 49.5 with KB; SMD7m: 101.4 and 95.9). With the local search (S3), most
  errors fall near zero.
- KB against EI (§IV-D; Table I): S1, KB better on 4 problems, worse on 3, equal on 5; S2, better on 3, never worse;
  S3, better on 10 of 12, equal on 2. My check: the arrows of Table I match these counts.
- Both steady-state rules beat a generational surrogate method on every problem (§IV-D; Table I).

**For us (my reading).**
- Solves the study's problem: no. One objective per level, no constraints, deterministic functions, five variables.
- Decision 2 (method): the nested scheme needs a separate follower search per leader point (60 evaluations each
  here). With our 300 to 600 runs, that would allow only 5 to 10 policies (my arithmetic). This supports the choice
  of one profit model shared by all policies.
- Decision 2 and the final front: the re-evaluation step is a precedent for checking the final policies with a
  more thorough operator search. An inexact best response flatters the leader (§III; Fig. 4); record C states the
  same for fronts (Alves et al. 2021).
- Decision 2 (acquisition): under a small budget, the greedy Kriging believer did as well as or better than EI.
  This is evidence for deterministic test functions only; with our noisy runs, its value is not shown.
- Decision 4 (budget): even with 2 + 3 variables and no noise, 100 leader and 6,000 follower evaluations leave
  large errors on several problems.

#### Work 6b. Islam, Singh, Ray 2018: efficient global optimisation at one or both levels (BLEGO, bilevel EGO)

**Bibliographic data.** Islam, M. M., Singh, H. K. and Ray, T. (2018). *Efficient global optimization for solving
computationally expensive bilevel optimization problems*. 2018 IEEE Congress on Evolutionary Computation (CEC), Rio
de Janeiro, 8–13 July 2018, pp. 1–8. doi:10.1109/CEC.2018.8477714. Version of record, IEEE Xplore HTML
(`https://ieeexplore.ieee.org/document/8477714`), access under the ETH licence, read in my own browser tab,
22 Dec 2026.

**Evidence basis.** Read in full: §I–§V, Eqs. (1)–(12), Tables I and III (images, read at full size). Table II
(follower accuracy), Algorithms 1–3 and Fig. 1: captions and the text that describes them only. Reference list not
read.

**Problem.** Unconstrained bilevel problems with one objective per level (Eq. (1); §I). Test problems SMD1–SMD8,
with two leader and three follower variables (§IV-A). Analytic and deterministic. §I names expensive simulations
(computational fluid dynamics, finite element analysis) as the motivation, but none is used.

**Method.**
- EGO (efficient global optimisation): a Gaussian process with a Gaussian correlation function (Eqs. (2)–(10)) and
  expected improvement (Eqs. (11)–(12)) (§II).
- BLEGO_V1: differential evolution at the leader's level, EGO at the follower's level; each follower answer is then
  polished by an interior-point local search of at most 250 evaluations (§III-A).
- BLEGO_V2: EGO at both levels, nested: a separate follower search for each leader point (§III-B; Algorithm 3).
- "Re-evaluation": a thorough follower search (differential evolution, population 20, 50 generations, then the
  interior-point method) for the best leader point. V1 does it every generation; V2 only at the end (§III; §IV-A).
  The reason given: an inexact follower optimum can make the leader's value "deceptively low", even below the true
  optimum (§I; §IV-A).
- Settings of V2: 20 initial points at each level; 80 leader iterations and 30 follower iterations (§IV-A).

**Budget and results (Table III, median run).**

| Method | Leader evaluations | Follower evaluations |
|---|---|---|
| SABLA (surrogate-assisted bilevel algorithm, the authors' earlier method) | 147 to 168 | 2.47 × 10^4 to 2.89 × 10^4 |
| BLEGO_V1 | 357 to 399 | 2.36 × 10^4 to 2.70 × 10^4 |
| BLEGO_V2 | 101 | 2.28 × 10^4 to 2.77 × 10^4 |

- Accuracy (Table I, median leader error): BLEGO_V2 is best on 6 of 8 problems, with errors from 2.3 × 10^-4
  (SMD7) to 0.61 (SMD8); BLEGO_V1 is best on SMD3 and SMD4. This matches §IV-B.
- My check: §IV-B says BLEGO_V2 beats the others by "almost 2–3 orders of magnitude" on SMD7 and SMD8. Table I shows
  about three orders on SMD7, but only a factor of about 4 (against V1) and 15 (against SABLA) on SMD8.
- The paper states the method only for unconstrained problems; constraints are future work (§V).

**For us (my reading).**
- Solves the study's problem: no. One objective per level, no constraints, deterministic functions, five variables.
- Decision 2 (method): the nested Bayesian scheme with about 100 leader evaluations still spends 2 × 10^4 to
  3 × 10^4 follower evaluations. By my arithmetic, the follower EGO searches account for about 5,000 of them
  (101 × 50) and the final re-evaluation for at most 1,250; the rest must come from local searches. Out of reach for
  us, where each follower evaluation is a MATSim run. Confirms the case for one profit model shared by all policies.
- Decision 2 and the final front: a second source for re-evaluating the reported solutions with a thorough
  follower search, because inexact follower answers flatter the leader (§I; §IV-A; §IV-B on SMD4 in Fig. 1).

#### Work 6c. Kieffer, Danoy, Bouvry, Nagih 2017: Bayesian optimisation of general bilevel problems

**Bibliographic data.** Kieffer, E., Danoy, G., Bouvry, P. and Nagih, A. (2017). *Bayesian optimization approach of
general bi-level problems*. In: Proceedings of the Genetic and Evolutionary Computation Conference Companion
(GECCO '17), Berlin, 15–19 July 2017, pp. 1614–1621. ACM. doi:10.1145/3067695.3082537 (ORBilu record
`https://orbilu.uni.lu/handle/10993/32009`, checked 22 Dec 2026).

**Evidence basis.** Not read. The ACM Digital Library answered with a Cloudflare bot check in my own browser tab and
to a HEAD request (HTTP 403, "cf-mitigated: challenge"), 22 Dec 2026; I did not try to pass it. The ORBilu author
preprint (`bayesian-optimization-approach.pdf`, 1.72 MB per the record page) redirects to "request a copy": not open.

**What citing works say (read in part: their related-work paragraphs, 22 Dec 2026).** BILBO (arXiv:2502.02121v2,
§1) calls it a nested framework: Bayesian optimisation at the leader's level, and a separate follower optimisation
at each leader query. Ekmekcioglu et al. (arXiv:2412.18518v1, §1.1) add that the follower's problem is solved to
optimality by SLSQP (sequential least squares programming), assuming the follower's function is not a black box.
Neither gives a location in the paper, so this is a weak carriage.

**For us (my reading).** Low priority. If the two citing works describe it rightly, it is the same nested scheme as
works 6a and 6b, with an exact follower solver. It would not change a decision of 11 Dec 2026.

### Work 7. Cortina, Khalesian, Leclercq 2024: TRB poster on Gaussian processes and a Pareto evolutionary method

**Bibliographic data.** Cortina, M., Khalesian, M. and Leclercq, L. (2024). *Multi-modal Traffic Management
Optimization Using Gaussian Process and Pareto-based Multi-Objective Evolutionary Approach*. Poster, 103rd Annual
Meeting of the Transportation Research Board (TRB), Washington, D.C., January 2024. Data as given by Cortina's thesis
(record A2, *Leads not read*, citing Cortina 2023, pp. 40 and 137).

**Evidence basis.** Not read: no full text found, 22 Dec 2026. Searched: the HAL API by author (Cortina with
Leclercq: two other works; Khalesian: one other work); four web searches on the title and the authors. The TRID
database refused the connection. The TRB annual-meeting compendium is not open.

**For us (my reading).** Low priority. Record A2 calls it a later version of the method of Cortina's chapter 5,
which record A2 read in full (multi-objective Bayesian optimisation of regulator prices over an agent-based
simulator, with no operator best response). A poster is unlikely to add a budget or a method beyond that chapter.

### Work 8. DIT4TraM Deliverable D5.2 (2024): fair cooperation schemes towards the social optimum

**Bibliographic data.** DIT4TraM project (EU Horizon 2020, grant 953783). *Short-term and long-term fair
cooperation schemes towards social optimum*, Deliverable D5.2. CORDIS lists it as a public report on the project's
tasks 5.2 and 5.3. The listing says that the report of project month 24 (M24) "is an intermediary version", and that
a final version follows at month 33 (M33) (CORDIS results page `https://cordis.europa.eu/project/id/953783/results`,
read 22 Dec 2026; metadata only).

**Evidence basis.** Not read.
- The project website `dit4tram.eu` is closed: on 22 Dec 2026 the domain shows a sale page ("The website that used
  to be here is closed").
- CORDIS links the report as a public document
  (`https://ec.europa.eu/research/participants/documents/downloadPublic?documentIds=080166e5121b7c73&appId=PPGMS`).
  A HEAD request gives HTTP 200 and text/html, with no size. I did not fetch it, because it is most likely a PDF
  (my reading).

**For us (my reading).** Low priority. Record A2 states that chapters 4 and 5 of Hryhoryeva's thesis come from this
deliverable (Hryhoryeva, pp. 71, 101), and record A2 read both chapters in full. The deliverable would add only the
parts that are not in the thesis, and the final M33 version may differ from the M24 version.

## Entries from the downloaded PDFs (22 Dec 2026)

### Work 4 (PDF round). Wang, Ehrgott, Dirks, Gupta 2014: multi-objective road pricing over a bi-objective user equilibrium

**Bibliographic data.** Wang, J. Y. T., Ehrgott, M., Dirks, K. N. and Gupta, A. (2014). *A bilevel multi-objective
road pricing model for economic, environmental and health sustainability*. Transportation Research Procedia 3,
393–402 (17th Meeting of the EURO Working Group on Transportation, EWGT2014, Sevilla, 2–4 July 2014).
doi:10.1016/j.trpro.2014.10.020. Read: the authors' manuscript in the journal's template, from the White Rose
repository (`https://eprints.whiterose.ac.uk/id/eprint/82493/1/TRPRO_Template-17thMeeting_WangEhrgottDirksGupta.pdf`,
321,306 bytes), stored as `data/literature/wang2014/wang2014_multiobjective_road_pricing.pdf`. Its running head is
not filled in ("Transportation Research Procedia 00 (2014) 000–000"), so it is not the version of record; I did not
compare the two. 10 pages. Affiliations: University of Leeds (Wang), Lancaster University (Ehrgott), University of
Auckland (all four) (p. 1). Locations are PDF pages.

**Evidence basis.** Read in full, 22 Dec 2026: the text layer of all 10 pages (`pdftotext -layout`): abstract,
§1–§5, acknowledgements, references. Equations (2)–(21) and the table of algorithm steps read on rendered pages 4–9.
The paper has no figure and no table of results: its only images are logos on p. 1 (`pdfimages -list`).

**Problem.**
- Leader: a policy decision-maker who sets a toll τ_a ≥ 0 on each link. Non-negativity is the only upper-level
  constraint (p. 8).
- Three leader objectives, all minimised (§2.1, pp. 4–6):
  - total system travel time z_t = Σ_a f_a t_a(f_a), with the BPR link function, α = 0.15, β = 4.0 (Eqs. 2–3, p. 4);
  - total CO emission z_e = Σ_a f_a e_a, with two emission functions: one of flow, from Yin and Lawphongpanich 2006
    (Eq. 5), and one of speed that is "neither decreasing nor increasing, neither convex nor concave", from Niemeier
    and Sugawara 2002 (Eq. 6) (Eqs. 4–8, pp. 4–5);
  - health, as the CO dose of travellers. Emission gives a concentration by the SOSE box model, with wind speed and a
    background level (Eq. 9). Dose = concentration × link travel time × breathing rate at rest (Eq. 10), summed along
    each path (Eq. 11). Measured as the median (Eq. 12) or the maximum (Eq. 13) path dose (pp. 5–6).
- Follower: the travellers, in a bi-objective user equilibrium of travel time and toll (Definition 1, p. 6). Each OD
  pair has a strictly decreasing indifference curve T_p^max between toll and time; each traveller maximises the time
  surplus T_p^max(τ_k) − T_k(f) (Eqs. 14–15; Definition 2; pp. 6–7). So the follower is an equilibrium of many
  travellers, not one optimiser.
- The paper calls the model a Stackelberg leader–follower game (§3.1, p. 7).
- No simulator and no noise: an analytic network model.
- Test case: a network of 4 nodes and 8 links; four cases, from the two emission functions and the two dose measures
  (§4, p. 9).

**Method (§3, pp. 7–9).**
- Lower level: the time-surplus equilibrium is recast as an unconstrained minimisation of a gap function built from
  φ(a, b) = ½(√(a² + b²) − (a + b))² (Eqs. 20–21, p. 8; after Lo and Chen 2000). Path cost:
  C_k(F) = Σ_{a∈k} t_a(f_a) + T^max(0) − T^max(τ_k) (p. 8). Solved by MATLAB's quasi-Newton routine `fminunc` (p. 8).
- Upper level: NSGA-II over toll vectors: non-dominated sorting, crowding distance, tournament selection into a parent
  pool of half the population, real-valued crossover or mutation (Steps 1–10, p. 9).
- Nested: one equilibrium solve for every individual of every generation (Steps 2 and 6, p. 9).

**Budget and results.**
- Not reported: population size, number of generations, number of equilibrium solves, run time, network data
  (demands, capacities, free-flow times), wind and breathing parameters, and the curves T_p^max (my check of the whole
  text).
- Results in words only (§4, p. 9). The population moves from random objective vectors to an approximate
  non-dominated front. Minimum total travel time and minimum CO emission trade off by "around 1-2%". The tolls that
  minimise the maximal or the median dose give 4–5 % more total travel time and 5 % to 18 % more CO emission than the
  respective minima, depending on the emission function.
- Future work: realistic networks (§5, p. 9).

**Limits and my checks.**
- No proof and no guarantee; "a small test problem" (§5, p. 9).
- Non-unique lower-level answers are not discussed (my check). The leader takes the flow that `fminunc` returns.
- The text does not report whether the gap function (21) reached 0 at the returned flows, nor a tolerance (my check).
  A local minimum above 0 is not an equilibrium.
- Units of z_e: e_a is called the total CO emission rate of a link, in grams per hour (pp. 4–5), yet Eqs. (7)–(8)
  multiply it again by the link flow f_a. For z_e in grams per hour (§3.1, p. 7), e_a must be per vehicle (my check).
- Eq. (6) (p. 5) puts "1.837 · l_a" inside the exponential, so emission would grow exponentially with link length.
  My reading: 1.837 is the intercept and l_a a factor outside the exponential; not checked against Niemeier and
  Sugawara 2002.
- Eqs. (12)–(13) take the median and the maximum over all paths k ∈ K, not weighted by path flows, although the text
  speaks of the "individual" dose on each "used" path (p. 6).

**For us (my reading).**
- Solves the study's problem: no. An analytic four-node network, no simulator and no noise; the follower is the
  travellers in equilibrium, not an optimising operator; no constraint beyond non-negative tolls; no budget reported.
- Decision 1 (best-response rule): no tie rule, and several equilibria are not discussed. Like works 1 and 5, a known
  follower preference (here the indifference curve between toll and time) turns the follower's two objectives into one
  choice. Our operator has one objective, Π, so this device does not apply.
- Decision 2 (method): confirms the row "Nested evolutionary search: out of reach". NSGA-II with one equilibrium solve
  per leader point works here only because the lower level is an analytic complementarity problem.
- Decision 4 (budget): nothing; no counts are reported.
- Knobs and metrics:
  - A toll per link, like work 1's toll per road, is close in spirit to the charges γ.
  - A health objective as an exposure (dose) needs a dispersion model, wind data and a breathing rate (Eqs. 9–10).
    The paper gives the chain, not values for Zurich.
  - On the example, emission and dose conflict: the dose-minimising tolls raise CO emission by 5 % to 18 % (p. 9).
    Evidence from four nodes only: if the metric owners want both, they are separate objectives.
  - The dose measures range over paths, not persons (Eqs. 12–13). MATSim's agents allow a measure over persons.

## Checks by the main session (22 Dec 2026)

- Work 3, in the source (arXiv HTML v1): 368,048 connected subsets, 4,900 of them simulated at random plus the 20
  single districts; 50 seeds of the status quo; one seed per policy; 0.1 % of the households, about 20 minutes per
  run; R² = 0.41 (validation, and test set over all roads, Table 2). All hold.
- The evaluation counts of works 1, 6a and 6b are this agent's readings, not checked by the main session.

## Answer for the main agent

- **Solved?** No. No work in this share combines several leader objectives, a follower whose best response needs an
  expensive noisy simulator, and constraints. Read in full: works 1, 3, 4, 5, 6a, 6b (work 4 from the downloaded PDF,
  *Entries from the downloaded PDFs (22 Dec 2026)*). Not read: works 2, 6c, 7, 8.
- **The only transport application read** (work 1) is an analytic toll model whose follower is the travellers. No
  work here has an operator as the follower.
- **Decision 2 (method), confirmed: nested evolutionary search is out of reach.** Work 1: 20,000 leader and
  2 × 10^5 to 1.8 × 10^6 follower evaluations (Table V). Work 5: no counts given; tens of thousands of leader
  evaluations by my estimate.
- **Decision 2, confirmed: a separate follower search per policy is out of reach, even with Gaussian processes.**
  Work 6a: 100 leader evaluations need 6,000 to 16,103 follower evaluations (Table II). Work 6b: 101 leader
  evaluations need 2.3 × 10^4 to 2.8 × 10^4 (Table III). At 60 follower runs per policy (work 6a), our 300 to 600
  runs would cover only 5 to 10 policies (my arithmetic). This supports one profit model shared by all policies.
- **Decision 2, an addition: re-evaluate the reported policies.** Works 6a and 6b re-evaluate the final leader
  solution with a thorough follower search, because an inexact follower answer flatters the leader (6a, §III and
  Fig. 4; 6b, §I and §IV). A reserve of runs to check W_ε(x_M) for the policies on the final front would follow the
  same practice (my reading).
- **Decision 2, acquisition:** under small budgets, the greedy Kriging believer matched or beat expected
  improvement (work 6a, Table I). The evidence covers deterministic test functions only; it does not bear on qLogNEHVI
  under noise.
- **Decision 2, surrogates of MATSim:** a graph neural network trained on about 4,970 runs of a 0.1 % Paris model
  reached R² = 0.41, and failed on small policies (work 3, Tables 2–3). This supports modelling a few aggregate run
  outputs (Π, F, G), not network-wide fields.
- **Decision 4 (budget) and noise:** with one seed per scenario, seed noise hid the effect of small policies
  (work 3, §5.2.2, §6). This supports the pilot that measures seed noise against the effect size of the knobs before
  ε and the budget are fixed.
- **Decision 4:** no work gives a bilevel budget near 300 to 600 expensive evaluations. The smallest budgets read
  (works 6a, 6b) are for five variables, one objective per level and no noise.
- **Knob Z (service area):** connected sets of 20 districts number 368,048 (work 3, §4.2). This supports a small
  catalogue of service areas.
- **Decision 1 (best-response rule):** no change. Works 1 and 5 remove non-unique follower answers by known follower
  preferences (a value function or weight vectors); work 5's front is optimistic. Work 1 warns that ignoring the
  follower's choice makes the leader's front "overly optimistic" (§II).
- **Decision 3 (libraries):** no change. Works 5, 6a and 6b use MATLAB; none uses BoTorch.
- **Checks of the sources that the main agent may want to repeat:** work 5, Table 2 (identical comparator values on
  F01 and F10); work 6b, §IV-B (the "2–3 orders of magnitude" claim fails on SMD8 in Table I); work 3, baseline
  3.94 (§4.3.1) against 4.00 (Table 2).
- **(PDF round) Wang et al. 2014 (work 4) does not solve the problem, and adds no budget.** Three leader objectives
  (total travel time, total CO emission, CO dose) over link tolls; the followers are travellers in a bi-objective user
  equilibrium (§2, pp. 4–7). Analytic network of 4 nodes and 8 links; no simulator, no noise, no operator, no
  constraint beyond non-negative tolls (pp. 8–9). NSGA-II with one equilibrium solve per leader point (p. 9): confirms
  "Nested evolutionary search: out of reach". No population size, generation count, evaluation count or run time is
  reported (my check). Decision 1: as in works 1 and 5, a known follower preference (an indifference curve between toll
  and time) reduces the follower's two objectives to one; no tie rule; several equilibria are not discussed.
- **(PDF round) Metrics from Wang et al. 2014.** A health objective as CO dose: emission, then concentration by a box
  model with wind speed, then dose = concentration × travel time × breathing rate (Eqs. 5–11, pp. 4–6). On the example,
  the dose-minimising tolls cost 4–5 % more travel time and 5 % to 18 % more CO emission than the minima (p. 9): emission
  and exposure are distinct objectives. The dose is a median or maximum over paths, not over persons (Eqs. 12–13). My
  checks found a unit slip in the emission objective (Eqs. 7–8) and a likely typesetting slip in Eq. (6).

## Leads not read

| Lead | Where seen | Why it may matter | Access |
|---|---|---|---|
| Sinha, A., Bedi, S. and Deb, K. (2018), *Bilevel optimization based on kriging approximations of lower level optimal value function*, IEEE CEC 2018 | work 6a, §I and ref. [12] | a Kriging model of the follower's optimal value, max Π(x_M, ·) in our terms: the quantity that BR_ε needs. Decisions 1 and 2 | IEEE; HTML probably readable under the ETH licence, as for works 1, 6a, 6b (not checked) |
| Sinha, A., Malo, P., Deb, K., Korhonen, P. and Wallenius, J. (2016), *Solving bilevel multicriterion optimization problems with lower level decision uncertainty*, IEEE Transactions on Evolutionary Computation 20(2), 199–217 | work 1, ref. [29] | the journal version of m-BLEAQ, with an uncertain follower decision. Decision 1 | IEEE; not checked |
| Singh, H. K., Islam, M. M., Ray, T. and Ryan, M. (2019), *Nested evolutionary algorithms for computationally expensive bilevel optimization problems: variants and their systematic analysis*, Swarm and Evolutionary Computation 48, 329–344 | work 6a, ref. [13] | a systematic study of nested budgets for expensive bilevel problems. Decisions 2 and 4 | Elsevier; not checked |
| Shulajkovska, M., Smerkol, M., Dovgan, E. and Gams, M. (2023), *A machine-learning approach to a mobility policy proposal* (Heliyon, judging by the ISSN in the link of work 3) | work 3, §2 and ref. [27] | machine-learning surrogates of MATSim for policy tests; work 3 says they cut one policy check from 3 hours to about 10 seconds. Decision 2 | Heliyon is an open-access journal; not checked |
| Kieffer, E. (2019), *Co-evolutionary hybrid bi-level optimization*, doctoral thesis, University of Luxembourg, ORBilu `https://orbilu.uni.lu/handle/10993/38566` | web search, 22 Dec 2026 | may contain work 6c in full. Decision 2, low priority | ORBilu; not checked |

## Needs a download

Work 7 (Cortina, Khalesian, Leclercq 2024) has no URL: no full text was found (see its entry). Work 4 (Wang, Ehrgott,
Dirks, Gupta 2014) was downloaded and read in the PDF round (22 Dec 2026), so its row is removed.

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| Sinha, Malo, Deb 2015, EMO 2015, LNCS 9018, 426–443 (m-BLEAQ) | https://link.springer.com/content/pdf/10.1007/978-3-319-15934-8_29.pdf | 511,419 bytes, application/pdf (HTTP HEAD, 22 Dec 2026) | ETH licence (Springer) | the m-BLEAQ method and its test budgets; low priority, because work 1 already gives its principle and cost |
| Kieffer, Danoy, Bouvry, Nagih 2017, GECCO '17 Companion, 1614–1621 | https://dl.acm.org/doi/pdf/10.1145/3067695.3082537 | not known: the HEAD request met a Cloudflare check (HTTP 403); the ORBilu preprint is 1.72 MB per its record page, but restricted | ETH licence (ACM); the user must open it in a normal browser | the nested Bayesian baseline that BILBO and Ekmekcioglu et al. compare against; low priority |
| DIT4TraM Deliverable D5.2 (2024), *Short-term and long-term fair cooperation schemes towards social optimum* | https://ec.europa.eu/research/participants/documents/downloadPublic?documentIds=080166e5121b7c73&appId=PPGMS | not known: the HEAD request gives text/html with no length | public (CORDIS) | the source of chapters 4–5 of Hryhoryeva's thesis, already read in record A2; lowest priority |
