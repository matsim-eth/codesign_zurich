# Reading record A3: Bayesian optimisation of simulation-based transport policies

Status (22 Dec 2026): done. Read in full: work 1 (Liu et al. 2019); work 2 (Huo et al. 2025, from the accepted
manuscript, a PDF; entry under *Entries from the downloaded PDFs (22 Dec 2026)*). Read in part: work 5 (Wang et al.
2024; all text, not the tables). Not read: works 3, 4, 6, 7 (PDF only or a bot check; under *Needs a download*). The
main session checked load-bearing claims of works 1, 2 and 5 in the sources: section *Checks by the main session
(22 Dec 2026)*.

- Topic: Bayesian optimisation (BO) and other surrogate-based searches over the decisions of a transport policy,
  when each evaluation is an expensive, noisy simulation run.
- Questions for each work: how many simulation runs it needed, for how many decision variables; how it treats
  noise (replications, a model of heteroscedastic noise); whether it has several objectives; whether an operator
  optimises its own decisions (a follower) or only travellers are simulated.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.
- Terms. BO: Bayesian optimisation. GP: Gaussian process. MoD: mobility on demand. UL / LL: upper level (leader) /
  lower level (follower). Notation of the study as in `read_B_bilevel_expensive.md`, lines 15-31: municipality
  x_M, operator x_O, profit Π, objectives F (k = 4), constraints G, BR_ε, W_ε, Q_ε, P_ε.

## Works

| # | Work | Why it is listed | Result |
|---|---|---|---|
| 1 | Liu, Bansal, Daziano, Samaranayake 2019, TR-C 105, 648-665 | BO of an MoD operator's fleet size and fare, with mode choice; carried by Dandl et al. 2021, §2.2 (record A) | read in full |
| 2 | Huo, Gu, Liu, Wang, Laporte 2025, Transportation Science 59(6), 1353-1374 | heteroscedastic noise in simulation-based transport problems (record A) | read in full (PDF round: accepted manuscript; entry under *Entries from the downloaded PDFs*) |
| 3 | Huo, Liu, Chen, Cheng, Meng 2023, TR-B 169, 1-28 | BO for congestion pricing (record A) | not read: CAPTCHA |
| 4 | Zhong, Gong, Zhou, Cheng, Xiao 2021, TR-C 125, 103002 | multi-objective active learning for congestion pricing (record A) | not read: bot checks |
| 5 | Wang, Xu, Zhang 2024 (online 2023), IEEE T-ITS 25(1), 884-895 | high-dimensional multi-objective BO on transport simulations (record A2) | read in part (all text, not the tables) |
| 6 | Rodríguez-Román and Ritchie 2020 (online 2018), TR-A 137, 485-503 | surrogate-based multi-objective toll design (record B, *Starting facts*) | not read: closed |
| 7 | Pinto, Hyland, Mahmassani, Verbas 2020 (online 2019), TR-C 113, 2-20 | bilevel transit network and shared autonomous fleet design (record A) | not read: closed |

Order: as in the prompt. The full texts did not change it; works 1, 2 and 5 could be read (work 2 from the downloaded
PDF, *Entries from the downloaded PDFs (22 Dec 2026)*).

## Entries

### Work 1. Liu, Bansal, Daziano, Samaranayake 2019: BO of an MoD operator's fleets and fares, with mode choice

**Bibliographic data.** Liu, Y., Bansal, P., Daziano, R. and Samaranayake, S. (2019). *A framework to integrate
mode choice in the design of mobility-on-demand systems*. Transportation Research Part C 105, 648-665.
doi:10.1016/j.trc.2018.09.022. Read: arXiv:1805.06094v4 [eess.SY], 7 Oct 2018 (v1 16 May 2018). Its front matter
says "Accepted manuscript for Transportation Research Part C", licence CC BY-NC-ND 4.0. All four authors at Cornell
University. I did not compare v4 with the version of record; locations are those of v4.

**Evidence basis.** Read in full: arXiv HTML v4 (`https://arxiv.org/html/1805.06094v4`), fetched and converted to
text (the text copy is not kept), 22 Dec 2026: abstract, §1-§5, Algorithm 1, Eqs. 1-13, Tables 1-8, reference
list. Figures 5, 6 and 9 seen in the browser pane, 22 Dec 2026 (axes and curves); the other figures: captions only.

**Problem.**
- One MoD operator runs three services: ride-hailing (capacity 1), ridepooling (capacity 4) and micro-transit
  (capacity 10) (§1; §4). Travellers choose among them and public transit by a multinomial logit (MNL) model,
  estimated from a stated-preference survey in New York City with 1,507 respondents (§2.1; Table 3).
- Five decision variables: the fleet sizes n_1, n_4, n_10 and the discount factors of the two shared services on
  the ride-hailing fare (the paper's γ_4, γ_10; not the study's tax rates) (§4; Eq. 11).
- One objective: the operator's profit, fares minus (leasing cost + driver salary) × fleet minus a cost per mile ×
  distance (Eq. 12; §3.2). The paper says that the framework could serve consumer surplus or vehicle miles
  travelled (VMT) (§3; §5), but it optimises only the profit.
- No leader optimises. A government tax of $2 per ride-hailing trip is one scenario: the operator's BO is run again
  under the tax and compared with no tax (§4.5; Table 8).
- One evaluation is an inner loop of simulated "days": mode choice; MoD simulation with the trip-vehicle assignment
  of Alonso-Mora et al. 2017 every 60 s (an integer linear program, Eq. 2) and rebalancing by a linear program
  (§2.2.1); attributes updated by exponential smoothing with β = 0.5 (Eq. 4). The loop stops when the mean change
  of the mode shares is below 0.01 (Eq. 5; §2.3). The objective is read at this equilibrium (§2; Fig. 1).
  Unserved requests go to transit, with a penalty multiplier c_m = 2 on the next day's utility (Eq. 3).
- Case: Manhattan taxi trips, 8-9 am on 6 May 2013; road network of 4,092 nodes and 9,453 edges; subway (§4).
- Constraints: a maximum waiting time Ω = 10 min and a maximum delay inside the simulator (§2.2.1; §4). No
  constraint at the level of the BO (my check).

