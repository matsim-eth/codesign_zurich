Status: done (11 Dec 2026). Entries 1–4 (Dandl et al. 2021, partly from the earlier record R2; He et al. 2026b, Natterer
et al. 2025 and Kügler et al. 2026, read in full); entries 5–7 (Shanahan 2025, Liu et al. 2024, Ma and Chow 2022, read
in full from local PDFs); answer, leads and downloads updated. Next (main agent): check the load-bearing claims of
entries 5–7; decide on the two theses under *Needs a download*.

# Reading record A: regulator–operator games with agent-based simulators

- Question: has a policymaker–operator–traveller problem (a regulator, an on-demand or robotaxi operator,
  and travellers simulated by an agent-based or similar model) been formulated and solved, in particular
  with a leader that has several objectives? Which method, which budget of simulation runs, which results?
- Decisions it informs (`phase_1/scoping.tex`, *Target*; `phase_1/spec.tex`, *Search driver*, *Search result*):
  1. the best-response rule of the operator;
  2. the search method;
  3. the libraries;
  4. the budget of runs.
- Rules of this record: each fact has its location in the source; each work has its evidence basis
  ("read in full", "read in part (sections ...)", "not read"); quotes are under 15 words.

## Facts carried from existing records (not read again)

All records below are earlier reading records kept in a private repository (not shared). Each fact is used as the record states
it, with the record's location in the work. The record's evidence basis is given per work.

**Earlier record 1: leader–follower design**

- Sinha, Malo and Deb 2018, review of bilevel optimisation (read in full, arXiv v2):
  - bilevel programming is strongly NP-hard (§I);
  - the optimistic position (the follower picks the optimum best for the leader) and the pessimistic position
    (worst for the leader) are defined in §II-A and §II-B; the pessimistic optimum needs stronger assumptions
    (§II-B, Theorem 2);
  - nested methods are "computationally very expensive" for large problems (§IV-A); evolutionary methods can
    use surrogate models of the follower's reaction (§IV);
  - an exact method for multiobjective bilevel problems (Eichfelder) does not scale (§VI-C).
- Nnene, Joubert and Zuidgeest 2023, transit design with MATSim (read in full):
  - MATSim computes the passengers' response to each candidate network (§2.1.2, §3);
  - each candidate is scored by 30 parallel MATSim runs of 80 iterations, averaged (§4.2);
  - the genetic algorithm NSGA-II returns a near-optimal set of 14 networks for two objectives (§4.3, §5.1,
    Table 1); it stops at 50 generations, when the hypervolume stops rising (§5.1.1);
  - one experiment took about 15 minutes on up to 240 cluster nodes (§5, Fig. 9);
  - §2 names Dandl et al. 2021 (tri-level, Bayesian optimisation, agent-based, Munich) and Ma and Chow 2022
    (bilevel, agent-based lower level, Brooklyn).

**Earlier record 2: Gu and Saberi**

- Gu and Saberi 2021, simulation-based toll design, Melbourne (read in full, arXiv v1):
  - one objective evaluation is one simulation run, one replication, because the model has "rather low
    simulation stochasticity" (pp. 6, 11);
  - four derivative-free methods; regressing kriging (RK, a surrogate model of the simulation's input–output
    map) performs best on the 16-variable problem, with a budget of 100 runs per search (3 searches); DIRECT
    used nearly 600 runs; SPSA 200 per starting point (pp. 23–27; record, Q7 table);
  - metaheuristics "are not advisable" because they need many evaluations (p. 3);
  - no convergence guarantee for the black-box problem (pp. 21, 26–27).

**Earlier record 3: equilibrium problems**

- Carvalho et al. 2024 (read in full, arXiv v6): the optimistic assumption on followers "may be quite
  restrictive" when the followers' game has several solutions (§3.2).
- Feinstein and Rudloff 2024 (read in full, arXiv v5): with vector-valued costs, fixed weights miss equilibria
  (§4.2, Example 4.6; Remark 4.2).
- Eichfelder 2010, multiobjective bilevel optimisation: not read (PDF only).

**Earlier records found beyond the brief's list** (same rules apply)

- Earlier record R2, regulation of mobility and energy (11 Nov 2026):
  - §2, Dandl et al. 2021, **read in full** (arXiv v1): see entry 1 below, which uses it;
  - §4, Zhou, Zhong, Yang, Gong, Xiao, Jiang 2026, *Pareto optimal regulatory strategies for coupled
    ridesourcing and taxi markets with impatient passengers*, Transportation Research Part E 208, 104677,
    doi:10.1016/j.tre.2026.104677, **read in full** (accepted manuscript):
    - upper level: four objectives (passengers' cost; profits of taxi drivers, ride-sourcing drivers and the
      platform) over four regulations (fleet cap, two fares, a wage floor) (eqs. 1–4, p. 10; p. 9);
    - lower level: an agent-based simulation on a 17 × 17 grid with logit choices (§4.1, pp. 15–20);
    - method: multi-objective Bayesian optimisation with a hypervolume-based probability of improvement;
      10 initial samples and 70 iterations, so 80 simulations (pp. 25–28, 33);
    - the platform does not optimise in the model (Table 2, p. 14; Algorithm B.1, p. 42);
    - no guarantees; Hangzhou case (pp. 28–29).
  - §5, Li, Zhang, Zardini 2026, arXiv:2605.18687, from its own record (read in full): the municipality pays
    the least transfer that makes one socially optimal target dominant for two operators (AMoD and transit);
    no bilevel search; logit passengers, no simulator; Manhattan.
- Earlier reading notes (two files):
  He, He, Ghadamian, Dörfler, Frazzoli, Zardini, *Hierarchical Strategic Decision-Making in Layered Mobility
  Systems*, arXiv:2511.08734v2, ECC 2026, **read in full** (21 and 28 Sep 2026):
  - a tri-level game: municipality (taxes, subsidies, a licence cap), two operators (public transport and a taxi
    service with a driver), travellers in a congestion equilibrium (Frank–Wolfe on the Beckmann form);
  - model-free: municipality and operators update by a projected two-point zeroth-order scheme; a neural
    network pre-trained offline approximates the operators' equilibrium map;
  - the municipality minimises one weighted sum of welfare, emissions and revenue (eq. 8a); one policy returned
    (Definition 3);
  - Zurich network: 891 vertices, 4,244 edges, 1,928 trips in one hour; compared with Bayesian optimisation
    and a genetic algorithm (best objective −61.96 against −27.37 and +5.59 CHF per hour).

## Works chosen

| Work | Why (one line) | Basis in this record |
|---|---|---|
| 1. Dandl et al. 2021 | The closest precedent: regulator, MoD operator and travellers, agent-based simulator, nested Bayesian optimisation | R2 record (read in full) + §§2–8 re-read for budget, noise and best response |
| 2. He et al. 2026b, arXiv:2611.18313 | Newest work, same city and same three levels; existence proofs; compares a model-free controller with three black-box optimisers | read in full |
| 3. Natterer et al. 2025, arXiv:2501.11057 | Surrogates of an agent-based model (MATSim) for policy search; bears on the budget and the libraries | read in full (an extended abstract) |
| 4. Kügler et al. 2026, arXiv:2611.07122 | Regulator over a profit-seeking AMoD operator in a simulator, with Dandl; a learning-based alternative | read in full |
| 5. Shanahan 2025, MSc thesis, VU Amsterdam | Operators' best responses computed in a loop around MATSim runs; bears on decision 1 | read in full |
| 6. Liu et al. 2024, Cities 146, 104742 | A planner with two objectives over a land-use and transport model, solved by multi-objective Bayesian optimisation; bears on decision 2 | read in full |
| 7. Ma and Chow 2022, TRR 2676(4), 41–57 | A leader over a city-scale MATSim lower level, with runs of about 11 hours; bears on decisions 2 and 4 | read in full |

- AMoD: automated mobility-on-demand. MoD: mobility-on-demand.
- Not chosen, with the reason, under *Leads not read* and *Needs a download*.

## Entries

### 1. Dandl et al. 2021: regulator, MoD operator and travellers, nested Bayesian optimisation

