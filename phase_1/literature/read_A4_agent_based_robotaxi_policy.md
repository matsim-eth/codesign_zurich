# Reading record A4: agent-based studies of automated taxi policy and pricing

Status (22 Dec 2026): done. Read in full: work 5; work 2b (Räth et al. 2023), work 3 (Bösch et al. 2018, submitted
version) and work 4 (Kaddoura et al., working paper of 10 Feb 2020), from PDFs, entries under *Entries from the
downloaded PDFs*. Work 1 is read in full in record E, entry 1 (pointer entry here; not read again). Work 7 is read in
record A5, work 10, read in full (the TRB 2026 paper); work 8 in record A5, work 9, read in full. Not read: work 2
(work 2b holds its two policies; a low-priority download); work 6 (not located). The main session checked
load-bearing claims of work 5 in the source: section *Checks by the main session (22 Dec 2026)*.

- Topic: agent-based simulation studies (MATSim and others) in which an automated taxi operator or a regulator sets
  a fare, a fleet size, a service area, a tax or a subsidy.
- Questions for each work: which simulator and scenario (city, sample size); which levers; whether the operator's
  decisions are optimised or fixed; which metrics; how many runs, how long each run took, and how the work treats
  random seeds. These bear on the study's knobs: the service area Z, the taxes γ, the fare f and the fleet size N.
- Leads come from `phase_1/literature/read_A_regulator_operator_games.md` and `read_A2_regulation_theses.md`
  (sections *Leads not read*).
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.
- Terms. AV: automated vehicle. AMoD: automated mobility on demand. BO: Bayesian optimisation. GP: Gaussian process.
  MATSim: Multi-Agent Transport Simulation. PT: public transport. SAV: shared automated vehicle. TRB: Transportation
  Research Board.

## Works

1. Hörl, Becker, Axhausen 2021, TR-C 123, 102974, doi:10.1016/j.trc.2021.102974. Read in full in record E, entry 1
   (PDF round: pointer entry; not read again here).
2. Räth, Balać, Hörl, Axhausen 2021, working paper, IVT, ETH Zurich, doi:10.3929/ethz-b-000474208. Not read: work 2b
   holds its two policies (PDF round); a low-priority download.
   2b. Räth, Balac, Hörl, Axhausen 2023, Journal of Urban Mobility 3, 100038, doi:10.1016/j.urbmob.2022.100038. Read
   in full (PDF round).
3. Bösch, Ciari, Axhausen 2018, TRR 2672(8), 698–707, doi:10.1177/0361198118791391. Read in full (PDF round):
   submitted version.
4. Kaddoura, Bischoff, Nagel 2020, TR-A 136, 48–63, doi:10.1016/j.tra.2020.03.032. Read in full (PDF round): the
   working paper of 10 Feb 2020 (VSP Working Paper 18-01); the journal version not read.
5. Kaddoura, Kickhöfer, Neumann, Tirachini 2015, Transportation 42(6), 1039–1061, doi:10.1007/s11116-014-9533-6.
   Read in full.
6. Zhou and Chow 2021, TRB paper TRBAM-21-01729. Not read (not located).
7. Paithankar, Jayashankar, Gurumurthy, Kockelman 2026, *Agent-based analysis of competitive robotaxi operations:
   Variable pricing and multi-service strategies*, TR-A 214, 105232, doi:10.1016/j.tra.2026.105232. Read in record
   A5, work 10, read in full: the TRB 2026 paper; the TR-A article not seen.
8. Anzenhofer, Schmidbaur, Klein, Steinhardt 2025, *The potential of governmental regulation on shared
   mobility-on-demand systems*, TR-A 192, 104360, doi:10.1016/j.tra.2024.104360. Read in record A5, work 9, read in
   full.

## Entries

Access found on 22 Dec 2026, before reading:
- Only work 5 has a full text in HTML (Springer, through the Swiss consortium licence).
- Works 1, 2, 3, 4, 7 and 8 have open full texts only as PDFs. For work 4, only earlier versions are open (a
  working paper and a conference paper). For work 7, the open file is a TRB 2026 paper that may be an earlier
  version (not checked).
- Publisher pages tried: ScienceDirect, for work 1, answered HTTP 403 to WebFetch and closed the connection to
  PowerShell; SAGE, for work 3, answered HTTP 403. Works 2b, 4, 7 and 8 are on ScienceDirect too; their pages were
  not tried. Elsevier's text-mining interface answered HTTP 400 without a key (tried for work 1).
- No arXiv preprint was found for works 1, 3, 4, 7 or 8 (arXiv API, queries on the authors' names: Hörl, Ciari,
  Kaddoura, Paithankar, Gurumurthy with Kockelman, Anzenhofer, Steinhardt with Klein).
- No copy of work 6 was located.
- So work 5 comes first, and the others go to *Needs a download*.

### Work 5. Kaddoura, Kickhöfer, Neumann, Tirachini 2015: fare and headway by grid search over MATSim runs, with a seed analysis

**Bibliographic data.** Kaddoura, I., Kickhöfer, B., Neumann, A. and Tirachini, A. (2015). *Agent-based
optimisation of public transport supply and pricing: impacts of activity scheduling decisions and simulation
randomness*. Transportation 42(6), 1039–1061. Published online 19 July 2014; issue November 2015.
doi:10.1007/s11116-014-9533-6. Affiliations: TU Berlin, Transport Systems Planning and Transport Telematics (VSP);
Universidad de Chile (author information). Earlier versions: Kuhmo-Nectar Conference 2012 and Latsis Symposium 2012
(Acknowledgments).

**Evidence basis.** Read in full: version of record, Springer HTML
(`https://link.springer.com/article/10.1007/s11116-014-9533-6`), 22 Dec 2026, through the Swiss consortium licence
(the page says "Access provided by SWI Journal Cons"); not open access. Read: abstract, Introduction,
Methodology, Scenario, Results and discussion, Conclusions, Notes 1–4, Tables 1–5 (from the separate table pages).
Figures 1–12 are images: captions only. Reference list scanned for leads only.

**Problem.**
- Simulator: MATSim, an iterative loop of plan choice, queue-based traffic flow simulation, scoring and
  replanning, run until an "approximate stochastic user equilibrium"; the paper says there is no quantitative
  convergence measure (*MATSim overview*).
- Scenario: a synthetic corridor of 20 km, bus stops every 500 m, 20,000 travellers with random activity
  locations; trips "Home-Work-Home" 35 % and "Home-Other-Home" 65 % (*Setup*). No sample fraction or capacity
  scaling is mentioned (my check of the whole text). Cars meet dynamic congestion; buses
  run on their own lane; bus capacity 60 passengers (*Setup*; *The influence of departure time choice*). Every
  agent has a car (*Users*). Behavioural parameters from an Australian study (Tables 2–3); costs from Australian
  data (Table 4); all money in Australian dollars (note under Table 2).
- Two demand models: NDTA (no departure time adaptation: mode choice only) and TDTA (total departure time
  adaptation: mode and departure time choice) (*Setup*).
- Levers: a flat bus fare per boarding and the headway, set by the number of buses (*Users*; *Simulation
  procedure*). Fares from $0 to $5.00 in steps of $0.25; headways from 51 min 30 s to 1 min 27 s (*The influence of
  departure time choice*, first paragraph).