**Method.**
- BO with a GP surrogate: zero mean, Matérn 5/2 kernel (Eqs. 6-8; §3.1). Acquisition: GP-UCB, the upper confidence
  bound with κ from Srinivas et al. 2009 and δ = 0.1 (Eqs. 9-10). EI (expected improvement) and PI (probability of
  improvement) are compared on the small case (§4.3; Fig. 5).
- Output: "the best y" observed (Algorithm 1, line 7). So the operator's answer is the best evaluated point.
- The GP of Eq. 6 has no noise term: the covariance of the observations is the kernel matrix K alone (my check of
  Eqs. 6-7).

**Budget and results.**
- Small case (10 % of the demand; three fleet sizes; discounts fixed): a full enumeration of 2,912 settings gives a
  best profit of 13,001; BO's best is 12,674, a gap of about 2.5 % (§4.3). Fig. 5: about 50 evaluations per BO run;
  UCB and EI reach their best after about 20 (my reading of the figure).
- Real-scale case (five variables): BO's best profit is 145,015, against 126,308 for random search with the same
  number of evaluations, +15 % (§4.3). Fig. 6: about 80 evaluations; BO's best changes little after about 50 (my
  reading of the figure).
- Each scenario of Table 6 and the tax case of Table 8 is a new BO run; their numbers of evaluations are not stated
  (my check).
- The time of one evaluation is not stated (my check: searched "minute", "hour", "second"). The system runs in
  Python 3.5 on one Intel Core i7 computer (§4). The inner loop ran 20 iterations in the convergence tests; the
  shares were stable after about 5 (§4.1).

**Noise.** The paper names simulation noise from the mode-choice prediction and from random factors such as the
initial vehicle locations (§3, item 3). The shares "fluctuate a little even after reaching equilibrium" (§4.1). No
replications and no noise model (my check of §3-§4).

**Several objectives.** No: profit only. VMT, the ratio of passenger miles to VMT, the mode shares and the tax
revenue are reported for the tax case (Table 8; §4.5).

**Guarantees and limits, as the source states them.**
- The equilibrium of the inner loop is shown only numerically; a proof is future work (§5).
- The optimal supply parameters are "very sensitive" to the parameters of the mode-choice model (§5).
- Without a term for the disutility of small discounts, BO set both discounts to 0, which the authors call
  unrealistic (§4.3). They add an assumed discount-factor function (Eq. 13; Table 5); the optimum then changes
  greatly, for example n_1 from 817 to 2,826 (Table 6).
- One operator; no competition (§1).
- My check of Table 8 against Tables 6-7: the "No tax" row has the decision variables and the mode shares of
  scenario 1, but the profit 145,015 of the case without a discount-factor function. Scenario 1's profit is
  122,838 (Table 6). The stated fall of profit under the tax, 30.5 % (§4.5), equals 1 − 100,748/145,015; against
  122,838 it would be 18.0 % (my arithmetic).

**Software.** Python 3.5 (§4). No code link (my check).

**For us (my reading).**
- It is the operator level of our problem, alone. Its operator knobs match ours: the fleet size per vehicle type
  (our N and vehicle type) and fare parameters (our f) (§4; Eq. 11).
- The municipality has one tax at two values, 0 and $2 per ride, each with its own BO run of the operator (§4.5).
  This is a nested search with an outer grid of two points: no search over the leader's decisions, one objective.
- Decision (1): the operator's answer is the best evaluated point of one BO run: no ε, no uncertainty, no tie rule.
  This is our fallback.
- Decision (2): the inner BO (GP-UCB over five operator variables) is the inner layer of a nested search without a
  shared model: each tax value gets a new search.
- Decision (4): about 80 evaluations for five operator variables at one policy (Fig. 6). With a separate inner
  search of that size per policy, 300 to 600 runs would cover only about 4 to 7 policies (300/80 ≈ 3.8; 600/80 =
  7.5; my arithmetic). This supports the shared profit model of decision (2).
- Noise: named, but not modelled and not replicated. The work gives no evidence on the cost of noise.
- Knob γ: a tax per ride is a form of T that `scoping.tex` does not list among its examples (fixed fee, fee per
  vehicle, rate per vehicle-km). Metrics: operator VMT, passenger miles per VMT, mode shares (Table 8).
- Operating cost: leasing per vehicle-day, scaled to the simulated hour by the share of daily demand (5.94 %),
  driver salary, and a cost per mile (§4).
- It does not solve our problem: one operator objective, no search over policies, no noise model, no constraints
  at the policy level.

### Work 2. Huo, Gu, Liu, Wang, Laporte 2025: heteroscedastic robust BO (not read)

**Bibliographic data** (repository record, not content). Huo, J., Gu, Z., Liu, Z., Wang, S. and Laporte, G. (2025).
*A heteroscedastic robust Bayesian optimization method for solving simulation-based transportation problems*.
Transportation Science 59(6), 1353-1374. doi:10.1287/trsc.2024.0840. Preprint on SSRN, doi:10.2139/ssrn.4772850.
The author order of the PolyU record (Huo, Gu, Liu, Wang, Laporte) differs from the order in the lead (Huo, Liu,
Gu, ...); the record's rights statement gives the PolyU order.

