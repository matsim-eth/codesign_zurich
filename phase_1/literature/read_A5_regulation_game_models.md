# Reading record A5: game models of a regulator, mobility operators and travellers

Status: done (22 Dec 2026). Read in full: works 1–4 and 8; works 9 (Anzenhofer et al. 2025), 10 (Paithankar et al.
2026, the TRB 2026 paper; the journal article not seen) and 7 (Ke et al. 2021), from PDFs, in section *Entries from
the downloaded PDFs (22 Dec 2026)*. Not read: works 5 and 6 (no open copy that could be opened; *Needs a download*).
The main session checked load-bearing claims of work 1 in the source: section *Checks by the main session (22 Dec
2026)*. Updated 29 Dec 2026 (Jira ZRT-81, review of pull request #6): the date of work 2 is checked and is the same
in the list of works and in its entry.

- Topic: game models (Stackelberg, bilevel, Nash) in which a regulator or municipality sets levers, one or more
  mobility operators answer, and travellers react. Leads from `read_A_regulator_operator_games.md` and
  `read_A2_regulation_theses.md` (sections *Leads not read*).
- Questions for each work: who leads and who follows; the regulator's levers and objectives (one or several; a
  floor on the operator's profit); the operator's levers; how travellers react (an equilibrium model or a
  simulator); how the equilibrium or the optimum is computed; which results bear on the study's knobs (tax γ,
  subsidy ψ, incentives d, service area Z, fleet size N, fare f) and on its target P_ε.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.
- Study notation (`phase_1/scoping.tex`, *Target*, *Knobs*): x_M = (γ, ψ, d, Z), x_O = (N, start points, vehicle
  type, f); profit Π = R − C − T + S; municipal budget B = T − S − I; ε-best responses BR_ε; worst answers W_ε;
  feasible policies Q_ε; front of policies P_ε.

## Works

1. Zardini, Lanzetti, Belgioioso, Hartnik, Bolognani, Dörfler, Frazzoli 2023: strategic interactions in
   multi-modal mobility systems.
2. Gao and Li 2023: regulating for-hire autonomous vehicles for an equitable multimodal network
   (arXiv:2301.05798; journal version 2024).
3. Zambrano, Li, Fiorista, Zardini 2025: a graphical tool for municipality–provider–traveller games
   (arXiv:2502.04155).
4. Kadem et al. 2026: dynamic multi-agent reinforcement learning for pricing and PT incentives (TR-C).
5. Zhu, Xu, He, Yang 2021: TNC–government competition with subsidies to PT riders (TR-E 152, 102426).
6. Ke, Li, Yang, Yin 2021: Pareto-efficient solutions and regulations of congested ride-sourcing markets (TR-E 154,
   102483).
7. Ke, Zhu, Yang, He 2021: a coupled market of ride-sourcing and PT (TR-E 148, 102236).
8. Mo, Cao, Zhang, Shen, Zhao 2021: shared autonomous vehicles against PT in Singapore (TR-C 127, 103058).
9. Anzenhofer, Schmidbaur, Klein, Steinhardt 2025: the potential of governmental regulation of shared
   mobility-on-demand systems (TR-A 192, 104360). From record A4's list (its work 8).
10. Paithankar, Jayashankar, Gurumurthy, Kockelman 2026: competitive robotaxi operations with variable pricing and
    several services (TRB 2026 paper; TR-A 214, 105232). From record A4's list (its work 7).

Result per work (22 Dec 2026): works 1–4 and 8 read in full (first round); works 7, 9 and 10 read in full from PDFs
(PDF round); works 5 and 6 not read (*Needs a download*).

## Entries

### Work 1. Zardini et al. 2023: a game of travellers, inside a municipality–operators Stackelberg game

**Bibliographic data.** Zardini, G., Lanzetti, N., Belgioioso, G., Hartnik, C., Bolognani, S., Dörfler, F. and
Frazzoli, E. (2023). *Strategic interactions in multi-modal mobility systems: a game-theoretic perspective*. 2023 IEEE
26th International Conference on Intelligent Transportation Systems (ITSC), pp. 5452–5459,
doi:10.1109/ITSC57777.2023.10421926 (Crossref record). Preprint arXiv:2308.04820v1, 9 Aug 2023, 8 pages, licence
CC BY-NC-ND 4.0. Affiliations: IDSC and Automatic Control Laboratory, ETH Zürich.

**Evidence basis.** Read in full: the arXiv HTML of v1 (`https://arxiv.org/html/2308.04820v1`), 22 Dec 2026:
abstract, §I–§IV, references, Appendix A (proofs). Figures 1–5 are images: only their captions seen. The published
version was not compared with the preprint.

**Problem.**
- Travellers (§II): N locations; K populations, each a continuum; demand d_ijk. M mobility service providers (MSPs)
  plus walking (m = 0). Capacities: vehicles available at a location, vehicles arriving at a location, customers per
  ride (§II-B). The cost of a mode is travel time plus fare divided by the value of time (Eq. 1), or a congestion
  function of the BPR type (Bureau of Public Roads) (Eq. 2) (§II-C).
- Equilibrium of travellers: a feasible flow in which every used mode costs no more than every alternative that is
  not saturated (Definition 2).
- Stakeholders (§III-C, Fig. 4): a two-stage game from their earlier work [8]. The municipality announces its action
  first. Then two MSPs, an AMoD (autonomous mobility on demand) operator and a bike-sharing operator, choose their
  actions at the same time. The low-level model of travellers gives every payoff.
- Municipality's lever: the public transport (PT) price per ride, 0 to 4 USD in steps of 0.5 (table in §III-C).
- Operators' levers: the AMoD price, 0 to 4 USD/km in steps of 0.5; the bike price, 0 to 1.2 USD/km in steps of 0.4
  (same table). Fleets are fixed: 1,200 vehicles each in the nominal case (§III, *Travel time*).
- Municipality's payoff: a weighted combination of three metrics, with weights ρ_cost, ρ_CO2, ρ_revenue ≥ 0: the
  citizens' average travel cost (fare and time), the CO2 emissions of autonomous vehicles (AVs) and bikes, and the
  ticket revenue (§III-C). PT emissions are not counted (§III-C).
- Operators' payoff: fare revenue only (§III-C). No operating cost, no constraint on the municipality and no floor on
  the operators' profit appear (my check of §III-C).
- No noise: the travellers' model is a deterministic convex program (§II-E).

**Method.**
- Travellers: every minimiser of the convex program (3) is an equilibrium, so an equilibrium always exists
  (Theorem 1, proof in Appendix A). The converse fails: some equilibria are not minimisers (Example 1). Without
  capacities, the equilibria are exactly the minimisers of (4) (Corollary 2). They are in general not unique, even
  with strictly increasing costs (Example 2).
- Case study: a quadratic regularisation with weight 0.001 picks one solution, for reproducibility (§III). CVXPY with
  the ECOS solver; about 1 s per solve on a laptop (§III).
- Stakeholders: backward induction. For every municipal action, they find the pure Nash equilibria of the operators'
  game (§III-C, after [8]). The paper does not say how it searches the operators' game, nor which equilibrium the
  municipality expects when there are several (my check of §III-C).

**Budget and cost.** Sioux Falls: 24 nodes, a 3-hour morning peak, three populations (students, business, leisure),
four modes (bus, AMoD, shared bikes, walking) (§III). The grid has 9 × 9 × 4 = 324 joint actions, one solve of about
1 s each (my arithmetic, from the table in §III-C and the time in §III).

**Several objectives.** Figure 5 plots all Nash equilibria of the operators' game, over the municipal actions, in
the space of the three municipal metrics. "Some configurations are dominated, others are incomparable" (§III-C). The
best action depends on the weights (Fig. 5, caption). So the outcomes are shown as a front, but no front of policies
is defined as the target (my reading).

**Results that bear on the knobs.**
- PT fare: free PT does not give the lowest average cost and emissions. The average cost rises monotonically with the
  PT price; emissions do not (§III-C). Low PT prices push both operators to lower their prices and serve more people;
  high PT prices let them raise prices, with fewer vehicles on the road and lower emissions (§III-C).
- Placement of vehicles: the same fleet, spread over the 66 % most populated locations, raises the AMoD revenue by
  5 % and the bike revenue by 9 %. The average cost barely changes, but some populations and origin–destination
  pairs face much higher costs (§III-B, Fig. 3).
- Nominal mode shares: 49.9 % bus, 17.3 % AMoD, 30.6 % bikes, 2.2 % walking (§III-A).

**Guarantees and limits, as the source states them.**
- Existence of an equilibrium of the travellers' game (Theorem 1). No result on the stakeholders' game itself (my
  check).
- No network topology, no trip that combines modes, no interference between modes (§II-F).
- The authors prefer the convex model to high-fidelity simulators, which are "much harder to calibrate" and slow
  (§III-C).

**For us (my reading).**
- Order of play: the same as ours (municipality, then operators, then people). But the municipality's lever is the
  PT fare, not a lever on the operator (γ, ψ, Z). The operators' only lever is a price per km; N is fixed.