- Objectives, one at a time: operator profit Π = T_pt·f − C (Eq. 5), with cost C = (vkm·c_vkm + vh·c_vh)·O +
  vNr·c_vday, which includes a daily capital cost per vehicle (Eq. 4; Table 4); social welfare W = Π + the sum of
  the agents' logsums divided by |β_c| (Eq. 6). One constrained variant: maximum W subject to Π ≥ 0, that is, no
  subsidy (Table 5; text before Table 5).
- Levels: none. The same grid of (fare, headway) is evaluated once, and each objective is maximised over it. No
  regulator acts on the operator (my reading).

**Method (*Simulation procedure*).**
- Full grid search: an outer loop over fares and an inner loop over headways. Every grid point starts from the same
  initial plans.
- One run: 300 MATSim iterations, at most 6 plans per agent, each replanning module (mode, time) applied with
  probability 10 %; new plans are switched off after iteration 250; the last iteration gives welfare and profit.
- Seeds: the whole grid is repeated for 10 random seeds, and results are averages over them (*The influence of
  departure time choice*, first paragraph). A second experiment uses 50 seeds for the TDTA model (*Simulation
  randomness*; Figs. 11–12).

**Budget and cost.**
- The paper states neither the number of runs nor the time of one run (my check of the whole text).
- Lower bound: 21 fares × 10 seeds = 210 runs per headway value and per demand model (my arithmetic). The number of
  headway values is not given in the text; the figures that show the grid are images.
- The headways quoted equal the cycle time of 1 h 43 min divided by the number of buses: 25 buses give 4 min 07 s
  and 28 buses give 3 min 40 s, as the text states (*Setup*; *Simulation randomness*; my arithmetic). The grid spans
  about 2 to 71 buses (my arithmetic).

**Results (Table 5; *Operator profit and social welfare*).**

| Objective | NDTA: headway, fare, bus share | TDTA: headway, fare, bus share |
|---|---|---|
| max W | 4 min 28 s, $0.5, 72.48 % | 3 min 26 s, $0.5, 93.73 % |
| max Π | 25 min 45 s, $5.0, 3.38 % | 5 min 25 s, $1.5, 55.55 % |
| max W with Π ≥ 0 | 17 min 10 s, $5.0, 4.37 % | 4 min 28 s, $1.0, 81.36 % |

- Profit maxima: NDTA $1,198 (σ = $207); TDTA $7,088 (σ = $137). In the NDTA model, profit still grows at the edge
  of the grid, towards larger headways and higher fares (Fig. 4 text).
- Welfare maxima: NDTA $8,447,645 (σ = $76); TDTA $8,557,438 (σ = $112). The paper calls σ the standard deviation
  "of average social welfare" (Fig. 7 caption); I read it as the spread across the seeds.
- The welfare and profit optima differ; the gap is smaller when users can shift departure times (Conclusions).

**Noise and seeds (*MATSim overview*; *Simulation randomness*).**
- The seed fixes all random draws, so results can be reproduced. The paper claims that, with the same seed, a
  difference before and after a policy "can only be the result of the measure itself" (citing Horni et al. 2011,
  2012). The whole grid is repeated for each seed (*Simulation procedure*), so every grid point uses the same seeds
  (my reading).
- Different seeds give different optimal (fare, headway). With 3 buses and fares $0.25 to $1.75, one seed peaks at
  $1.00, one is flat over $0.75 to $1.25, and one peaks at $0.75 with a second local peak at $1.25; the 10-seed
  average has one peak at $0.75 (Fig. 10 text).
- With 50 seeds (TDTA), only two headways maximise welfare for single seeds: 3 min 40 s (28 buses) or 4 min 07 s
  (25 buses). The best fare lies between $0.4 and $0.7: $0.6 for 15 of 50 seeds (30 %), $0.4 for 26 %, $0.7 for
  24 %. Welfare is flat near the optimum (Figs. 11–12 text).
- The spread across seeds is larger where users compete for scarce capacity: full buses, and congested roads in the
  NDTA model at large headways and high fares (*Simulation randomness*, first paragraph; Fig. 7).
- My checks: the fares $0.4, $0.6 and $0.7 are not on the $0.25 grid, so the 50-seed experiment used another grid,
  which the text does not state. Its per-seed optima (3 min 40 s or 4 min 07 s) do not include the 10-seed optimum
  (3 min 26 s); the text does not discuss this.

**Guarantees and limits, as the source states them.** No guarantee; the evidence is empirical. Limits named in the
Conclusions: one corridor, with Australian demand and cost data. Future work: real-world scenarios with more
diverse activity types, travel time variability and crowding. The scenario has two activity patterns over three
activity types (*Setup*; Table 1).

**Software.** MATSim with its public transport module (*Methodology*). No code link.

**For us (my reading).**
- It does not solve the study's problem: one decision-maker and one objective at a time, an exhaustive grid of two
  knobs, a synthetic corridor, a scheduled bus and no leader–follower structure.
- Decision 1 (best-response rule): the welfare optimum moves between seeds, and welfare is flat near it (Figs.
  10–12). The profit optimum is the same "for most of the random seeds" (*Operator profit and social welfare*), so
  it moves for some. This supports a best response defined as the set within ε of the best profit, not as one
  point. The 50-seed evidence concerns welfare only.
- Decision 2 (method): an exhaustive grid with 10 seeds per point is the opposite of a sample-efficient search. A
  Gaussian process over (fare, fleet) would pool the neighbouring points that the grid evaluates separately (my
  inference).
- Decision 4 (budget and noise pilot):
  - Single-seed curves had false local maxima that 10 seeds removed (Fig. 10). The noise pilot should repeat seeds
    at a few policies before fixing ε.
  - The noise grows where capacity is scarce (Fig. 7): the pilot should include a congested or fleet-limited policy.
    A Gaussian process with a noise level that varies over the inputs may fit better than one noise level (my
    inference).
  - The relative noise of profit at its optimum was 17 % (NDTA: 207/1,198) and 2 % (TDTA: 137/7,088) (my
    arithmetic): the same lever gives very different noise in two behavioural models.
  - The same seeds at every policy (common random numbers) make comparisons between policies paired. Fig. 10 shows
    that this does not remove false optima on its own.
- Knobs: fare f and fleet size N (here through the headway). Eq. 4 keeps a daily capital cost per vehicle in the
  operator's cost, as `search_method_options.md` asks. The NDTA profit optimum lies at the edge of the grid: the
  ranges of f and N must contain the operator's optimum.
- Metrics: welfare as logsum user benefits plus profit (Eq. 6); the no-subsidy constraint Π ≥ 0 is a constraint of
  the planner, like our G.

### Bibliographic data and versions, found before reading

Evidence basis of every row: metadata, found before reading. The data come from DOI records (Crossref), repository
records and Unpaywall, 22 Dec 2026: metadata only, no claim about content. Read since, all in full: work 1 in record
E, entry 1; works 2b, 3 and 4 in *Entries from the downloaded PDFs (22 Dec 2026)*; work 7 in record A5, work 10 (the
TRB 2026 paper); work 8 in record A5, work 9.