**Evidence basis.** Not read. Checked on 22 Dec 2026: no arXiv version (arXiv API, title words "heteroscedastic"
and "transportation": 0 results); the INFORMS HTML answers HTTP 403 to a script and a Cloudflare check ("Just a
moment...") in the browser pane, which I did not pass. The only open full text is the accepted manuscript, a PDF in
the PolyU repository (record `http://hdl.handle.net/10397/119238`, "Final Accepted Manuscript", open access). It is
listed under *Needs a download*. Nothing about its content is recorded here.

### Work 3. Huo, Liu, Chen, Cheng, Meng 2023: BO for congestion pricing and its instability (not read)

**Bibliographic data** (OpenAlex record, not content). Huo, J., Liu, Z., Chen, J., Cheng, Q. and Meng, Q. (2023).
*Bayesian optimization for congestion pricing problems: A general framework and its instability*. Transportation
Research Part B 169, 1-28. doi:10.1016/j.trb.2023.01.003 (ScienceDirect PII S0191261523000036).

**Evidence basis.** Not read. Checked on 22 Dec 2026: OpenAlex marks it closed access; no arXiv version (arXiv API);
ScienceDirect shows a CAPTCHA ("Are you a robot?") in the browser pane and answers HTTP 403 to a script; the
Bristol research portal, the only other location in OpenAlex, answers HTTP 403. Listed under *Needs a download*.

### Work 4. Zhong, Gong, Zhou, Cheng, Xiao 2021: active learning for multi-objective congestion pricing (not read)

**Bibliographic data** (OpenAlex record, not content). Zhong, S., Gong, Y., Zhou, Z., Cheng, R. and Xiao, F.
(2021). *Active learning for multi-objective optimal road congestion pricing considering negative land use
effect*. Transportation Research Part C 125, 103002. doi:10.1016/j.trc.2021.103002.

**Evidence basis.** Not read. Checked on 22 Dec 2026: OpenAlex marks it closed access; no arXiv version (arXiv API);
OpenAlex lists a submitted version in DTU Orbit (`https://orbit.dtu.dk/en/publications/78391cab-b169-49f6-9599-9c4cf80577d4`),
but Orbit answers HTTP 403 to a script and shows a Cloudflare check in the browser pane, which I did not pass.
Listed under *Needs a download*.

### Work 5. Wang, Xu, Zhang 2024: Block-MOBO, high-dimensional multi-objective BO

**Bibliographic data.** Wang, H., Xu, H. and Zhang, Z. (2024). *High-dimensional multi-objective Bayesian
optimization with block coordinate updates: Case studies in intelligent transportation system*. IEEE Transactions
on Intelligent Transportation Systems 25(1), 884-895, January 2024 (online 7 Feb 2023). doi:10.1109/TITS.2023.3241069.
Affiliation: Tsinghua University (all); Huawei Technologies (Zhang). The lead gave the year 2023, the online year.

**Evidence basis.** Read in part: the HTML full text of the version of record on IEEE Xplore
(`https://ieeexplore.ieee.org/document/10040106`), shown under the ETH licence in the browser pane, 22 Dec 2026:
abstract and §I-§V in full, with Algorithms 1-3, Eqs. 1-3, Definitions 1-2. Not seen: the contents of Tables I-IV
and of the figures (only captions are in the HTML), the footnotes, and the appendix with the mDTLZ results.

**Problem.**
- One decision-maker; an expensive multi-objective problem min F(x) with x ∈ R^D, D ≥ 10 (§II-A). No levels, no
  follower.
- The two "real-world" problems "in transportation system" are vehicle design problems: the car side impact
  problem (7 variables, 3 objectives, 10 constraints summed into a fourth objective) and the car cab design (11
  variables, of which 4 are random parameters, 2 objectives) (§IV-A-2). Their formulas come from the literature
  ([67], [71], [72]); no traffic or transport simulation is involved (my check of §IV).
- Synthetic tests: DTLZ, mDTLZ and WFG with 3 objectives and D = 10 to 50 (§IV-A-2; Tables II-IV, captions).

**Method.**
- Block-MOBO: at each iteration, d of the D variables are chosen at random (1 < d ≪ D) and modelled by a GP; the
  other D − d variables are copied from the best Pareto solution found so far, the "context vector" (§III-C;
  Algorithms 1-2). The value of d is not given in the text (my check).
- Scalarisation as in ParEGO: the augmented Tchebycheff function, or, with probability ε = 0.1, a rank by
  θ-dominance (§III-D; Algorithm 3; Definition 2; §IV-A-4). Acquisition: expected improvement on the scalar cost
  (Eqs. 1-3).
- GP: kriging (DACE predictor) with a Gaussian correlation function (§II-B).

**Budget and results.**
- Initial design N = 11D − 1 points by Latin hypercube sampling; stop after N + 200 evaluations; 300 evaluations for
  the two car problems; 30 independent runs per test (§IV-A-4). For D = 10 to 50, N + 200 is 309 to 749
  evaluations (my arithmetic).
- Car side impact: Bayesian methods beat random search, NSGA-II and SMS-EMOA at 300 evaluations; ParEGO has a
  slightly better hypervolume than Block-MOBO, with a longer CPU time (§IV-B-1; Fig. 3).
- Car cab design: the reference front came from evolutionary solvers with 40,000 evaluations (§IV-B-2). All BO
  methods give "many low-quality solutions" at 300 evaluations, and few final solutions are feasible (§IV-B-2).
- Synthetic tests: the text says that Block-MOBO beats the baselines, with exceptions: ParEGO on the non-separable
  DTLZ6 and DTLZ7, MOEA/D-EGO on DTLZ6, and MOEA/D-ASS at D = 10 (§IV-B-3). I did not see the tables.
- Limit stated: convergence holds for separable problems; non-separable ones need further study (§IV-B-3; §V).

**Noise.** The only noise in the text is the error term ε(x_i) ~ N(0, σ_i²) of the kriging model (§II-B). The car
cab design draws four parameters from normal distributions (§IV-A-2); the text does not say whether an evaluation
is repeated (my check). No simulator noise is treated.

**Several objectives.** Yes: 2 to 4 objectives. Constraints are summed into one extra objective (§IV-A-2).

**Software.** The PlatEMO platform (§IV-A-4). No code link in the text read (my check).

**For us (my reading).**
- The lead (record A2, from Cortina §6.1) presents it as multi-objective BO on simulation-based transport problems
  with many variables. The full text does not support this: its "transportation" cases are analytic car-design
  benchmarks (§IV-A-2).
- Decision (2): one idea is reusable if our knobs grow: optimise a random block of the knobs and fix the others at
  the best known policy. Its evidence is on cheap, noise-free, separable test functions only.
- Decision (4): the budgets, 300 to 749 evaluations with initial designs of 11D − 1 points, are of the same order as
  our 300 to 600 runs, but for a one-level problem.
- Constraints as a summed objective: this differs from our G, which must hold at every ε-best response.
- It does not solve our problem: one level, no operator, no simulator noise.

### Work 6. Rodríguez-Román and Ritchie 2020: surrogate-based multi-objective toll design (not read)

**Bibliographic data** (OpenAlex and UC Irvine ITS records, not content). Exact reference, found on 22 Dec 2026:
Rodríguez-Román, D. and Ritchie, S. G. (2020). *Surrogate-based optimization for multi-objective toll design
problems*. Transportation Research Part A 137, 485-503. doi:10.1016/j.tra.2018.11.014 (online 3 Dec 2018, hence
"2018" in Gu and Saberi, p. 32). I could not open Gu and Saberi's reference list (ar5iv has no HTML of
arXiv:2011.11892); the match rests on authors, year, title and topic.