- Target: the three municipal metrics are kept apart in Fig. 5, which is close in spirit to P_ε. No front of
  policies, no ε-rule, no tie rule among the operators' equilibria.
- Decision 1 (best-response rule): Example 2 shows non-unique equilibria of travellers even with strictly increasing
  costs, and the case study fixes one by regularisation. Non-unique answers are the normal case: a tie rule is
  needed.
- Decision 2 (method): exhaustive enumeration of a small grid, possible because one evaluation takes 1 s. For us one
  evaluation is one MATSim run of 1.5 to 2 hours. The same grid of 324 joint actions, with 9 policies and one price
  per operator, would use 54 % to 108 % of the budget of 300 to 600 runs, before any repeated run for the noise (my
  arithmetic). A grid over our eight knobs is out of reach.
- Knob "start points": the relocation result (§III-B) shows that a placement rule can shift costs between groups
  while averages stay. Metrics by group, not only averages, catch this.
- It does not solve the study's problem: a cheap, deterministic lower level; a weighted single objective; no tax,
  subsidy or service area; no operating costs.

### Work 2. Gao and Li 2023: a tax on robotaxi rides to fund PT subsidies, and a minimum service level, for equity

**Bibliographic data.** Gao, J. and Li, S. (2023). *Regulating for-hire autonomous vehicles for an equitable
multimodal transportation network*. Preprint arXiv:2301.05798v2 [math.OC], 30 Oct 2023 (v1: 14 Jan 2023). Journal
version: Transportation Research Part B 183 (2024), 102925, doi:10.1016/j.trb.2024.102925 (Crossref record). Affiliation:
Hong Kong University of Science and Technology. Date (checked 29 Dec 2026): the records date the work 2023, the year
of v2, the version read. The first page of v2 carries the arXiv stamp of 30 Oct 2023 and the line "Preprint submitted
to Elsevier", dated 31 Oct 2023; the arXiv page gives the dates of v1 and v2. The year 2024 of the journal version
rests on the Crossref record only: the publisher's page answered HTTP 403 on 29 Dec 2026.

**Evidence basis.** Read in full: the arXiv HTML of v2 (`https://arxiv.org/html/2301.05798v2`), 22 Dec 2026: abstract,
§1–§7, references, Appendices A–E. Figures 1–10 are images: only their captions and the text that describes them
seen. The journal version was not read; it may differ from v2.

**Problem.**
- Players (§3): a transportation network company (TNC) that runs a fleet of AVs; a public transit agency; passengers
  in K = 3 income classes. San Francisco: 18 zones (zip codes, some merged), 5 light-rail and 3 rapid-bus lines
  (§5.2; Appendix D).
- TNC levers: base fare b, per-mile rate r_i^a by origin zone, idle AVs per zone N_i^I, fleet size N (Eq. 22). Profit:
  fares minus N·C_av, with C_av the hourly cost of an AV, capital included (Eq. 22, footnote 8). Repositioning of idle
  vehicles is not modelled (footnote 7).
- Transit agency levers: the fare per mile r^p and two frequencies, one for high-frequency and one for low-frequency
  lines (Eq. 23). Objective: ridership (Eq. 26), under a budget constraint, deficit ≤ π_0 = 10,000 USD/hour (Eq. 25;
  §5.2).
- Order of play: the TNC and the transit agency play a simultaneous Nash game with perfect information (§3.4,
  Eq. 27). The regulator is not a player: its parameters are fixed before the game and swept by hand (§6).
- Regulator's levers (§6): (a) a minimum service level, an upper bound w_max on the average waiting time in every zone
  (Eq. 46); (b) a subsidy s per PT trip for low-income people from underserved zones, paid by a per-ride tax τ on the
  TNC, with revenue neutrality: total tax = total subsidy (Eq. 48). For each s, bisection finds τ (§6.2). The tax
  lowers the TNC's profit (Eq. 49).
- Regulator's objectives: equity of accessibility, measured by the Theil index (Eq. 39) and its two parts (Eq. 43):
  WITHIN, the spatial inequity across zones, and BETWEEN, the social inequity across income classes. Accessibility is
  the logsum of the mode-choice model (Eq. 40). These metrics are evaluated, not optimised (my reading of §6).
- No floor on the TNC's profit (my check of §6).
- Travellers (§3.1): a multinomial logit over six options: AMoD, PT, three bundles of AMoD with PT (first mile, last
  mile, both), and an outside option (Eq. 19). AMoD waiting time from a Cobb–Douglas matching function:
  w_i = 1/(A_i √N_i^I) (Eq. 2–4). PT routes by a hyperpath assignment, a linear program (Eq. 9); stations by a logit
  (Eq. 12). No road congestion and no PT crowding (Remark 1).
- No noise: an analytic, deterministic model (my reading of §3).

**Method (§4; Algorithm 1 in Appendix C).**
- Best-response iteration: the TNC's problem by an interior-point method (non-convex, so only a local optimum); the
  agency's problem by grid search over three variables (global optimum). Stop when both strategies change by less
  than a tolerance σ.
- Ex-post certificate: relax the rule that the TNC uses one strategy for all destination zones; split the zones into
  pairs; solve each part globally by primal decomposition and grid search. This gives an upper bound on the TNC's best
  profit (Proposition 1, Remark 4). The candidate is then an ε-Nash equilibrium with ε = upper bound − profit
  (Proposition 2, Eq. 38).

**Budget and results.**
- Calibration case, C_av = 30 USD/hour: TNC profit 95,563 USD/hour; upper bound 97,283; lower bound 95,096 (§5.2).
  The paper calls ε 2.0 % of the global optimum; my arithmetic gives 1,720/97,283 = 1.8 %. The iteration reaches the
  same equilibrium from different initial guesses "in a few iterations" (§5.2).
- No unregulated optimum is computed for the regulator: one-dimensional sweeps of C_av (§5.2), w_max (§6.1) and s
  (§6.2), each point one equilibrium solve. Run times are not reported (my check).
- Cheaper AVs (lower C_av): lower fares, larger fleet, higher profit; idle AVs concentrate in the core; both inequity
  parts rise (Figs. 2, 4). Transit ridership first rises, then falls below C_av = 36 USD/hour (Fig. 3(d)).
- Minimum service level (C_av = 20 USD/hour): a stricter w_max adds idle AVs in low-demand zones, lowers the TNC's
  profit, and raises its fares; the agency lowers its fare and raises frequencies; ridership rises (Fig. 5). Spatial
  inequity falls, social inequity rises, and the Theil index first falls, then rises (Fig. 6(b)): high-income people
  in underserved zones gain most (§6.1).
- Subsidy funded by the tax: a small tax funds a fairly large subsidy, because the subsidy targets few people
  (Fig. 7). As s grows, the TNC raises fares, cuts idle AVs mainly in the core, and loses profit (Fig. 8(a)–(c)). PT
  ridership rises up to s = 5.6 USD/trip, then falls (Fig. 8(f)). Both inequity parts first fall, then rise
  (Fig. 9(b)).

**Guarantees and limits, as the source states them.** The ε-Nash certificate holds only if the best-response
iteration converges (Proposition 2). No existence or uniqueness result for the equilibrium (my check). No congestion
or crowding (Remark 1). Equal logit scales for all classes (Remark 2).

**For us (my reading).**
- Knobs: the tax per ride τ is one form of our γ; the PT subsidy for a target group is one form of our d (incentives
  for PT); the minimum service level is a constraint on the operator that our knobs do not have (it acts like a part
  of X_O(x_M)). Revenue neutrality (Eq. 48) is our budget B = T − S − I set to 0 with S = 0.
- Target: the two parts of the Theil index move in opposite directions under the minimum service level (Fig. 6(b)).
  Two municipal objectives in conflict: evidence for a front such as P_ε, not a single weighted objective.
- Response shapes: ridership and equity are not monotone in the subsidy and tax (Figs. 8(f), 9(b)). The search over
  γ and d must cover interior values, not only the bounds of their domains.
- Decision 1 (best-response rule): the TNC's best response is certified only up to an ε, about 2 % of profit, computed
  from a bound. This is an ε-best response in our sense, with no tie rule. It shows that a careful analytic study
  still ends with an ε of a few per cent of profit; with a noisy simulator, ours is unlikely to be smaller.
- Decision 2 (method): each equilibrium needs repeated optimisation of the full model; with MATSim this is not
  possible. The regulator is never optimised here: sweeps only.
- Operator's levers: fleet size N, prices per origin zone and idle vehicles per zone are the TNC's levers, as N,
  start points and f in our x_O. The TNC concentrates idle vehicles in the core (Fig. 2(d)), the same effect as in
  work 1, §III-B.
- It does not solve the study's problem: a Nash game between operator and PT agency, with the regulator outside the
  game; one-dimensional sweeps; an analytic model with no noise.

### Work 3. Zambrano et al. 2025: a graphical tool where people play the municipality and the providers