| Work | Bibliographic data, checked | Versions found | Note on the lead |
|---|---|---|---|
| 1 | Hörl, S., Becker, F., Axhausen, K.W. (2021). TR-C 123, 102974, Feb 2021. doi:10.1016/j.trc.2021.102974 | published version, CC BY 4.0, and submitted version, both PDF in the ETH Research Collection (doi:10.3929/ethz-b-000451099) | the repository lists MATSim, Zurich, AMoD and discrete choice among its subjects |
| 2 | Räth, Y.M., Balać, M., Hörl, S., Axhausen, K.W. (2021). Working paper, IVT, ETH Zurich, March 2021. doi:10.3929/ethz-b-000474208 | PDF only | record A2 spells the first author "Rüth"; the repository's metadata record gives "Räth". Subjects include MATSim and eqasim |
| 2b | Räth, Y.M., Balac, M., Hörl, S., Axhausen, K.W. (2023). *Assessing service characteristics of an automated transit on-demand service*. Journal of Urban Mobility 3, 100038. doi:10.1016/j.urbmob.2022.100038 | published version, CC BY 4.0, PDF in the ETH Research Collection (doi:10.3929/ethz-b-000588552) | a later article by the same authors on the same kind of service (titles); whether it keeps the policies of work 2 is not checked |
| 3 | Bösch, P.M., Ciari, F., Axhausen, K.W. (2018). TRR 2672(8), 698–707. doi:10.1177/0361198118791391 | submitted version, PDF in the ETH Research Collection (doi:10.3929/ethz-b-000238539); version of record on SAGE | — |
| 4 | Kaddoura, I., Bischoff, J., Nagel, K. (2020). TR-A 136, 48–63. doi:10.1016/j.tra.2020.03.032 | journal version closed (Unpaywall: no open location); VSP Working Paper 18-01 (PDF); hEART 2017 accepted version in DepositOnce (doi:10.14279/depositonce-9216, PDF) | — |
| 6 | Zhou and Chow 2021, TRB paper TRBAM-21-01729 | none located: no DOI record (Crossref), no arXiv entry, not on Chow's NYU page, not found by web search | TRB meeting papers are usually not public (my reading) |
| 7 | Paithankar, P., Jayashankar, N., Gurumurthy, K.M., Kockelman, K.M. (2026). TR-A 214, 105232, Dec 2026. doi:10.1016/j.tra.2026.105232 | journal version closed (Unpaywall); a TRB 2026 paper on Kockelman's page (PDF), whose file name suggests the same study (not checked) | record A gives no authors; they are added here |
| 8 | Anzenhofer, F., Schmidbaur, S., Klein, R., Steinhardt, C. (2025). TR-A 192, 104360, Feb 2025. doi:10.1016/j.tra.2024.104360 | CC BY 4.0 for the version of record from 11 Dec 2024 (Crossref); PDF in the Augsburg repository (OPUS); SSRN preprint doi:10.2139/ssrn.4845234 | record A dates it 2024, the year of the DOI |

## Entries from the downloaded PDFs (22 Dec 2026)

The PDFs were downloaded with the user's approval on 22 Dec 2026, into `data/literature/<folder>/` of the repository.
Text layers extracted with `pdftotext -layout`; pages with tables, figures or garbled equations rendered and read.
Locations give the page of the PDF file (a cover page counts as page 1) and the section of the work.

### Work 1. Hörl, Becker, Axhausen 2021: pointer to record E

- Not read again here. Read in full on 11 Dec 2026 in `phase_1/literature/read_E_robotaxi_choice.md`, entry 1, from
  the local PDF in `data/literature/hoerl2021/` (published version, CC BY 4.0). Its fleet cost and fare rule are also in
  `phase_1/literature/read_F_robotaxi_costs.md`, entry 2 (read in part).
- Facts for this record's questions, as the records state them (record E gives printed pages; PDF page = printed page
  + 1):
  - Simulator: MATSim with the discrete mode choice extension, part of eqasim; 5 % of the agents choose new modes in
    each iteration (E, entry 1, *How the model is used in the simulation*, pp. 9, 20–21).
  - Sample and seeds: a 10 % sample; five seeds per case (E, *Results that bear on the weights*, p. 10).
  - Levers: the fleet size (results from 1,000 to 8,000 vehicles, E, Fig. 5, p. 11) and a base fare of 0, 1 or 2 CHF.
    The distance fare is not chosen: it is computed to cover the fleet cost, iterated with demand (E, p. 10; F, entry 2,
    Eqs. 1–2, pp. 5–6).
  - No profit maximisation and no regulator; "Policies not tested" (E, *Limits, as stated*, p. 21).
  - Run time 8–14 h per simulation, 1,627 h in total (E, *Limits, as stated*, App. B, p. 26).
- For us (my reading): the precedent for the fleet size N and the fare f in our city and model family. The fare covers
  the cost; it is not an operator's best response. Five seeds per case is a precedent for the noise pilot.

### Work 2b. Räth, Balac, Hörl, Axhausen 2023: service area, accessibility-based fare and cordon charge in the Zurich eqasim model, by scenarios

**Bibliographic data.** Räth, Y.M., Balac, M., Hörl, S. and Axhausen, K.W. (2023). *Assessing service characteristics
of an automated transit on-demand service*. Journal of Urban Mobility 3, 100038. doi:10.1016/j.urbmob.2022.100038.
Received 22 Nov 2021, revised 23 Oct 2022, accepted 2 Dec 2022; open access, CC BY 4.0 (PDF p. 2). Affiliations: IVT,
ETH Zurich; Hörl at IRT SystemX, Palaiseau (PDF p. 2). ETH Research Collection: doi:10.3929/ethz-b-000588552 (cover
page, PDF p. 1). Its reference list does not cite the 2021 working paper of work 2 (my check).

**Evidence basis.** Read in full, 22 Dec 2026: version of record with an ETH Research Collection cover page, local PDF
`data/literature/raeth2023/raeth2023_system_level_policies_zurich.pdf`, 14 pages. The file name uses the title of
work 2; the content is the 2023 article (title page, PDF p. 2). Text layer of all pages; pages 4–13 rendered and read,
because the text layer loses the Greek letters and scrambles Tables 1–5 and 7. Page 14 (Table A.1, references) from
the text layer.

**Problem.**
- Service: AToD (automated transit on demand), a station-based pooled service. Pick-up and drop-off stations (PUDOs)
  on a hexagonal grid of 500 m radius (mean walk 300 m); departures in fixed 15-minute slots; direct rides without
  detours; electric automated vehicles with 2, 5 or 10 seats (§3, PDF pp. 3–4).
- Simulator: MATSim with its queue-based traffic simulation and the discrete mode choice extension, on the Zurich model
  of work 1, built with the eqasim pipeline. Traffic simulation and mode choice repeat until an equilibrium (§4.1, PDF
  p. 4). Modes: car, PT, bicycle, walking, AToD.
- Scenario: the city of Zurich and a belt of 5 km around it (§3, PDF p. 3; Fig. 1, PDF p. 4). Sample size, iterations
  and run time: not stated (my check of the whole text).
- AToD demand: a fifth alternative of the multinomial logit, in place of work 1's AMoD (Eq. 3; Table 2, PDF p. 5). Its
  weights come from work 1: in-vehicle time as AMoD (−0.015/min); waiting as PT transfer (−0.012/min); access and
  egress as PT (−0.014/min); work purpose as AMoD (−1.9377); constant 0 (§4.1; Tables 1–2, PDF p. 5). Waiting = the
  time to the next 15-minute slot (PDF p. 5).
- The AToD vehicles are not in the MATSim traffic simulation: the fleet is sized after the run and does not load the
  roads (§4.2, PDF p. 5; named as a limit in §8.2, PDF p. 13).