**Evidence basis.** Not read. OpenAlex marks it closed access; the UC Irvine ITS page links only to the DOI; no
arXiv version. The first author's PhD thesis (UC Irvine, 2015, *Designing environment-oriented pricing and traffic
rationing schemes for travel demand management*) is an open PDF on eScholarship; whether it holds the same method
is not checked. Both are listed under *Needs a download*.

### Work 7. Pinto, Hyland, Mahmassani, Verbas 2020: joint design of transit networks and shared autonomous fleets (not read)

**Bibliographic data** (OpenAlex record, not content). Pinto, H. K. R. F., Hyland, M. F., Mahmassani, H. S. and
Verbas, I. Ö. (2020). *Joint design of multimodal transit networks and shared autonomous mobility fleets*.
Transportation Research Part C 113, 2-20. doi:10.1016/j.trc.2019.06.010 (online 22 Jun 2019; the lead gave 2019).

**Evidence basis.** Not read. OpenAlex marks it closed access; the UC Irvine ITS pages of the article and of its
TRB 2019 conference version link only to the DOI; no arXiv version (arXiv API). Listed under *Needs a download*.

## Entries from the downloaded PDFs (22 Dec 2026)

### Work 2 (PDF round). Huo, Gu, Liu, Wang, Laporte 2025: heteroscedastic robust BO (HRBO)

**Bibliographic data.** Huo, J., Gu, Z., Liu, Z., Wang, S. and Laporte, G. (2025). *A heteroscedastic robust
Bayesian optimization method for solving simulation-based transportation problems*. Transportation Science 59(6),
1353-1374. doi:10.1287/trsc.2024.0840. Read: the accepted manuscript ("This is the Pre-Published Version", p. 1), from
the PolyU repository (record `http://hdl.handle.net/10397/119238`; file
`https://ira.lib.polyu.edu.hk/bitstream/10397/119238/1/Huo_Heteroscedastic_Robust_Bayesian.pdf`, 2,820,382 bytes),
stored as `data/literature/huo2025/huo2025_heteroscedastic_robust_bo.pdf`. 60 pages: the article (pp. 1-50) and its
supplemental material, Appendices A-E (pp. 51-60). Huo and Gu are co-first authors; Liu is the corresponding author.
Affiliations: Southeast University (Huo, Gu, Liu); The Hong Kong Polytechnic University (Wang); HEC Montréal and
University of Bath (Laporte) (p. 1). I did not compare it with the version of record. Locations are PDF pages; the
manuscript's printed page numbers are one higher (PDF p. 9 shows "10").

**Evidence basis.** Read in full, 22 Dec 2026: the text layer of all 60 pages (`pdftotext -layout`): abstract, §1-§5,
acknowledgement, references, Appendices A-E (Algorithms 1-3, proofs of Propositions 2-4, the M/M/1 experiments). The
text layer garbles the equations, so I read them on rendered pages 9, 10, 14, 15, 16, 20, 21, 23, 24, 26 and 36.
Tables 1-5 and E-1 from the text layer; Table 3 checked on the rendered p. 32. Figures 1, 3, 6, 7 and 8 seen as
images. Figures 2, 4, 5, 9-12 and E-1 to E-3: captions and the text that describes them only.

**Problem.**
- One decision-maker. min_x E[f(x, ξ)] subject to VAR[f(x, ξ)] ≤ σ_c² and bounds on each x_i; x is continuous, in
  R^d (Eqs. 1-3, p. 9). Notation: y(x) = E[f(x, ξ)], r(x) = VAR[f(x, ξ)] (p. 9).
- Proposition 1 restates it as min_x max_{θ ≥ 0} E[f] + θ(VAR[f] − σ_c²) (Eqs. 4-5, p. 10; proof cited to Zhang
  2017). My reading: this is the Lagrangian form of the constrained problem; "robust" means the bound on the variance.
- ξ holds only the simulator's own randomness, such as driver behaviour and route choice. Network and OD demand are
  fixed; there are no implementation errors (p. 10). Given x, f is assumed normal, because it is an average over all
  agents (central limit theorem) (p. 9).
- Heteroscedastic noise: the variance of the output "varies across the design space" (p. 2). Fig. 1 (p. 2) plots
  the total travel cost of a congestion-pricing simulation against a toll rate of 0.1 to 1.9 $. The 2σ band narrows
  as the toll grows (my reading of the figure). The simulator and the number of replications are not stated.
- Three test problems:
  - The one-dimensional Griewank function with added Gaussian noise. The noise's standard deviation varies linearly
    with the objective: light (15 % to 60 % of the range R_f) or heavy (150 % to 600 %); lowest at the optimum ("best
    case") or highest there ("worst case"). σ_c = 0.35 R_f (light) or 3.5 R_f (heavy) (Eqs. 46-48; Table 1;
    pp. 27-28). The runtime test also uses d = 2 to 20 (Fig. 7, p. 35).
  - A continuous network design problem (CNDP) in the inner city of Suzhou, in the microscopic simulator SUMO: 8,176
    nodes, 22,778 directed links, OD demand from licence-plate recognition data of 11 Oct 2021 (p. 37). Five knobs:
    the free-flow speeds of five main roads. Objective: mean travel time per traveller plus an investment cost per
    traveller (w_1 = 1, w_2 = 1/300,000); variance bound σ_c² = 100; a 30-minute peak (8:30-9:00) with 5 minutes of
    warm-up (Eqs. 51-54, pp. 36-37). The lower level, a simulation-based dynamic traffic assignment, is a black box
    inside the upper level (p. 37).
  - A variant of the M/M/1 queue: one knob, the service rate μ; 250 customers a day; σ_c² = 0.1. An enumeration with
    5,000 replications per point gives μ* = 1.72 and an optimal cost of 8.25 (Appendix E, pp. 57-58).