**Bibliographic data.** Zambrano, M., Li, X., Fiorista, R. and Zardini, G. (2025). *User-friendly game-theoretic
modeling and analysis of multi-modal transportation systems*. 2025 IEEE Conference on Control Technology and
Applications (CCTA), pp. 723–728, doi:10.1109/CCTA53793.2025.11151522 (Crossref record). Preprint arXiv:2502.04155v1
[cs.CY], 6 Feb 2025. Affiliation: MIT. The tool is online (footnote 1, bit.ly/mobility-game; not opened).

**Evidence basis.** Read in full: the arXiv HTML of v1 (`https://arxiv.org/html/2502.04155v1`), 22 Dec 2026: abstract,
§I–§V, references. Figures 1–3 are images: only their captions seen. The published version was not compared.

**Problem.**
- Travellers (§II): N zones; K populations; M modes plus walking. Each provider m has a capacity C_i^m of seats for
  trips from zone i (§II-B). The cost of a mode is fare plus value of time times travel time (Eq. 1). Costs do not
  depend on the number of travellers: no congestion (§II-C, §II-F).
- Equilibrium of travellers: as in work 1 (Definition 2). Every minimiser of the linear program (2) is an
  equilibrium; one always exists (Theorem 1). Solved with SciPy's `linprog` (§II-E).
- Stakeholders (§III): a user of the graphical user interface (GUI) acts as the municipality or as one of three
  providers (bus company, AMoD operator, bike sharing). The municipality sets tax rates on cars and bikes as a share
  of company revenue. The providers set their fleet in each zone and their prices (§III).
- Metrics shown: the average travel time, the CO2 emissions, the municipality's tax revenue, and each provider's
  costs and revenues (§III; Fig. 1 caption).
- No stakeholder is optimised: a person changes one decision and compares the equilibria (§III, §III-B). No noise.

**Case study (§III-A).** Boston and Cambridge: 8 zones, about 30,000 travellers per hour, three populations,
four modes. Nominal: 15 buses, 90 AMoD vehicles and 60 bikes per zone; a 20 % revenue tax on cars and bikes; bus fare
2 USD; AMoD 1 USD/mile; bikes 0.20 USD/mile. Doubling the buses doubles the bus share in zones 1 and 2 (44 % before)
and raises emissions (Fig. 1). Doubling the AMoD price makes its share in zones 5 and 6 drop to 0 %, mostly to buses
(Fig. 2).

**Guarantees and limits, as the source states them.** Existence of an equilibrium of travellers (Theorem 1). No
network topology, no private cars, no congestion; all trips of one hour are assigned at once (§II-F). The demand
data are rough estimates (§III-B). Changing several variables at once can give "unexpected network-wide effects"
(§III-B).

**For us (my reading).**
- Knobs: the tax as a share of the operator's revenue is one more form of γ, beside the forms that `scoping.tex`
  lists (fixed fee, fee per vehicle, rate per vehicle-km). The providers' levers, fleet per zone and price, match our
  N, start points and f.
- Target and decisions 1–4: nothing. No equilibrium among stakeholders is computed, no objective is optimised, and
  the model is linear and deterministic.
- It does not solve the study's problem. Its value is as a teaching tool and as a catalogue of levers.

### Work 4. Kadem et al. 2026: two reinforcement-learning agents, an authority's PT incentives and a provider's fares

**Bibliographic data.** Kadem, K., Ameli, M., Azevedo, C. L., Zargayouna, M. and Oukhellou, L. (2026). *Dynamic
multi-agent deep reinforcement learning-based pricing and incentivization approach in multimodal transportation
networks*. Transportation Research Part C 194, 106028, doi:10.1016/j.trc.2026.106028 (Crossref record). Preprint
arXiv:2606.23257v1 [cs.LG], 22 Jun 2026. Affiliations: Université Gustave Eiffel; UC Berkeley; Technical University
of Denmark.

**Evidence basis.** Read in full: the arXiv HTML of v1 (`https://arxiv.org/html/2606.23257v1`), 22 Dec 2026: abstract,
§1–§5, Appendices A–G. The reference list was searched for names, not read item by item. Figures are images: only
their captions seen. The journal version was not compared.

**Problem.**
- Players (§3): a public authority; a ridesharing (RS) provider with professional drivers under central dispatch; a
  carpooling provider with a static fare; travellers in three classes of value of time (VOT): 5, 8 and 13 (Table 3 in
  Appendix E; units not stated there).
- Order of play: simultaneous. In every 20-minute interval, both agents observe the state and choose their actions
  independently, with no exchange of information (§3, before §3.1). Not a Stackelberg game. The authors note that a
  provider acting more often than the authority could exploit it (§3).
- Authority's lever: a fare reduction for PT trips, per origin–destination (OD) pair and interval, set as the mean of
  an origin value and a destination value (Eq. 19–20), each from {0, 2.5, 5, 6} USD (Table 3 in Appendix E). The base
  PT fare is 3.5 USD (same table).
- Authority's objectives: three, each learned by a separate single-objective policy: the total generalised cost (TGC,
  Eq. 21), the Gini index of the benefits across classes and origins (Eq. 22), and the system emission rate (SER,
  Eq. 24). The authors chose this to avoid "an arbitrary weighting scheme" (§3.2). The state includes the available
  budget B_τ (§3.2), but no budget constraint appears in the actions or the reward (my check).
- Provider's lever: a price factor per OD pair and interval, the mean of an origin and a destination factor
  (Eq. 26–27), in [0.2, 2] (Table 3 in Appendix E; §3.3.2 writes ]0, 2]). Reward: fare revenue minus operating cost
  (Eq. 28). Fleet: 1,200 vehicles, fixed (Table 3 in Appendix E). No floor on its profit (my check).
- Travellers (§3.1): a multi-class user equilibrium over modes and paths, with integer flows and binary path
  indicators, solved by Gurobi (Eq. 8–18). Requests for shared modes go through a matching module (greedy assignment,
  then branch and bound per vehicle; Appendix D). A trip-based macroscopic fundamental diagram (MFD) simulates the
  road traffic (§3.4). The loop assignment–matching–simulation repeats until speeds and waiting times change by less
  than 10 % (§3; Appendix E).
- Case (§4.1): Sioux Falls, morning peak 7:00–10:00, departure times drawn at random. The paper reports no seeds and
  no repeated runs (my check).

**Method (§3.2, §3.3.2; Appendix E).**
- Authority: Proximal Policy Optimization (PPO). Provider: Soft Actor-Critic (SAC).
- Two stages. Stage 1: each agent trained alone for 1,000 episodes, the other fixed (the provider without incentives;
  three authority agents, one per objective, under static fares). Stage 2: each authority agent trained 500 more
  episodes against the pre-trained provider; the provider 500 more against the TGC authority.
- "strict convergence is not always achieved" (Appendix E): residual fluctuations remain in joint training.
- No equilibrium concept is defined for the joint outcome (my check of §3 and §4.3).

**Budget and results.**
- One episode takes about 25 minutes (Appendix E). So each agent used 1,500 episodes, about 625 hours of compute
  (my arithmetic).
- Static incentives (§4.2): a 50 % pass for low-VOT users on PT and shared modes raised the shared share to 57 % and
  cut PT to 38 % (Table 1); emissions rose slightly, 1,201 against 1,198 kg/h (Table 2).
- Joint pricing and incentives (Table 4): dynamic pricing alone raises the RS profit by 14 % (4,596 against 4,023
  USD). The equity-oriented authority (DP-I-G) raises the PT fare revenue by 74 % (9,882 against 5,658 USD), cuts
  the TGC by about 13 %, and lowers the RS profit by 10 % against dynamic pricing alone (4,135 against 4,596 USD)
  (§4.3, §5; my arithmetic agrees with the stated percentages).
- Each authority objective wins on its own metric and loses on others: the SER-oriented authority gives the lowest
  SER (859 kg/h); the equity-oriented one the lowest Gini (0.55) (Table 4).
- The authority's net financial outcome is negative for every strategy: −6,103, −5,163 and −7,827 USD (Table 5). The
  authors suggest platform taxes or revenue sharing to fund the incentives (§4.4).
- Sensitivity (Appendix G.1): the provider's profit depends more on the spatial distribution of its fleet than on its
  size. Vehicles concentrated in the centre lower the profit; a fleet 10 times larger adds little. The authors tie
  this to the assumption of central dispatch.

**For us (my reading).**
- Order of play: simultaneous learning agents, not a leader and a follower. No ε-best response, no tie rule, no
  equilibrium guarantee: nothing for decision 1.
- Target: three objectives learned one at a time, then compared on six scenarios (Table 4, Fig. 9b). The trade-offs
  among TGC, SER and Gini support a front such as P_ε over one weighted objective; the authors name multi-objective
  learning as future work (§4.4).
- Decision 2 (method): reinforcement learning needs about 1,500 episodes per agent. With MATSim runs of 1.5 to 2
  hours, 1,500 episodes take 94 to 125 days of one run at a time, against our budget of 300 to 600 runs (my
  arithmetic). This rules out the approach for our study.
