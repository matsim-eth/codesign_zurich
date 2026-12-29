Status: done (11 Dec 2026). Entries 1 (Cortina 2023) and 2 (Hryhoryeva 2024) written, with the answer and the
leads. Next (main agent): check the load-bearing claims against the PDFs.

# Reading record A2: two PhD theses on the regulation of on-demand mobility

- Question: do these two theses formulate or solve a problem with a regulator (or public authority) and one or
  more mobility operators? If so: the model, the follower's best response or equilibrium, the solution method,
  the simulator, the number of runs, the run time, the treatment of noise and the objectives.
- Decisions it informs (`phase_1/scoping.tex`, *Target*; `phase_1/literature/search_method_options.md`):
  1. the best-response rule of the operator;
  2. the search method;
  3. the libraries;
  4. the budget of runs.
- Rules of this record: each fact has its location in the source; each thesis has its evidence basis ("read in
  full: chapters ...; not read: chapters ..."); quotes are under 15 words; French terms are kept as evidence and
  glossed in English at first use.
- Sources: the two local PDFs in `data/literature/` (git-ignored), downloaded from theses.hal.science
  (record A, *Needs a download*).

## Entries

### 1. Cortina 2023: regulating autonomous mobility on demand to work with public transport

**Bibliographic data.** Mélanie Cortina, *Fostering synergy between Public Transportation and Autonomous Mobility
on Demand: the prospects of regulation*, PhD thesis in civil engineering, École Nationale des Travaux Publics de
l'État (ENTPE, a French engineering school), Université de Lyon, laboratory LICIT-ECO7; defended 6 Nov 2023;
supervisor Nicolas Chiabaut (title pages, PDF pp. 2, 4). National thesis number 2023ENTP0010; HAL identifier
**tel-04499874** (version v2, deposited 21 May 2024; HAL cover page). Written in English; the French title is
*Perspectives de régulation pour encourager les synergies entre les transports en commun et la mobilité autonome à
la demande* ("prospects of regulation to encourage synergies between public transport and autonomous mobility on
demand"). Chapter 3 was published as Cortina, Chiabaut, Leclercq 2023, Transportation Research Part A 170, 103638
(p. 75).

**Evidence basis.**
- Read in full: abstract (p. v) and French *résumé* (summary, pp. vii–viii); contents and lists (pp. 11–20);
  chapter 1 *A general introduction* (pp. 23–40); chapter 3 *The joint MRT-AMoD design problem* (pp. 75–98) with
  the conclusion of Part II (p. 99); chapter 4 *AMoD operational policy modeling and analysis* (pp. 103–136);
  chapter 5 *The pricing scheme design problem: a simulation-multi-objective optimization approach* (pp. 137–180)
  with the conclusion of Part III (p. 181); chapter 6 *Global overview, findings and future research*
  (pp. 185–191).
- Read in part: chapter 2 *Modeling intermodal AMoD in a corridor: a dynamic user equilibrium approach*, only §2.1
  (pp. 43–46), §2.4.2 *The dynamic model* (pp. 66–70) and §2.6 (pp. 73–74). Chapter 3 optimises this model.
- Not read: chapter 2, §2.2–§2.4.1 and §2.5; Appendix A *Appendices for chapter 3* (pp. 193–196); Appendix B
  *Appendices for chapter 4* (pp. 197–202); the references, except single entries.
- Page numbers are the thesis's own ("p. X / 218"); PDF page = thesis page + 3. The text layer loses Greek letters:
  pp. 93, 121, 161, 170 and 172 were rendered to read Table 3.5, symbols, Table 5.2, Figure 5.12 and Table 5.4.
- Acronyms of the thesis: AMoD, autonomous mobility on demand; AV, autonomous vehicle; PT, public transport; MRT,
  massive rapid transit (here a regional train line); TA, transportation authority (the regulator).

**Problem.** Two case studies, each with its own regulation problem (§1.2.1.2, pp. 31–32; Fig. 1.7, p. 39).
- **A. Corridor (chapter 3).** The TA designs an MRT line and regulates AMoD by geofencing (§3.4, p. 85).
  - TA variables: the number and locations of MRT stations ("collectors"); the number of AV fleets and the
    coverage zone of each fleet (§3.4.2.1, p. 90).
  - Three policies (§3.4.1.2, p. 87; §3.4.2.2, p. 91; Table 3.4, p. 89): *protectionism* (no AMoD; the TA designs
    the MRT only); *opportunism* (the TA designs MRT and AMoD jointly); *liberalism* (the TA designs the MRT for
    one fleet over the whole corridor; then the operator sets its fleets and zones for its own profit).
  - Operator: profit is proportional to passenger-kilometres, so its objective "is reduced to maximizing the usage
    of AVs" (p. 87). No fares: "We did not include the monetary aspect" (§3.5, p. 97).
  - TA objective: one priority per run: maximise MRT use, minimise car use, or minimise mean travel time (p. 87).
  - Travellers: a deterministic dynamic user equilibrium (DUE) of mode and route, based on travel time only
    (Fig. 3.7, p. 89; §3.5, p. 97).
  - Case: west of Lyon, 20 × 5 km, 14,000 commuting trips over 5 hours, at most 700 AVs, an AV ratio of 5 %
    (§3.4.1.1, pp. 86–87; Table 3.3, p. 88).
- **B. Urban area (chapters 4–5).** The TA sets static flat prices for one morning peak (§5.3, pp. 143–144).
  - Five price types (§1.2.1.2, p. 32; Table 5.1, p. 142): paid by travellers, a tax on door-to-door AV rides
    p_TA, a subsidy for intermodal AV rides p_TAP and a tax on car trips p_TC; paid to or by the operator, a tax
    p_AA on AVs serving door-to-door rides and a subsidy p_AAP to AVs serving intermodal rides.
  - Formulation: min (f_1(x), …, f_n(x)) over the price vector x ∈ Ω ⊂ ℝ^|P| (eq. 5.1, p. 143). The output is the
    Pareto set and front.
  - **Not bilevel, by choice.** A bilevel model leaves the operator "blind to the regulator's logic"; instead,
    for-traveller and for-AV prices become separate TA variables (§1.2.1.2, p. 32).
  - Operator: fixed fleet (600 AVs) and fixed fares (§4.1, p. 103 and footnote 1; Table 5.2, p. 161). Dispatching
    is its "primary lever" (p. 103); it "only has short-term operational decision variables" (§6.3, p. 190). Its
    profit is an objective of the TA in §5.7.3 (pp. 172–173).
  - Travellers: deterministic choice of the cheapest mode and route (eq. 5.2, p. 146) among car, AMoD, PT, AMoD + PT
    and car + PT; prices enter the generalised costs (eqs. 5.3–5.7, pp. 147–148). No user equilibrium is computed
    (p. 148).
  - Objectives used (§5.7): CO2 of cars and AVs (eq. 5.18, p. 160); the TA's absolute pricing cost; a TA
    generalised cost (absolute pricing cost plus monetised CO2); operator profit; travellers' total travel cost;
    two fairness measures (§5.7.4, pp. 174–175).
  - Case: a theoretical city with 9 traffic reservoirs, 4 train, 4 metro and 40 bus lines (§5.6, pp. 156–157). Two
    demands: 6,000 travellers without a car on background car traffic; 10,000 travellers scaled by 10, 88 % with a
    car (§5.6.3, pp. 158–159; Table 5.2).

**Method.**
- **The operator's response.**
  - A, liberalism: a search over the operator's coverage-zone configurations, exhaustive when there are fewer than
    10 collectors, otherwise by the GA below with a ternary encoding (§3.4.2.2, p. 91; Fig. 3.7). The liberalism
    designs have 6, 12 and 10 collectors (Table 3.5, p. 93), so the exhaustive search applies to at most one of them
    (my reading). The TA does not anticipate this response: it designs the MRT for one fleet (p. 91). The thesis
    calls this a "consecutive" design (Table 3.4; Fig. 6.1, p. 186).
  - B: inside each simulation, by an operational policy, *iterative batch-matching over horizon*. Every
    dt_match = 5 min the operator matches the requests known within a horizon H = 15 min to AVs. It solves an
    integer linear program (ILP) that maximises the sum of match utilities, each a profit per time unit (eq. 5.9,
    p. 150; Algorithm 3, p. 151; Table 5.2). Chapter 4 solves the ILP with the solver CPLEX 20.1.0 at a
    mixed-integer gap ≤ 0.01 % (§4.5.2, p. 136). Taxes and subsidies on AVs enter the profit (§4.1, p. 104).
  - The thesis states "we are not seeking optimality here" for the operator's policy (§4.3.1.3, p. 110). No
    strategic operator variable (fleet size, fare) is optimised in either case.
- **The regulator's search.**
  - A: a genetic algorithm (GA): roulette selection with 1-elitism, two-point crossover with probability 0.5, the
    feasible crossover of Reid (1996), mutation at an adaptive rate, 80 individuals (§3.4.2.2, pp. 91–92). It stops
    when the fitness is stable or the population loses diversity (p. 91).
  - B: multi-objective Bayesian optimisation (MOBO) with a revised MOBOpt (Galuzio et al. 2020) (§5.5.2,
    pp. 152–155; Algorithm 4, p. 155):
    - initial points by a Latin hypercube (p. 153);
    - one Gaussian process (GP) per objective; kernel Matérn 5/2 plus a white-noise kernel, one length scale per
      price, |P| + 2 hyperparameters fitted by L-BFGS-B (eqs. 5.13–5.14, pp. 153–154);
    - the genetic algorithm NSGA-II on the GP means gives an estimated Pareto set; the next run is the estimated
      Pareto point farthest from all evaluated points, in price space and objective space, with weight w = 0.5
      (eq. 5.16, pp. 154–155);
    - with probability π (0.1 or 0.7, decreasing linearly; captions of Figs. 5.7 and 5.12), one price of that point
      is moved to where the GPs' predicted errors are largest (eq. 5.17, p. 155). This step is the thesis's own
      contribution to MOBOpt (§5.8, p. 179);
    - in §5.7.3 and §5.7.4.2, a penalty in the NSGA-II step keeps the estimated front to prices that improve the
      TA's objective over the unregulated case (p. 173; p. 177);
    - the search stops when the budget of simulations is spent (p. 144).
  - Population-based methods are rejected because they need many evaluations (§5.5.1, p. 151).

**Budget and cost.**
- A: 80 individuals per GA population (p. 92). The number of generations and of model evaluations is not stated
  (search of chapter 3 for "generation", "iteration", "evaluat"). Each evaluation solves the DUE by the method of
  successive averages (MSA) on a fixed point of the AV service time (§2.4.2.1, Algorithm 1, p. 68); ten iterations
  sufficed in the test scenario of §2.4.2.2 (Fig. 2.9a, p. 69; p. 70). The model's low computing cost is the stated reason for a GA
  (§2.1, p. 44; §6.1, p. 187). Run times are not reported (search for "second", "minute", "hour", "CPU").
- B, simulations per experiment:

| Experiment | TA prices | Objectives | Simulations | Location |
|---|---|---|---|---|
| §5.7.1, whole demand | p_TA, p_TC ∈ [0, 4] EUR | none; surrogates fitted for a sensitivity study | 100 | p. 162 |
| §5.7.2.1, no-car demand | p_TA, p_TAP | AV CO2; TA absolute cost | 200 (K_init = 100 or 6) | pp. 164–165 |
| §5.7.2.2, whole demand | p_TA = p_TC, p_TAP | car and AV CO2; TA absolute cost | 200 (text, p. 170) or 250 (p. 175; Fig. 5.12 axis) | pp. 168–176 |
| §5.7.3, no-car demand | p_TA, p_TAP, p_AA, p_AAP | TA generalised cost; operator profit; travel cost | 280 | p. 173 |
| §5.7.4.2, no-car demand | 6 (two prices × three zone groups) | CO2; TA absolute cost; proportional fairness | 400 | p. 177 |

- K_init = 100 initial points out of 200 gave a higher hypervolume and more non-dominated points than K_init = 6;
  the small start never reached the hypervolume of the 100 initial points (Fig. 5.7, p. 165).
- Run time per MnMS simulation and hardware: not reported (search for "second", "minute", "hour", "CPU", "core":
  only that the simulator already uses "the available machine cores", p. 152). §5.1 places Bayesian optimisation
  at evaluations of "several minutes to several hours" (p. 137), a general statement.
- Cost cuts named: demand scaled down by s = 10 to keep the simulation time "compatible with the optimization"
  (§5.6.3, p. 158), named as a limitation there; no user equilibrium, to keep the simulation time acceptable
  (§5.4.1, p. 148); shortest paths pre-computed (§5.6.1, p. 156).

**Noise.**
- A: deterministic model (deterministic DUE, Fig. 3.7). Departures are drawn by a Poisson process in time and
  uniformly over addresses (p. 87); repeated draws or seeds are not mentioned in chapter 3 (search).
- B: the mode choice is deterministic on purpose, so that "one simulation setting leads to one value for each
  objective function"; MOBO with noisy objectives is "kept for future research" (§5.4.1, p. 146). No seeds or
  replications are mentioned in chapters 4–5 (search).
- The white kernel is used even so: it absorbs local optima caused by the dispatching, which the thesis treats as
  noise (p. 153; §5.7.2.2, pp. 169–170). Stated consequence: the estimated front lies above the observed front, and
  the observed front holds points at local minima (p. 170).
- With a logit choice model, "when noise is substantial, the approach may fail to sample non-dominated points";
  the thesis points to Daulton et al. 2021 (noisy expected hypervolume improvement) (§6.3, p. 189).

**Several objectives.**
- A: one TA objective per GA run, three priorities in turn: "distinct single-objective optimization experiments"
  (§6.1, p. 187; Table 3.5, p. 93).
- B: Pareto fronts with two or three objectives (§5.7). The operator's profit and the travellers' cost are
  objectives of the TA, not results of a best response (§5.7.3, p. 172). Front quality: the number of
  non-dominated solutions and the normalised hypervolume (pp. 164–165).
- The reason given: with a weighted welfare as in Dandl et al. 2021, "policymakers do not know the weights"
  (§5.1, p. 138).

**Results.**
- A (west of Lyon): opportunism scores best for each TA priority (§3.5, p. 97; §6.2, p. 188). With MRT use as
  priority, the MRT distance-based share is 57.2 % under opportunism, 51.0 % under protectionism and 37.4 % under
  liberalism (Table 3.5, p. 93; the text gives 57.5 %, p. 94); one fleet per station emerges (p. 94; Fig. 3.11a,
  p. 95). Under that priority, AMoD cuts the mean travel time from 36:37 to 21:45 (regulated) and 22:13
  (unregulated) (Table 3.5; p. 95). With travel time as priority, "Regulation is not necessary" (§3.4.3.2, p. 96).
- B:
  - cars must be taxed at least as much as door-to-door AV rides, or CO2 rises (§5.7.1, pp. 162–164; §5.8, p. 179);
  - nearly revenue-neutral schemes reach nearly all CO2 cuts: 30 % without cars (regulation NM1: subsidy
    0.88 EUR, tax 3.97 EUR, cost 982 EUR; operator profit −14 %; pp. 165–166), up to 39 % with all travellers
    (§6.2, p. 188);
  - Table 5.4 (p. 172), whole demand: CO2 121.69 t without AMoD, 42.57 t without regulation, 29.08 t and 26.11 t
    under regulations WD1 and WD2; operator profit 108.9, 105.6 and 103.7 kEUR; empty share of AV kilometres
    11.3, 17.7 and 19.4 %;
  - separate traveller and AV prices: 35 points improve the TA's objective (p. 173); one cuts CO2 by 28 % with
    about 5.5 % less profit and 5.5 % more travel cost (p. 174);
  - origin-based prices (6 variables): regulation NM5 keeps 75.7 % of unregulated CO2 at less than half the
    proportional unfairness of NM1 (§5.7.4.2, p. 177).

**Guarantees and limits, as stated.**
- The GA "does not guarantee global optimality"; a good design gives a lower bound on the gains (p. 91; §3.5,
  p. 98). The DUE of the dynamic model has no proof of existence or uniqueness (§2.4.2.2, p. 69); the MSA stops at
  a mean absolute error below 40 s, quartiles within ±5 min and under 10 % wrong route choices (p. 69).
- B: no user equilibrium; for three quarters of travellers, realised minus predicted travel cost stays below
  2.78 EUR (no-car demand) and 2.34 EUR (whole demand); "the assumption deserves to be reworked" (§6.1, p. 187).
  Traffic functions are not calibrated (p. 156). Each design uses one typical peak demand; the work "remains
  exploratory" (p. 181). Bayesian optimisation is limited to about 20 variables (p. 137; §5.8, p. 180).
- Future work (§6.3, p. 190): strategic operator variables (fleet size, fares, horizon) and three "playing modes":
  cooperation on a joint Pareto front, where "the methodology presented in chapter 5 applies"; hierarchical
  competition, a Stackelberg equilibrium by a bilevel model "compatible with Bayesian Optimization"; simultaneous
  competition, a Nash equilibrium (Picheny et al. 2019).

**Software.**
- MnMS (Multimodal network Modeling and Simulation), the open-source simulator of the laboratory, with trip-based
  traffic reservoirs: github.com/licit-lab/MnMS (p. 137, footnote 1; not opened; §5.4.3, p. 150). Its AMoD service
  needed "significant extensions" for the thesis (§5.4.2.2, p. 149).
- MOBOpt, revised: github.com/ppgaluzio/MOBOpt (p. 152, footnote 2; not opened); scikit-learn for the GPs; NSGA-II
  inside MOBOpt (p. 154). CPLEX 20.1.0 for the matching ILP (chapter 4, p. 136). A simple simulator of the author
  for chapter 4 (§4.4.1, p. 115). Chapter 3 names no software (search).

**Relevance to our study (my reading).**
- Part III is the closest precedent in form for our outer search: a regulator with several objectives, MOBO over
  static prices, an agent-based simulator with a profit-seeking AMoD dispatcher, fronts from 200 to 400 runs with
  2 to 6 prices and 2 or 3 objectives. Our 300–600 runs are of the same order, but each of our runs costs
  1.5–2 hours, and we add an operator search.
- It does not compute our target. The operator has no strategic variable, so there is no best response and no
  Stackelberg equilibrium. Its profit is an objective of the leader: the thesis's "cooperation" mode. Our
  ε-Stackelberg front is the "hierarchical competition" mode that §6.3 leaves to future work (p. 190).
- Decision 1: the only operator response the thesis optimises is the choice of coverage zones in Part II
  (liberalism), by enumeration below 10 collectors and by the GA above; the TA does not anticipate it. If our
  operator's choices were reduced to a small catalogue (a few fleet sizes and vehicle types), the same enumeration
  would give the best response per policy, at one MATSim run per entry before noise.
- Decision 2: the acquisition is distance-based (MOBOpt), not hypervolume-based. For noisy objectives the thesis
  itself points to the noisy expected hypervolume improvement of Daulton et al. 2021 (p. 189), the method behind
  qNEHVI in BoTorch (`search_method_options.md`).
- Decision 4: a large space-filling start (100 of 200 runs) beat a small one (6) in hypervolume (Fig. 5.7). This
  supports a sizeable initial design.
- Noise: the thesis removed noise by design. MATSim's seed noise is a step it did not take, and it warns that
  substantial noise may defeat its sampling (p. 189).
- Reporting: the surrogate front lay above the front of evaluated runs (p. 170). Our search result should keep the
  two fronts apart.
- Knobs: p_AA and p_AAP are per-ride forms of our tax γ and subsidy ψ on the operator; p_TAP is an incentive d per
  intermodal trip; p_TA and p_TC tax people, which our knobs do not do (d ≥ 0) (`scoping.tex`, *Knobs*). The
  thesis's objective "regulator absolute cost" measures the distance from a "null monetary balance" (pp. 165, 170);
  no formula is given in the parts read. It plays the role of |B|, with B = T − S − I (`scoping.tex`, *Money
  flows*). Its main finding, nearly all CO2 cuts at a balance near zero (§5.8, p. 179), suggests watching the part
  of our front where B is near zero.
- The thesis is internally inconsistent on one budget: 200 or 250 runs for §5.7.2.2 (p. 170 against p. 175 and
  Fig. 5.12).

### 2. Hryhoryeva 2024: a charge on the empty kilometres of competing ride-hailing companies

**Bibliographic data.** Maryia Hryhoryeva, *Fair cooperation schemes for urban mobility management in future
multi-actor settings*, PhD thesis in mobility and networks engineering, ENTPE, Université de Lyon; defended
30 Aug 2024; supervisor Ludovic Leclercq (Université Gustave Eiffel and ENTPE) (title pages, PDF pp. 2–3). National
thesis number 2024ENTP0010; HAL identifier **tel-05081231** (version v1, deposited 23 May 2025; HAL cover page).
Written in English; the French title is *Méthodes de coopération équitables pour la gestion de la mobilité urbaine
dans les futurs contextes multi-acteurs* ("fair cooperation methods for urban mobility management in future
multi-actor settings"). Part of the EU Horizon 2020 project DIT4TraM, grant 953783 (p. 2). Chapters 4 and 5 come
from DIT4TraM Deliverable 5.2 (pp. 71, 101). Chapter 3 has the title of Hryhoryeva and Leclercq 2024,
Transportation Research Record 2678(1), 439–459 (p. 5).

**Evidence basis.**
- Read in full: abstract (p. v) and French *résumé* (pp. vii–viii); contents and lists (pp. ix–xix); chapter 1
  *Introduction* (pp. 1–5); chapter 4 *Regulating Ride-Hailing Service Operations: Impact of Idle Distance Charge
  and Demand Distribution on Network Performance* (pp. 71–99); chapter 5 *Regulation and Cooperation of
  Ride-Hailing Services: Lyon Metropolis Study Case* (pp. 101–116); chapter 6 *Conclusion* (pp. 117–120).
- Read in part, for leads only: chapter 2 *State-of-the-Art and Stakeholder Survey Analysis*, §2.1–§2.2
  (pp. 7–12), §2.4.4–§2.4.5 (pp. 25–26) and p. 31 of §2.6.1. Chapter 2 is a literature review and a stakeholder
  survey, taken from DIT4TraM Deliverable 5.1 (p. 7). Its §2.2.1 *Problem formulation* frames competition as a
  game in words (pp. 8–9); it has no model or solution of the thesis's own.
- Not read: the rest of chapter 2; chapter 3 *Competition in Ride-Hailing Service Operations: Impacts on Travel
  Distances and Service Performance* (pp. 43–70), which by the outline studies competition without a regulator
  (§1.2, p. 2; §1.3.3, p. 4); Appendix A *Stakeholder survey* (pp. 121–138); Appendix B *Competition with
  increased fleet* (pp. 139–141); the bibliography, except single entries.
- Page numbers are the thesis's own; PDF page = thesis page + 21.

**Problem.**
- Levels (§4.2.1, p. 74): a local authority charges two ride-hailing companies (C1, C2); the companies and their
  drivers "readjust their operating behavior" to stay profitable. Their users and private cars share one road
  network. Public transport is not simulated (pp. 72, 102).
- Authority's variable: one number, the charge c_e per kilometre driven without a passenger, the "idle kilometre
  charge" (eqs. 4.19–4.22, pp. 77–78).
- Operators: no strategic variable. Fleet sizes, fares, costs and wages are scenario parameters (§4.2.3, p. 79;
  §5.3, pp. 104, 108). Two operation modes (§4.2.1, pp. 74–77):
  - decentralised: a driver accepts a trip if its net profit is at least a minimum hourly wage times the trip time
    (eqs. 4.2–4.7, 4.20);
  - centralised, which the thesis equates with a fleet of automated vehicles (p. 76): every 60 s the company solves
    an assignment problem that maximises profit (eqs. 4.10–4.17, 4.21; p. 84); it then drops the least profitable
    matches until its profit per hour meets a floor (eq. 4.18, p. 77). No rebalancing and no cruising (p. 77).
- Users: accept any price; cancel after 3 min without a match or 10 min without pick-up (eqs. 4.8–4.9, p. 75). Each
  user is loyal to one company, except under "coopetition" (competition with partial cooperation), where an
  unmatched user passes to the other company (§4.3.5, p. 91).
- Objectives: none formal. Key performance indicators (KPIs) are read per scenario: cancellation rate, user waiting
  time, total idle distance, network speed, driver and company profit (§4.3, p. 79).
- Cases: a 9 × 9 km grid with 16 nodes and 5,000 requests between 17:00 and 20:00, 20 % for each company and 60 %
  for private cars (§4.2.3, pp. 78–79). Lyon: 10 traffic reservoirs, car demand from 7 to 10 am, 4 % of trips given
  to ride-hailing: 203,741 private-car users and 4,004 and 4,003 company users (§5.2, pp. 102–103).

**Method.**
- The operators' response: inside each simulation, by the operating rules above. No best response and no
  equilibrium between the companies is computed. The companies interact only through the shared network speed and,
  under coopetition, through transferred users (p. 80; §4.3.5).
- The authority's search: a sweep, not an optimisation. Grid: 9 charges from 0 to 4 in steps of 0.5, for 6 fleet
  sizes from 50 to 300 per company (§4.3.1, p. 79). Lyon: 5 charges from 0 to 4 in steps of 1, for fleets of 600,
  1,200 and 1,800 per company (§5.3.1, p. 104). Variants: centralised mode, a "doughnut" demand pattern, unequal
  fleets (300/100 and 1,800/600) and coopetition (§4.3.2–§4.3.6; §5.3.2–§5.3.4).
- Simulator: MnMS, agent-based, with vehicle speeds from trip-based traffic reservoirs (eq. 4.1, p. 73). Route
  choice: deterministic by travel time on the grid (p. 74); a logit model with parameter 0.09 in Lyon (eq. 5.1,
  pp. 102–103).

**Budget and cost.**
- Number of runs: no total is stated (search for "simulations", "runs"). My count from the grids: at least 54 runs
  in §4.3.1 (9 × 6) and 15 in §5.3.1 (5 × 3), before the variants.
- Run time and hardware: not reported (search for "second", "minute", "hour", "CPU", "run time"). The Lyon demand
  was "tuned according to the chosen ride-hailing fleet size and desirable simulation run time" (p. 102).

**Noise.**
- Sources of randomness: initial vehicle positions (uniform, p. 79); a random draw of the demand level per zone on
  the grid (p. 78); the logit route choice in Lyon (p. 102).
- The small differences between the two equal companies are put down to "randomness in the initial fleet and demand
  distribution"; the thesis then reports their mean (p. 80).
- One random seed for all analyses of chapters 4 and 5; "Further exploration using different random seeds is
  necessary" (§6.2, p. 119). No replications are reported (search for "seed", "replicat").

**Several objectives.** No aggregation and no Pareto front: the KPIs are plotted side by side per charge and fleet
(Figs. 4.5–4.22, 5.4–5.16). The trade-off is stated in words: the charge lowers idle distance and waiting time but
raises cancellations (§4.4, p. 98; §5.4, p. 115).

**Results.**
- The charge cuts the total idle distance and the waiting time and raises cancellations; on the grid, cancellation
  reaches a plateau from a charge of 2 (§4.3.1, pp. 81–82).
- A centralised company "naturally fights" the charge: with 150 vehicles, a charge of 4 under centralised matching
  has about the effect of 2 under decentralised drivers (§4.3.2, p. 85).
- With equal fleets the charge does not change the outcome of the competition (p. 80). With unequal fleets the
  interaction through network speed is minor on the grid (p. 90) and insignificant in Lyon (p. 109).
- Coopetition lowers cancellations. With unequal fleets the small company loses 25–40 % of its daily profit on the
  grid and 15–50 % in Lyon (pp. 97, 113).
- The charge revenue can compensate part of the operators' revenue loss (Figs. 4.23, 5.17; pp. 98, 116).

**Guarantees and limits, as stated.** No guarantee is claimed. Limits (§6.2, pp. 119–120): no rebalancing; unequal
treatment of users in isolated areas (also §4.4, p. 99); one random seed; sensitivity to the economic parameters.
Future work (§6.3, p. 120): combined regulations (the charge with fleet caps, adjusted to traffic), a charge that
depends on the distance to public transport, and a different charge for each company.

**Software.** MnMS, github.com/licit-lab/MnMS (p. 73, footnote 1; p. 102; not opened), the simulator of entry 1.
The Lyon reservoirs and their speed functions come from Mariotte et al. 2020 (p. 102); the demand from the open data
set of Ameli et al. 2021, doi:10.25578/MLIDRM (p. 103; bibliography). No optimisation library is used.

**Relevance to our study (my reading).**
- It does not formulate or solve a leader–follower problem. It sweeps one regulator lever over a grid and reads
  KPIs. It gives no method for decisions 1, 2 or 4.
- One finding bears on decision 1: an optimising operator (centralised, the thesis's model of an automated fleet)
  offsets part of the charge, so the same effect needs a higher charge (§4.3.2, p. 85). A policy tuned against a
  fixed operator behaviour overstates its effect on a profit-maximising operator. This supports computing the
  operator's best response in our search.
- If our study adds a second operator: the companies interacted only through congestion, and at a 4 % ride-hailing
  share this interaction was insignificant (§5.3.2, p. 109).
- The idle-kilometre charge is one possible form of the municipality's tax T on the operator, whose example form is
  "a rate per vehicle-km in the area" (`scoping.tex`, *Money flows*).
- Noise: one seed per scenario, which the author names as a limit (p. 119): the same gap as in entry 1 and in
  record A.

## Answer for the main agent

- **Neither thesis computes a best response or a Stackelberg equilibrium.** Cortina's pricing problem is a plain
  multi-objective problem over the regulator's prices (eq. 5.1, p. 143); a bilevel model is set aside on purpose
  (§1.2.1.2, p. 32). The operator's fleet and fares are fixed, and it "only has short-term operational decision
  variables" (Table 5.2, p. 161; §6.3, p. 190). Hryhoryeva sweeps one charge over a grid (§4.3.1, p. 79; §5.3.1,
  p. 104). The answer "not solved" in `search_method_options.md` stands.
- **Our target is Cortina's stated future work.** §6.3 (p. 190) leaves strategic operator variables (fleet size,
  fares) and a Stackelberg mode, by a bilevel model "compatible with Bayesian Optimization", to future research.
  Where her front includes the operator, its profit is one of the leader's objectives (§5.7.3, pp. 172–174).
- **Closest precedent for the outer search (decision 2).** Cortina: MOBO with a revised MOBOpt, one GP per objective
  (Matérn 5/2 plus a white kernel), NSGA-II on the GP means, a distance-based choice of the next run (§5.5.2,
  pp. 152–155). Fronts with 2 or 3 objectives and 2 to 6 prices from 200 to 400 MnMS runs (§5.7, pp. 164–177).
- **Initial design (decision 4).** With 200 runs, 100 initial points gave a higher hypervolume than 6; the small
  start never reached the hypervolume of the 100 initial points (Fig. 5.7, p. 165). Neither thesis reports a run
  time (full-text searches).
- **Noise was avoided, not handled.** Cortina made the choice model deterministic so that one run gives one value;
  noisy MOBO is future work (§5.4.1, p. 146). With substantial noise her sampling "may fail" to find non-dominated
  points; she points to Daulton et al. 2021, the qNEHVI paper (§6.3, p. 189). Hryhoryeva used one random seed and
  names it as a limit (§6.2, p. 119).
- **Surrogate and evaluated fronts differ.** The white kernel absorbed local optima, and the estimated front lay
  above the front of evaluated runs (§5.7.2.2, pp. 169–170).
- **The one optimised operator response is a search over a finite catalogue (decision 1).** In Cortina's corridor,
  the operator's coverage zones are found by enumeration below 10 stations and by a GA above; the regulator does not
  anticipate them (§3.4.2.2, p. 91; Table 3.4, p. 89). Two of the three such designs have 10 or more stations
  (Table 3.5, p. 93).
- **An optimising operator weakens a regulation.** A centralised company, the thesis's model of an automated fleet,
  needs a charge of 4 for the effect of 2 on decentralised drivers, at 150 vehicles (Hryhoryeva §4.3.2, p. 85).
- **A near-zero net budget reaches nearly all CO2 cuts.** In Cortina's fronts, nearly revenue-neutral schemes
  cut CO2 by 30 % and 39 % in the two demand cases (§5.8, p. 179; §6.2, p. 188). The operator's profit falls
  (Table 5.4, p. 172); separate traveller and operator prices limit the loss to about 5.5 % for a 28 % cut (p. 174).
- **Software.** Both theses use MnMS (github.com/licit-lab/MnMS), not MATSim. Cortina uses MOBOpt
  (github.com/ppgaluzio/MOBOpt) with scikit-learn (pp. 137, 152, 154). No library for a bilevel or noisy search is
  used.

## Leads not read

Read in the second round (22 Dec 2026): Mo, Cao, Zhang, Shen, Zhao 2021 (record A5, work 8, read in full); Picheny,
Binois, Habbal 2019 (record B2, work 6, read in full); Wang, Xu, Zhang 2023 (record A3, work 5, read in part: all
text, not the tables); Ke, Zhu, Yang, He 2021 (record A5, work 7, read in full: the accepted manuscript); Liu,
Bansal, Daziano, Samaranayake 2019 (record A3, work 1, read in full); Gao and Li 2023 (record A5, work 2, read in
full). Read on 11 Dec 2026: Hörl, Becker, Axhausen 2021 (record E, entry 1, read in full; record A4, work 1, points
to it).

Cited in the parts read; nothing below is a finding.

- **Rüth, Balac, Hörl, Axhausen 2021**, *System level policies for automated transit on-demand services: A case
  study for Zurich, Switzerland*, ETH report, doi:10.3929/ethz-b-000474208 (Cortina, p. 30; Fig. 1.4b, p. 31). A
  Zurich service area that excludes zones with high PT accessibility, and a pick-up and drop-off tax that grows with
  PT accessibility. Close to our knobs Z and γ. The simulator used is not stated in the thesis. Record A4, work 2
  (22 Dec 2026): not read; listed under its *Needs a download* at low priority, because work 2b, a 2023 article of
  the same authors (read in full), holds both policies. Record A4 gives the first author as Räth.
- **Zhu, Xu, He, Yang 2021**, *Competition between the transportation network company and the government with
  subsidies to public transit riders*, TR-E 152, 102426 (Hryhoryeva, p. 31). A bilevel government–operator model with
  subsidies for first- and last-mile rides. Record A5, work 5 (22 Dec 2026): not read, no open copy found; listed
  under its *Needs a download*.
- **Ke, Li, Yang, Yin 2021**, *Pareto-efficient solutions and regulations of congested ride-sourcing markets with
  heterogeneous demand and supply*, TR-E 154, 102483 (Hryhoryeva §2.4.4, p. 25; p. 71). Analytical equilibria: a
  "second-best" regulation with a floor on the operator's profit, and Pareto-efficient regulation. Record A5, work 6
  (22 Dec 2026): not read, the repository copy could not be opened; listed under its *Needs a download*.
- **Galuzio, de Vasconcelos Segundo, Coelho, Mariani 2020**, *MOBOpt – multi-objective Bayesian optimization*,
  SoftwareX 12, 100520 (Cortina, p. 152). The library behind Cortina's search. Record D2, work 7 (22 Dec 2026): the
  paper not read, ScienceDirect closed the connection; listed under its *Needs a download*; the library's code was
  read instead.
- **DIT4TraM Deliverable D5.2** (2024), *Short-term and long-term fair cooperation schemes towards social optimum*,
  dit4tram.eu/downloads (Hryhoryeva, pp. 5, 71, 101). The source of Hryhoryeva's chapters 4–5; its author list
  includes Cortina and Geroliminis. Record C3, work 8 (22 Dec 2026): not read, the project website is closed; listed
  under its *Needs a download*.
- **Cortina, Khalesian, Leclercq 2024**, TRB 103rd Annual Meeting poster, *Multi-modal Traffic Management
  Optimization Using Gaussian Process and Pareto-based Multi-Objective Evolutionary Approach* (Cortina, pp. 40,
  137). A later version of chapter 5's method. Record C3, work 7 (22 Dec 2026): not read, no full text found.
- Daulton, Balandat, Bakshy 2021 has an entry in record D (`read_D_mobo_libraries.md`).