- One objective and one constraint in every test. No follower optimises: the travellers of the CNDP are inside the
  simulator.

**Method (HRBO, §3).**
- Two Gaussian processes, fitted separately: one for y(·), one for log r(·) (§3.1, pp. 12-15). Kernel: radial basis
  function; prior mean "typically" 0 (p. 14).
- Each sample point x_i gets m_i replications (p. 14). The GP of y takes the posterior mean of y(x_i) as the datum
  and the posterior variance τ̃²_{y,i} as the noise of that point: a diagonal matrix Λ_n in Eqs. (10)-(11) (p. 14).
  The GP of log r does the same with the posterior of log r(x_i) (Eqs. 13-15, p. 15).
- Posterior at one point (§3.3):
  - "Non-informative": prior ∝ 1/r. Then y | data ~ N(f̄, r/m) and r | data ~ Inverse-Gamma((m − 1)/2, S_m/2), with
    S_m the sum of squared deviations from the sample mean f̄ (Eqs. 27-29, p. 20).
  - "GP-based": the GP's prediction at the point is the prior. The posterior mean of y weighs f̄ and the GP mean μ_y
    by their precisions (Eq. 31, p. 21). The posterior of r needs Metropolis-Hastings sampling (Eq. 32, p. 21).
  - A Kolmogorov-Smirnov test of the first replications against draws from the GP's prediction chooses between the
    two (§3.3.3, pp. 21-22).
  - The reason: the usual noise estimate r̂/m ignores the error of r̂ itself, which is large with few replications
    (p. 19).
- Acquisition (§3.2): expected improvement (EI) over ỹ*, the observed objective of the best feasible point, subject
  to a chance constraint P(r(x) ≤ σ_c² | D_n) > 1 − ε_EI (Eqs. 18-21, p. 16). Optimised in two stages: a penalty
  search for start points outside the "flat" areas where EI is near 0, then a feasible-direction method (Zoutendijk);
  a random point if no start point is found (Eqs. 22-26, pp. 17-19; Algorithm 1, p. 51).
- Allocation of replications (§3.4; Algorithm 2, p. 52):
  1. Replicate the new point until its feasibility is decided at level 1 − ε_r, P(r < σ_c²) > 1 − ε_r or
     P(r > σ_c²) > 1 − ε_r, or until a maximum m_max (Eqs. 35-36, p. 23). Without a decision at m_max, the posterior
     mean decides: the point is infeasible if r̂ > σ_c², and feasible otherwise (Algorithm 2, line 6, p. 52; added on
     29 Dec 2026).
  2. If it is feasible, compare it only with the incumbent x* (Proposition 2, p. 24). Replicate both until
     P(y_new < y*) > 1 − ε_y or the reverse (Eqs. 37-38, p. 24).
  3. Split the replications of each step by Eq. (45): (m_1 + m_1^p)/(m_2 + m_2^p) = (r̂_1/r̂_2)^{1/2}, where
     m^p = r̂/σ_y² is the worth of the GP prior in replications (p. 26). My reading: replications in proportion to
     the noise standard deviation, the classical rule for comparing two means.
  4. m_1 is fixed per step, and m_max caps the total. Telling apart two close points "is often unnecessary" (p. 26).
- Stopping: a budget, a target value, or an unchanged best over several iterations (Algorithm 3, p. 53).
- Seeds: a two-level random number generator gives every method the same sequence of simulation seeds, for a fair
  comparison (p. 27).

**Budget and results.**

| Experiment | Replications per point | Replications per optimisation run | Repeats | Location |
|---|---|---|---|---|
| GP accuracy, Griewank | 50, at 20 points | 1,000 | 10 per scenario | p. 29 |
| EI variants, Griewank | 50; 6 initial points | 1,000 (20 points) | 10 | p. 31 |
| Allocation, Griewank | 50 at 6 initial points; then 20 to 150 (adaptive) or 50 (fixed) | 1,800 | 5 per scenario | pp. 32-33 |
| CNDP, SUMO | HRBO 10 to 50; benchmarks 15; 5 initial points | 450 | 10 per method | p. 40 |
| M/M/1 | not stated | 200, 300 or 400; with stopping rules, mean 335 (HRBO) and 810 (CBO) | 10 | pp. 58-59 |

- GP accuracy: the adaptive posterior has the lowest mean squared error in scenarios 1-3, the GP-based one in
  scenario 4. The error rate of the feasibility test is 0.13 to 0.18 for the proposed GPs, against 0.58 to 0.64 for
  a log-variance GP without the Bayesian step (Table 2, p. 30).
- Acquisition: the two-stage method reached a local optimum of EI for 83 % of the samples; a genetic algorithm and
  random search, 65 % to 81 % (Table 3, p. 32).
- Allocation: adaptive and fixed replication perform alike at 300 to 800 replications; the adaptive rule is better at
  medium and high budgets "across almost all test cases" (pp. 33-34). My reading of Fig. 6(c) (p. 33): in scenario 3
  the fixed rule ends with a slightly smaller gap at 1,800.
- CNDP, HRBO against BO without the variance bound, after 450 replications: objective about 622 with variance about
  71, against 615 with variance 146 (p. 38). Each design re-run 250 times: mean travel time 604 s against 597 s, and
  "at least a 3.5%" more traveller utility under two utility models with a value of reliability (pp. 38-40).
- CNDP against three benchmarks, 10 runs of 450 replications each; final solutions re-evaluated with 100 replications
  (p. 41). Feasible final solutions: HRBO 5, constrained BO (CBO) 0, a response-surface method (RSM) 1, Taguchi with
  kriging (TKM) 3. Mean objective of the feasible ones: 620.3, none, 635.2, 628.6 (Table 4, p. 41). Share of the
  replications spent on feasible points: 53 %, 46 %, 19 %, 51 % (Table 5, p. 44).