- Knob d (incentives for PT or the robotaxi): an incentive that also covers the on-demand mode can pull people from
  PT, with no gain in emissions (Tables 1–2). The domain of d should allow PT-only incentives.
- Knob "start points": placement matters more than fleet size for the provider's profit (Appendix G.1), consistent
  with work 1, §III-B, and work 2, Fig. 2(d).
- Metric B (the municipality's budget): incentives cost the authority more than they return (Table 5); a tax on the
  operator is the authors' proposed remedy. In our terms, B = T − S − I links γ and d.
- It does not solve the study's problem: no leader–follower structure, one objective per policy, a macroscopic
  simulator, no tax, subsidy to the operator or service area, and a fixed fleet.

### Work 8. Mo et al. 2021: an AV operator and a PT operator adjust supply in an agent-based simulation of Singapore

Read before works 5–7, because it has an open full text and they do not (section *Needs a download*).

**Bibliographic data.** Mo, B., Cao, Z., Zhang, H., Shen, Y. and Zhao, J. (2021). *Competition between shared
autonomous vehicles and public transit: a case study in Singapore*. Transportation Research Part C 127, 103058,
doi:10.1016/j.trc.2021.103058. Preprint arXiv:2001.03197v3 [physics.soc-ph], 21 Feb 2021 (v1: 9 Jan 2020); the arXiv
record carries the journal DOI. Affiliations: MIT; Tsinghua University; SMART (Singapore); Tongji University.

**Evidence basis.** Read in full: the arXiv HTML of v3 (`https://arxiv.org/html/2001.03197v3`), 22 Dec 2026: abstract,
§1–§5, Appendices A–D. The reference list was not read item by item. Figures are images: only their captions seen.
The journal version was not compared.

**Problem.**
- Players (§3.1, §3.3): an AMoD operator and a PT (bus) operator, both private and profit-oriented; passengers;
  the transport authority, which only evaluates (Table 2). Fares are fixed by the government for both operators
  (§3.1).
- AMoD lever: the number of AVs in each hour, updated every day, between 0 and 150 (Table 3). PT lever: the headway
  of each of 26 routes in each 2-hour interval, updated every 30 days, between 210 and 2,100 s (Table 3; §3.2).
- Costs: AV 4 SGD per vehicle-hour plus 0.12 SGD/km; bus 2.71 SGD/km (Table 3; Appendix A.2–A.3). AV fare: taxi
  structure with a discount for detours (Appendix A.2, Eq. 2). Bus fare 0.77 SGD per trip (Table 3).
- Regulator's levers: not optimised. Five regulatory regimes are compared: both supplies fixed, only AV adjustable,
  only PT adjustable, both adjustable, and the Nash equilibrium (NE) (Table 1). Then PT subsidies: 0, 1 or 2 SGD per
  passenger, or 0, 0.5 or 1 SGD per bus-km (§4.5; Appendix C).
- Authority's metrics: average loads of AVs and buses, vehicle-km, total passenger car equivalents (PCE; a bus counts
  3.5) (§3.3, Table 2).
- Simulator: agent-based, in AnyLogic 8.1 (§3.5). First-mile trips to the Tampines metro station; 51,850 passengers
  on the study day, from smart-card data (§3.2). Mode choice by a mixed logit estimated on an AV survey (Appendix D),
  with a day-to-day lag factor of 0.5 (Appendix A.1, Eq. 1). Congestion is exogenous, from Google Maps speeds (§3.1).
  Demand is fixed (§3.1).
- Noise: the simulator is stochastic (random coefficients, random draws of modes, a random error on perceived waiting
  time; Appendix A.1). The paper reports no repeated runs or seeds (my check).

**Method (§3.5–§3.6).**
- Supply update (Algorithm 2): for each hour (and route), compare today's profit with the last one. If it rose, keep
  the direction of the change; if not, reverse it. Shrink the step by 0.75 at a bound or when the profit changes by
  less than 5 %. Each hour and route is treated as a separate one-variable problem; the authors admit that the
  profits are in fact coupled (§3.5).
- Regimes with adjustable supply run 365 simulated days (Table 3; §3.5).
- NE regime: iterated best response (IBR). Each best response repeats the update for one operator, the other fixed,
  until the relative change of total profit is below a threshold (Algorithms 3–4). The authors call this a heuristic
  that may stop at a local optimum (§3.6). From four initial supplies of each operator, the IBR reaches "a similar
  supply level", which they read as an approximate pure NE (Appendix B, Fig. 2).

**Budget and results.**
- Cost: 365 simulated days per regime, each day one evaluation of both profits (my reading of Algorithm 1). The
  number of days in the IBR and the run times are not reported (my check).
- Competition raises both operators' profits against the status quo (abstract; §5.1). The bus operator keeps short
  routes that feed the metro and peak hours, and cuts long routes and off-peak service (§4.1, Fig. 3).
- Passengers' generalised cost falls in every regime, most in the NE regime (Fig. 6(d)). People with higher income,
  and people far from the station, move from bus to AV (Table 4, two-sample Kolmogorov–Smirnov tests).
- The AV operator's profit-seeking lowers ride-sharing and the AV load (§4.4). Bus supply adjustment lowers the total
  PCE; AV supply adjustment raises it (§4.4; §5.1).
- PT subsidies per passenger: PT profit becomes positive from 1 SGD per passenger; AV profit, supply and share fall;
  the average generalised cost and the total PCE rise (§4.5, Figs. 9–13). The supply-based subsidies give "largely
  similar" results (§4.5; Appendix C).
- Policy advice (§5.2): limit AVs by the number of licences, operating hours, vacancy rate and service areas, and
  steer AVs to areas and hours with low PT frequency.

**For us (my reading).**
- Order of play: no leader. The regulator compares a handful of regimes and subsidy levels by enumeration; the
  operators play a simultaneous game. No front, no tie rule, no ε-best response in our sense.
- Decision 1 (best-response rule): the operator's best response is a local search on noisy simulated profits, stopped
  by a relative tolerance (5 % in the update, a threshold in the IBR). Different starts give "similar" supplies, not
  the same: in practice the best response is known only up to a tolerance, which supports our ε-rule.
- Decision 2 (method): this is the closest work to ours in the cost of an evaluation, one simulated day of an
  agent-based model. Its operator needed 365 simulated days for one regime. With one MATSim run per evaluation,
  365 runs for one policy exceed our budget of 300 runs and use 61 % of 600 runs (my arithmetic). Our search must
  share information across policies, as the shared profit model of decision 2 does.
- Knobs: N (here per hour) is the operator's lever, as in our x_O. The advice to limit licences and service areas
  supports Z and a cap on N as municipal levers. The subsidies go to the PT operator, not to the robotaxi operator (our
  ψ) or to people (our d).
- Metrics: PCE and vehicle-km for the authority, and the income and distance of the people who switch, are close to
  the study's congestion and equity metrics.
- It does not solve the study's problem: no regulator optimisation, no several objectives, no treatment of the noise,
  fixed fares, no tax.

### Works 5–7: not read (no open HTML full text)

Nothing below is a finding. The reasons for reading come from the record that listed each lead, or from a citing
work read above.

**Work 5.** Zhu, Z., Xu, A., He, Q.-C. and Yang, H. (2021). *Competition between the transportation network company
and the government with subsidies to public transit riders*. Transportation Research Part E 152, 102426,
doi:10.1016/j.tre.2021.102426.
- Evidence basis: not read. No open version found (22 Dec 2026): Semantic Scholar marks it closed; two web searches
  found no repository copy. ScienceDirect answers HTTP 403 to automated requests.
- Why it was listed: a bilevel government–operator model with subsidies for first- and last-mile rides
  (`read_A2_regulation_theses.md`, *Leads not read*). Work 2 (§2.2, its ref. [25]) describes it as a bilevel game
  between the TNC and the government, in which a well-designed subsidy can benefit both. Not checked.

**Work 6.** Ke, J., Li, X., Yang, H. and Yin, Y. (2021). *Pareto-efficient solutions and regulations of congested
ride-sourcing markets with heterogeneous demand and supply*. Transportation Research Part E 154, 102483,
doi:10.1016/j.tre.2021.102483.
- Evidence basis: not read. An accepted manuscript appears in the HKU repository as a .docx file
  (`https://hub.hku.hk/bitstream/10722/308882/1/content.docx`, from a web search result); the repository answers HTTP 403
  to automated requests, so neither its page nor the file was opened. ScienceDirect answers HTTP 403.
- Why it was listed: analytical equilibria, a "second-best" regulation with a floor on the operator's profit, and
  Pareto-efficient regulation (`read_A2_regulation_theses.md`, *Leads not read*). It is the only lead of this record
  said to have a profit floor.

**Work 7.** Ke, J., Zhu, Z., Yang, H. and He, Q. (2021). *Equilibrium analyses and operational designs of a coupled
market with substitutive and complementary ride-sourcing services to public transits*. Transportation Research Part E
148, 102236, doi:10.1016/j.tre.2021.102236.
- Evidence basis: not read. Open access as an accepted manuscript (CC BY-NC-ND 4.0) in the PolyU repository
  (`https://ira.lib.polyu.edu.hk/handle/10397/94210`), but only as a PDF.