**Bibliographic data.** Florian Dandl, Roman Engelhardt, Michael Hyland, Gabriel Tilg, Klaus Bogenberger, Hani S.
Mahmassani, *Regulating mobility-on-demand services: Tri-level model and Bayesian optimization solution approach*,
Transportation Research Part C 125 (April 2021) 103075, doi:10.1016/j.trc.2021.103075 (Crossref record, checked
11 Dec 2026: six authors, title, volume and article number as given). Preprint arXiv:2102.10382v1, 20 Feb 2021,
the only version; arXiv comment "submitted to Transportation Research Part C, Special Issue on ISTTT24" (arXiv API,
11 Dec 2026). Nnene et al. 2023 carry it as "Dandl et al. 2021" (earlier record, §2); their description (tri-level,
Bayesian optimisation, agent-based, Munich) matches this work.

**Evidence basis.** Read in full in the earlier record R2 (§2, arXiv v1 PDF, 11 Nov 2026). Here, §§2–8 re-read in the
arXiv HTML of v1 (11 Dec 2026), for the passages R2 does not cover (nesting, budget, noise, best response,
software). §1 and Appendix A were not re-read. Figures 1–3, 6–7 and 9–11 have no image in the HTML: not seen.
Locations are the sections and equations of v1. The journal version was not read.

**Problem.**
- Three levels (§3.1–§3.2, eqs. 1–3): the regulator maximises social welfare W; one operator of pooled automated
  MoD maximises profit P given the rules; each traveller maximises utility. The paper calls it "a non-cooperative
  game" with a hierarchy (§3.1).
- Regulator (4 variables, Table 1): parking fee in the inner zone (2.50–5.00 €); distance toll above a density
  threshold (0–1 €/km, eq. 23); a scale factor of transit frequencies (0.25–2.0, eqs. 24–27); a number of vehicle
  licences (1–50,000). One more rule is fixed: only a pooling service is allowed (§5.1, §7).
- Operator (3 variables, Table 1): fleet size (0 to the licence cap); distance fare (0.25–2.00 €/km); a surge factor
  applied above 75 % utilisation (1.0–10.0) (§5.5.4).
- Profit (eq. 28): fares minus fixed and distance costs minus tolls. Welfare (eq. 30): travellers' utilities, transit
  revenue minus cost, parking and toll revenues, minus emission costs.
- Travellers: logit choice among car, transit and AMoD, one value of time (eq. 11–14, §5.2); travel times scaled by
  network fundamental diagrams (NFD) of two zones (eqs. 15–16, §5.3.1); transit crowding (eqs. 17–18).

**Method.**
- Simulation-optimisation (§4): Bayesian optimisation (BO) at both upper levels; the agent-based simulation at the
  lowest level. The paper says the simulation "solves for user-equilibrium" (§4). My reading: §5.4 describes one
  pass in which each traveller chooses once, given the operator's current offer; no day-to-day iteration is
  described.
- Two loops (§4, Fig. 2): the operator loop iterates "until a solution to Eqn. (2) is found"; then the regulator
  loop iterates "until the solution converges". No stopping rule is given (full-text search for "criterion",
  "terminat", "toleran": no hit).
- Surrogates (§4): Gaussian processes with a Matérn kernel, ζ = 5/2 (eq. 7); acquisition by upper confidence bound,
  with κ_n from Srinivas et al. 2012 and δ = 0.1 (eqs. 9–10); κ capped at 1 after 34 operator iterations, because
  the search "hardly exploited the prior knowledge" (§6.5.2).
- **The key device for the best response** (§4, paragraph before *Gaussian Process*; §6.5.4): one profit surrogate
  P(x^r, y^s) over the joint 7-dimensional space. Data from nearby regulator settings inform the operator's search in
  a new regulator setting. Many regulator settings start in parallel and share data after each evaluation (§4,
  *Parallel Initialization*).
- **The best response used.** The welfare surrogate W(x^r, y^{s,*}(x^r)) is defined on the 4 regulator variables;
  "only the simulations with the highest operator profit contribute data points", one per regulator setting
  (§6.5.4). My reading: the best response is the best evaluated operator setting; it is not exact, no ε is stated,
  and ties are not discussed (search for "optimistic", "pessimistic", "unique": no hit on this point).
- Start: Sobol sequences plus the corners of each box, first for the operator without regulation, then for the
  regulator (§4). Variables scaled to [0, 1] (§6.3).

**Budget and cost.**
- 272 initial operator settings in the case without regulation, then one new setting per BO step (§6.5.1–§6.5.2).
- 272 initial regulator settings, each with its own operator search (§6.5.2).
- Each set of variables is evaluated by 3 simulations of the morning peak (6–9 am), with different random seeds
  (§6.3). My arithmetic: at least (272 + 272) × 3 = 1,632 simulations before the BO steps. The total is not stated in
  the text; Fig. 9 shows the iterations (image not available, not seen).
- Run time per simulation and hardware: not stated (full-text search, 11 Dec 2026). Computing time was given by the
  Leibniz Supercomputing Centre on its Linux cluster (§9).
- The model was made cheap on purpose: two NFD zones instead of a traffic simulation, pre-computed transit skims,
  insertion heuristic for pooling, only the 3-hour peak (§5, §5.3, §5.4, Fig. 5). Scale: 2.3 million daily trips in
  Munich, 18 % in the peak (Fig. 5 caption).

**Noise.** 3 seeds per set of variables (§6.3). The Gaussian process of eqs. (4)–(6) has no noise term (my reading
of the equations); "noise" does not occur in the text (search).

**Several objectives.** One weighted welfare (eq. 30). A second weighting, "Pro-PT" (eqs. 31–36), gives a second
answer; the paper calls the problem "multi-objective" (§6.4). Re-weighting needs no new simulation, because the
weights do not enter the simulation and the components are stored (§6.4, last paragraph; §8.1). No Pareto front
("Pareto": no hit).

**Results** (Table 2). Default welfare: maximum toll (1 €/km), minimum transit frequency (0.25); the operator cuts
its fleet from 25,400 to 14,600 and raises its fare from 0.86 to 1.01 €/km. Pro-PT: parking fee 4.84 €, toll
0.06 €/km, frequency 1.23. The licence cap binds in neither (§6.5.3).

**Guarantees and limits, as stated.** Bilevel problems are non-convex, and global optima are hard to obtain
(§2.2). The main limit is the computing time of the tri-level model, traded against resolution and sensitivity to
the rules (§8.2). Results are specific to the city (§8.2). The weights must be chosen explicitly and checked (§7).

**Software.** OpenTripPlanner for transit routing (§5.3.2). No BO library is named (search: "python", "library":
no hit). The simulation model is the authors' own (§5). Their later open-source simulator FleetPy (Engelhardt,
Dandl et al., arXiv:2207.14246, 2022) cites this work (arXiv and OpenAlex records only; FleetPy not read).

**Relevance to our study (my reading).**
- The same three levels and the same kind of knobs (tolls, licences, fares, fleet size). It is the direct
  precedent of our target, with one scalar welfare instead of four objectives and one operator.
- The joint surrogate over (x^r, y^s) is a concrete answer to decision 2: it shares runs across leader policies
  instead of a fresh operator search per policy.
- Decision 1: the paper takes the best evaluated operator point as the best response, with no ε and no tie rule.
  Our search result must report the uncertainty of each best response (`spec.tex`, *Search result*), which this
  paper does not.
- Decision 4: more than 1,632 runs of a 3-hour, aggregated model. A MATSim run of 1.5–2 hours on 48 cores makes this
  budget out of reach at first. The budget must come from a cheaper design: fewer variables, coarser grids or
  surrogates.
- Differences: no MATSim; one-shot mode choice per traveller; no noise model; one weighted objective.

### 2. He et al. 2026b: municipality, two competing operators and travellers in Zurich, model-free control

**Bibliographic data.** Mingjia He, Zhiyu He, Jan Ghadamian, Florian Dörfler, Emilio Frazzoli, Gioele Zardini,
*Hierarchical Interactions in Mobility Networks: A Model-Free Feedback Approach*, arXiv:2611.18313v1 [eess.SY],
13 Nov 2026, 12 pages; licence CC BY-NC-ND 4.0 (arXiv API and HTML header, 11 Dec 2026). No journal reference. ETH
Zürich (IDSC; Automatic Control Laboratory; Institute of Construction and Infrastructure Management) and MIT (LIDS).
It extends the ECC 2026 paper (arXiv:2511.08734, "He et al. 2026a" above) in four ways: a stochastic user
equilibrium, structural theorems, operator equilibria computed online with a stopping rule instead of a learned
surrogate, and a larger case study (§I-B, last paragraph). Not peer-reviewed, as far as the records show.