- M/M/1 with stopping rules: 10 of 10 feasible final solutions for HRBO and CBO; mean error 0.13 against 1.53, with
  335 against 810 replications (Table E-1, p. 59).
- Overhead: HRBO's own computation takes about 1,000 s per optimisation run, plain BO 21 s: about 1.4 s more per
  replication (pp. 34-35).
- The time of one SUMO run is not stated (my check: searched "minute", "hour", "second"). The simulated period was cut
  to 30 minutes because "thousands of simulations" were needed (p. 37).

**Noise.** The core of the paper. The noise variance changes with the knobs; it is estimated from replications,
modelled by a GP on log r, and given to the GP of y as a per-point noise term (§3.1; §3.3). The variance is also a
constraint (Eq. 2), read as travel-time reliability (pp. 38-39).

**Several objectives.** No. One objective; the variance enters as a constraint.

**Guarantees and limits, as the source states them.**
- No convergence result for HRBO as a whole (my check of the whole text). Propositions 1-4 cover the reformulation, the
  choice between the new point and the incumbent, and the allocation rule (pp. 10, 24-26; Appendices B-D).
- Suited to 1 to 20 variables; above 30, dimension reduction or other methods (§5, pp. 44-45). My check: accuracy is
  tested only at d = 1 (Griewank, M/M/1) and d = 5 (CNDP); d = 2 to 20 appear only in the runtime test (Fig. 7,
  p. 35).
- One implicit constraint; several constraints are future work (§5, p. 45).
- The identification of feasible solutions is "a potential area for enhancing HRBO" (p. 43).
- My checks:
  - Proposition 2, step (A7) (p. 55): a joint probability is written as a product of two probabilities that both
    involve y(x_b). This needs independence, which is not stated. With independent posteriors, the two events are
    positively correlated, so the product is a lower bound, and the claim still holds.
  - Eq. (15) (p. 15) writes h̃_0(x, x) where the prior covariance κ̃_0(x, x) is meant (compare Eq. 11, p. 14).
  - P. 59 cites "Table 5" for the numbers of Table E-1, and gives 41.5 % for 335/810 = 41.4 % (my arithmetic).
  - The reference list gives Gu et al. 2024 as Transportation Science 58(4):685–918 (p. 47); the lead row of this
    record gives pp. 860-875 (OpenAlex).

**Software.** Not stated; no code link (my check).

**For us (my reading).**
- It does not solve the study's problem: one objective, one decision-maker, continuous knobs, no optimising follower.
- The noise pilot:
  - Fig. 1 (p. 2) shows a traffic simulator whose output variance changes strongly with a toll rate. In the CNDP, two
    designs had variances of about 71 and 146 (p. 38). So the pilot should measure the seed noise at several knob
    settings spread over the space, not at one. Record D2 (*Answer*, item 11) gives the same advice from another work.
  - A variance estimated from few seeds is itself uncertain (p. 19; Eq. 29, p. 20). For normal outputs, its relative
    standard error is (2/(m − 1))^{1/2}: about 71 % with 5 seeds, 47 % with 10, 32 % with 20 (my arithmetic). A GP on
    the log variances pools the settings, as HRBO does (Eqs. 13-15, p. 15).
  - HRBO assumes normal outputs because they are averages over many agents (p. 9). The study's Π, F and G are also
    aggregates. The pilot can test normality across seeds, for example with the Kolmogorov-Smirnov test that HRBO
    uses (p. 22).
- Replications in the search: HRBO spends 10 to 50 runs per point on the CNDP (p. 40). With 10 seeds per point, 300
  to 600 runs give 30 to 60 points (my arithmetic). That is too few for a search over policies and operator answers.
  Replication belongs to the pilot and to the check of the final front, not to every point.
- The BoTorch loop (decisions 2 and 3):
  - HRBO's GP takes each point's variance as a known noise term (Eqs. 10-11, p. 14). BoTorch accepts known variances
    as `train_Yvar`, and has no heteroskedastic model "out of the box" (record D, *Models*, *Noise*).
  - HRBO's second GP, on log r (Eqs. 13-15, p. 15), fills that gap. Fitted to the pilot's seed variances, it could
    give `train_Yvar` for single-seed runs at new knob settings (my inference; not tested in any work read).
  - The authors name LogEI and LogConstrainedEI (Ament et al. 2023) as a remedy for the "flat" areas of EI that their
    two-stage optimiser handles (§5, p. 45). qLogNEI and qLogNEHVI belong to that family (record D). This supports
    decision 3.
- The constraints G and the search result: under noise, feasibility read from few runs is unreliable. Even HRBO's
  final solutions were feasible in only 5 of 10 runs when re-evaluated with 100 replications; CBO's in none (Table 4,
  p. 41). This supports a probability-of-feasibility threshold for G and a reserve of runs to confirm the final
  policies (record D2, *Answer*, item 12; record C3, *Answer*, "re-evaluate the reported policies").
- Decision 1: HRBO caps the replications spent on two close points, because telling them apart "is often
  unnecessary" (p. 26). The ε-rule follows the same logic for the operator's profit: answers within ε of the best are
  not told apart.
- Decision 4: the transport case used 450 runs for one objective, five knobs and one level (p. 40); the queue, 335 runs
  for one knob (Table E-1, p. 59). These single-level budgets are of the order of the study's whole budget. They
  confirm that 300 to 600 runs leave little room for replication.
- Metrics: travel-time reliability (range, variance and skew of the mean travel time across seeds; pp. 38-39) is a
  possible municipality metric. It needs many seeds per policy: 250 per design here (p. 38).

## Checks by the main session (22 Dec 2026)

- In the sources: Liu et al. 2019 (arXiv HTML v4), Table 6 and Table 8 (the "No tax" row pairs scenario 1's
  decisions with the profit 145,015), §4.3 (145,015 against 126,308, +15 %), §4.5 (a $2 tax per ride-hailing trip;
  profit −30.5 %), Eq. 6 (covariance K alone, no noise term), Fig. 6 (x-axis to about 80 evaluations; BO's best flat
  after about 50); Wang et al. 2024 (IEEE Xplore, ETH licence), §IV-A-2 (benchmarks: car side impact, car cab design,
  DTLZ, mDTLZ, WFG). All hold.