- Why it was listed: analytical equilibria of ride-sourcing and PT (`read_A2_regulation_theses.md`, *Leads not read*).
  Work 2 (§2.2, its ref. [23]) describes it as a user-equilibrium model of complement and substitution between
  ride-sourcing and PT. The repository abstract (metadata only) names fleet size and fares as the TNC's decisions,
  and a strategy that improves both the TNC's profit and social welfare.
- Read in full in the PDF round (22 Dec 2026): see its entry in section *Entries from the downloaded PDFs (22 Dec
  2026)*.

## Entries from the downloaded PDFs (22 Dec 2026)

Read from the PDFs that the user approved and that were downloaded on 22 Dec 2026, one folder per work in
`data/literature/` (git-ignored). Text extracted with `pdftotext -layout`; pages with garbled tables or equations
rendered and read as images. Locations give the page numbers of the PDF file. Order: closest to the study's problem
first.

### Work 9. Anzenhofer et al. 2025: a regulator's minimum rates as constraints on an operator's exact routing problem

From record A4's list (its work 8, *Needs a download*); added to this record because it is about a regulator's levers.

**Bibliographic data.** Anzenhofer, F., Schmidbaur, S., Klein, R. and Steinhardt, C. (2025). *The potential of
governmental regulation on shared mobility-on-demand systems*. Transportation Research Part A 192, 104360,
doi:10.1016/j.tra.2024.104360. Available online 18 Dec 2024; open access, CC BY 4.0 (p. 2). Affiliations: University
of Augsburg; University of the Bundeswehr Munich (p. 2).

**Evidence basis.** Read in full: the version of record, as a PDF from the Augsburg repository OPUS
(`https://opus.bibliothek.uni-augsburg.de/opus4/files/117843/1-s2.0-S0965856424004087-main.pdf`; local copy
`data/literature/anzenhofer2025/`), 22 Dec 2026. 31 PDF pages: p. 1 is the repository's cover sheet, so PDF page =
journal page + 1. Pages below are PDF pages. Read: abstract, §1–§6, Appendices A–J, references. Table 2 (p. 9) and
Fig. 10 (p. 19) rendered and read as images; the other figures are images, so only their captions and the values
quoted in the text were seen.

**Problem.**
- Players. A public authority sets a regulatory instrument. A shared mobility-on-demand (SMOD) provider then plans its
  operations under it. The authors call this "an external third-party intervention" in the provider's planning
  (p. 3). The paper never uses the words leader, follower, Stackelberg, bilevel or game (my check of the whole text).
- Provider's problem: a selective dial-a-ride problem (SDARP) with the instruments as constraints, called SDARP-REG,
  a mixed-integer linear program (MILP) (pp. 5–7, Eqs. 1–12). Decisions: accept or reject each request, the routes
  and the service times. Objective: the number of served passengers (Eq. 1, p. 7). No profit, no fare and no cost
  appear; the fleet size K is a fixed parameter (pp. 6–7).
- Regulator's levers, one at a time (p. 9): a minimum pooling rate (MPR) p, the ratio of passenger-km to vehicle-km,
  as defined in the German Passenger Transport Act of 2021 (p. 6; Eq. 8); a minimum spatial acceptance rate (MSAR)
  β, a minimum share of served passengers in every spatial subset of requests (Eq. 9). Two design choices beside the
  level: the monitoring horizon (the rate must hold each day, or on average over 5 or 10 days: the multi-period
  model, Eqs. 13–24, pp. 8–9) and the spatial partition for the MSAR (pp. 6, 10, 14; Appendices D–E).
- Regulator's metrics (Table 2, p. 9): global acceptance rate (GAR, served passengers over all passengers, "the
  primary maximization objective" of the provider, p. 10); distance savings per passenger (DSP, booked direct
  passenger-km minus vehicle-km, per served passenger; ecological impact); standard deviation of the acceptance rates
  of the spatial subsets (SDSA; social equity). Three metrics, kept apart.
- Floor on the provider: no profit floor. The level is capped by feasibility: the maximum applicable regulation
  level (MARL) is the highest level at which every instance still has a feasible plan (p. 9).
- Travellers: no reaction. Demand is a fixed list of requests known in advance (static and deterministic, p. 4). A
  rejected request leaves; mode choice is not modelled, although the authors note that rejected customers may drive
  (p. 18).

**Method.**
- Each instance and level: the MILP solved to optimality with Gurobi (version 11.0.0, references, p. 30) in Python,
  on a 6-core i7-8700 with 32 GB (p. 9). Formulation after Gaul et al. 2025, with their preprocessing (pp. 3, 9).
- Regulator: no optimisation. A sweep from the unregulated case (p = 0, β = 0) in steps of 0.05, each instrument
  separately (pp. 9, 11, 14). Feasibility analysis: the share of feasible instances per level, which gives the MARL.
  Impact analysis: the mean of each metric over the instances, as a deviation from the unregulated case (p. 11).
- The provider's answer is exact and deterministic. Ties: the objective counts passengers only, so vehicle-km, DSP
  and SDSA are not fixed among the optimal plans. The paper does not say which optimal plan is used (my check of the
  whole text; no secondary objective or tie rule appears).

**Budget and cost.**
- Artificial data: the a-instances of Ropke et al. 2007, with fleet sizes chosen for three supply–demand settings:
  low (GAR 0.50–0.70), balanced (0.70–0.95), high (≥ 0.95) (Table 3, pp. 10–11). Time limit one hour per solve;
  "almost all instances" solve in under 10 minutes, with under 1 % outliers (p. 11).
- Real-world data: the operator FLEXIBUS in Krumbach, Bavaria; the first 100 working days from February 2022; on
  average 81.53 requests a day; 2 vehicles of 8 seats; 563 virtual stops (pp. 13–14). Every instance solves in under
  10 minutes; the 5-day and 10-day models raise the average run time by at most 2.66 % (p. 14).
- The total number of MILP solves is not reported (my check).

**Several objectives.**
- MPR: GAR and DSP conflict. At p = 0.95 (artificial data), GAR falls by 36.64 % to 46.32 % and DSP rises by 26.30 %
  to 35.41 %, by setting; SDSA worsens by up to 187 % (p. 12). Real-world, at p = 1.10: GAR −29.57 % to −33.82 %,
  DSP +80.26 % to +84.39 %, SDSA +113.93 % to +123.71 % (p. 15).
- MSAR: hardly any conflict. GAR and DSP change by at most a few per cent, SDSA improves (pp. 13, 16–17).
- Fig. 10 (p. 19): every regulation level of the MPR and of a booked MPR (bMPR, below) is a point in the plane
  (DSP, GAR); the Pareto-efficient levels are marked. The authors then illustrate a choice: the best DSP within a GAR
  loss of 10 % or 20 % (yellow stars: p_b = 0.70 to 0.80, p. 20). "There is no universal 'sweet spot'" (p. 20).
  SDSA is left out of the front; the authors recommend "a goal-weighting approach" for it (p. 20).

**Results that bear on the knobs.**
- Gaming of a metric-based rule: to meet the MPR, the provider can add "unnecessary detours" with passengers on
  board, which inflate passenger-km (p. 18; Appendix G, Table G1, p. 28). The bMPR counts the booked direct distance
  instead (Eq. 25, p. 19) and dominates the MPR in Fig. 10 at higher levels (p. 20).
- Averaging over days: enforcement on the average of 5 or 10 days raises the MARL of the MPR by 18.18 % and 27.27 %
  (p. 19) and of the MSAR by 18.18 % (p. 20), because bad days are offset by good ones (pp. 8, 15).
- Fleet size: the MARL of the MPR hardly depends on the fleet; the MARL of the MSAR grows with it, from β = 0.30 to
  0.85 (pp. 13, 17). A provider can meet an MSAR by a larger fleet, at a cost (p. 21).
- Spatial partition: the effect and the MARL of the MSAR depend strongly on how the area is split (pp. 18, 20;
  Appendices D–E). Peripheral trips are the binding subset in Krumbach (p. 15).
- Money: an MSAR may require subsidies "for serving specific customers" or for a larger fleet (p. 19). Penalties
  or monetary incentives instead of hard minimum rates are named as future research (p. 22); the paper has no result
  on them.

**Guarantees and limits, as the source states them.**
- Static and deterministic: the results are "upper bounds" for the stochastic, dynamic problem of a real provider
  (p. 21).
- Only accept-or-reject demand management (p. 21). Artificial instances lack realism (p. 21). Data confidential
  (p. 30).
- My checks: p. 19 says GAR and DSP both "tend to deteriorate" as the level rises, but Fig. 10 and §4.3.2 (p. 15)
  show DSP improving; §6.2 (p. 21) gives "up to +27.27 %" higher MARL for the MSAR, but §4.3.3 (p. 15) and §5.3.2
  (p. 20) give 18.18 % (0.55 to 0.65).