- Levers (Table 3, PDF p. 6; §§5–6, PDF pp. 6–10):
  - Fare: 0.30 CHF/km plus a base fare. P1: 3.00 CHF. P2: the base fare depends on the PT accessibility of the origin
    and destination zones: +6 CHF for each end with high accessibility (≥ 5.7; at most 15 CHF in total); −1.5 CHF if
    either end has low accessibility (≤ 4.8); range 1.50–15.00 CHF (§6.1, PDF p. 8). The 0.30 CHF/km comes from the
    cost model of Bösch et al. 2018, with an assumed 50 % occupancy, 15 % empty time and every 10th ride for
    maintenance (§3, PDF p. 3).
  - Cordon charge C1 on private cars that enter the high-demand area: 2 to 10 CHF by hour, scaled linearly with the
    hourly car arrivals; 10 CHF at 08:00 (§6.2, PDF p. 8; Figs. 7–8, PDF p. 9).
  - Service area: A1 is the whole study area; A2 leaves out the PUDOs whose logarithmic PT accessibility at 07:00
    exceeds 5.7 (§6.3, PDF pp. 8, 10; Fig. 9, PDF p. 9). Accessibility: the number of workplaces reachable by PT within
    30 minutes, from the Federal Office for Spatial Development, ARE (§6.3; Fig. 9 caption).
- Decision-makers: none optimises its levers (only the fleet is computed, after the run). Fares, cordon charge and area
  are set by hand; the authors call them implemented heuristically (§8.2, PDF p. 13). Optimal pricing is left to
  future work (§8.2).