- PDF round: Huo et al. 2025, Table 4 (p. 41: HRBO 5 feasible final solutions of 10, the other methods 0, 1 and 3;
  each final solution re-run 100 times). Holds.

## Answer for the main agent

1. **Not solved in the works read.** Three of seven works were read: Liu et al. 2019 (in full), Huo et al. 2025 (in
   full, *Entries from the downloaded PDFs (22 Dec 2026)*) and Wang et al. 2024 (all text, not the tables). None has a
   municipality that searches several objectives against an operator's best response (Huo et al.: item 14). Four
   works are PDF-only or behind a bot check (*Needs a download*).
2. **Liu et al. 2019 is the operator level alone.** BO with GP-UCB over five operator variables (three fleet sizes,
   two fare discounts), profit only (§3.2, Eq. 12; §4). Full scale: about 80 evaluations; +15 % profit over random search
   (§4.3; Fig. 6). Small case: within 2.5 % of a 2,912-point enumeration after about 50 evaluations (§4.3; Fig. 5).
3. **Its policy layer is a grid of two.** A $2 tax per ride is compared with no tax by a new operator BO for each
   value (§4.5; Table 8). Decision (2): at about 80 runs per inner search, 300 to 600 runs give about 4 to 7
   policies. This supports the shared profit model (my arithmetic).
4. **Decision (1).** Liu et al. take the best evaluated point as the operator's answer (Algorithm 1, line 7): our
   fallback, with no ε and no uncertainty.
5. **Noise is treated only by Huo et al. 2025 among the works read** (its entry, *Noise*, §3.1 and §3.3). Liu et al.
   name the simulation noise (§3, item 3), but their GP has no noise term (Eqs. 6-7) and they run no replications.
   Wang et al. treat no simulator noise. Decision (4): Liu et al. and Wang et al. give nothing to size replications;
   Huo et al. 2025 does (item 14).
6. **The operator's answer depends strongly on the mode-choice model.** Liu et al. call the optimum "very
   sensitive" to the mode-choice parameters (§5). Without an assumed disutility of small discounts, both discounts
   went to 0 (§4.3); with it, the ride-hailing fleet grew from 817 to 2,826 (Table 6). For us: the people's knobs ω
   can move BR_ε strongly (my inference).
7. **A defect in Liu et al. (my check).** Table 8's "No tax" row pairs scenario 1's decisions and shares with the
   profit of another case (145,015 instead of 122,838, Table 6). The stated 30.5 % fall of profit under the tax
   (§4.5) would be 18.0 % against scenario 1 (my arithmetic).
8. **The lead on Wang et al. does not hold.** Its "transportation" cases are analytic car-design benchmarks (car side
   impact, car cab design), not transport simulations (§IV-A-2). Record A2 (from Cortina §6.1) described it as BO
   on simulation-based transport problems.
9. **Block-MOBO, an option if our knobs grow.** Wang et al. model a random block of d variables and fix the others at
   the best Pareto point found so far (§III-C). Evidence: cheap, noise-free test functions; convergence only for
   separable problems (§V). Decision (2) unchanged for about 10 knobs or fewer (my reading).
10. **Budgets read.** Liu et al.: 50 to 80 evaluations, 3 to 5 variables, one objective (Figs. 5-6). Wang et al.:
    300 to 749 evaluations, 7 to 50 variables, 2 to 4 objectives, initial designs of 11D − 1 points (§IV-A-4).
    Neither has an optimising follower, so neither tests the split of the budget between levels. Decision (4)
    unchanged.
11. **Constraints.** Neither work has constraints at the policy level. Wang et al. sum their constraints into an
    extra objective (§IV-A-2); our G must hold at every ε-best response.
12. **Decision (3) unchanged.** Liu et al. use their own Python code, with no code link (§4); Wang et al. use
    PlatEMO (§IV-A-4). Neither uses BoTorch.
13. **Knob γ.** A tax per ride is a form of T that Liu et al. evaluated (§4.5); `scoping.tex` lists other example
    forms (fixed fee, fee per vehicle, rate per vehicle-km).
14. **(PDF round) Huo et al. 2025 does not solve the problem, but it shapes the noise pilot.** One objective, one
    decision-maker, no optimising follower (§2; §4). The noise of a traffic simulator can change strongly with a toll
    rate (Fig. 1, p. 2), so the pilot should replicate seeds at several knob settings, not at one. A variance from m
    seeds has a relative standard error of (2/(m − 1))^{1/2}, 47 % with 10 seeds (my arithmetic). HRBO pools the
    settings with a GP on the log variance (Eqs. 13-15, p. 15). Its replications per point (10 to 50 runs on the SUMO
    case, p. 40) would leave only 30 to 60 points of 300 to 600 runs: replicate in the pilot and for the final front
    only (my arithmetic and reading).
15. **(PDF round) Huo et al. 2025 and the BoTorch loop.** HRBO gives each point's variance to the GP as a known noise
    term (Eqs. 10-11, p. 14): BoTorch's `train_Yvar` (record D). A GP on the log variance could predict `train_Yvar`
    where no replicates exist (my inference). The authors name LogEI (Ament et al. 2023) as the remedy for the flat
    areas of EI (§5, p. 45), the family of qLogNEI and qLogNEHVI: decision 3 unchanged. Under noise, feasibility is
    often misjudged: 5 of 10 HRBO final solutions were feasible on re-evaluation, 0 of 10 for constrained BO (Table 4,
    p. 41). This supports a probability threshold for G and a reserve of runs to confirm the final policies. Budgets
    of one level: 450 runs for five knobs (p. 40), 335 for one (Table E-1, p. 59); decision 4 unchanged.

## Leads not read

Metadata or a citing source only; nothing below is a finding.

