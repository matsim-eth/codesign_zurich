Status: done (11 Dec 2026). Entry 1 (Hörl, Becker and Axhausen 2021) read in full; entry 2 (the authors' eqasim code
in this repository's history) read in part; the survey report and the estimation sources identified, PDF only, not
read; mapping, fallback inputs, answer and downloads written.
- Checked by the main session (11 Dec 2026): Table 1 (p. 7, rendered), the survey (p. 6), the car-passenger sentence
  (p. 24) and "not significantly different" (p. 8) in the PDF; the code values of the three estimates (`bd90109f8`,
  `0a4f09171`); our weights in `calibrated_dmc_parameters.yml`; the arithmetic of the candidates. No error found.
- Decision (user, 11 Dec 2026): the position rule (constant as PT, tested over the survey's 95 % interval;
  in-vehicle time interpolated between our PT and car-passenger weights at 0.43; waiting 7.75 × our PT waiting;
  access and egress from PT; the generic price term). Recorded in `phase_1/spec.tex`, section *Robotaxi behaviour and
  costs*. The downloads below were not taken; they remain leads for a later refinement.
- Found by the main session: the core `PtPredictor` skips the first wait of a PT trip, so our PT waiting weight
  applies to transfer waits (and transfer walks), as the survey's PT transfer waiting does.

# Reading record E: choice weights for the robotaxi mode

- Question: which choice weights (alternative-specific constant, in-vehicle time, waiting, access and egress, cost) do
  Swiss sources give for an automated taxi? Can they be carried into our mode-choice forms?
- Decision it informs: the robotaxi weights of the run file (`drt.*` in the mode-parameter file read by
  `DrtUtilityEstimator`); user's instruction of 11 Dec 2026: Swiss sources first; if they are not sufficient, a
  defensible interpolation between the car-passenger and the public-transport weights.
- Rules of this record: each fact has its location in the source; each work has its evidence basis
  ("read in full", "read in part (sections ...)", "not read"); quotes are under 15 words.
- Acronyms: SP, stated preference; MNL, multinomial logit; ASC, alternative-specific constant; VTTS, value of travel
  time savings; PT, public transport; AV, automated vehicle; DRT, demand-responsive transport (MATSim's name for the
  robotaxi service); CHF, Swiss franc; s.e., standard error; LL, log-likelihood.
- Institutions and series: IVT, Institute for Transport Planning and Systems, ETH Zurich; ASTRA, Federal Roads Office;
  UVEK, Federal Department of the Environment, Transport, Energy and Communications; VSS, Swiss association of road
  and transport professionals; TIB, German National Library of Science and Technology; STRC, Swiss Transport Research
  Conference; IATBR, International Association for Travel Behaviour Research.

## Works chosen

| Work | Why (one line) | Basis in this record |
|---|---|---|
| 1. Hörl, Becker, Axhausen 2021, TR-C 123, 102974 | A Swiss automated taxi in a MATSim model of Zurich, with a choice model estimated on a Zurich SP survey | read in full |
| 2. The source's eqasim code, in this repository's git history | How the authors implemented the model of entry 1: values with four decimals, the terms Table 1 omits, earlier estimates | read in part (files named in the entry) |

- AMoD: automated mobility on demand, the source's name for the individual automated taxi.
- Page numbers of entry 1 are the printed ones (PDF page = printed page + 1, because of the cover page).

## Entries

### 1. Hörl, Becker and Axhausen 2021: a cost-covering automated taxi in Zurich, with weights from a Zurich SP survey

**Bibliographic data.** Sebastian Hörl, Felix Becker, Kay W. Axhausen, *Simulation of price, customer behaviour and
system impact for a cost-covering automated taxi system in Zurich*, Transportation Research Part C 123 (2021) 102974,
doi:10.1016/j.trc.2021.102974; received 23 Jul 2020, accepted 6 Jan 2021, online 3 Feb 2021; open access, CC BY 4.0
(p. 1). ETH Research Collection: handle 20.500.11850/451099, doi:10.3929/ethz-b-000451099, internal number 1575; the
item holds the published version (29 pp., `ab1575.pdf`) and a submitted version (40 pp.) (API record, 11 Dec 2026).
Funding: project SVI 2016/001, *Induced demand by automated vehicles*, commissioned by the Association of Swiss
Transport Engineers and Experts (SVI) and funded by the "Federal Road Administration of Switzerland" (Acknowledgements,
p. 22).

**Evidence basis.** Read in full (11 Dec 2026), local PDF
`data/literature/hoerl2021/hoerl2021_cost_covering_automated_taxi_zurich_ab1575.pdf`: the published version with a
Research Collection cover page. Text layer of all 30 PDF pages; the pages with formulas, tables and figures rendered and
read (pp. 2, 5–18, 23–26). The text layer loses the Greek letters and scrambles Table 1; the values below come from the
rendered page 7.

**Survey** (§3.2, p. 6).
- Place: canton of Zurich. Sample: 343 respondents. Year: not stated in the paper.
- Phase 1: socio-demographics and two regular trips, one below and one above 50 km, with the usual mode.
- Phase 2: 24 mode choice situations per respondent, with conventional modes (PT, private car, walk, bike) and automated
  modes (private automated car, individual and pooled automated taxi, automated feeder to train stations).
- Price and waiting-time levels were varied for all alternatives, including the individual automated taxi.
- Design (attribute levels, design type): not given; the paper refers to Hörl et al. 2019c (the SVI report) for the
  survey and for a fuller model with socio-demographics and attitudes.
- Weighting: Iterative Proportional Fitting to the national household travel survey (*Mikrozensus Mobilität und
  Verkehr*, BFS and ARE 2018; BFS: Swiss Federal Statistical Office; ARE: Federal Office for Spatial Development),
  trips starting or ending in the study area; attributes: household cars and income, person age and PT subscription,
  trip mode and Euclidean distance (p. 6).

**Model** (§3.2, eqs. 3–9, pp. 6–8; Table 1, p. 7).
- MNL with car, PT, bicycle, walk and AMoD. Private automated cars and pooled automated taxis are excluded (p. 6).
  Estimated with the R package Apollo (p. 8).
- Fit (Table 1): 343 individuals, 5,159 observations, 28 parameters, LL(0) −3,683.03, LL(final) −2,252.31, adjusted
  ρ² 0.381. 343 × 24 = 8,232 situations; the paper does not explain the gap to 5,159 (my arithmetic).
- Constants: PT is the reference, ASC_pt = 0 (Table 1).
- Distance and income enter as elasticities (eqs. 7–8): ξ_TD = (d/39 km)^λ_TD multiplies in-vehicle and travel times;
  ξ_CD = (d/39 km)^λ_CD and ξ_CI = (income/12,260 CHF)^λ_CI multiply the cost. d is the Euclidean distance; 39 km and
  12,260 CHF are the sample means (p. 8). The period of the income is not stated.
- One cost coefficient β_cost for all modes. Car cost: 0.27 CHF/km of driven distance. PT cost: from agent attributes,
  such as owning a GA, the Swiss annual pass for all PT (p. 8).
- Car (eq. 3): ASC_car + β_ivt,car·ξ_TD·x_ivt + β_work,car·x_work + β_city,car·x_city + β_cost·ξ_CD·ξ_CI·x_cost.
  x_work: the trip starts or ends at work; x_city: the trip starts or ends in the city of Zurich (p. 7).
- PT (eq. 4): in-vehicle time split into train (with ξ_TD), "other" (bus, tram or ferry on a route without a train, with
  ξ_TD) and "feeder" (bus or tram on a route with a train stage, without ξ_TD); transfer waiting time; access and egress
  time; headway; PT quality class B, C, D or none (A is the reference; the federal ÖV-Güteklassen, PT quality classes of
  ARE 2011); cost (pp. 7–8). Waiting, access, egress and headway carry no ξ_TD.
- Bicycle (eq. 5): ASC, travel time with ξ_TD, a term for age ≥ 60. Walk (eq. 6): ASC, travel time with ξ_TD.
- AMoD (eq. 9): ASC_AMoD + β_ivt,AMoD·ξ_TD·x_ivt + β_accessEgress,AMoD·x_ae + β_wait,AMoD·x_wait + β_work,AMoD·x_work
  + β_highAge,AMoD·[age ≥ 60] + β_cost·ξ_CD·ξ_CI·x_cost. Waiting has no ξ_TD.
- **Table 1 has no estimate for β_accessEgress,AMoD or β_highAge,AMoD**, although eq. (9) names them. The simulated
  service is door-to-door (p. 20), so access and egress time is zero there (my reading).
- Units are not printed. Time in minutes and cost in CHF reproduce Fig. 4: car 0.019/0.089 × 60 = 12.8 CHF/h at
  39 km, as in Fig. 4a (my arithmetic). Eq. (A.1) states its time threshold in minutes (p. 23).

**Coefficients** (Table 1, p. 7; "Rob." = robust; t-ratios against 0).

| Mode | Parameter | Estimate | Rob. s.e. | Rob. t |
|---|---|---|---|---|
| Car | ASC_car | 0.224 | 0.698 | 0.32 |
| | β_ivt,car | −0.019 | 0.010 | −1.88 |
| | β_work,car | −1.161 | 0.515 | −2.25 |
| | β_city,car | −0.459 | 0.621 | −0.74 |
| PT | ASC_pt | 0 (fixed) | – | – |
| | β_ivt,feeder | −0.045 | 0.029 | −1.55 |
| | β_ivt,other | −0.012 | 0.024 | −0.51 |
| | β_ivt,train | −0.007 | 0.006 | −1.22 |
| | β_transferTime,pt | −0.012 | 0.020 | −0.61 |
| | β_accessEgressTime,pt | −0.014 | 0.023 | −0.62 |
| | β_headway,pt | −0.030 | 0.018 | −1.67 |
| | β_ptQuality,B / C / D / None | −1.744 / −1.641 / −0.965 / −1.089 | 0.578 / 0.609 / 0.680 / 0.911 | −3.02 / −2.70 / −1.42 / −1.19 |
| Bicycle | ASC, β_tt, β_highAge | 0.152, −0.126, −2.659 | 0.769, 0.071, 0.974 | 0.20, −1.78, −2.73 |
| Walk | ASC, β_tt | 0.590, −0.046 | 0.879, 0.086 | 0.67, −0.53 |
| AMoD | ASC_AMoD | −0.061 | 0.747 | −0.08 |
| | β_ivt,AMoD | −0.015 | 0.010 | −1.53 |
| | β_wait,AMoD | −0.093 | 0.100 | −0.93 |
| | β_work,AMoD | −1.938 | 0.610 | −3.18 |
| Others | β_cost | −0.089 | 0.021 | −4.27 |
| | μ_SP | 0.942 | 0.155 | 6.06 |
| | λ_CI, λ_CD, λ_TD | −0.817, −0.221, 0.115 | 0.352, 0.078, 0.403 | −2.32, −2.84, 0.29 |
| | θ_referenceDistance, θ_referenceIncome | 39 and 12.260 (fixed; 39 km and 12,260 CHF in the text, p. 8) | – | – |

- μ_SP is not defined in the text. Against 1 its t-ratio is −0.37 (my arithmetic).
- Of the AMoD terms, only β_work,AMoD differs from zero at the 5 % level; ASC_AMoD is not identified (t = −0.08).
- The authors: the travel time parameters "are not significantly different from each other" (p. 8).

**Values of time** (eqs. 10–11, Fig. 4, pp. 8–9).
- VTTS (value of travel time savings) = (∂u/∂x_time)/(∂u/∂x_cost), eq. (10); VWTS (value of waiting time savings), the
  same for waiting time, eq. (11).
- At the reference income, the AMoD VTTS is below the private car's; it is close to the bus and well above the train
  (Fig. 4a, p. 8). The authors read this as a more comfortable ride. Steck et al. 2018 (Germany): 6.46 EUR/h AMoD
  against 7.22 EUR/h car (p. 8).
- AMoD waiting is valued "substantially" above PT transfer waiting and headway (Fig. 4b, p. 9).
- My arithmetic from Table 1 (CHF/h, reference income); in-vehicle values scale with (d/39)^0.336, waiting values with
  (d/39)^0.221, all with (income/12,260)^0.817. At 39 km the values match Fig. 4 as read.

| Euclidean distance | car | AMoD | PT bus/tram, no train | PT train | AMoD waiting | PT transfer waiting | PT headway |
|---|---|---|---|---|---|---|---|
| 3 km | 5.41 | 4.27 | 3.42 | 1.99 | 35.6 | 4.59 | 11.5 |
| 5 km | 6.42 | 5.07 | 4.06 | 2.37 | 39.8 | 5.14 | 12.8 |
| 10 km | 8.11 | 6.40 | 5.12 | 2.99 | 46.4 | 5.99 | 15.0 |
| 39 km | 12.81 | 10.11 | 8.09 | 4.72 | 62.7 | 8.09 | 20.2 |

- Ratios free of the cost scale, distance and income (my arithmetic): AMoD/car in-vehicle 0.79; AMoD/PT bus-tram 1.25;
  AMoD/train 2.14; AMoD waiting / PT transfer waiting 7.75; AMoD waiting / PT headway 3.1.
- AMoD waiting / AMoD in-vehicle: 6.2 at 39 km, 7.9 at 5 km, 8.3 at 3 km, because only in-vehicle time carries ξ_TD.

**How the model is used in the simulation** (§§3.3–3.4, Appendices A–B).
- MATSim with the discrete mode choice extension of Hörl et al. 2019a; no MATSim scoring (p. 20). Each iteration, 5 % of
  the agents choose new modes (p. 9). Choices are made per home-based tour, by a logit over mode chains with tour
  constraints (p. 23). The code is part of eqasim (p. 21, footnote 4).
- Calibration (App. A.2, p. 23): ASC_car changed "from 0.223" to −0.8, an offset of about 11 CHF; a walk penalty
  u′_walk = u_walk − exp(log(101)·x_tt,walk/θ) + 1, θ = 120 min (eq. A.1); road capacities adjusted (p. 24). Table 1
  prints 0.224, the text 0.223.
- **Car passenger was "not considered explicitly in the survey".** Its trips are kept fixed from the population
  synthesis (App. A.2, p. 24). The source gives no car-passenger weights.
- AMoD constraints (p. 10): both trip ends inside the operating area; Euclidean distance ≥ 0.25 km; predicted waiting
  time ≤ 15 min, else AMoD is not offered.
- Predicted waiting time: the mean observed wait per hexagonal zone (500 m outer radius) and 15-min bin of the last
  iteration, 10 min at the start (p. 10).
- Price: base fare b (0, 1 or 2 CHF) plus a distance fare that covers the fleet cost (eqs. 1–2, pp. 5–6); unit costs
  0.098 CHF/vkm, 0.375 CHF/trip, 33.30 CHF/vehicle/day from Bösch et al. 2018 (p. 5); a fixed 0.7 CHF for the first 25
  iterations (p. 10). Single passenger, door-to-door, no pooling and no rebalancing (pp. 19–20).

**Results that bear on the weights** (§4; five seeds per case, 10 % sample, p. 10).
- Demand peaks at about 4,000 vehicles; there the accepted mean wait is 4 min, the 90 % quantile under 7.5 min; 10 min
  at 1,000 vehicles, 2 min at 8,000 (Fig. 5, p. 11).
- At 4,000 vehicles AMoD reaches almost 20 % of the distance-based mode share; car loses up to 6 points, PT up to 7,
  active modes up to 5 (Fig. 11, p. 15). PT trips are lost mainly at 2–4 km (Fig. 10, p. 14).
- Zurich in Table 3 (p. 18): 0.50 CHF/km, 2,000 vehicles, 100,000 requests, 7 min; 0.75 CHF/km, 5,000, 125,000, 4 min;
  1.40 CHF/km, 8,000, 100,000, 2 min.

**Limits, as stated.**
- The travel time parameters are not significantly different from each other (p. 8).
- The survey asked about "generally long distances", so the short-distance fit needed adjustments (p. 23).
- No consistent way existed to translate survey-based choice models into MATSim scoring parameters (p. 4).
- Only mode choice; no departure-time or location choice; no penalty for being late (p. 20).
- No pooling, rebalancing, parking or charging; door-to-door pick-up (pp. 19–20). Policies not tested (p. 21).
- Run time 8–14 h per simulation, 1,627 h in total (App. B, p. 26). The Swiss input data are not open (p. 21).

**Relevance to our study (my reading).**
- The only Swiss source read so far with estimated weights for an individual automated taxi, in the same model family
  as ours (eqasim, Swiss MATSim, discrete mode choice).
- Its AMoD time and waiting weights rest on 343 respondents and are not significant at 5 %; its ASC is not identified.
  Ratios to the same source's car and PT weights are the robust content (see *Mapping to our model*).
- It names a fuller model and the survey description in Hörl et al. 2019c (the SVI report): next source.

### 2. The source's eqasim code: the model of entry 1 as the authors implemented it

**Bibliographic data.** Git history of this repository, inherited from upstream eqasim-java (the paper's code is
"part of the eqasim framework", entry 1, p. 21). Two project packages, all commits by Sebastian Hörl:
- `examples/src/main/java/org/eqasim/projects/dynamic_av/`: 4 Oct 2019 to 5 Feb 2020, last commit `0a4f09171`;
- `examples/src/main/java/org/eqasim/projects/astra16/`: 21 Mar 2020 to 21 Dec 2020, last commit `bd90109f8`; its
  second commit is "Switch to ASTRA 2018 parameters" (`b7c38ec21`, 27 Mar 2020);
- with the module `automated_vehicles/` (base AV estimator, predictor and parameters) at `bd90109f8`.

**Evidence basis.** Read in part (11 Dec 2026): the commit logs of both packages; at `bd90109f8` the files
`mode_choice/AstraModeParameters.java`, `mode_choice/AstraAvModeParameters.java`,
`mode_choice/estimators/AstraAvUtilityEstimator.java`, `mode_choice/predictors/AstraAvPredictor.java`,
`pricing/model/AstraAvCostModel.java`, the terms of `mode_choice/estimators/AstraPtUtilityEstimator.java`, and
`automated_vehicles/.../AvUtilityEstimator.java`, `AvPredictor.java`, `AvModeParameters.java`; at `0a4f09171` the files
`mode_choice/ProjectModeParameters.java` and `mode_choice/ProjectAvModeParameters.java` and their diffs; the file list
and the new `DrtUtilityEstimator` of commit `b6bd8eddf`; the authors of both packages (40 and 69 commits, all by
Hörl). Other files not read. Code shows what the authors implemented; it is not evidence of how the model was
estimated.

**The model of Table 1, with four decimals** (`AstraModeParameters.buildFrom6Feb2020()`,
`AstraAvModeParameters.buildFrom6Feb2020()`, `bd90109f8`).
- General: β_cost −0.0888; λ_CI −0.8169; λ_CD −0.2209; λ_TD 0.1147; reference distance 39 km; reference income 12,260.
- PT: α 0; transfer waiting −0.0124; access/egress −0.0142; feeder −0.0452; bus −0.0124; rail −0.0072; headway −0.0301;
  PT quality B −1.7436, C −1.6413, D −0.9649, none −1.0889.
- Car: α −0.8, with the comment "Original from fb model: 0.2235"; travel time −0.0192; work −1.1606; city −0.4590.
- Bicycle: α 0.1522; travel time −0.1258; age ≥ 60 −2.6588. Walk: α 0.5903; travel time −0.0457; threshold 120 min.
- **AV: α −0.0608; travel time −0.0150; waiting −0.0925; access/egress −0.0142; age ≥ 60 −2.6588; work −1.9377.**
- The AV access/egress value equals the PT one, and the AV age value equals the bicycle one. Table 1 has 28
  estimated parameters, and its rows count exactly 28 (my count), so eq. (9)'s access/egress and age terms have no own
  estimate. My reading: both are generic parameters shared with PT and bicycle; the paper does not say so.
- "fb model": my reading is a model by Felix Becker, the second author; the paper says only that it was estimated in
  Apollo (p. 8).

**Form and inputs as implemented.**
- `AstraAvUtilityEstimator`: α + β_tt·t·ξ_TD + β_wait·t_wait + β_cost·ξ_CD·ξ_CI·c + β_ae·t_ae + β_age·[age ≥ 60] +
  β_work·[work trip]: eq. (9). Field names fix the units: utility per minute (`_u_min`), cost in CHF (`_MU`).
- `AstraAvPredictor` adds 3 min (2 + 1) to the in-vehicle time, "for pickup and dropoff" (code comment). The paper does
  not mention this.
- `AvPredictor`: in-vehicle and waiting times from the AV route; access/egress = walk legs; Euclidean distance.
- `AstraAvCostModel`: price per trip + price per km × in-vehicle distance.
- `AstraPtUtilityEstimator`: rail and bus times carry ξ_TD, the feeder time does not, as in eq. (4).

**Earlier estimates in the same code** (`ProjectModeParameters`, `ProjectAvModeParameters`, `0a4f09171`; commit
`f62d3d09e` of 4 Oct 2019, "new choice model").

| Version | AV α | AV time | AV waiting | AV access/egress | AV age ≥ 60 | AV work | β_cost | λ_TD, λ_CD, λ_CI |
|---|---|---|---|---|---|---|---|---|
| `buildPrevious()` | −0.415 | −0.0277 | −0.0769 | −0.0751 | +0.574 | −0.785 | −0.0959 | −0.105, −0.34, −0.321 |
| `buildDefault()`, "4 Oct" | −0.080 | −0.016 | −0.097 | −0.015 | – | −1.919 | −0.089 | 0.088, −0.225, −0.826 |
| `buildFrom6Feb2020()` (= Table 1) | −0.0608 | −0.0150 | −0.0925 | −0.0142 | −2.6588 | −1.9377 | −0.0888 | 0.1147, −0.2209, −0.8169 |

- Same-model ratios (my arithmetic). AV/bus in-vehicle: 0.93, 1.14, 1.21. AV/car in-vehicle: 0.95, 0.84, 0.78. AV
  waiting / AV in-vehicle: 2.8, 6.1, 6.2 (without ξ_TD). AV waiting / PT transfer waiting: 6.1, 8.8, 7.5.
- In both older versions the AV access/egress value again equals the PT one (−0.0751; −0.015).
- `ProjectModeParameters.buildDefault()` later gained calibration offsets for walk, bicycle and car (commit `a5957c61b`,
  25 Nov 2019, "ASTRA params").

**Relevance to our study (my reading).**
- The code is the closest thing to a mapping already made. Commit `b6bd8eddf` (19 May 2021, Hörl) removed
  `AvUtilityEstimator` and added a `DrtUtilityEstimator` with the same five base terms; our core `DrtUtilityEstimator`
  has these terms too. The authors' project estimator added the source's other terms on top.
- The three versions from one survey show how unstable the AV weights are. The AV in-vehicle weight stays near the
  bus weight (0.93–1.21 of it); the waiting-to-in-vehicle ratio moves from 2.8 to 6.2.
- Do not carry the AV age term (−2.6588, about 30 CHF at the reference distance and income) without the estimation
  report: Table 1 has no such row, and the 4 Oct version has no age term.

## The survey and the model behind entry 1: sources identified, not read

Metadata and catalogue records only (checked 11 Dec 2026); nothing below is a finding about their content.

- **The survey.** SVI research project 2016/001, *Induzierter Verkehr durch autonome Fahrzeuge* (induced demand by
  autonomous vehicles). Federal research database ARAMIS, project SVI2016/001 (www.aramis.admin.ch, ProjectID 38227):
  1 Jul 2016 to 6 Feb 2019; approved cost 146,340 CHF; report number 1650. Its plan: stated choice experiments on
  automated taxis "in different sizes and service levels", with a representative sample, and the estimated models used
  in MATSim (project description, an HTML page, read in full).
- **The report.** Hörl, Becker, Dubernet, Axhausen 2019, *Induzierter Verkehr durch autonome Fahrzeuge: Eine
  Abschätzung*, UVEK/ASTRA research report 1650, published by VSS, 202 pp., German with summaries in French and English
  (TIB catalogue TIBKAT:1669603741; Research Collection handle 20.500.11850/346381, "Metadata only"). Entry 1 cites it
  for the survey design and a fuller model (p. 6). It is the primary source for the survey year, the attribute levels
  and the model with attitudes.
- **The estimation.** The code comment "fb model" (entry 2) and the authorship point to Felix Becker. His doctoral
  thesis: Becker 2020, *Multidimensional mobility behavior today and in a future with automated vehicles*, ETH Zurich,
  308 pp., CC BY 4.0, doi:10.3929/ethz-b-000455318. A search summary (not evidence) says it uses an SP survey in the
  canton of Zurich and reports values of travel time for automated modes.
- **Survey papers by the same authors** (Research Collection): Becker and Axhausen 2016, *Designing a stated
  preferences mode choice survey for the introduction of shared and pooled autonomous vehicles*, IVT working paper 1207
  (metadata only); Becker and Axhausen 2017, *Predicting the use of automated vehicles*, STRC 2017, 13 pp.,
  doi:10.3929/ethz-b-000130762; Becker and Axhausen 2018, *Predicting the use of automated vehicles for Zurich,
  Switzerland*, IATBR 2018 extended abstract, 7 pp., doi:10.3929/ethz-b-000297579.
- **Other versions of entry 1.** Hörl's doctoral thesis, *Dynamic Demand Simulation for Automated Mobility on Demand*,
  ETH Zurich 2020, 157 pp., doi:10.3929/ethz-b-000419837; the IVT working paper 1534 (Jul 2020, 27 pp.,
  doi:10.3929/ethz-b-000426751), which the Research Collection links as the previous version of entry 1. Not needed for
  the weights, unless the thesis gives the survey in more detail.
- **A later Swiss federal report with an overlapping author team:** Axhausen, Livingston, Hörl, Bruns, Fischer,
  Tasnády 2020, *Auswirkungen des automatisierten Fahrens, Teilprojekt 2: Verkehrliche Auswirkungen und
  Infrastrukturbedarf*, ASTRA 2018/002, report 1683, VSS, 270 pp., German (TIBKAT:1741709253; handle
  20.500.11850/453371, metadata only). Whether it uses the same choice model is not known; the commit "Switch to ASTRA
  2018 parameters" of the `astra16` code (entry 2) hints at a link.
- All full texts above are PDFs; no HTML full text was found. See *Needs a download*.

## Mapping to our model (my reading)

**Our forms at `6e20d2348`.**
- `DrtUtilityEstimator`: u = drt.alpha_u + drt.betaTravelTime_u_min·t_ivt + drt.betaWaitingTime_u_min·t_wait +
  betaCost_u_MU·(d/15 km)^λ_CD·c + drt.betaAccessEgressTime_u_min·t_ae. Times in minutes, linear; the cost term uses
  the generic betaCost_u_MU −0.1082 and λ_CD −0.5026 at 15 km (`calibrated_dmc_parameters.yml`). No ξ_TD, no income,
  no work or age term.
- `DefaultDrtPredictor`: t_ivt = the route's maximum travel time, t_wait = the maximum wait of the route constraints
  ("worst case", code comment); t_ae = walk legs; c from the DRT cost model (`ZeroCostModel` today).
- It has the five base terms of eqasim's former `AvUtilityEstimator`, which commit `b6bd8eddf` replaced by a DRT
  estimator (entry 2). The source adds ξ_TD, ξ_CI, work and age (eq. 9).
- Our PT: in-vehicle −0.4986·(t/10)^1.0, so −0.0499 per min; waiting −0.0974·t/10, so −0.0097 per min; access/egress
  −1.582·(t/10)^0.3411; cost as above, with lambdaCostIncome −0.0, so no income effect. Our car: −1.2092·(t/10)^0.8536.

**Two facts decide the mapping** (my arithmetic).
- Ratios of time weights within one model are free of the logit scale and of the cost coefficient. They carry from
  the source to our model as ratios.
- Absolute values of time do not carry cleanly. Our PT in-vehicle VTTS is 27.7·(d/15)^0.5026 CHF/h: 12.3 CHF/h at
  3 km, 3.6 times the source's bus value there (3.42 CHF/h). Our PT waiting is 0.195 of our PT in-vehicle weight; in
  the source, PT transfer waiting equals bus in-vehicle time (both −0.012).

**Candidates per term** (utility per minute; d = Euclidean distance; source values from Table 1).

| Term | Rule | Arithmetic | Value |
|---|---|---|---|
| In-vehicle | R1: source AMoD/bus ratio × our PT | 1.25 × −0.0499 (code values: 1.21×) | −0.062 (−0.060) |
| In-vehicle | R2: source AMoD/car ratio × our car marginal | 0.79 × −0.103 (t = 10 min) or × −0.114 (5 min) | −0.082 to −0.090 |
| In-vehicle | R3: source VTTS in our cost units | −(4.27/60)·0.1082·(3/15)^−0.5026 at 3 km | −0.017 (5 km −0.016; 10 km −0.014) |
| Waiting | W1: source AMoD waiting/in-vehicle × R1 | 8.3 (3 km) or 6.2 (39 km) × −0.062 | −0.52 to −0.39 |
| Waiting | W2: source AMoD waiting/PT transfer × our PT waiting | 7.75 × −0.0097 | −0.076 |
| Waiting | W3: source VWTS in our cost units | −(35.6/60)·0.1082·(3/15)^−0.5026 at 3 km | −0.144 (5 km −0.125; 10 km −0.103) |
| Access/egress | A1: our PT term, linearised | marginal at 5 min; average over 0–5 min | −0.085; −0.25 |
| Cost | C1: our generic cost term, unchanged | the source also uses one cost coefficient for all modes (eq. 9) | −0.1082·(d/15)^−0.5026 per CHF |
| Constant | K1: our PT constant + source difference | 0 + (−0.061 − 0) | −0.06 (not identified) |

- R1 keeps the source's ranking (robotaxi time 1.25 × bus) and our model's money scale. The robotaxi's implied VTTS is
  then 15.4 CHF/h at 3 km. R3 keeps the source's VTTS level instead: the robotaxi's time becomes 3.6 times cheaper,
  relative to PT, than in the source.
- R1 needs a choice of PT segment: our PT has one in-vehicle weight. The bus/tram ratio (1.25) fits city trips; with
  the train the ratio is 2.14, with the feeder 0.33.
- R2 depends on a reference time, because our car term is concave.
- W1 and W2 differ by a factor of 5 to 7: the two models value PT waiting very differently. W3 lies between them.
- The source's waiting weight is −0.093 with s.e. 0.100: its 95 % interval, −0.29 to +0.10, includes zero.
- Waiting means different things. In the survey it was a shown attribute (p. 6); in the source's simulation it was
  the mean observed wait per zone and 15-min bin (p. 10). Our predictor feeds the maximum wait, so any carried weight
  multiplies a larger number than the source assumed.
- Access/egress: the source has no own estimate (entry 2). For a door-to-door service the term is about zero.
- C1 needs no new number. The robotaxi then shares PT's money scale, as in the source.

**What cannot be carried** into `DrtUtilityEstimator` without a code change, or at all.
- The constant (K1). It is not identified (t = −0.08) and was never calibrated: the AMoD was absent from the baseline
  calibration (p. 23). Our pt.alpha_u is also 0, but our PT utility has terms the DRT form lacks (PT quality at origin
  and destination, densities, line switches). Equal constants do not give equal base utilities.
- The work term (−1.938; car −1.161; PT 0), the age term (entry 2), ξ_TD (λ_TD 0.115, t = 0.29) and ξ_CI.
- The SP scale μ_SP and the source's cost level (−0.089 at 39 km): they belong to the source's model only.
- Pooling: the source's AMoD carries one passenger, and pooled taxis are outside its model (p. 6). If our four-seat
  vehicles pool riders, the source says nothing on detours or shared rides.

## Inputs for the fallback (my reading)

**Our calibrated weights** (`data/zurich_scenario/calibrated_dmc_parameters.yml`, file of 2 Dec 2026) with the forms of
`SwissCarPassengerDetailedUtilityEstimator` and `SwissPtDetailedUtilityEstimator` at `6e20d2348`. Only terms the
estimators use are listed; T = t/10 with t in minutes (timeScale_min 10).

| Component | Car passenger (`cp.*`) | PT (`pt.*`) |
|---|---|---|
| Constant | −2.7428 | 0 |
| In-vehicle time | −2.0244·T^0.5342: −0.149/min at 5 min, −0.108 at 10, −0.078 at 20 (marginal) | −0.4986·T: −0.0499/min |
| Waiting | – | −0.0974·T: −0.0097/min |
| Access/egress | – | −1.582·T^0.3411: −0.085/min at 5 min (marginal) |
| Line switches | – | −0.1029·g(n, d); g with peak 7 km, amplitude 1.5488, shape 5.1684 |
| Cost | **no cost term** | −0.1082·(d/15)^−0.5026·c (income exponent 0) |
| Distance | −0.266·max(1 − d/5, 0); −0.03/km above 25 km | – |
| Trip history | previous trip by cp +2.7186; any earlier cp trip in the tour +1.6539 | – |
| Purpose, origin | destination home −1.0789, work −0.8292, education −1.4347, shop 0.0701, leisure 0.2338; origin home +0.37, work −0.2505 | – |
| Person | age and income curves; sex 0.2022; licence 0.0155; car-ownership ratio −0.5463; has car 0.2983 | – |
| Place | densities −2.3503·D; urban 0.0759; urban core −0.1655; region 0.2144 / −0.0039; canton Zurich −0.1804 | densities 1.1256·D; PT quality origin −0.4883·q^0.4172, destination −0.1125·q^0.3164 |

- D is the weighted density index of the destination (`Utils.getDensitiesAtDestination`); q the PT quality class, 0
  for A to 4 for none.
- Our cp in-vehicle weight is 2.2 times our PT one at 10 min and 3.0 times at 5 min (marginal; my arithmetic).
- cp has no cost term, so our model gives no cp value of time. With the generic cost coefficient, the cp marginal at
  10 min would be worth 26.7 CHF/h at 3 km, against 12.3 CHF/h for PT (my arithmetic; an assumption, not a model value).
- The cp constant and the trip-history terms describe riding with a household driver. A robotaxi has no such
  constraint (my reading).

**Evidence in the sources on where an automated taxi sits.**
- No read source has a car-passenger alternative: entry 1's survey left it out (p. 24).
- In-vehicle time: the AMoD weight lies between bus and car driver, 0.43 of the way from bus to car (Table 1; my
  arithmetic); its VTTS is below the car's, close to the bus's, above the train's (Fig. 4, p. 8). Across three
  estimates from the same survey: 0.93–1.21 × bus, 0.78–0.95 × car (entry 2).
- Steck et al. 2018 (Germany), carried by entry 1 (p. 8): AMoD 6.46 against car 7.22 EUR/h, a ratio of 0.89.
- Waiting: the AMoD waiting weight is 7.75 times the PT transfer-waiting weight and 3.1 times the headway weight (Table
  1); the authors conclude that waiting is what an operator must minimise (p. 9).
- Constant: the AMoD constant equals the PT reference within its error (−0.061, s.e. 0.747).
- Work trips: the AMoD penalty (−1.938) exceeds the car's (−1.161); PT has none (Table 1).

**Candidate rules** (not ranked; w is the weight on cp, 1 − w on PT; values per minute).
- **F1, component by analogy.** In-vehicle time from cp (the rider sits in a car and does not drive); waiting and
  access/egress from PT (the rider waits for a service); cost from the generic term (C1); constant from PT (K1).
  Basis: the robotaxi's attributes; the source's constant near PT's. Weak point: cp time is 2.2–3.0 times PT time,
  while the source puts the robotaxi at 1.25 times bus.
- **F2, convex combination per component**, with the cp time weight linearised at a reference time t_ref:
  β = w·m_cp(t_ref) + (1 − w)·(−0.0499); α = w·(−2.7428). Choices of w:
  - w = 0.43, the source's position of the AMoD between bus and car driver; the car driver stands in for the car
    passenger. In-vehicle −0.075 (t_ref 10 min) or −0.093 (5 min); constant −1.18;
  - w = 0.5, no evidence, symmetric: −0.079 or −0.100; constant −1.37;
  - w such that the time weight equals R1 (1.25 × PT): w = 0.21 at t_ref 10 min, 0.125 at 5 min.
- **F3, utility-level combination.** u_DRT = w·u_cp + (1 − w)·u_pt, evaluated with the robotaxi's times. Basis: none
  in the sources; a convention. Weak points: cp has no cost and has trip-history terms; it needs a new estimator.
- **F4, source ratios anchored to PT** (not an interpolation): R1, W1 or W2, C1, K1 of the mapping section. Basis:
  entry 1, Table 1.
- **F5, value-of-time bracket.** Set the robotaxi's VTTS between our PT value and a cp value built with the generic cost
  coefficient (12.3 to 26.7 CHF/h at 3 km). Basis: the source's ranking. Weak point: cp was not estimated with a cost.
- For the constant, every rule above gives a number without evidence behind it. The constant could instead be set
  by a calibration target, such as a robotaxi share (my reading).

## Answer for the main agent

- **Survey and model.** An SP survey in the canton of Zurich: 343 respondents, 24 choice situations each; an MNL with
  car, PT, bicycle, walk and an individual automated taxi, estimated in Apollo; 5,159 observations, adjusted ρ² 0.381
  (entry 1, §3.2, Table 1, pp. 6–8). The survey year and design are not in the paper; they are in SVI report 1650.
- **Robotaxi weights** (entry 1, Table 1, p. 7): constant −0.061 against PT = 0 (s.e. 0.747); in-vehicle −0.015/min,
  times (d/39 km)^0.115; waiting −0.093/min; work trip −1.938; one cost weight for all modes, −0.089/CHF times
  (d/39 km)^−0.221 and (income/12,260 CHF)^−0.817. Only the work term differs from zero at 5 %.
- **Terms without estimates.** Eq. (9) has access/egress and age ≥ 60 for the robotaxi; Table 1 has neither. The
  authors' code uses the PT access/egress value −0.0142 and the bicycle age value −2.6588 (entry 2, `bd90109f8`).
- **Scale-free ratios** (Table 1; my arithmetic). Robotaxi in-vehicle = 1.25 × bus/tram, 2.14 × train, 0.79 × car.
  Robotaxi waiting = 7.75 × PT transfer waiting; = 6.2 × robotaxi in-vehicle at 39 km, 8.3 at 3 km. Three estimates
  from the same survey give 0.93–1.21 × bus and waiting/in-vehicle 2.8–6.2 (entry 2).
- **Values of time** at the reference income (Fig. 4, p. 8; my arithmetic): robotaxi 4.3 CHF/h at 3 km and 10.1 at
  39 km; car 5.4 and 12.8; bus 3.4 and 8.1; robotaxi waiting 35.6 and 62.7.
- **No car passenger.** The survey did not include it; its trips stay fixed in the simulation (App. A.2, p. 24). No
  read source places a robotaxi relative to a car passenger.
- **Mapping.** Our `DrtUtilityEstimator` has the base terms of the authors' AV estimator (entry 2). Ratios carry; absolute
  values of time do not, because our PT value is 3.6 × the source's bus value at 3 km. Candidates per minute:
  in-vehicle −0.062 (1.25 × our PT), −0.082 to −0.090 (from car), −0.017 (source VTTS); waiting −0.39 to −0.52, −0.076
  or −0.144 (*Mapping to our model*).
- **Not carriable.** The constant: not identified, and never calibrated in the source's simulation (p. 23). Also the
  work and age terms, the distance factor on time and the income factor. The source's taxi is single-passenger, with
  pooled taxis excluded (p. 6). The source fed the mean predicted wait (p. 10); our predictor feeds the maximum wait.
- **Fallback inputs.** Our cp in-vehicle marginal is 2.2–3.0 × our PT one at 10–5 min; cp has no cost term; the cp
  constant is −2.7428, with trip-history terms of +2.72 and +1.65 (`calibrated_dmc_parameters.yml`; estimators at
  `6e20d2348`). Five candidate rules with their basis are in *Inputs for the fallback*.
- **Next reading.** Becker's 2020 thesis (the "fb model", first priority) and SVI report 1650 (the survey) are PDFs:
  see *Needs a download*.

## Needs a download

| Work | URL | Size | Why it is needed |
|---|---|---|---|
| Becker 2020, doctoral thesis, *Multidimensional mobility behavior today and in a future with automated vehicles*, ETH Zurich, 308 pp., CC BY 4.0 | https://www.research-collection.ethz.ch/bitstreams/053b3d6c-beeb-4f10-a7bb-bdc20d9ffc72/download | 7,736,139 bytes (repository record; HEAD gave no Content-Length) | Most likely the estimation report of the "fb model" (entry 2): the full specification, the shared parameters, the attribute levels and perhaps models with better precision. First priority. |
| Hörl, Becker, Dubernet, Axhausen 2019, *Induzierter Verkehr durch autonome Fahrzeuge: Eine Abschätzung*, report 1650, 202 pp., German | https://edocs.tib.eu/files/e01mr19/1669603741.pdf | 7,773,521 bytes, application/pdf (HEAD) | The survey description and the fuller model that entry 1 cites (p. 6): year, sample, design, levels, attitudes. The file name matches the TIB record TIBKAT:1669603741; its content is not checked. |
| Becker and Axhausen 2018, *Predicting the use of automated vehicles for Zurich, Switzerland*, IATBR 2018 extended abstract, 7 pp. | https://www.research-collection.ethz.ch/bitstreams/1494b7a0-fb10-4848-a2d8-246c2be01873/download | 171,698 bytes (repository record; HEAD gave no Content-Length) | A short account of the same survey and model; a cheap first check before the thesis. |
| Becker and Axhausen 2017, *Predicting the use of automated vehicles*, STRC 2017, 13 pp. | https://www.research-collection.ethz.ch/bitstreams/f637a2b4-5d37-48d3-8f68-c753f0f2bcca/download | 375,761 bytes (repository record; HEAD gave no Content-Length) | The pilot survey; lower priority. |
| Hörl 2020, doctoral thesis, *Dynamic Demand Simulation for Automated Mobility on Demand*, ETH Zurich, 157 pp. | https://www.research-collection.ethz.ch/bitstreams/8e9e84b8-d6f5-40a7-b2dc-36fe16ab04f2/download | 8,657,701 bytes (repository record; HEAD gave no Content-Length) | Probably repeats entry 1; read only if the two items above leave the survey unclear. |
| Axhausen et al. 2020, *Auswirkungen des automatisierten Fahrens, Teilprojekt 2*, report 1683, 270 pp., German | https://edocs.tib.eu/files/e01mr20/1741709253.pdf | 17,631,296 bytes, application/pdf (HEAD) | A Swiss federal study of automated driving with an overlapping author team; whether it holds robotaxi weights is not known (see the hint in entry 2). Lowest priority. |

- The ETH Research Collection also serves plain-text extractions of five of these works; the repository's permission
  check allows anonymous download of each (11 Dec 2026). They are files, so they are listed here and were not fetched:
  - Becker's thesis, `Dissertation_Druck_FB.pdf.txt`, 384,231 bytes:
    https://www.research-collection.ethz.ch/bitstreams/50a3a225-d57e-4fc8-a7ee-92851a687aef/download
  - report 1650, `ab1433.pdf.txt`, 561,659 bytes, although the item itself is "metadata only":
    https://www.research-collection.ethz.ch/bitstreams/ef957226-3dd5-43b0-8d44-e034c9e6c7bd/download
  - the IATBR abstract, 16,356 bytes:
    https://www.research-collection.ethz.ch/bitstreams/a35a3e2d-9b94-45dd-b9f3-0e78ea5fd2c1/download
  - the STRC paper, 25,836 bytes:
    https://www.research-collection.ethz.ch/bitstreams/ae0a8814-b8e1-4540-9e3a-ee0974684fec/download
  - Hörl's thesis, 297,853 bytes:
    https://www.research-collection.ethz.ch/bitstreams/e563b710-9793-4790-a3c5-cd0b6848d83c/download
- Text extractions lose tables and formulas, so the PDFs remain the sources for the coefficient tables.