- The two policies of work 2 (record A2's lead) are both here. A2 excludes zones of high PT accessibility. The charge
  that grows with PT accessibility is P2, a surcharge on the service's base fare at the origin and destination (§6.1).
  The article calls it a pricing scheme of the service, not a tax; who receives the surcharge is not stated (my check).

**Method.**
- Scenarios, not a search: 9 scenarios (Table 4, PDF p. 6). S1 has no AToD; S2–S9 are the full 2 × 2 × 2 design of
  area (A1, A2) × cordon (none, C1) × price (P1, P2).
- Fleet sizing after the simulation: a minimum-cost flow over a graph of (PUDO, time slot) nodes (Balac et al. 2020)
  gives the smallest fleet that serves every booked ride. Requests are first packed into 10-, 5- and 2-seaters with at
  least 60 % occupancy (§4.2, PDF pp. 5–6); §7 calls it a MILP, a mixed-integer linear program (PDF p. 10). It is
  solved only for the evening peak, 16:15–18:00, because it is expensive to compute (§7.3, PDF p. 11), and only
  for S2, S3 and S6, each with relocation ranges of 6 and 12 zones (Table 7, PDF p. 12).
- Sensitivity of AToD demand to its constant (6 values) and its in-vehicle time weight (3 values), on S2 (App. A;
  Fig. A.1, PDF p. 13; Table A.1, PDF p. 14).

**Budget and cost.** 9 scenario runs and 9 sensitivity runs, if each case is one run (my count); the paper states
neither the runs per case nor the run time. 6 fleet-sizing problems (Table 7).

**Results.**
- S2, no constraint: AToD takes 19.6 % of trips; car trips −33.0 %, PT −31.2 %, cycling −30.7 %, walking −1.01 % (§5,
  PDF p. 6). The densest AToD flows are short trips in the core (Fig. 4a, PDF p. 7).
- P2 (S3): AToD trips −29.6 % against S2; against S1, car trips −27.2 % and PT −22.8 % (§7.1, PDF p. 10). Trips between
  high-accessibility zones −76.2 %; between low-accessibility zones +10.56 % (§7.1).
- C1 (S4): car trips about −1 %; the AToD share hardly changed (§7.2, PDF p. 10).
- A2 (S6): AToD share 6 % against 20 % in S2 (Fig. 3, PDF p. 7); PT share 25.6 % against 29.8 % in S1 (§7.2.1, PDF
  p. 11).
- Combining the measures adds little change (§7, PDF p. 10; Fig. 3).
- Fleet for the evening peak, relocation range 6 / 12 zones (Table 7, PDF p. 12): S2 17,828 / 15,914 vehicles; S3
  13,643 / 12,124; S6 4,648 / 4,192; mostly 2-seaters. Occupancy about 56 %; empty relocation 9.25–14.08 % of AV km;
  road VKT +1.24 % to +10.59 %; private car fleet −3.02 % to −8.77 %.
- Cost coverage 74.8 % (S2) to 120.6 % (S3, range 12), against 65 % for Zurich's PT (Table 7; PDF p. 12). Its formula
  is not given (my check). Unit costs per vehicle size in Table 6 (PDF p. 11); for the 2-seater they equal work 1's
  values: 0.098 CHF/vkm, 0.375 CHF/trip, 33.30 CHF per vehicle-day (record F, entry 2).
- Sensitivity: twice the time weight cuts AToD demand by 12 %; half adds 6.3 %; each step of 0.112 in the constant moves
  demand by about 5.6 %; the flow patterns stay (App. A, PDF pp. 13–14).

**Noise and seeds.** Not treated: no seed, repetition or spread is mentioned (my check of the whole text).

**Guarantees and limits, as the source states them.** No guarantee. Limits (§8.2, PDF p. 13): the AToD vehicles are
not in the traffic simulation; no parking prices for cars; no dynamic ride sharing; prices and cordon set heuristically,
so the results are specific to those prices. The fleet is sized for the evening peak only (§7.3).

**My checks.**
- The text gives a fleet of 5,674 vehicles with 12 ten-seaters for scenario 8 (§7.3, PDF p. 11); Table 7 has no
  scenario 8.
- Fig. 10 (PDF p. 11) shows at most about 5,500 AToD passenger departures per 15 minutes in S2. §7.3 reports on average
  9,735 OD pairs served per slot in the evening peak of S2 (77,864 over 8 slots), which needs at least 9,735 passengers
  per slot. The two do not fit (my arithmetic); the paper does not explain. So the counts do not reveal the sample size.
- The "40 to 44 percent growth" of empty kilometres when the relocation range doubles (§7.3) is the growth of the empty
  share (+41 %, +42 %, +45 %); the empty kilometres grow by 47 % to 52 % (my arithmetic from Table 7).

**Software.** MATSim, eqasim and the discrete mode choice extension (§4.1); the fleet sizing of Balac et al. 2020
(§4.2). No code or data link (my check).

**For us (my reading).**
- It does not solve the study's problem: nobody optimises; 9 hand-set scenarios; the operator does not respond; the
  fleet is sized after the run; no seeds.
- Knob Z: A2 defines the service area by one threshold on a published PT accessibility measure per zone (ARE). A family
  of areas indexed by the threshold makes Z one scalar, as `search_method_options.md` asks ("a small catalogue of
  areas or a parameter"). Of the three measures, the exclusion had the largest effect: AToD share 20 % → 6 % (Fig. 3).
- Knob γ: P2 is a surcharge by PT accessibility at the pick-up and drop-off zones. As a municipal lever, the same form
  is a charge per pick-up and drop-off by zone class, paid to the city. In P2's form it cut AToD trips by about 30 %
  and raised the trips between poorly served zones by 10.56 % (S3). The cordon charge on private cars hardly moved
  AToD (S4).
- Knob f: P1 is a cost-based fare (3 CHF + 0.30 CHF/km), not an operator's optimum. The paper gives no evidence on
  decision 1 (best-response rule).
- Knob N: fleets of 4,192 to 17,828 vehicles for the evening peak, sized to the demand of the run, with no feedback to
  the simulation (Table 7; §8.2). In our study N is the operator's decision and its vehicles run in MATSim.
- Decision 4 (noise pilot): nothing; no seeds.
- Metrics: mode shares, the change of the private car fleet, the change of VKT, parking demand per zone, the vehicle
  replacement rate and cost coverage are candidates for F and G. Parking demand per zone needs the vehicle positions over
  the day (Figs. 5–6).
- Robotaxi weights: Table 2 builds the AToD weights from work 1's AMoD and PT weights, the same kind of rule as record
  E's decision of 11 Dec 2026.
- Work 2 (the 2021 working paper) is no longer needed for the two policies. It stays a low-priority download: it would
  show whether the working paper treats the accessibility charge as a tax (Cortina's description, record A2).

### Work 3. Bösch, Ciari, Axhausen 2018: 72 policy combinations enumerated in a MATSim model of Zug, judged by total travel time and total VKT

**Bibliographic data.** Bösch, P.M., Ciari, F. and Axhausen, K.W. (2018). *Transport Policy Optimization with
Autonomous Vehicles*. Transportation Research Record 2672(8), 698–707. doi:10.1177/0361198118791391. The submitted
version is titled *Transport Policy Optimization with AVs*, submitted 15 Nov 2017 (PDF p. 2). ETH Research Collection:
doi:10.3929/ethz-b-000238539, "In Copyright - Non-Commercial Use Permitted" (cover page, PDF p. 1). Affiliations: IVT,
ETH Zurich (Bösch, Axhausen); Joanneum Research, Graz (Ciari) (PDF p. 2). Funding: Swiss National Science Foundation,
project 200021_159234, *Autonomous Cars* (Acknowledgement, PDF p. 15).

**Evidence basis.** Read in full, 22 Dec 2026: submitted version, not the version of record. Local PDF
`data/literature/boesch2018_policy/boesch2018_transport_policy_optimization_av_submitted.pdf`, 18 pages with an ETH
cover page; printed page = PDF page − 2. Text layer of all pages; pages 10–12 (Figure 1, Figure 2, Table 2) rendered
and read. Differences from the version of record not checked.

**Problem.**
- Question: which combination of policies makes the most of services with automated vehicles (Introduction, PDF
  pp. 4–5). The method of May et al. 2000 for optimal transport strategies, simplified: no staging in time, less
  detailed policies (Methodology, PDF p. 5).
- Levers, discrete levels only (Table 1, PDF p. 7; *Policy Measures*, PDF pp. 6–7):
  - Price of automated PT (aPT), through subsidies: no change (0.27 CHF/km), −50 % (0.13 CHF/km), −100 % (free).
  - Price of automated private cars (aMIT), through taxes or mobility pricing: no change (0.18 CHF/km) or +25 %
    (0.22 CHF/km).
  - Comfort of aMIT, an assumption, not a policy: value of travel time (VOT) 23.29 CHF/h (as driving), 14.43 CHF/h
    (as PT) or 10.82 CHF/h (PT − 25 %).
  - Organisation of the AV service, treated as a policy: none; a monopoly of automated taxis, aTaxi (6,000 vehicles,
    0.46 CHF per passenger-km, VOT 10.82 CHF/h); a monopoly of ride sharing, aRS (4,000 vehicles, 0.30 CHF per
    passenger-km, VOT 14.43 CHF/h); an oligopoly of 6 services (3 aTaxi with 2,000 vehicles each, 3 aRS with 1,500
    each), at three comfort and price levels: VOT −25 %, 0, +25 % with price +25 %, 0, −25 %.
  - 3 × 2 × 3 × 4 = 72 scenarios (PDF p. 7).
- Operators: no decision. Fleet sizes are "an educated guess" (Discussion, PDF p. 13), from Bösch et al. 2016: one
  aTaxi replaces four cars, and the monopolist serves 25 % of the population (PDF p. 7). Prices per passenger-km follow
  the cost analysis of Bösch et al. 2017 (PDF p. 7).
- Objectives: two indicators instead of one weighted function, to avoid weights that politics would set (PDF p. 7):
  total travel time (TT) of all trips in the area, and total vehicle kilometres travelled (VKT) of all modes, a proxy
  for costs and externalities (PDF pp. 7–8). For the monopolists, a third factor: profitability, passenger-km × price
  against cost per VKT × VKT (PDF p. 8).
- Simulator: MATSim with its co-evolutionary plan loop, MATSim scoring and a queue model of traffic (PDF p. 8). The AV
  extension (Hörl 2017; Bischoff and Maciejewski 2016): a central dispatcher sends the closest free taxi; no
  relocation; taxis start where the population is dense; ride sharing pools a passenger while the first passenger's
  extra time stays below 800 s (PDF p. 8). AV services serve only trips inside the area (PDF p. 9).
- Scenario: the agglomeration of Zug (canton population 117,695 in 2015), cut from the IVT 2015 MATSim model of
  Switzerland. Full population: one agent per person. Analysis restricted to the main settlement area and its
  inhabitants (PDF p. 9). Zug was chosen because it is small enough for quick runs with the full population, which the
  authors call "required" for realistic PT and taxi use (PDF p. 9, citing their ref. 28).
- Noise: not addressed; no seed is mentioned (my check of the whole text).

**Method.**
- Full enumeration: all 72 scenarios simulated, 250 iterations each. The authors call 250 iterations low and their
  results conservative indications: AV services might gain more mode share until the user equilibrium (Results, PDF
  p. 9).
- Analysis: the trade-off of TT and VKT by market form (Fig. 2, PDF p. 11); a multiple linear regression of total TT on
  the policy levels, outliers excluded (Table 2, PDF p. 12); the neutral aTaxi monopoly against the reference scenario
  (PDF p. 12).

**Budget and cost.** 72 runs of 250 iterations; one run per scenario (my reading: no repetition is mentioned). Run time
and hardware: not stated (my check).

**Results.**
- The organisation of the AV service dominates: the runs cluster by market form (Fig. 2b, PDF p. 11). Regression
  (Table 2, PDF p. 12): RS monopoly +9,672.90 h (t = 89.79), taxi monopoly −4,276.57 h (t = −37.50), oligopoly −492.51 h
  (t = −4.32), against an intercept of 103,665.31 h. The price of aPT (85.11 h, t = 0.87), the price of aMIT
  (−247.46 h, t = −0.76) and the VOT of aMIT (t = 1.06 and 0.65) are not significant.
- aTaxi monopolies: −4.1 % TT for +16.0 % VKT on average, outliers excluded (PDF p. 10). The neutral aTaxi monopoly
  against the reference: travel time savings worth CHF 185,000 per day for +15.7 % VKT (+240,000 km per day); mode
  shares 32.9 % aTaxi, 35.5 % car, 11.7 % PT, 19.9 % slow modes, against 47.9 %, 16.0 % and 36.0 % (PDF p. 12).
- No aTaxi monopoly was profitable with the chosen prices and fleets; productive share of VKT 46 % (1.84 km trip, 2.13 km
  pick-up) (PDF p. 12).
- aRS drove 8.4 km per trip for a Manhattan distance of 1.3 km and still reached a 13 % mode share on average
  (Discussion, PDF p. 13).
- Outliers: several AV runs have far more TT than their cluster, from major traffic congestion with no clear common
  cause; the authors see the system close to breakdown, with occasional tipping (PDF p. 10). Fig. 2a
  shows about 9 such runs among the 54 with AVs, with TT up to about twice their cluster's (my count from the figure,
  PDF p. 11).

**Guarantees and limits, as the source states them.** No guarantee. Limits (Discussion, PDF p. 13): fleet sizes and
prices are educated guesses, and fleet sizes that are not optimal are a suspected reason for the losses; simple AV
dispatch without relocation. No activity location adaptation (PDF p. 12). 250 iterations, short of equilibrium (PDF
p. 9).

**My checks.**
- The baseline mode split that validates the model is 14 % PT, 42 % MIT, 44 % slow modes (PDF p. 9). The reference
  scenario of the results has 47.9 % car, 16.0 % PT, 36.0 % slow modes (PDF p. 12). Both have no AV and no policy; the
  paper does not explain the gap.
- Despite the title, no optimisation algorithm is used: the method is a full enumeration of 72 combinations.

**Software.** MATSim with the AV extension of Hörl 2017 (PDF p. 8). No code link (my check).

**For us (my reading).**
- It does not solve the study's problem: the regulator's levers and the market form are enumerated; no operator
  chooses its fleet or price; one run per scenario.
- The municipality's view: two indicators kept apart (TT and VKT) to avoid weights (PDF p. 7). Fig. 2 shows the outcome
  space with two objectives; no front is computed.
- Decision 1 (best-response rule): with guessed fleets and prices, every aTaxi monopoly lost money, and the authors blame
  the guessed values (PDF p. 13). A policy judged against a fixed operator answer can be judged against an answer that
  no operator would give.
- Decision 4 (noise pilot):
  - Congestion breakdowns made outliers in about 1 in 6 AV runs (Fig. 2a), with no common cause. Single runs can have
    heavy tails where traffic is near capacity. The pilot should include fleet-heavy policies; the model of the noise
    may need to be robust to such runs.
  - The price levers had effects below the residual spread of one run per scenario (Table 2). Effects of γ or f of this
    size will need repeated runs, or a model that pools neighbouring runs.
  - 250 iterations were judged short of equilibrium for the AV mode share (PDF p. 9). The pilot should check the number
    of iterations as well as the seeds.
- Knobs: aMIT pricing and the aPT subsidy are levers of the same kind as γ; fleet size and price, our N and f, are
  fixed here. The full population was called "required" for PT and taxi use (PDF p. 9): this bears on the study's
  sample size.
- Metrics: total TT and total VKT as separate objectives; profitability as a check on the operator.

### Work 4. Kaddoura, Bischoff, Nagel, VSP Working Paper 18-01 (version of 10 Feb 2020): congestion pricing of shared automated vehicles in the MATSim Berlin scenario

**Bibliographic data.** Kaddoura, I., Bischoff, J. and Nagel, K. *Towards welfare optimal operation of innovative
mobility concepts: External cost pricing in a world of shared autonomous vehicles*. Working paper, TU Berlin, Transport
Systems Planning and Transport Telematics (VSP); title page dated 10 Feb 2020 (p. 1). The series number 18-01 comes
from the download location (*Needs a download* of this record); the PDF itself carries none (my check of p. 1).
Affiliations: TU Berlin; Bischoff at Swiss Federal Railways (SBB) (p. 1). A previous version was presented at hEART
2017 (Acknowledgements, p. 26). Funding: German Federal Ministry of Transport and Digital Infrastructure, 16AVF2160
(p. 26). Journal version: Transportation Research Part A 136 (2020), 48–63, doi:10.1016/j.tra.2020.03.032; not read,
and its differences from this version not checked.

**Evidence basis.** Read in full, 22 Dec 2026: working paper, local PDF
`data/literature/kaddoura2018/kaddoura2018_sav_pricing_vspwp.pdf`, 30 pages, no cover page (PDF page = printed page).
Text layer of all pages; pages 8, 10, 11, 13, 16 and 19 rendered and read (Fig. 1, Eqs. 1–5, Tables 1 and 3–5, Fig. 7;
Fig. 7a also at 300 dpi). Figures 2–6 and 8–10 not viewed: captions and the text that describes them.

**Problem.**
- Aim: welfare-optimal operation of shared automated vehicles (SAVs) by Pigouvian pricing of congestion (§1, pp. 2–3).
- Simulator: MATSim, the Open Berlin Scenario, release 5.2 (Ziemke et al. 2019), Greater Berlin area. A 10 % sample,
  with the SAV fleet and the road capacities scaled down, to speed up the computation (§4.1, p. 7). SAVs
  use the dynamic vehicle routing module and the AV module of Bischoff and Maciejewski 2016a; SAVs and private cars
  (CC) share the queue-based network (§3.2, pp. 6–7).
- SAV service: 10,000 vehicles at full scale; the inner-city Berlin service area (Fig. 1, p. 8); requests from or to
  outside it are rejected; no pooling; pick-up 2 min, drop-off 1 min; a vehicle waits where its last passenger left;
  random start positions in the first iteration (§4.2, p. 7; §4.5, p. 9). The fleet is so large that capacity effects
  do not arise; the authors expect this to overestimate SAV use (§4.2, p. 7).
- Users: mode choice per subtour, route and departure time; 5 plans per agent; 200 iterations, the first 160 with
  innovation (10 % mode, 5 % route, 5 % time), the last 40 with a multinomial logit choice among the plans (§4.4,
  p. 9). SAV time cost 4.2 EUR/h, 70 % of the car's 6.0 EUR/h; a daily reward of 5.3 EUR for giving up a car (Table 1,
  p. 11).
- Lever: a congestion charge per road segment and 15-minute interval. A proportional controller sets it in proportion
  to the average delay; it is updated in each iteration by the method of successive averages (the interval-based list
  pricing of Kaddoura and Nagel 2019) (§3.1, pp. 5–6). The operator routes and dispatches against the charge; the user
  pays the trip's congestion cost, pick-up leg included, on top of the base fare (§3.1, p. 6). Base fare 0.35 EUR/km,
  "the approximate operating cost level" (§4.3, p. 8).
- Experiments (§4.3, p. 8): bc-0 without SAV; SAV-0, SAV at the base fare; SAV-1, the charge on SAV only; SAV-2, the
  charge on SAV and on private cars.
- Objective: system welfare W = V + Π + C_toll^CC + C_toll^SAVo (Eq. 1, p. 10): user benefits V in money (Eqs. 2–3);
  operator profit Π = fare revenue − tolls paid − operating costs (Eq. 4); the regulator's toll revenues. Hence
  W = V + fares + car tolls − SAV operating costs (Eq. 5, p. 11). NOx and noise are analysed apart, outside W (§5.6,
  p. 19).
- Operator: "the vehicle fleet is fixed" (§3.1, p. 6) and the fare is fixed at cost level; only routing and dispatch
  respond to the charge (§3.1).
- Noise: not addressed; no seed is mentioned (my check of the whole text).

**Method.** Four scenario runs, compared in pairs. The charge rule works inside the MATSim iterations; no search over
policy parameters takes place (my reading of §3.1 and §4.3).

**Budget and cost.** Four runs of 200 iterations on a 10 % sample, one per experiment (my reading; no repetition is
mentioned). Run time and hardware: not stated (my check).

**Results.**
- SAV share of the 1,847,310 trips inside the service area: 17.7 % (SAV-0), 14.8 % (SAV-1), 15.8 % (SAV-2); 326,420,
  272,620 and 292,080 SAV trips per day at full scale. Car share of all trips: 43.2 % (bc-0), 42.5 %, 42.6 %, 39.4 %
  (Table 3, p. 13).
- Charges: average SAV fare 0.35, 0.46 and 0.45 EUR/km, or 1.00, 1.24 and 1.23 EUR per trip; car toll in SAV-2
  0.04 EUR/km, 0.44 EUR per trip (Table 2, p. 12). About 95 % of SAV trips pay a charge of 0.05–0.30 EUR/km; the
  maximum is 7.16 EUR/km (SAV-1) and 5.03 EUR/km (SAV-2) (§5.1, p. 12).
- Congestion, for car users who stay with the car: beeline speed −1.13 % with SAV (SAV-0 vs bc-0), +0.15 % with the SAV
  charge (SAV-1 vs SAV-0), +4.03 % with the charge on both (SAV-2 vs SAV-0) (Table 4, p. 16).
- Welfare change against bc-0, full scale: +262.81 k EUR (SAV-0), +237.44 k EUR (SAV-1), +818.06 k EUR (SAV-2) (Table 5,
  p. 19). Charging SAV alone gives less welfare than the unpriced SAV market; charging both gives the most (§5.6; §7,
  p. 25). The SAV charge pushes users back to the car; the charge on both avoids this (§5.2, pp. 13–15).
- Operation: about half of the fleet idle all day; mean waiting 185 s and in-vehicle time 740 s in SAV-0; waiting
  169 s (SAV-1) and 170 s (SAV-2) (§5.5, p. 18; Fig. 7, p. 19).
- Environment: NOx falls in the inner city as electric SAVs replace cars; noise rises slightly on minor roads; SAV-2
  reduces both the most (§5.7, pp. 19–23).

**Guarantees and limits, as the source states them.** No guarantee. Only congestion is priced (§6, p. 23). The fleet is
deliberately oversized; by earlier studies, a fleet cut to the 5,000–6,000 vehicles needed at once would not change
the results much (§6, p. 23). The noise model may overstate electric vehicles below 30 km/h (§6). The base scenario
has no daily fixed cost of car ownership; the reward for giving up a car stands in for it (§6, p. 24). The small
service area limits the reduction of car ownership (§6, p. 24). Future work: sensitivity to cost parameters, service
area and fleet size (§7, p. 26).

**My checks.**
- Table 5 adds up: welfare = user benefits + monetary payments − operating costs in all three columns.
- In SAV-0 the operating costs (389.85 k EUR) exceed the monetary payments (329.00 k EUR), which in SAV-0 are the fares
  alone (Eq. 5; 326,420 trips × 1.00 EUR, Tables 2–3). So the operator loses about 61 k EUR per day at a fare set at
  about the operating cost (my arithmetic). The paper reports neither Π nor the operating cost rate (my check of the
  whole text).
- Fig. 7a shows about 660 vehicles in use at 9:00 in the 10 % sample, about 6,600 at full scale, above the 5,000–6,000
  that §6 reads from Fig. 7 (my reading of the figure).

**Software.** MATSim with the dynamic vehicle routing and AV modules; the Open Berlin Scenario on GitHub,
matsim-vsp/matsim-berlin, release 5.2 (§4.1, p. 7). No code link for the pricing (my check).

**For us (my reading).**
- It does not solve the study's problem: four hand-set experiments; one welfare objective; the operator's fleet and fare
  fixed; no seeds.
- Knob γ: the charge here is no scalar policy but a congestion price per link and 15 minutes, computed inside the
  simulation. The lesson is its scope: a charge on robotaxis alone gave less welfare than no charge, because users moved
  back to private cars; a charge on both gave the most (Table 5). A robotaxi charge γ must be judged with what the policy
  does to private cars.
- The operator's response: under the charge the operator only re-routes and re-dispatches (§3.1), and the fare passes
  the charge on to the users. In our study the operator chooses f and N; passing γ into f is one response the operator
  search must be able to find.
- Knob N: a fleet sized for no rejections left half the vehicles idle (§5.5), and the operator lost money at a
  cost-level fare (my check). The range of N should reach well below such a fleet, where the operator's optimum is
  likely to lie.
- Knob f: 0.35 EUR per passenger-km, set at about the operating cost, did not cover the empty and idle vehicles (my
  check). The operator's cost must count vehicle-km and the fleet, not only passenger-km (record F's form of C;
  `search_method_options.md`, cost per vehicle).