**Evidence basis.** Read in full, arXiv HTML v1 (11 Dec 2026): abstract, §I–§VI, Algorithm 1, Tables I–V,
Appendix A; the references consulted for single entries. Figures 1–7 are images: only their captions were seen.

**Problem.**
- Three levels (§II-A, Fig. 1): a municipality; two competing operators, public transport (PT) and taxi (TX); three
  traveller groups with different values of time (19, 32 and 12 CHF/h, Table V).
- Municipality z = (τ, λ, σ) (§II-B): revenue taxes or subsidies τ_k ∈ [−1, 1] as a fraction of fare revenue; a
  licence cap λ on the taxi fleet; integration subsidies σ per transfer between PT and TX. Five variables in the case
  study (Table V).
- Operators (§II-B, Table I): PT chooses frequency and two prices (3 variables); TX chooses fleet size and four prices
  (5 variables). Waiting times: half the headway for PT; a spatial-matching law for TX (eq. 2). Each operator
  minimises minus after-tax revenue plus operating cost minus subsidies (eqs. 7a, 8a); the licence enters as w ≤ λ
  (eq. 8d).
- Travellers: logit stochastic user equilibrium (SUE) on a multimodal graph with BPR congestion on roads (eqs. 1,
  3–5; Definition 1).
- Municipality's objective: one weighted sum of travel cost, taxi emissions and net fiscal revenue (eq. 11), with
  weights 1, 0.12, 0.2 (Table V).
- **The equilibrium notion is optimistic**: Definition 3 minimises over the induced follower equilibria, "in which ties
  among follower equilibria are broken in favor of the leader" (§II-E, last paragraph).

**Method.**
- Theorems (§III): the SUE flows exist and are unique (Theorem 1) and are Lipschitz and continuously differentiable in
  the operators' strategies (Theorem 2); the variational inequality (VI) of the operator game has a solution for every
  policy (Theorem 3, by Brouwer); a Stackelberg equilibrium exists when VI solutions replace Nash equilibria
  (Theorem 4). A VI solution is "a first-order (stationary) equilibrium rather than a Nash equilibrium" (§III-B).
  Theorem 4 "does not provide a way to compute" the optimum (§III-C).
- Algorithm 1, three nested loops (§IV): the municipality takes projected steps along a two-point zeroth-order
  gradient estimate (two perturbed policies per step); the operators update in turn with the same estimator; the
  SUE is computed by the method of successive averages.
- **Best-response rule.** The operator loop stops when a residual r(x) ≤ ε_MNE = 0.03; r combines the VI residual and
  each operator's projected-gradient residual, all estimated by zeroth-order differences (§IV, *Stopping rule*; §V).
  The paper calls the result a "certified operator equilibrium". The equilibrium is selected implicitly by the
  initialisation (§VI, second open direction).
- Warm starts: the operator loop at a new policy starts from the equilibrium of the nearest evaluated policy; each
  SUE starts from the previous flow (§IV; Algorithm 1, line 6).

**Budget and cost.**
- Operator loop: 100 policies by Latin hypercube, 8 random starts each, 800 runs; median 6 rounds, 90 % within 16,
  all within 42 (§V, Fig. 3).
- Grid: 5 levels per variable, 5^5 = 3,125 policies, each with a certified operator equilibrium (§V, Table II).
- Optimiser comparison: 200 evaluations of the municipal objective per run; tuning on 3 seeds, comparison on 20 seeds
  (§V, Table III).
- Hardware: Python 3.10 on one core of an AMD EPYC 7763 node of the ETH Euler cluster (§V). Run times are not
  reported (search for "seconds", "hours", "runtime": no hit). My reading: one evaluation is a static network
  equilibrium of one hour of demand (1,928 trips, §V), far cheaper than one MATSim run.

**Noise.** The model is deterministic ("noise": no hit). Spread comes from the operator equilibrium selected: across
8 starts, the median relative spread is 0.3 % of the municipal objective and 1.2 % and 1.7 % of the TX and PT profits
(§V). The differences between optimisers (19 to 76 CHF/h) are "small relative to the variation of the objective
across operator initializations" (§V, *Top-Level Performance Optimization*).

**Several objectives.** One weighted sum (eq. 11). On the grid, the paper adds a Pareto reading of the operators'
profits (Fig. 5) and counts policies that improve both operators (33) and, in addition, the travellers and the
municipal objective (24) (Table II). A multi-objective municipal problem "rather than fixing their relative weights a
priori" is named as open (§VI, last direction).

**Results.** Best grid policy 46,593 CHF/h against 48,414 without intervention; 89 % of the grid improves on it (§V).
Terminal policies over 20 runs (Table IV): model-free controller median 46,614 (standard deviation 13), CMA-ES 46,690
(43), genetic algorithm 46,634 (61), Bayesian optimisation 46,633 (39) CHF/h. Every method finds, during a run, a best
value between 46,591 and 46,609 CHF/h (§V). The objective is flat along the PT integration subsidy and the licence near
the optimum (§V).

**Guarantees and limits, as stated.** Existence, not convergence; the effect of inexact inner equilibria on the
municipal updates is open (§VI, first direction). Several operator equilibria may exist, and the choice among them is
not characterised (§VI, second). Stochastic and time-varying demand, more operators and a multi-objective municipality
are future work (§VI).

**Software.** Python 3.10 (§V). The three black-box optimisers are cited by their reviews or original papers
([47]–[49]); no library is named (search: "library", "package", "botorch", "optuna", "pymoo", "pycma": no hit).

**Relevance to our study (my reading).**
- The closest structure in the literature: the same city, a municipality with taxes, subsidies and a licence cap,
  competing operators, travellers reacting. It is not agent-based: a static SUE on 1,928 trips.
- Decision 1: it gives a precise template for "within ε": an ε-stationary operator equilibrium with a residual test,
  optimistic selection in the definition, and selection by initialisation in the computation. With one operator, as in
  our target, the operator's VI reduces to its own first-order condition: a local, not global, best response.
- Decision 2: on a smooth, deterministic model, Bayesian optimisation, CMA-ES, a genetic algorithm and the model-free
  controller reach policies of the same quality within 200 evaluations. Our runs are noisy and 1.5–2 hours each; a
  two-point gradient method needs two full operator searches per leader step, which our budget cannot pay.
- Decision 4: 200 leader evaluations, each with up to 42 operator rounds of several evaluations, is affordable for a
  network model, not for MATSim runs at our cost.
- The grid analysis (Table II) is a simple and useful output for a report to the city: which policies improve every
  stakeholder.

### 3. Natterer et al. 2025: a graph neural network as a surrogate of MATSim for policy studies

**Bibliographic data.** Elena Natterer, Roman Engelhardt, Sebastian Hörl, Klaus Bogenberger, *Machine Learning
Surrogates for Optimizing Transportation Policies with Agent-Based Models*, arXiv:2501.11057v2 [cs.CE], 17 Feb 2025
(v1 19 Jan 2025); licence CC BY-NC-ND 4.0. An **extended abstract** "accepted for presentation" at TRISTAN XII,
Okinawa, June 2025 (title footnote). No journal reference (arXiv API, 11 Dec 2026). TU Munich and IRT SystemX, Paris.
Hörl "provided the MATSim simulation for Paris" (§6).

**Evidence basis.** Read in full, arXiv HTML v2 (11 Dec 2026): §1–§6, Table 1, references. Figures 1–2 are images:
only their captions were seen. v1 was not compared.

**Problem.** No optimisation and no game. The study learns a map F from policy inputs to the MATSim output: the change
of car volume on each road (eqs. 1–3, §2). One policy type: a 50 % capacity cut on primary, secondary and tertiary roads
in a random set of Paris's 20 districts (§3).

**Method.** A graph neural network on the dual graph of the road network (roads as nodes), with static, positional
and policy features; two PointNet layers, two Transformer layers and one graph attention layer (§2, Fig. 1); trained
on the mean squared error (eq. 2).

**Budget and cost.**
- Training data: 10,000 MATSim scenarios of a 1 % population sample; split 80/15/5 % (§3).
- Base case: MATSim without policy, 50 random seeds, averaged (§3).
- One prediction takes 0.1 s (§3). The run time of one MATSim scenario and the hardware are not given (search for
  "hour", "minute", "GPU": no hit).