- It cites Dandl et al. 2021 only as an example of agent-based simulation, outside the scope of its review (p. 4).

**For us (my reading).**
- Order of play: regulator first, operator second, with an exact answer. But the regulator does not optimise: a
  one-dimensional sweep per instrument, the instruments never combined. The operator maximises served passengers,
  not profit; there is no fare and no mode choice.
- Target P_ε: Fig. 10 is a front of regulation levels over two of the regulator's metrics, with the operator's answer
  inside each point. The final pick adds a cap on the loss of the operator's own objective (≤ 10 % or ≤ 20 % GAR
  loss). This is close to our use of G: a floor on the operator's outcome, here on its served passengers, not on its
  profit.
- Decision 1 (best-response rule): ties among the operator's optimal plans are left to the solver, and two of the
  three metrics depend on that choice. This shows that the tie rule matters even with an exact follower, and that a
  published study can leave it implicit. It supports an explicit rule, as our pessimistic one.
- Decision 2 (method): a grid with step 0.05 on one lever, each point a MILP solve of up to 10 minutes. For our 8
  knobs, a grid of only 3 levels per knob has 3^8 = 6,561 points, against a budget of 300 to 600 runs (my
  arithmetic).
- Constraints G and noise: the MARL is a feasibility limit set by the operator's ability to comply. Enforcement on
  an average over days, rather than per day, raises that limit. For noisy runs, this supports stating each part of G
  on a mean over runs, not on every run.
- Knobs: the MSAR is a minimum service level per zone, like work 2 (Eq. 46). It would be a new lever beside Z, and its
  effect depends on N and on the zoning. The gaming result warns that any rule written on a ratio metric invites a
  best response that games it.
- It does not solve the study's problem: no optimisation of the regulator, no simulator, no noise, no money flows.

### Work 10. Paithankar et al. 2026: two robotaxi operators with fixed or rule-based fares in POLARIS, no regulator

From record A4's list (its work 7, *Needs a download*); added to this record because it is about operators' fares
in competition.

**Bibliographic data.** Paithankar, P., Jayashankar, N., Gurumurthy, K.M. and Kockelman, K.M. *Agent-based analysis
of competitive SAV operations: variable pricing and multi-service strategies*. Paper "accepted for presentation at
TRB 2026" (Transportation Research Board) and submitted to a special issue of Transportation Research Part A (TR-A)
(p. 1). 24 pages, no DOI. Affiliations: The University of Texas at Austin; Argonne National Laboratory (p. 1). The
journal article (TR-A 214, 105232, doi:10.1016/j.tra.2026.105232; record A4, work 7) has the same structure of title,
with "robotaxi" for "SAV". It was not seen, so whether it differs from this paper is not known.

**Evidence basis.** Read in full: the conference paper as a PDF from the corresponding author's page
(`https://www.caee.utexas.edu/prof/kockelman/public_html/TRB26MultiOperatorSAV.pdf`; local copy
`data/literature/paithankar2026/`), 22 Dec 2026: abstract, all sections, Tables 1–5, references. PDF pages equal the
printed pages. Figures 1–7 are images: only Fig. 7 (p. 14) was rendered; no fact below rests on a figure.

**Problem.**
- Players: two shared autonomous vehicle (SAV) operators in "Bloomington city" (the state is not named), each with
  four ride options: economy or premium, 4 or 6 seats (pp. 1, 4). No regulator and no public transport (PT) operator
  among the players (my check of the whole text).
- Operators' levers: the fare rule, the fleet size and its split over the four options (pp. 14–17, Tables 3–4).
  - Fixed fares: a base fare plus a rate per mile and per minute, per option; Operator 2 is cheaper (p. 14).
  - Variable fares: ordinary least squares (OLS) regressions of fares on New York City ride-hailing data of September
    2024, one column for Uber and one for Lyft (p. 7; Table 2, pp. 9–10). Terms: distance, time, option, weekend, hour
    of day and, in the Uber column only, a demand-ratio surcharge (Table 2). The paper does not say which operator uses
    which column (my check).
- Costs per vehicle: a 4-seater $40 a day plus $1.00 per mile; a 6-seater $60 plus $1.50; premium vehicles twice
  these; cleaning $1.50 per trip (p. 10).
- Objective: profit is reported per vehicle and day (Tables 3–5), but no operator optimises it. Fares follow the
  fitted rule, and fleets are inputs. Operator 2 has 210 vehicles with fixed fares and 140 with variable fares
  (Tables 3–4); the paper does not say how the fleets were chosen (my check), only that a fleet "is based on
  anticipated demand" (p. 19).
- Travellers: POLARIS, an agent-based, mesoscopic simulator of the whole population, with dynamic traffic assignment
  and nested-logit mode choice over nine modes (pp. 3–4). A multinomial logit chooses SAV against the other modes from
  skims of travel time, wait time and fare; then riders choose an operator and an option from predicted fares and
  trip durations (p. 4; Fig. 1, p. 5). Each request goes to a nearby idle or repositioning vehicle that meets the
  capacity and ride-sharing rules (p. 5; Fig. 2, p. 6).
- Noise: not discussed. No seeds, repeated runs or run times are reported (my check).

**Method.** Two scenarios are compared: fixed fares and variable fares (Tables 3–5). There is no search, no
equilibrium and no iteration between the operators (my check). The authors state that each operator sets fares
"without anticipating or strategically responding to competitors' fares" (p. 20).

**Budget and results.**
- Budget: two scenarios; the number of runs is not stated (my check).
- Fixed fares: Operator 1 earns a margin of 51 %, Operator 2 of 2 % (Table 5, p. 18). Operator 1's 6-seaters get no
  demand, because Operator 2's 6-seater fares are lower (p. 15). Operator 2's premium vehicles lose $66 and $278 a day
  each (p. 15).
- Variable fares: total profit rises by 174 %, profit per vehicle from $107 to $348 a day, with 385 vehicles instead
  of 455 (pp. 1, 20). Total demand falls by 14 %, vehicle-miles by 17 %, empty vehicle-miles by 21 % (p. 20). The
  morning wait of Operator 2's 4-seat economy riders rises to nearly 17 minutes at 8 AM, against 4.8 minutes with
  fixed fares (p. 11).
- Policy claim: "simplistic fare caps or surge multipliers risk starving SAV fleets of revenue" (p. 20). No fare cap
  was simulated (my check): this is the authors' opinion, not a result.

**Guarantees and limits, as the source states them.**
- No downtime for charging, cleaning or maintenance, so efficiency is overestimated (p. 20). Both operators present
  from the start, with all four options (p. 20). No fare war is simulated, so profits may be "optimistic" (p. 20).
  Fleets are constant over the day (p. 20).
- My checks (arithmetic from Tables 3–5):
  - Operator 1's 4-seat economy vehicles under fixed fares: profit $59 a day (Tables 3, 5), but revenue $593 minus
    cost $351 is $242. The totals of Table 5 (51 %, $189 per vehicle and day) match $242. So the "sixfold increase" of
    that profit under variable fares (p. 19) is in fact about +60 % ($242 to $386).
  - The four "margins" of Table 5 equal total profit over total cost, not over revenue.
  - p. 13 says variable fares "consistently generate 2–4 times higher total demand"; Tables 3–4 give 14 % fewer
    requests (25,528 to 21,921), as p. 20 says.
  - pp. 3 and 18 say the fares respond to competitors' fares; Table 2 has no such term, and p. 20 says they do not.
  - The fleet splits on p. 15 (165, 41, 88, 59 and 38 vehicles) differ from those on p. 14 and in Table 3 (179, 59,
    94, 45 and 45).

**For us (my reading).**
- Order of play: no leader. Two operators act side by side, and nothing is optimised. Nothing on the municipality's
  levers or on a regulator's objectives.
- Decisions 1 and 2: no best response is computed, so the work gives no evidence on the best-response rule or on the
  method. Decision 4: no budget is reported.
- Knob f: in the study, f holds the parameters of one fare form per experiment, built only on trip attributes that
  the mode choice knows (`scoping.tex`, *Knobs*). This work's forms add rates per minute, per option and, if
  variable, per hour and demand level. Demand reacts strongly to relative fares: at its fixed fares, Operator 1's
  6-seaters get no rides at all (p. 15).
- Knob "vehicle type": the result on 6-seaters shows that the type pays only together with a fare that riders accept.
- Knob N: Operator 2's fleet changes together with the fare rule (210 to 140), so the effect of the fares is mixed
  with that of the fleet.
- Costs C in Π: a cost per vehicle and day, per mile and per trip (p. 10). This is the example form of C in
  `scoping.tex` (*Money flows*: a cost per vehicle, per vehicle-km and per ride), with one set of values in US
  dollars. It includes the cost per vehicle that `search_method_options.md` asks for (record A, entry 5).
- Metrics: the share of empty vehicle-miles (26 % to 47 % by option), occupancy per revenue-mile, idle hours and
  median waits by hour (Tables 3–4). Waiting time is already a metric of the study (`scoping.tex`, *Welfare of
  people*); the other three are not in `scoping.tex` (my check by search) and would be new diagnostics.