- Metrics: welfare split into user benefits, operator profit and toll revenues (Eqs. 1–5) gives separate candidates
  for F and for Π; NOx and noise maps (§5.7) are candidates for F.
- Decision 4 (noise pilot): nothing; no seeds. The 10 % sample with a scaled fleet and scaled road capacities is a
  precedent for our sample.
- New lead: Kaddoura, Leich, Nagel 2020, VSP Working Paper 20-03, on pricing and service area design for
  demand-responsive transit (reference list, p. 29; cited in §6, p. 24, and §7, p. 25): our knobs Z and f.

## Checks by the main session (22 Dec 2026)

- Work 5, in the source (Springer version of record, ETH licence): welfare-maximising fares between $0.4 and $0.7
  over 50 seeds, $0.6 in 15 of 50 (Fig. 11 text); welfare flat near the optimum (Fig. 12); single runs with a local
  maximum that the average over 10 runs removes (Fig. 10 text); the profit optimum "for most of the random seeds",
  with σ = $207 on $1,198 and σ = $137 on $7,088. All hold.

## Answer for the main agent

- **No work of this share solves the study's problem**, as far as read (updated in the PDF round). Read: works 5, 2b,
  3 and 4 here, and work 1 in record E. In none does an operator answer a regulator's policy by maximising profit.
  Only works 1 and 5 repeat seeds (five per case in work 1, record E; 10 and 50 in work 5). Work 2 is not needed for
  its policies, which 2b holds; works 7 and 8 are read in record A5 (works 10 and 9); work 6 was not located.