| Lead | Where seen | Why it may matter | Access |
|---|---|---|---|
| Gu, Li, Saberi, Liu 2024, *Simulation-based robust and adaptive optimization method for heteroscedastic transportation problems*, Transportation Science 58(4), 860-875, doi:10.1287/trsc.2023.0485 | web search for work 2, 22 Dec 2026; authors and pages from OpenAlex | the title names heteroscedastic noise in simulation-based transport problems: decisions (2) and (4) | OpenAlex: closed; INFORMS shows a bot check; no open copy found on 30 Dec 2026 |
| Liu, Jiang, Azevedo 2020, *Bayesian optimization of area-based road pricing*, arXiv:2012.11047v1 | web search for work 3, 22 Dec 2026 | the arXiv abstract names BO of area- and distance-based pricing with an agent-based simulation as the evaluation function: a municipality's pricing searched by BO over a simulator; decisions (2) and (4) | arXiv (open; HTML not checked) |
| Liu, Jiang, Seshadri, Ben-Akiva, Azevedo 2024, *Contextual Bayesian optimization of congestion pricing with day-to-day dynamics*, TR-A 179, 103927, doi:10.1016/j.tra.2023.103927 | web search for work 3, 22 Dec 2026; data from the IDEAS record | contextual BO may treat scenario parameters such as our people's knobs ω; day-to-day dynamics as in MATSim iterations: decision (2) | not tried |
| Djavadian and Chow 2017a, *An agent-based day-to-day adjustment process for modeling "mobility as a service" with a two-sided flexible transport market*, TR-B 104, 36-57 | Liu et al. 2019, §1 and reference list | an MoD operator that adjusts day by day inside an agent-based simulation (§1 of Liu et al.): another way to obtain the operator's answer; decision (1) | not tried |
| Ankenman, Nelson, Staum 2010, *Stochastic kriging for simulation metamodeling*, Operations Research, issue 2, 371-382 (Huo et al.'s list gives no volume) | PDF round: Huo et al. 2025, pp. 12-13 and 19; reference list p. 46 | the standard GP for replicated simulations whose noise varies by point; HRBO builds on it and criticises its point estimate of the noise (p. 19). Decision (2) (noise model) and the seeds per pilot point | no open copy found on 30 Dec 2026; its conference version of 2008 is read in full in record D4, W2 |
| Chen, He, Xiong, Zhu, Zhang 2019, *A Bayesian stochastic kriging optimization model dealing with heteroscedastic simulation noise for freeway traffic management*, Transportation Science 53(2), 545-565 | PDF round: Huo et al. 2025, p. 4; reference list pp. 46-47 | a GP with heteroscedastic noise, applied to toll rates and message signs on freeways in a traffic simulator (Huo et al., p. 4). Decision (2) and the noise pilot | not tried |
| Tay and Osorio 2022, *Bayesian optimization techniques for high-dimensional simulation-based transportation problems*, TR-B 164, 210-243 | PDF round: Huo et al. 2025, pp. 4, 7 and 17; reference list p. 49 | BO for transport simulators with many decision variables (Huo et al., p. 4). Decision (2), if the knobs grow beyond about 10 | not tried |

Jalali, Van Nieuwenhuyse, Picheny 2017 (EJOR 261(1)), the source of HRBO's noise settings (Huo et al., p. 28), is
already a lead of record D2.

## Needs a download

Rows in the order of value (my ranking, from the leads and the titles). One row is open access. The other four
are Elsevier articles, expected under the ETH licence (not checked). Huo et al. 2025 was downloaded and read in the PDF
round (22 Dec 2026), so its row is removed. ScienceDirect showed a CAPTCHA in the browser
pane, and answered HTTP 403 to a HEAD request for each of the four PDF links (`.../pii/<PII>/pdfft`), so their
sizes are not known.

| Work | URL | Size (HTTP HEAD, 22 Dec 2026) | Access | Why it is needed |
|---|---|---|---|---|
| Pinto, Hyland, Mahmassani, Verbas 2020, TR-C 113, 2-20 (version of record) | https://doi.org/10.1016/j.trc.2019.06.010 (PII S0968090X18317728) | not known (HTTP 403) | ETH licence expected (not checked) | record A (from Dandl et al. §2.2): a bilevel design with mode choice and fleet service at the lower level; it may give the budget and the treatment of a fleet's answer in a simulation-based bilevel design. Bears on decisions (1) and (2). |
| Zhong, Gong, Zhou, Cheng, Xiao 2021, TR-C 125, 103002 (version of record; a submitted version is listed in DTU Orbit) | https://doi.org/10.1016/j.trc.2021.103002 (PII S0968090X21000346) | not known (HTTP 403; Orbit also 403) | ETH licence expected (not checked); the Orbit copy may be open | the title names multi-objective road pricing by active learning; record A lists it as the earlier multi-objective BO of the group of Liu et al. 2024 (Cities). Bears on decision (2) (several objectives of the municipality). |
| Rodríguez-Román and Ritchie 2020, TR-A 137, 485-503 (version of record) | https://doi.org/10.1016/j.tra.2018.11.014 (PII S0965856417313654) | not known (HTTP 403) | ETH licence expected (not checked) | record B (from Gu and Saberi, p. 32): surrogate-based multi-objective toll design: a municipality with several objectives, searched with surrogates. Bears on decision (2). |
| Huo, Liu, Chen, Cheng, Meng 2023, TR-B 169, 1-28 (version of record) | https://doi.org/10.1016/j.trb.2023.01.003 (PII S0191261523000036) | not known (HTTP 403) | ETH licence expected (not checked); no open copy found on 30 Dec 2026 | the title names an "instability" of BO for congestion pricing; it may say how a GP behaves on traffic simulations. Bears on decision (2). Lower priority than Huo et al. 2025, the same first author's later work on noise (my ranking, from the titles). |
| Rodríguez-Román 2015, PhD thesis, UC Irvine (open alternative to the Rodríguez-Román and Ritchie row; relation not checked) | https://escholarship.org/content/qt7249s6jm/qt7249s6jm.pdf | 2,092,732 bytes, application/pdf | open access (eScholarship) | only if the article cannot be obtained; its chapters may hold an earlier version of the same method (title only). |