- Weight as evidence: low, because of the slips found in the tables.
- It does not solve the study's problem.

### Work 7. Ke, Zhu, Yang, He 2021: a ride-sourcing company beside PT; profit, welfare, and welfare under a profit floor

Work 7 of this record's list; the first round could not read it (section *Works 5–7*).

**Bibliographic data.** Ke, J., Zhu, Z., Yang, H. and He, Q. (2021). *Equilibrium analyses and operational designs of
a coupled market with substitutive and complementary ride-sourcing services to public transits*. Transportation
Research Part E 148, 102236, doi:10.1016/j.tre.2021.102236. Accepted manuscript ("Pre-Published Version"), licence
CC BY-NC-ND 4.0 (p. 1). 27 pages. The manuscript gives no affiliations; the funding is from Hong Kong and Chinese
research councils and a joint laboratory of HKUST and Didi Chuxing (p. 22).

**Evidence basis.** Read in full: the accepted manuscript as a PDF from the PolyU repository
(`https://ira.lib.polyu.edu.hk/bitstream/10397/94210/2/Ke_Equilibrium_Analyses_Operational.pdf`; local copy
`data/literature/ke2021/`), 22 Dec 2026: abstract, §1–§6, Appendix A, references. PDF pages equal the printed pages.
The default `pdftotext` garbled this file; the text was extracted with the poppler build of MiKTeX, in which some
mathematical symbols remain garbled. Fig. 4 (p. 20) was rendered and read; Figs. 1–3 only through the text. The
version of record was not compared.

**Problem.**
- Players: one transportation network company (TNC) and passengers. The government is not a player: the scenarios
  only change who chooses the TNC's levers and with which objective (pp. 9–10).
- Passengers choose among three modes: PT with a ride-sourcing trip to or from the hub (bundled mode b), PT with a
  walk or bike to the hub (mode p), and a direct ride-sourcing trip (mode r) (p. 6). Logit demand on generalised costs
  with one value of time (Eqs. 4–9, pp. 8–9; Eqs. 27–29, pp. 13–14).
- Market equilibrium: stationary and aggregate, without a road network and without congestion (pp. 6–7). The waiting
  time falls with the number of idle vehicles (Eqs. 1–2, p. 7; A/N_v^0.5 in the case study, Eq. 31, p. 14); a fleet
  balance links idle vehicles, demand and trip times (Eq. 3, p. 8). The equilibrium solves a system of nonlinear
  equations (p. 9). Existence and uniqueness of the equilibrium are not discussed (my check of the whole text).
- TNC's levers: the fare rate of the feeder service τ_b, the fare rate of the direct service τ_r, and the fleet size
  N (pp. 7, 9). The TNC controls N through drivers' wages (Appendix A, p. 23). PT fare, speeds and distances are
  exogenous (p. 7).
- Three objectives, one at a time (pp. 9–10):
  - monopoly optimum (MO): the TNC's profit, fares minus a cost per vehicle-hour (Eq. 10, p. 10);
  - social optimum (SO): social welfare, consumer surplus plus profit (Eq. 16, p. 11);
  - second best (SB): social welfare subject to a floor on the TNC's profit, Π ≥ Π* (Eqs. 21–22, p. 12).
- No noise: an analytic, deterministic model.

**Method.**
- Analysis: first-order conditions. At MO, each fare is the marginal cost of a trip plus a mark-up that depends on the
  direct and the cross elasticities, a Lerner formula (Eqs. 11–13, pp. 10–11). At SO, each fare equals the marginal
  cost (Eqs. 17–18, p. 12). At SB, the fares are a weighted combination of the two (Eqs. 24–26, p. 13).
- SO needs a subsidy: the TNC's profit at SO is minus the cost of its idle vehicles, so always negative (Eq. 20,
  p. 12). The SO "is unattainable unless the government subsidizes the TNC" (p. 12).
- Numerics: for each pair (τ_r, N), τ_b is varied "within a large range"; the best pair is read from the
  two-dimensional plot (p. 19). The grid, the equilibrium solver and the number of evaluations are not reported (my
  check). SB: the curve of welfare against Π* (Fig. 4(d), p. 20); the method for P3 beyond its Lagrangian (Eq. 23) is
  not stated (my check).

**Budget and cost.** Not reported; each evaluation is the solution of a small system of equations (my reading).
Parameters in Hong Kong dollars (HKD): 3,000 passengers per hour, value of time 80 HKD/h, vehicle cost 50 HKD/h, PT
fare 1.0 HKD/km, PT leg and direct trip 10 km each, first-mile or last-mile distance 1.0, 1.5 or 2.0 km (p. 14).

**Several objectives.**
- Profit against welfare. MO fares are higher and MO fleets smaller than at SO: direct fare 3.2 to 3.8 against 1.6
  HKD/km; fleet 496 to 768 against 942 to 1,142 vehicles (pp. 19–20).
- Fig. 4(d) (p. 20) plots the SB frontier from SO to MO for each first-mile distance. End points (profit, welfare, in
  thousand HKD/h): SO at (−15.1, 77.9), (−16.5, 73.6), (−16.4, 71.0); MO at (5.1, 67.6), (13.2, 60.8), (23.7, 55.7).
  The curves stay almost flat over most of the range from SO, then fall, most steeply near MO.
- At a first-mile distance of 2.0 km, a floor of about 20.0 against the MO profit of 23.7 keeps welfare at about 65.0,
  against 55.7 at MO and 71.0 at SO (p. 21).
- "A regulation/policy is said to be Pareto-efficient, if it can induce the TNC" to choose an SB point (p. 13). No
  regulatory instrument is modelled (my check).

**Results that bear on the knobs.**
- Fleet size decides whether ride-sourcing complements or replaces PT; the fares decide the split between feeder and
  direct trips (abstract, p. 1; pp. 18–19).
- In a middle range of the direct fare, which the authors call the idle vehicle shifting interval, demand reacts
  strongly to the direct fare and hardly to the fleet size (p. 15). With a low direct fare, PT demand falls sharply as
  N rises from about 1,100 to 1,200 (p. 16).
- A longer first-mile distance raises the MO profit: 5.1, 13.2 and 23.7 thousand HKD/h at 1.0, 1.5 and 2.0 km
  (p. 19).

**Guarantees and limits, as the source states them.**
- One value of time, no congestion, no ride-splitting, no game with PT operators, no calibration with data: all
  listed as future work (p. 22).
- My checks: the abstract says the TNC can choose a strategy "that makes both the two objectives better off" (p. 1).
  Fig. 4(d) shows a trade-off: against MO, the SB point at a floor of 20.0 has less profit (−16 %) and more welfare
  (+17 %) (my arithmetic, from p. 21). The caption of Fig. 3 (p. 18) names the direct mode's demand q_b instead of
  q_r.

**For us (my reading).**
- Order of play: one level. The TNC's levers are chosen once for profit, once for welfare, and once for welfare under
  a profit floor. There is no regulator with its own levers, so no bilevel problem.
- Profit floor: this is the first work in this record with one, Π ≥ Π* (Eq. 22). It works as the constraint method
  of multi-objective optimisation: varying Π* traces a two-objective front between welfare and profit. In our terms,
  it is a part of G on the operator's outcome.
- Size of the floor: the shape of Fig. 4(d) says that a floor well below the MO profit costs little welfare. Near the
  MO profit, the cost grows fast. A profit floor in G is worth testing at more than one level.
- Knob ψ: at SO the operator loses the cost of its idle vehicles (Eq. 20). In that model, a municipality that wants
  welfare-optimal fares and fleets must pay a subsidy of that order. This supports ψ as a lever, and B as a metric.
- Knobs f and N: the operator's profit optimum has higher fares and a smaller fleet than the welfare optimum
  (pp. 19–20). This is the conflict the municipality's levers must correct. The optimal rates per km differ strongly
  between feeder and direct trips (20.6 against 3.2 HKD/km at MO, first-mile distance 1.0 km, p. 19). The example
  fare form of `scoping.tex` (*Money flows*), a base fare plus a price per km, reproduces both MO fares of that case:
  19.3 HKD plus 1.27 HKD/km (my arithmetic).
- Service type: the complement to PT comes from feeder trips. In the study, the service type (door-to-door or
  door-to-station) is a setting that each experiment fixes (`scoping.tex`, *Knobs*). An experiment with door-to-door
  service only cannot show this complement.
- Decision 1 (best-response rule): the strong reactions to the direct fare and the sharp fall of PT demand with N
  (pp. 15–16) mean that small changes of the operator's levers can move the outcome a lot. Near such regions, the
  ε-best responses can differ widely for the municipality. This supports judging a policy over the whole set of
  ε-best responses, as the pessimistic rule does, rather than by a single answer.
- Decision 2 (method): the response surfaces in Fig. 4(a)–(c) have narrow bands of tightly packed contours. A
  stationary Gaussian process may smooth them out; the noise pilot and the first runs should look for such bands.