- **Work 5 has no leader and no follower.** One decision-maker maximises profit or welfare over a full grid of fare
  × headway in MATSim, with 10 seeds per grid point (Table 5; *Simulation procedure*).
- **Decision 1 (ε-rule) is supported.** The welfare optimum moves from seed to seed, and welfare is flat near it:
  the best fare over 50 seeds lies between $0.4 and $0.7 (Figs. 11–12 text). One seed per policy produced false
  local maxima (Fig. 10 text). The profit optimum is the same only "for most of the random seeds" (*Operator profit
  and social welfare*). A best response as one point is not identifiable from single runs (my reading).
- **Decision 4 (noise pilot): the seed noise is not constant.** It grows where users compete for scarce capacity:
  full buses, congested roads (*Simulation randomness*; Fig. 7). The pilot should include a congested or
  fleet-limited policy, and a model with input-dependent noise may be needed (my inference).
- **Decision 4: the noise level depends on the behavioural model.** At the profit optimum, the spread across seeds
  was 17 % of the profit without departure time choice and 2 % with it (my arithmetic from the text of Fig. 4).
  Our own pilot must measure it.
- **Common random numbers:** work 5 repeats the whole grid for each seed, so every policy uses the same seeds (my
  reading of *Simulation procedure*); the paper says one seed isolates the policy effect (*MATSim overview*). Fig.
  10 shows that this does not remove false optima on its own.
- **Decision 2 (method) is unchanged.** The full grid of work 5 is the opposite of a sample-efficient search; it
  gives no evidence against the nested search with a shared profit model.
- **Budget:** work 5 states neither the number of runs nor the time per run. Lower bound: 210 runs per headway value
  and per behavioural model (my arithmetic).
- **Knobs f and N:** in one model the operator's profit optimum lay at the edge of the grid (Fig. 4 text). The
  ranges of f and N must contain the operator's optimum. Work 5's cost keeps a daily capital cost per vehicle
  (Eq. 4), as `search_method_options.md` asks.