**Noise.** The base case averages 50 seeds (§2, §3). Each policy scenario is, in my reading, one run: the text says
only that the scenarios were simulated (§3). The authors explain the better fit on primary roads by "reduced
stochastic variation" there (§3).

**Several objectives.** None; one output, car volume per road.

**Results** (Table 1, §3). R² = 0.76 on all roads (MSE 24.95 against 103.47 for the naïve baseline); 0.92 on roads
with the policy; 0.39 on roads without it. The model learns direct effects and is weaker on indirect effects such as
detours (§3).

**Limits and next steps, as stated** (§4): only car volumes; mode shift and transit use, other policies, dynamic
scenarios and transfer to other cities are future work. Simulation-based optimisation is the long-term aim, not done
(§1, §4).

**Software.** MATSim (§3). No machine-learning library is named (search for "torch": no hit). §1 cites Dandl et al.
2021 and Huo et al. 2023 (Bayesian optimisation for congestion pricing) as ways to reduce the number of simulations.

**Relevance to our study (my reading).**
- It does not answer the regulator–operator question. It shows the price of a surrogate of MATSim: 10,000 simulated
  scenarios of a 1 % sample for one policy type and one output. With our 10 % sample, 1.5–2 hours on 48 cores per run, such a training
  set is out of reach.
- The weak fit off the policy roads (R² 0.39) warns that indirect effects, such as mode shift and detours, are the
  hard part. Our objectives (congestion, emissions, welfare, PT use) are mostly indirect effects.
- For decision 2, a surrogate learned once over the whole knob space is not a near-term option for us. A surrogate fit
  during the search (Bayesian optimisation, as in entry 1) fits our budget better.

### 4. Kügler et al. 2026: a regulator's penalties on a learning AMoD operator

**Bibliographic data.** Korbinian Kügler, Carolin Schmidt, Florian Dandl, Filipe Rodrigues, *Regulating Autonomous
Mobility-on-Demand Operators with Fixed and Adaptive Penalties: A Multi-Agent Reinforcement Learning Approach*,
arXiv:2611.07122v1 [cs.LG], 4 Nov 2026; arXiv perpetual non-exclusive licence (not an open licence). No journal
reference (arXiv API, 11 Dec 2026). TU Munich and Technical University of Denmark. Not peer-reviewed, as far as the
records show.

**Evidence basis.** Read in full, arXiv HTML v1 (11 Dec 2026): abstract, §I–§VI, the appendix on rebalancing, the
supplementary sections S-I to S-VII, Tables I–VI and S1–S3; the references consulted for single entries. Figures are
images: only their captions were seen.

**Problem.**
- A regulator, one AMoD operator, fixed public transport, and travellers (§III). Two penalty instruments, used
  separately: on prices above 1.2 times the historical fare (surge pricing), and on regional service rates below a
  target (eqs. 4–7).
- Static regulation: fixed penalties; the operator's problem is a Markov decision process (MDP). Dynamic regulation: the
  regulator changes regional penalties every hour from partial observations; a partially observable stochastic game
  (POSG) (§IV-B).
- Operator: regional price factors and target shares of idle vehicles, every 3 minutes; profit minus penalties
  (eq. 3). Travellers: binary logit between AMoD and transit, Poisson demand, a 6-minute waiting limit (eqs. 8–11).
- Simulator: 12 regions of southern Manhattan, 15:00–20:59 on 20 Sep 2013, 120 steps, 850 vehicles; adapted from
  Gammelli et al. 2022; transit times from the FleetPy router (§V; S-III). A region-level model, not agent-based on a
  road network.

**Method.** The operator is trained by Soft Actor-Critic, the regulator by Advantage Actor-Critic; both use one graph
convolutional layer and three dense layers (§IV-C). The operator is pre-trained with varied static penalties before
joint training (§IV-C). 20,000 training episodes per model; evaluation over ten test runs (§V; Table S1).

**Budget and cost.** 20,000 episodes of the 6-hour region model per training (Table S1). No run time and no hardware
are reported (search for "GPU", "CPU", "training time": no hit). Code: github.com/korbiniankuegler/rl-regulating-amod
(§V, footnote 1; not opened).

**Noise.** Demand and mode choice are random (Poisson and Bernoulli draws, §IV-B1); results are means and standard
deviations over ten test runs (§V); the scenario is described over 100 simulation samples (Table S2).

**The operator's response is not always a best response.** Under surge-pricing penalties of 1 and 5 US$, the operator
trained without regulation earns more under those penalties than the operator trained with them (Table III). The
authors attribute this to high penalties during early exploration: "Observed responses may therefore partly reflect
training artifacts" (§V-A1). Under dynamic regulation the selected policy pair is the one with the best regulator
reward, not the best operator reward (§V-B1). The words "Stackelberg", "equilibrium" and "best response" do not occur
(search).

**Several objectives.** The regulator's reward is one weighted sum of service deficits and penalty levels, with a
weight λ ∈ {1, 0.1, 0.05, 0.01} (eq. 13, §V-B). The paper reports the regulator, operator and traveller outcomes side
by side for each λ (Tables IV–V), with no Pareto front.

**Results.** Fixed surge penalties cut the share of travellers facing excessive prices from 22 % to 1 % (Table I).
Dynamic service-availability penalties beat static penalties of the same mean level by up to 15.6 % in regulator
reward (Table IV), but not at every weight (§V-B1). Peak-hour deficits persist when the fleet is nearly fully used
(§V-B3; Table II).

**Limits, as stated** (§V-A1, §VI): training artefacts in the operator's response; one operator; homogeneous
travellers; the expected AMoD service quality is not in the mode choice; competing operators are future work.

**Relevance to our study (my reading).**
- On topic, but a different problem: operational, closed-loop regulation every hour, not a strategic choice of tax,
  subsidy and service area before a season. It does not give a method for our target.
- For decision 1 it gives a warning and a check. A learned or searched best response can fall short of the true one,
  and the shortfall can be found by cross-evaluation: evaluate the operator strategy found for one policy under
  another policy, and compare (Table III). The same check applies to any best response we estimate from a few runs.
- Its region-level simulator makes 20,000 episodes cheap. Learning an operator policy by reinforcement learning on
  MATSim is not feasible at our cost per run.

### 5. Shanahan 2025: operators' best responses fitted between MATSim runs (MSc thesis)

**Bibliographic data.** Lewis Shanahan, *Cheap, Fast, Fair? Welfare Effects of Market Structure in Automated Mobility: A
Game-Theoretic Comparison of Monopoly, Duopoly, and Public–Private Partnership*, MSc thesis, Department of Spatial
Economics, School of Business and Economics, Vrije Universiteit Amsterdam, 29 June 2025 (title page; p. 3: submitted
28 June 2025); supervisor Erik Verhoef; 153 pages. An MSc thesis, not a conference paper as the search summary said; not
peer-reviewed. PDF: https://spatialeconomics.nl/wp-content/uploads/2025/10/STR_2025_Shanahan-L.-Cheap-Fast-Fair-Welfare.pdf
(2,933,404 bytes); local copy in `data/literature/shanahan2025/` (git-ignored).

**Evidence basis.** Read in full (11 Dec 2026), local PDF: the text layer of all 153 pages; the pages whose formulas,
tables or figures the text layer garbles were rendered and read as images (pp. 27–28, 41–43, 50–53, 55–57, 60, 69–73,
75–78, 85–86, 89, 94, 99–106, 122, 144–153). Pages 144–145 are blank. Printed page numbers equal the PDF page numbers.
The thesis numbers two sections 4.3.2 (pp. 67, 71) and two appendices G (pp. 137, 146), so locations below give pages.

**Problem.**
- Three market structures for automated taxis (AT) beside a bus operator (PT) (§1.1, p. 13; pp. 68–73): monopoly (one
  profit-maximising AT firm; a PT operator that maximises its net financial benefit); duopoly (two identical AT firms);
  public–private partnership (PPP: one social planner sets AT and PT service to maximise welfare).
- Roles: the operators are the leaders; the travellers in MATSim are the followers (§1.3, p. 18). No regulator acts on
  the operators: no tax, toll or subsidy is a decision variable (full-text search for "regulat", "toll", "subsid").