- It does not solve the study's problem: one level, analytic, deterministic, and no levers for the municipality.

## Checks by the main session (22 Dec 2026)

- Work 1, in the source (arXiv HTML v1): a two-stage game, the municipality first and the providers simultaneously
  second, solved by backward induction (§ on the game, Fig. 4); the municipality's payoff is one weighted combination
  of cost, CO2 and revenue with weights ρ ≥ 0. Both hold. The count of 324 joint actions is this agent's arithmetic;
  it is not written in the text.

## Answer for the main agent

Basis: works 1–4 and 8 read in full (first round); works 7, 9 and 10 read in full from PDFs (PDF round, 22 Dec
2026); works 5 and 6 not read (*Needs a download*).

- **No work solves the study's problem.** None has a leader with several objectives optimised over its levers, an
  operator whose best response needs an expensive noisy simulator, and constraints (works 1–4, 8). (PDF round) Nor do
  works 7, 9 and 10: work 7 has one level; work 9 sweeps one regulatory lever over an exact, deterministic operator;
  work 10 has no regulator and optimises nothing.
- **Only work 1 solves a game in our order of play** (municipality, then operators, then people). It enumerates 324
  joint actions of a convex model that takes 1 s each (§III-C, §III). Works 2 and 8 make the operators play a
  simultaneous game, with the regulator outside it (sweeps, or a few regimes). In work 4 the authority and the
  provider act at the same time, as two learning agents (§3).
- **Decision 1, the ε-rule, is supported.** Every work that computes an operator's best response knows it only up to
  a tolerance: ε of about 1.8–2 % of profit, certified by a bound (work 2, Proposition 2, §5.2); a relative profit
  tolerance, with "similar" supplies from different starts (work 8, Algorithm 4, Appendix B); co-training that does
  not fully converge (work 4, Appendix E).
- **Decision 1, the tie rule: no evidence either way.** No work states which equilibrium the regulator expects. Work
  1 shows non-unique equilibria even with strictly increasing costs (Example 2), picks one by regularisation (§III),
  and plots all operator equilibria (Fig. 5). The pessimistic rule stays our own choice. (PDF round) Work 9 shows why
  the rule must be explicit: its operator maximises served passengers only, so vehicle-km and two of the three
  regulator's metrics depend on which optimal plan the solver returns, and the paper does not say which (Eq. 1, p. 7;
  my check). In work 7, small changes of the operator's levers move demand sharply (pp. 15–16); there, ε-best
  responses can differ widely for the municipality (my reading).
- **The target P_ε is supported.** Municipal metrics conflict in three works: cost, CO2 and revenue (work 1, Fig. 5);
  spatial against social inequity (work 2, Fig. 6(b)); total cost, emissions and Gini index (work 4, Table 4). Work 4
  avoids a weighted sum on purpose (§3.2). (PDF round) Work 9 marks the efficient regulation levels in the plane of
  two regulator's metrics, then picks one within a cap on the loss of the operator's own objective (Fig. 10,
  pp. 19–20). Work 7 traces welfare against a floor on the operator's profit (Fig. 4(d), p. 20).
- **Decision 2 is supported by the costs reported.** Reinforcement learning used about 1,500 episodes per agent (work
  4, Appendix E): 94 to 125 days of MATSim runs, one at a time. A local search used 365 simulated days per regime
  (work 8, Table 3). A grid of 324 evaluations covered only 9 policies and one price per operator (work 1). None
  scales to our knobs within 300 to 600 runs; a search that shares one profit model across policies is needed (my
  reading).
- **Decisions 3 and 4: nothing new.** No work uses Bayesian optimisation. (PDF round) Works 7, 9 and 10 neither.
- **Knob γ: two more forms of the tax.** A tax per ride (work 2, Eq. 49) and a share of the operator's revenue (work
  3, §III). Work 2 funds a PT subsidy with the tax under revenue neutrality (Eq. 48): in our terms B = 0.
- **Knobs γ and d: responses are not monotone.** PT ridership and both inequity parts first improve, then worsen,
  as the tax-funded subsidy grows (work 2, Figs. 8(f), 9(b)). The domains must include interior values.
- **Knob d: an incentive that also covers the on-demand mode can pull people from PT**, with no gain in emissions
  (work 4, Tables 1–2). The domain of d should allow PT-only incentives.
- **Start points matter.** The placement of vehicles shifts costs between groups (work 1, §III-B), concentrates
  service in the core (work 2, Fig. 2(d)), and changes the operator's profit more than the fleet size does (work 4,
  Appendix G.1). Metrics by group and zone catch this.
- **Z and N: support for limits.** Work 8 advises limits on licences, operating hours and service areas (§5.2). Work 2
  adds a minimum service level per zone (Eq. 46), a regulatory constraint that our knobs lack; it could become part
  of G or of X_O(x_M) if the team wants it. (PDF round) Work 9 studies such a rule, a minimum acceptance rate per
  zone: it costs the operator almost no served passengers, and its highest feasible level grows with the fleet and
  depends on the zoning (pp. 13, 17, 20).
- **Profit floor: none in works 1–4 and 8; work 7 has one (PDF round).** Work 6, not read, is said to have one (record
  A2): it is the first download to ask for. (PDF round) Work 7 maximises welfare subject to Π ≥ Π* (Eq. 22, p. 12).
  Its frontier stays almost flat over most of the range from the social optimum and falls steeply near the monopoly
  profit (Fig. 4(d), p. 20). Work 9 picks a regulation level within a cap on the loss of the operator's own objective,
  10 % or 20 % (p. 20).
- **(PDF round) Knob ψ: a welfare-optimal operator needs a subsidy.** In work 7, at the social optimum the operator's
  profit is minus the cost of its idle vehicles (Eq. 20, p. 12); its profit optimum has higher fares and a smaller
  fleet than the welfare optimum (pp. 19–20). Work 9 says a minimum service level per zone may need subsidies (p. 19).
  This supports ψ as a lever and B as a metric. Work 7's complement to PT comes from feeder trips; in the study, these
  need the service type door-to-station, a setting that each experiment fixes (`scoping.tex`, *Knobs*; my reading).
- **(PDF round) Constraints and metrics.** A rule written on a ratio metric invites gaming: in work 9 the operator adds
  detours to inflate passenger-km (p. 18; Appendix G). A rule enforced on the mean over 5 or 10 days allows levels
  18 % to 27 % higher than a daily rule (p. 19). For noisy runs, this supports stating each part of G on a mean over
  runs (my reading). Work 10 gives a cost model per vehicle-day, per mile and per trip (p. 10); slips in its tables
  give its results little weight.

## Leads not read

Only leads that bear on a decision. Nothing below is a finding.

- **Zardini, Lanzetti, Guerrini, Frazzoli, Dörfler 2021**, *Game theory to study interactions between mobility
  stakeholders*, ITSC 2021, pp. 2054–2061, doi:10.1109/ITSC48978.2021.9564501; open preprint arXiv:2104.10394v3 (arXiv
  record). Seen in work 1 (§III-C, ref. [8]), work 3 (refs. [10], [40]) and work 4 (§2.1). It defines the
  municipality–operators Stackelberg game that work 1 solves by backward induction. It may say which operator
  equilibrium the municipality expects (decision 1) and which levers the municipality has.
- (PDF round) **Dandl, Bogenberger, Hörl 2021**, *Regulatory frameworks for autonomous ridepooling services: a
  tri-level optimization approach*, in *Competition and Cooperation of Autonomous Ridepooling Services*, TUM repository
  (`https://mediatum.ub.tum.de/doc/1736558/1736558.pdf`). Seen in work 10's references (p. 21), which give the same
  document for a chapter on fleet-size limits and PT subsidies (p. 23). The citations look garbled: work 10's text
  (p. 3) describes Dandl et al. 2021 (TR-C; record A, entry 1) and Mo et al. 2021 (work 8 here). Worth a look only if
  the document holds a tri-level study beyond the TR-C article (decision 2). Size and access not checked.

## Needs a download

Checked 22 Dec 2026. ScienceDirect and the HKU repository answered HTTP 403 to automated HEAD requests, so their sizes
are unknown. Order: most useful first.

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| 6. Ke, Li, Yang, Yin 2021, TR-E 154, 102483 | accepted manuscript: `https://hub.hku.hk/bitstream/10722/308882/1/content.docx`; version of record: `https://www.sciencedirect.com/science/article/pii/S1366554521002453` | unknown (HTTP 403) | HKU repository copy, open according to a search result (not checked); version of record under the ETH licence | Said to treat a floor on the operator's profit and Pareto-efficient regulation (record A2): bears on G and on the target. |
| 5. Zhu, Xu, He, Yang 2021, TR-E 152, 102426 | `https://www.sciencedirect.com/science/article/pii/S1366554521001927` | unknown (HTTP 403) | ETH licence; no open copy found | A bilevel government–operator game with subsidies (record A2; work 2, §2.2): closest lead to our leader–follower structure with ψ or d. |