- **Metrics:** welfare as logsum user benefits plus profit (Eq. 6) and a no-subsidy constraint Π ≥ 0 (Table 5) are
  candidates for F and G (my reading).
- **Corrections to the leads (metadata):** the first author of work 2 is Räth, not "Rüth"; a 2023 article by the
  same four authors exists (Journal of Urban Mobility 3, 100038, CC BY). Work 5's DOI is
  10.1007/s11116-014-9533-6. Work 4's journal version is closed access. Work 8 appeared in volume 192 (2025).
- **Knobs Z and γ (PDF round).** Räth et al. 2023 define a Zurich service area by one threshold on the PT accessibility
  of each zone: a ready way to make Z one scalar. Leaving out the best-served zones cut the share of their robotaxi
  service from 20 % to 6 % (Fig. 3). A surcharge by the PT accessibility of the pick-up and drop-off zones cut its
  trips by about 30 %; a cordon charge on private cars hardly moved them (§7). In Kaddoura et al., a congestion charge
  on robotaxis alone gave less welfare than no charge, because users went back to private cars; a charge on both gave
  the most (Table 5). So γ must be judged with what the policy does to private cars (my reading).
- **Decision 1 is supported from the operator's side (PDF round).** In the four robotaxi works read (1, 2b, 3, 4), the
  operator does not optimise. Fleets were guessed (Bösch et al.), sized after the run (Räth et al.) or oversized
  against rejections (Kaddoura et al.); fares were set at cost, or to cover the cost (work 1). With such fixed answers,
  every automated-taxi monopoly of Bösch et al. lost money (PDF p. 12), and Kaddoura et al.'s operator lost about
  61 k EUR per day with half its fleet idle (my arithmetic from Table 5; §5.5). A policy judged against a fixed
  operator answer is judged against an answer no operator would give (my reading). The range of N must reach well
  below a fleet sized for no rejections.
- **Decision 4, noise pilot (PDF round).** In Bösch et al., about 1 in 6 runs with automated taxis lay far from its
  cluster after a congestion breakdown with no common cause (Fig. 2a; PDF pp. 10–11), and the price levers' effects
  stayed below the spread of single runs (Table 2). 250 iterations were judged short of equilibrium (PDF p. 9). The
  three works read here state no seeds and no run times. The pilot should repeat seeds at a fleet-heavy policy and also
  vary the number of iterations. Samples: the full population in Zug (called "required", Bösch et al., PDF p. 9); 10 %
  with scaled fleet and road capacities in Berlin (Kaddoura et al., §4.1); not stated in Räth et al.
- **Remaining downloads (updated in the PDF round):** work 2, only if its framing of the accessibility charge as a tax
  matters. Works 7 and 8 are read in record A5 (works 10 and 9). A new lead for Z and f, Kaddoura, Leich, Nagel 2020,
  is under *Leads not read*.

## Leads not read

Only leads that bear on a decision. Nothing below is a finding.

- **Horni, A., Charypar, D., Axhausen, K.W. (2011).** *Variability in transport microsimulations investigated for
  MATSim: preliminary results.* Proceedings of the 11th Swiss Transport Research Conference (STRC). Seen in work 5,
  *MATSim overview* and reference list. Read in full on 30 Dec 2026: record D4, W3. Work 5 cites it for the claim that
  one seed isolates a policy's effect. The paper does not make this claim: it varies the seeds with one set of inputs
  and compares no policies. Bears on decision 4 (seeds, the noise pilot).
- **Horni, A., Nagel, K., Axhausen, K.W. (2012).** *High-resolution destination choice in agent-based demand
  models.* TRB Annual Meeting preprint 12-1989; VSP WP 11-17. Seen in work 5, *MATSim overview* (cited with the
  same claim). Lower value: the title concerns destination choice.
- **Simoni, M.D., Kockelman, K.M., Gurumurthy, K.M., Bischoff, J. (2018).** *Congestion Pricing in a World of
  Self-driving vehicles: an Analysis of Different Strategies in Alternative Future Scenarios.* arXiv:1803.10872 (v4
  listed). Seen in the arXiv API answer to the query "Gurumurthy and Kockelman" (22 Dec 2026), and as a web search
  result while looking for work 4. Title only: charges on self-driving vehicles, our knob γ. Open on arXiv, so an
  HTML version (ar5iv) may exist and no download would be needed. A journal version was not checked.
- **Work 6 (Zhou and Chow 2021)** stays a lead: the service area Z by surrogate-based optimisation (title; Ma and
  Chow 2022, ref. 85, record A). No copy located; the main session may ask the authors.
- **Kaddoura, I., Leich, G., Nagel, K. (2020).** *The impact of pricing and service area design on the modal shift
  towards demand responsive transit.* VSP Working Paper 20-03, TU Berlin (PDF round). Seen in work 4, reference list
  (p. 29), cited for a larger service area (§6, p. 24) and for a fare above operating cost or a minimum fee (§7, p. 25).
  By its title and these citations: the knobs Z and f for an on-demand service in MATSim. Not located; no download
  attempted.
- **Bösch, P.M., Ciari, F. (2017).** *MacroSim – A macroscopic Mobsim for MATSim.* Procedia Computer Science 109,
  861–868 (PDF round). Seen in work 3, ref. 28 (PDF p. 18), cited for the claim that the full population is required
  for realistic PT and taxi use (PDF p. 9). Bears on the study's sample size, and so on the run time and the budget
  (decision 4).
- **Balac, M., Hörl, S., Axhausen, K.W. (2020).** *Fleet sizing for pooled (automated) vehicle fleets.*
  Transportation Research Record 2674(9), 168–176 (PDF round). Seen in work 2b, §4.2 (PDF p. 5) and reference list:
  the smallest fleet that serves a given demand, by a minimum-cost flow. Lower value: it could bound the range of the
  knob N from below (my reading).

## Needs a download

Read in record A5 (22 Dec 2026): work 7, Paithankar et al. (record A5, work 10, read in full: the TRB 2026 paper from
the authors' page; the TR-A article not seen); work 8, Anzenhofer et al. 2025 (record A5, work 9, read in full: the
version of record from the Augsburg repository OPUS).

Sizes: from an HTTP HEAD request where the server gave a length; for the ETH Research Collection, whose HEAD answers
gave no length, from the repository's own file record (`/server/api/core/bitstreams/<id>`, field `sizeBytes`).

| Work | URL | Size (22 Dec 2026) | Access | Why it is needed |
|---|---|---|---|---|
| 1. Hörl, Becker, Axhausen 2021 | — | — | — | No download needed: read in full in `phase_1/literature/read_E_robotaxi_choice.md`, entry 1, from the local PDF in `data/literature/hoerl2021/`. See the pointer entry *Work 1* above. |
| 2. Räth, Balać, Hörl, Axhausen 2021, working paper (`ab1597.pdf`) | https://www.research-collection.ethz.ch/server/api/core/bitstreams/e96966f9-712a-44e0-abab-4dc8ae36ec76/content (record: https://doi.org/10.3929/ethz-b-000474208) | 5,607,973 bytes (file record) | open access; In Copyright, non-commercial use permitted | Low value now: work 2b, read, holds both policies of record A2's lead (the service area A2 and the surcharge P2). Needed only to see whether the working paper frames the accessibility charge as a tax, as Cortina describes it (record A2). |
| 6. Zhou and Chow 2021 | none located | — | — | The service area Z by surrogate-based optimisation (title). |