- Decision variables in the MATSim model: AT fleet size F and PT headway h. Fares are fixed by rules (pp. 63, 69).
- Three models: an analytic benchmark with homogeneous travellers (ABC, §4.1); a logit model with three income classes on
  one link (HMCDM, §4.2); the MATSim loop AEIOU, "Approximating Equilibria Iteratively – Operators & Users" (p. 20; §4.3).
- MATSim scenario: two synthetic 10 × 30 grids (600 nodes) joined by two bridges; 20,000 facilities; 15,000 agents in
  three income classes, all with one activity chain; AT served by MATSim's multi-mode DRT module (pp. 64–66; App. A,
  pp. 118–122). Values of time from Kolarova et al. 2019 and costs from Tirachini and Antoniou 2020, for Munich (§3).

**Method.**
- Outer loop in Python around MATSim (pp. 67–68; Fig. 1, p. 60): write the inputs for the current F and h; run MATSim;
  parse demand, waiting times, vehicle-km and mode shares; re-fit a demand model on all past runs; compute each
  operator's optimal variable; repeat until the variables "stabilise" (p. 70). No tolerance is given (search for
  "toleran", "criterion", "threshold": no hit).
- **The best response is computed on a fitted demand model, not on MATSim.** Demand is log-log in F and h, re-fitted at
  each step by weighted least squares (WLS), with weights that decay with the age of a run (pp. 69–70). A "bounded scalar
  optimiser" gives F* and h*; the next state moves towards them by a smoothing factor (p. 70; duopoly, p. 72). The PPP
  planner maximises welfare over (F, h) by dual annealing (p. 73).
- Objectives (pp. 70–73): AT profit = (fare − cost per km) × distance × predicted demand, a cost "purely variable" in
  passenger-km (p. 70); the duopoly adds the empty-running ratio of the last run (p. 71). PT benefit = revenue − cost of
  the scheduled vehicle-km (p. 70). PPP welfare = producer plus consumer surplus of AT and PT (pp. 72–73).
- In game terms: best-response dynamics of a Cournot game between operators, with the MATSim travellers reacting at each
  step (p. 59; p. 68).
- **Fares were not optimised.** Pilots gave "persistent corner solutions", a flat landscape and positive own-price
  elasticities of AT demand (p. 63). Fares were then set by rules: a 100 % mark-up on cost (monopoly), cost (duopoly),
  cost plus 10 % of the capital cost (PPP) (pp. 50–51; App. C, pp. 125–129); in the monopoly loops, €0.001 and €0.009
  per metre (p. 102).

**Budget and cost.**
- Pilots: a 36-run central composite design over AT fleet (50–2,000), PT headway (5–60 min) and both fares (App. D,
  pp. 129–132); other pilots varied fleet, headway and fares, two seeds per configuration (pp. 62–63). The total number of
  pilot runs is not stated.
- Loops, one MATSim run per step: 10 and 34 steps in the monopoly at the low and the high fare (Figs. 15 and 14,
  pp. 102–103); about 42 and 50 steps in the PPP with fleet caps 5,000 and 10,000 (Figs. 18–19, p. 106; my count from
  the axes). No duopoly loop result (p. 100).
- One MATSim run: 50 iterations, 35 in the last PPP runs, because of time limits (p. 48; §8, p. 112). Run time and
  hardware: not stated (search for "hour", "CPU", "core", "GB").

**Noise.** MATSim's randomness and the short runs are named as a limit (p. 48). Pilots used two seeds per configuration
(p. 62). The loops use one run per step, in my reading: no replication is stated. The decaying WLS weights are meant "to
reduce noise" from older runs (p. 70). No noise model enters the optimisation.

**Several objectives.** None. Each decision maker has one objective (pp. 70–73). Equity by income class is reported
from the analytic HMCDM model, not optimised (§5.2, pp. 84–91).

**Results.**
- Duopoly: "a true Cournot competition between firms did not take place" (p. 100). AT demand grew almost linearly with
  fleet size (Figs. 12–13).
- Monopoly: at the low fare both operators cut service (AT fleet 800 → 50, headway about 23 → 58 min; Fig. 15). At the
  high fare, fleet and headway oscillate for 34 steps; "a pure strategy Nash equilibrium is not reached" (p. 103; Fig. 14).
- PPP: the fleet grows linearly to its cap, and the headway cycles without converging (Figs. 18–19, pp. 106–107). The
  author names the WLS weighting as a possible cause (p. 107).
- Robustness tables (App. G, pp. 146–153): over several settings of the loop's parameters (elasticity override,
  consumer-surplus weight, THETA), the loop returns the same values, many at the bounds (my reading; the tables have no
  explanation).
- MATSim demand: the service level dominates; fare effects are weak; the AT own-price elasticity has the wrong sign at
  high fares (pp. 92–98; Table 8: pseudo R² 0.0205 on 350,008 observations).
- Analytic models: each extra euro of AT cost goes with about €1.10 more profit under monopoly, €0.15 under duopoly and
  zero under PPP (HMCDM regression, p. 79; §6.1, p. 108).

**Guarantees and limits, as stated.** None proved. "the optimiser repeatedly failed to locate best-response strategies"
(§6.4, p. 110); no interior Nash equilibrium was found, and own-price elasticities had the wrong sign (p. 110). The
framework is not reliable for policy appraisal until the scoring is recalibrated and the optimiser improved (p. 110). The
corner solution "looks like a calibration artefact" (§6.2, p. 109). The short MATSim runs may contribute (§8, p. 112).

**Software.** MATSim with the multi-mode DRT module (p. 66); Java builders for the inputs (App. A); Python scripts with a
YAML configuration and pandas (App. D–E); R for regressions and figures (captions). No optimisation library is named
(search for "scipy": no hit); no code repository is given (search for "github": no hit).

**Relevance to our study (my reading).**
- The search summary was half right. A Python loop around MATSim does compute best-response fleet sizes. But it sets no
  fares, has no regulator above the operators, and did not converge.
- Decision 1: a best response fitted from a few noisy runs, and approached by best-response dynamics with smoothing,
  cycled or ran to its bounds. Our nested search does not iterate best responses between players: for a fixed policy
  x_M, the inner search maximises a model of Π over x_O.
- The AT cost had no per-vehicle term (p. 70; the PPP uses the same producer surplus, p. 72), so more vehicles only added
  demand and revenue, and the PPP fleet ran to its cap. Our template's example form of C, "a cost per vehicle plus a cost
  per vehicle-km" (`scoping.tex`, *Money flows*), must keep its per-vehicle term.
- Pessimistic ε-rule: fares moved MATSim demand little (pp. 63, 93). If Π is that flat in the fare, BR_ε(x_M) holds many
  fares, and the fare worst for the municipality decides the front. The pilots should measure the response to the fare
  and the seed noise before ε is fixed.
- Decision 4: 10 to 50 loop runs per scenario on a 15,000-agent synthetic network, with no converged result. It is not a
  usable budget benchmark.

### 6. Liu et al. 2024: a planner's two-objective pricing over a land-use and transport model, by Bayesian optimisation

**Bibliographic data.** Ao Liu, Shaopeng Zhong, Daniel (Jian) Sun, Yunhai Gong, Meihan Fan, Yan Song, *Joint optimal
pricing strategy of shared autonomous vehicles and road congestion pricing: A regional accessibility perspective*, Cities
146 (2024) 104742, doi:10.1016/j.cities.2023.104742; received 14 Jan 2023, accepted 8 Dec 2023, online 21 Dec 2023
(p. 1). A peer-reviewed journal article; Dalian University of Technology and others (p. 1). Local copy in
`data/literature/liu2024/` (git-ignored).

**Evidence basis.** Read in full (11 Dec 2026), local PDF of the journal version, 18 pages: the text layer of every page,
and every page with equations, tables or figures rendered and read as images (pp. 2–16).

**Problem.**
- Upper level: "urban planning departments" (§1.2, p. 3) choose two prices: the fare θ of shared autonomous vehicles
  (SAV), 0.1–3 yuan per km, and a cordon congestion charge ω on private cars, 10–30 yuan per entry (§2.2.3, eqs. 4–8;
  §4.2, p. 9). A base fare of 4 yuan per SAV trip is fixed, not a decision variable (p. 9).
- Two objectives (§2.2.1, eqs. 1–2): minimise the regional total flow time T = Σ q_ij t_ij (PCU·h); maximise the regional
  accessibility H_i = Σ_j A_j α exp(β + γ t_ij), with jobs A_j and α = 0.01, β = −0.4, γ = −0.15.
- Lower level: the integrated land-use and transport model (ILUTM) TRANUS. Logit models for location, trip generation,
  distribution, mode split and assignment, with capacity restraint, give an equilibrium of land use and traffic
  (§2.2.2, Fig. 1, eq. 3). It is a "macro static" model (§6, p. 16), not agent-based.
- **No operator optimises in the main problem.** The planner sets the SAV fare itself; TRANUS sizes the fleet to the
  demand, with no limit (§2.2.2, p. 4). An operator appears only in one comparison scheme, G1 (§5.1, p. 10): it maximises
  profit = fare revenue − 0.5 yuan per vehicle-km over the fare alone, with the charge fixed at 20 yuan.
- Case: Jiangyin City, China; 265 zones, 56 inside the cordon; six modes; model years 2010–2040 in five-year steps,
  results for 2040; SAV market share fixed at 40 % (§4.1–§4.2, p. 9).

**Method.**
- Multi-objective Bayesian optimisation (MBO): one Gaussian process per objective, zero mean and "zero-noise", Matérn 5/2
  kernel, hyperparameters by gradient on the log marginal likelihood (§3.1, eqs. 9–15).
- Acquisition: hypervolume-based probability of improvement, Hv-PoI (Couckuyt et al. 2014) (§3.2, eq. 17). One new point
  per step (§3, p. 6).
- Loop (§3.3, Fig. 4): a Latin hypercube start; fit; maximise Hv-PoI; run TRANUS; update the Pareto set; stop when the
  change of the hypervolume improvement is below "a predetermined value" (p. 8). The value is not given.
- No follower best response is computed: the lower level is an equilibrium model, not an optimising operator (my reading
  of §2.2).

**Budget and cost** (§5.1, p. 10).
- 5 initial Latin hypercube points. The hypervolume improvement rises from 1.90 × 10^6 to 9.08 × 10^6 in 56 iterations,
  then changes little (Fig. 6, whose x-axis runs to about 60).
- One TRANUS run: 11.6 min on average; one MBO step: 0.25 min; total 769 min on a laptop (AMD Ryzen 7 5800H, 16 GB).
  My arithmetic: 769 / 11.85 ≈ 65 TRANUS runs.
- The profit scheme G1 took six iterations (p. 10). Five more searches, one per SAV market share from 20 to 40 %, have no
  stated budget (§5.4).

**Noise.** None modelled. The Gaussian process has zero noise (§3.1, p. 7). TRANUS is deterministic, in my reading: no
seed or replication is mentioned (search for "seed", "noise", "stochastic").

**Several objectives.** Two, handled by Pareto dominance and the hypervolume (§3.2). The reported answer is one point,
P1, the 56th iteration (§5.1, Fig. 7). In Fig. 7(b) this point dominates every other evaluated point, so the front has one
point (my reading). In Table 2, P1 is the best listed scheme in both objectives.

**Results** (Table 2, Fig. 8, p. 11).
- P1: charge 11.47 yuan, fare 0.35 yuan/km; accessibility +14.0 % and total flow time −18.5 % against business as usual
  (BAU: accessibility 27.30; flow time 1.19 × 10^7 PCU·h).
- T1 (charge 10, fare 0.1): accessibility −22.2 %; flow time 5.0 % worse.
- G1, the operator's profit optimum at a charge of 20: fare 0.26 yuan/km, profit 3.54 × 10^6 yuan; accessibility +2.2 %,
  flow time −15.0 %. At P1 the operator earns 2.90 × 10^6 yuan.
- Under P1, traffic volume −56.2 % and passenger-km +8.5 % (Table 3, p. 13). Zones just outside the cordon lose
  accessibility (Figs. 9–10, pp. 11–13).
- Accessibility rises with the SAV market share from 20 to 40 %; flow time first rises, then falls above 35 % (§5.4,
  Fig. 13).

**Guarantees and limits, as stated.** No convergence guarantee; the stopping rule is the hypervolume improvement (§3.3).
The bilevel problem is NP-hard, and MBO is chosen to cut the number of TRANUS runs (§3, p. 6). Limits (§6, p. 16): price
ranges from present assumptions; a static cordon charge; TRANUS misses dynamic flows and speeds.

**Software.** TRANUS for the lower level; the MBO written in Python (§5.1, p. 10). No library is named (search for
"library", "package"). Data "available on request" (p. 17); no code link.

**Relevance to our study (my reading).**
- The claim carried by record R2 holds in part. It is a multi-objective bilevel model solved by Bayesian optimisation
  (eqs. 4–8, §3). But the lower level is an equilibrium of travellers and land use: the leader sets the fare itself, and
  no profit-maximising follower exists. It is not a Stackelberg game with an operator.
- Decision 2: it is a working example of our outer loop, with one Gaussian process per objective and a hypervolume
  acquisition: 2 knobs, 2 objectives, about 65 runs of an 11.6-minute deterministic model. Our outer search has 4
  objectives, more knobs, noisy runs of 1.5–2 hours, and an operator search inside each policy.
- Decision 1: at P1 the operator earns 18 % less than at G1 (my arithmetic: 2.90 against 3.54 × 10^6 yuan), though at
  another charge. The paper does not check the operator's best fare at P1's charge. A profit-seeking operator that sets
  its own fare would not keep P1's fare when a higher profit exists. Our target lets the operator choose the fare, as it
  should.
- Pessimistic ε-rule: not addressed; there is no follower set to be pessimistic about.
- The one-point front (Fig. 7(b)) shows that objectives may not conflict over the ranges searched. Some of our four
  objectives may also move together, and the front may then be small.

### 7. Ma and Chow 2022: transit frequencies over a city-scale MATSim lower level, by an iterative loop

**Bibliographic data.** Ziyi Ma, Joseph Y. J. Chow, *Transit Network Frequency Setting With Multi-Agent Simulation to
Capture Activity-Based Mode Substitution*, Transportation Research Record 2676(4) (2022) 41–57,
doi:10.1177/03611981211056909 (© National Academy of Sciences: Transportation Research Board 2021, p. 41). C2SMART
University Transportation Center, New York University (p. 41). A peer-reviewed journal article. Local copy in
`data/literature/ma_chow2022/` (git-ignored).

**Evidence basis.** Read in full (11 Dec 2026), local PDF, 17 pages: the text layer of every page; pages 2 and 4–14,
with the equations, tables and figures, rendered and read as images. Locations are equations, figures, tables and the
journal's page numbers (41–57).

**Problem.**
- Upper level (eqs. 3–4, p. 44): choose the frequency f_rp of each route r and hourly period p to minimise
  Σ_p Σ_r C_t(f_rp, N_rp), with f_rp ≥ f_m. C_t is Tirachini's route cost: operator cost plus the users' access, egress,
  waiting and in-vehicle costs (eqs. 1–2, p. 42).
- Lower level: N = Φ(f; θ), the activity-based market equilibrium of the travellers, computed by MATSim-NYC (eq. 5,
  pp. 44–45); eight modes, ride-hail included (p. 47).
- The decision maker is one transit planner who weighs operator and user costs. There is no regulator–operator split.
  Ride-hail supply is fixed; changing it is a scenario (p. 45).
- Case (pp. 45–48): Brooklyn; a redesigned network of 39 routes, two directions and 24 hourly periods: 1,872
  frequencies, plus 1,872 route demands from MATSim, counted together as 3,744 decision variables (p. 48); at least two
  buses per hour (pp. 45–46). MATSim-NYC simulates 4 % of a synthetic population of 8.24 million people (p. 43).

**Method** (Fig. 3; pp. 45, 48–50).
- An iterative optimisation algorithm (IOA) adapted from Yang and Bell: (a) given the demand N^n of the last MATSim run,
  set every frequency by the closed-form square-root rule of eq. 6, the zero of the derivative of eq. 2; (b) run MATSim
  with the new frequencies to get N^(n+1); stop when Δ^(n+1) = |N^(n+1) − N^n| / N^n ≤ ε (eq. 7). The value of ε is not
  given.
- The authors call it "a heuristic designed to obtain a local optimum" (p. 45); the loop "converged to an equilibrium
  outcome" (p. 54).
- My reading: each frequency step holds the demand of the last run fixed and ignores how demand reacts to the frequency.
  The loop finds a fixed point of frequencies and demand; it does not search the leader's optimum over the travellers'
  response.

**Budget and cost.**
- 10 loop iterations, each one MATSim-NYC run of 100 iterations, with replanning off after iteration 80 (pp. 47–50;
  Figs. 8, 10). Ridership is stable from loop iteration 5, at about 644,000 per day; final Δ = 0.064 % (p. 50).
- One run takes about 11 h on a PC with an Intel Xeon E5-2637 and 128 GB of memory; at least 70 GB is advised (p. 48).
  My arithmetic: about 110 hours for the loop, plus one run for each of the two comparison scenarios.

**Noise.** Not discussed. One run per loop step; no seeds or replications are mentioned (search for "seed", "random",
"noise"). The final Δ of 0.064 % mixes the effect of the frequencies with the run-to-run variation of MATSim (my
reading).

**Several objectives.** One: the total cost of eq. 3. Ridership, operating cost and farebox recovery are reported, not
optimised (Table 3).

**Results.**
- Optimised frequencies (Scenario 3) against the existing network (Scenario 1): ridership +20 % (644,788 against
  537,217 per day), operating cost −25 % ($2,081,994 against $2,790,451), farebox recovery 0.35 against 0.22 (Table 3,
  p. 53).
- The redesign with its own frequencies (Scenario 2): ridership +23 %, cost −6 %, farebox recovery 0.29 (Table 3).
- New bus riders come mostly from car (73.5–73.7 %), then from walking (11.7 %); 2.5–2.6 % come from ride-hail, about
  2,700 trips per day (Fig. 15, p. 52).
- Base calibration: MATSim bus ridership scaled by 3.69; route error weighted by ridership 21 % (p. 48).

**Guarantees and limits, as stated.** The bilevel problem is NP-hard and nonconvex, so a heuristic is used (pp. 43, 45).
The upper level uses a line-level cost; route design and operational decisions are out of scope (p. 45). Future work:
several operators, and surrogate-based optimisation to cut the computing cost (p. 54).

**Software.** MATSim-NYC (Chow et al. 2020 report, ref. 70); Simunto Via for visualisation (p. 47). Case data on Zenodo,
doi:10.5281/zenodo.3894549 (p. 47). The language of the loop is not stated.

**Relevance to our study (my reading).**
- The closest precedent in cost per run: a city-scale MATSim lower level at about 11 hours per run, and about 10 runs
  for the whole search. Our runs are shorter (1.5–2 hours), but the number of affordable runs is of the same order.
- It does not answer the regulator–operator question: one planner, one cost objective, no profit-seeking operator, fixed
  ride-hail supply.
- Decision 2: the loop converged in 10 runs because the leader's rule has a closed form for given demand (eq. 6). Our Π
  has no closed form in x_O, and our leader has four objectives. A fixed-point loop returns one point; it cannot give
  the pessimistic ε-front.
- Decision 1: two loops around MATSim, two outcomes. Here the leader's rule has an interior optimum and the loop
  converged; in Shanahan 2025 (entry 5) the AT cost had no per-vehicle term and the loop cycled or ran to bounds. The
  shape of the cost model decides whether such a loop works.
- The authors name surrogate-based optimisation as the next step (p. 54), which is our choice.

## Answer for the main agent

- **Solved before? The structure yes, our target no.** A regulator–operator–traveller problem with an agent-based
  simulator was formulated and solved approximately by Dandl et al. 2021 (eqs. 1–3, §4; Munich), with one weighted
  welfare and two weightings (eqs. 30–36). Leaders with several objectives exist only without an optimising operator:
  Zhou et al. 2026, four objectives over an agent-based model, where the platform does not optimise (earlier record R2, §4:
  pp. 10, 14, 25–28, 33); Liu et al. 2024, two objectives over a land-use and transport model, where the leader sets the
  fare itself (entry 6: eqs. 4–8, p. 4). The one MATSim work with operators' best responses, Shanahan 2025, has no
  regulator and found no equilibrium (entry 5: pp. 18, 100–110). I found no work that computes a Pareto front of
  Stackelberg equilibria with a profit-maximising operator over an agent-based simulator (searches of 11 Dec 2026: the
  83 works that cite Dandl et al. 2021 in OpenAlex, titles only; six web searches; arXiv API). Entries 5–7 do not
  change this. He et al. 2026b name the multi-objective municipality as open (§VI).
- **Best response in practice (decision 1).** Dandl et al. take, for each leader policy, the best operator point
  evaluated, with no ε and no tie rule (§6.5.4). He et al. 2026b accept an ε-stationary operator equilibrium,
  residual ≤ 0.03 (§IV, §V); their definition is optimistic, "ties ... broken in favor of the leader" (§II-E); the
  computation selects by its starting point (§VI). Shanahan 2025 maximises a demand model re-fitted from past MATSim runs
  and moves towards that optimum with smoothing; the loop cycled or ran to bounds (pp. 70, 100–107, 110). The
  pessimistic optimum needs stronger assumptions (Sinha et al. 2018, §II-B, Theorem 2; earlier record).
- **A check for any estimated best response.** Under surge penalties of 1 and 5 US$, Kügler et al. 2026 found that the
  operator trained with the penalty earned less than the operator trained without it, both evaluated with the penalty
  (Table III, §V-A1). Cross-evaluating operator strategies across leader policies exposes such shortfalls (my
  reading).
- **Loops around MATSim (decisions 1 and 2).** Two read works alternate an optimisation step with one MATSim run. Ma
  and Chow 2022 converged in 10 runs of about 11 hours, because the leader's rule has a closed form for given demand
  (eq. 6; pp. 48–50). Shanahan 2025 did not converge: in the PPP loops the fleet ran to its cap and the headway cycled
  (Figs. 18–19); in the monopoly loops fleet and headway oscillated or fell (Figs. 14–15). The taxi cost in its formulas
  has no per-vehicle term (pp. 70–71). That this explains the cap is my reading; the author suspects the calibration and
  the weighting of past runs (pp. 107, 109). Such a loop returns one point, not a front and not an ε-set (my reading).
  Our cost template keeps a per-vehicle term (`scoping.tex`, *Money flows*).
- **Search method (decision 2).** Dandl et al. fit one Gaussian-process surrogate of profit over leader and operator
  variables together, so runs at nearby policies guide each operator search (§4; §6.5.4), and start many leader
  policies in parallel (§4). On a smooth deterministic model, Bayesian optimisation, CMA-ES, a genetic algorithm and a
  zeroth-order controller reach the same quality within 200 leader evaluations (He et al. 2026b, Table IV, §V).
  Multi-objective Bayesian optimisation gave a 4-objective front from 80 simulations (Zhou et al. 2026; R2, p. 33). Liu
  et al. 2024 used one Gaussian process per objective and a hypervolume-based acquisition, over 2 knobs (§3).
- **Budget (decision 4).** Dandl et al.: at least 1,632 runs of an aggregated 3-hour model (272 + 272 initial settings,
  3 seeds each; §6.3, §6.5.1–§6.5.2; my arithmetic). Nnene et al. 2023: 30 MATSim runs per candidate (§4.2; earlier
  record). Natterer et al. 2025: 10,000 simulated MATSim scenarios of a 1 % sample for one surrogate (§3). He et al.
  2026b: 800 operator-loop runs and a 3,125-policy grid on a static network model (§V). Liu et al. 2024: about 65 runs
  of an 11.6-minute model (§5.1; my arithmetic). Ma and Chow 2022: about 10 city-scale MATSim runs of 11 hours each
  (pp. 48–50). At 1.5–2 hours on 48 cores per run, a fresh operator search per leader policy is out of reach for us;
  data must be shared across policies (my reading).
- **Noise.** No read work models simulation noise inside the search. Dandl et al. average 3 seeds, and their Gaussian
  process has no noise term (§6.3; eqs. 4–6); Liu et al. 2024 use a "zero-noise" Gaussian process on a deterministic
  model (§3.1). Gu and Saberi (p. 11; earlier record) and Ma and Chow 2022 (pp. 48–50) use one run per evaluation;
  Shanahan 2025 uses one run per loop step and two seeds per pilot (p. 62). He et al. 2026b is deterministic (§V). The
  best responses and the front in our search result must carry their uncertainty (`spec.tex`, *Search result*): the
  literature gives no method for this (my reading).
- **Several objectives.** Every read work with a strategic operator scalarises the leader (Dandl eq. 30; He et al.
  2026b eq. 11; Kügler eq. 13); Shanahan 2025 has no leader above the operators. The read Pareto searches have no
  optimising operator (Zhou et al. 2026; Liu et al. 2024), and the front of Liu et al. has one point (Fig. 7(b); my
  reading). Dandl et al. re-weight welfare without new runs, because the components are stored (§6.4). Our design
  already computes metrics after the run (`spec.tex`, *Vision and principles*), so the same reuse is open to us.
- **Guarantees.** He et al. 2026b prove that a Stackelberg equilibrium exists for a smooth network model, with
  first-order operator equilibria in place of Nash equilibria (Theorems 1–4), and no convergence (§VI). Dandl et al.
  state none (§2.2). Liu et al. 2024 and Ma and Chow 2022 give stopping rules and no guarantee (§3.3; p. 45). No result
  covers a noisy agent-based simulator (my reading).
- **Libraries (decision 3).** No read work names a Bayesian-optimisation or evolutionary library (full-text searches of
  Dandl et al., He et al. 2026b, Liu et al. 2024 and Shanahan 2025; Ma and Chow 2022 do not state the language). He et
  al. 2026b ran Python 3.10 on one core of Euler (§V); Liu et al. wrote their search in Python (§5.1). The literature
  does not settle decision 3.
- **Zurich.** He et al. 2026a/b already model Zurich with a municipality, a PT operator and a taxi operator, on a
  network of 891 vertices and 4,244 edges with 1,928 trips (He et al. 2026b, §V). On their grid, only policies with
  integration subsidies improve both operators (Table II). Our study differs by MATSim, a robotaxi, the service area
  and four objectives.

## Leads not read

Metadata or a citing source only; nothing below is a finding.

- **Liu, Bansal, Daziano, Samaranayake 2019**, *A framework to integrate mode choice in the design of mobility-on-demand
  systems*, TR-C 105, 648–665, doi:10.1016/J.TRC.2018.09.022. Carried by Dandl et al. (§2.2): fleet size and fare at
  the upper level, BO, a tax on MoD evaluated. The operator level of our problem, alone.
- **Pinto, Hyland, Mahmassani, Verbas 2019**, *Joint design of multimodal transit networks and shared autonomous
  mobility fleets*, TR-C, doi:10.1016/j.trc.2019.06.010. Carried by Dandl et al. (§2.2): bilevel, with mode choice
  and fleet service at the lower level.
- **Hörl, Becker, Axhausen 2021**, *Simulation of price, customer behaviour and system impact for a cost-covering
  automated taxi system in Zurich*, TR-C 123, 102974, doi:10.1016/j.trc.2021.102974 (Crossref). Title only: the price
  of an automated taxi operator in a Zurich simulation. Which simulator it uses is not checked. A candidate precedent
  for the operator level of our study.
- **Huo, Liu, Chen, Cheng, Meng 2023**, *Bayesian optimization for congestion pricing problems: A general framework
  and its instability*, TR-B 169, 1–28, doi:10.1016/j.trb.2023.01.003 (Crossref; cited by Natterer et al. [4]).
- **Huo, Liu, Gu, Wang, Laporte 2025**, *A Heteroscedastic Robust Bayesian Optimization Method for Solving
  Simulation-Based Transportation Problems*, Transportation Science, doi:10.1287/trsc.2024.0840 (OpenAlex); preprint
  SSRN doi:10.2139/ssrn.4772850. Cites Dandl et al.; the title bears on noise (decision 2).
- **Xi, Aussel, Liu, Waller, Rey 2024**, single-leader multi-follower regulation of a MaaS market, EJOR 317(3),
  718–736; **Gu, Cai, Han, Wang 2019**, tri-level private road competition, EJOR 273(1), 190–197; **Yao, Ma, Zhang
  2026**, MaaS as a multi-leader–multi-follower variational inequality, TR-C 188, 105703. Exact methods with explicit
  follower models (He et al. 2026b, §I-A, refs. [17], [18], [20]).
- **Zardini, Lanzetti, Belgioioso, Hartnik, Bolognani, Dörfler, Frazzoli 2023**, *Strategic interactions in
  multi-modal mobility systems: a game-theoretic perspective*; **Gao and Li 2024**, *Regulating for-hire autonomous
  vehicles for an equitable multimodal transportation network*; **Kadem et al. 2026**, dynamic multi-agent RL for
  pricing and PT incentives, TR-C (Kügler et al. refs. [22], [5], [14]).
- **Zambrano, Li, Fiorista, Zardini 2025**, arXiv:2502.04155: a graphical tool for municipality–provider–traveller
  games (arXiv abstract only).
- **Natterer, Engelhardt, Hörl, Bogenberger 2024**, arXiv:2408.06762: the GNN study of Paris capacity cuts (arXiv
  abstract only); same line as entry 3.
- **Other works that cite Dandl et al. 2021** (OpenAlex titles only): *The potential of governmental regulation on
  shared mobility-on-demand systems*, TR-A 2024, doi:10.1016/j.tra.2024.104360; *Agent-based analysis of competitive
  robotaxi operations: Variable pricing and multi-service strategies*, TR-A 2026, doi:10.1016/j.tra.2026.105232;
  *Subsidy Allocation Problem with Bus Frequency Setting Game: A Trilevel Formulation and Exact Algorithm*,
  Transportation Science 2024, doi:10.1287/trsc.2023.0037.
- **Leads from entries 5–7** (titles in their reference lists only):
  - **Zhou and Chow 2021**, *Surrogate-Based Optimization of Activity-Based Connected Subgraph Problem for Robotic Taxi
    Fleet Service Region Design*, 100th TRB Annual Meeting, paper TRBAM-21-01729 (Ma and Chow 2022, ref. 85). The
    service area of a robotaxi fleet, our knob Z, by surrogate-based optimisation.
  - **Kaddoura, Kickhöfer, Neumann, Tirachini 2015**, *Agent-Based Optimisation of Public Transport Supply and Pricing:
    Impacts of Activity Scheduling Decisions and Simulation Randomness*, Transportation 42(6), 1039–1061 (Ma and Chow
    2022, ref. 16). Optimisation over MATSim runs and their randomness: bears on noise.
  - **Kaddoura, Bischoff, Nagel 2020**, *Towards welfare optimal operation of innovative mobility concepts: External cost
    pricing in a world of shared autonomous vehicles*, TR-A 136, 48–63, doi:10.1016/j.tra.2020.03.032 (Shanahan 2025,
    p. 30; Liu et al. 2024, p. 2).
  - **Zhong, Gong, Zhou, Cheng, Xiao 2021**, *Active learning for multiobjective optimal road congestion pricing
    considering negative land use effect*, TR-C 125, 103002 (Liu et al. 2024, §2.2.1, §3.1). The same group's earlier
    multi-objective Bayesian optimisation.
  - **Bösch, Ciari, Axhausen 2018**, *Transport Policy Optimization with Autonomous Vehicles*, TRR 2672(8), 698–707,
    doi:10.1177/0361198118791391 (Shanahan 2025, p. 17; Liu et al. 2024, §2.1).

## Needs a download

| Work | URL | Size (HTTP HEAD, 11 Dec 2026) | Why it is needed |
|---|---|---|---|
| Cortina 2023, PhD thesis, *Fostering synergy between public transportation and autonomous mobility on demand: the prospects of regulation* | https://theses.hal.science/tel-04499874v2/file/Cortina_PhD_thesis_2023.pdf | 17,148,734 bytes, application/pdf | The French abstract (OpenAlex) asks how to regulate on-demand automated mobility so that it cooperates with transit, with an optimisation approach and pricing schemes for a metropolitan area. It may treat our leader's problem; lower priority. |
| Hryhoryeva 2024, PhD thesis, *Fair cooperation schemes for urban mobility management in future multi-actor settings* | https://theses.hal.science/tel-05081231v1/file/Hryhoryeva_PhD_thesis_2024.pdf | 14,595,618 bytes, application/pdf | The abstract (OpenAlex) treats competition between on-demand operators and its effect on congestion; useful only if our study adds a second operator. Lowest priority. |
