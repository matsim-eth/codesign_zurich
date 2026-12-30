# D5. Search algorithms when the noise changes from strategy to strategy

Status: done (30 Dec 2026). Read in full from its PDF file: W1 (23 pages, with its figures and appendices). Web
searches: 1, for bibliographic data only.

## Question

One run of the simulation takes hours, so a search has some hundred runs. Each strategy runs once, with its own random
seed. The noise of a run may differ from strategy to strategy.

- (a) Should a search run a strategy again, and how many times?
- (b) How should the final best strategy be chosen when the noise differs from strategy to strategy?
- (c) What happens to a search when the noise is high?
- (d) What does the work confirm, contradict or qualify in record D4 and in *The noise of a run*, a section of
  `search_method_options.md`?

Words:

- The *noise* is the random part of one run. A *replicate* is one more run of the same point with new random numbers.
- A *Gaussian process* (GP) is a statistical model that gives an estimate and its uncertainty at every point.
  *Kriging* is the prediction with a GP.
- The *range* of a function is its largest minus its smallest value.
- *Ranking and selection* names the statistical methods that find the best of a few given points with few runs.

## Works

| Code | Work | Basis |
|---|---|---|
| W1 | Jalali, Van Nieuwenhuyse, Picheny 2017, a comparison of six searches with a GP | read in full, all 23 pages |

## W1. Jalali, Van Nieuwenhuyse, Picheny 2017: six searches under a noise that changes

**Bibliographic data.** H. Jalali, I. Van Nieuwenhuyse, V. Picheny, *Comparison of Kriging-based algorithms for
simulation optimization with heterogeneous noise*, European Journal of Operational Research 261(1), 279–301, 2017,
doi:10.1016/j.ejor.2017.01.035 (issue number from a web search, 30 Dec 2026).

- File read: `jalali2017_kriging_simulation_optimization_heterogeneous_noise.pdf`, the publisher's version, 23 pages.
  The PDF is kept outside git. The pages below are those of the journal.
- Basis: read in full, all 23 pages, with the figures and the appendices A to F.
- The paper shows the errors of the searches as boxplots only, without numbers and without a test of significance. I
  measured the medians and the quartiles in the drawing commands of the PDF (502 boxplots). The 96 medians that appear
  in two figures agree to 0.0003. A result in percent below is such a value over the printed range of the function.

**Setting.**

- One decision-maker minimises one function f over a box. There is no other constraint (Eq. 1, §1, p. 279).
- Run j at the point x gives f(x) + ε_j(x). The noise ε_j(x) has the mean 0. Its variance changes with x (p. 279).
- The noise is independent between runs and between points (App. A, p. 293).
- The search chooses among a finite set of points, and the optimum is the best of them (§3.1, p. 283). Only very few
  points can be run (§3.4, p. 285).
- The model is stochastic kriging (record D4, W2), with a constant trend, a Matérn 5/2 kernel and maximum likelihood
  (§3.3, pp. 283, 285). It sees the mean of the runs at each point. Its noise there comes from the sample variance of
  these runs (App. A, p. 293).
- The steps (Fig. 1, p. 280): a first design; then the search, for some algorithms with extra replicates; at the end the
  *identification*. This last step returns one of the points already run (§2.1, p. 281).

**The six algorithms** (Table 2, p. 282; §2.2, pp. 281–283; settings in Table 6, p. 285).

Let q_β(x) be the β-quantile of the GP at x, and B the number of runs per step.

| Name | Next point | Runs per step | Final point | Needs the noise at all points |
|---|---|---|---|---|
| MQ | smallest q_0.1 | B at one point | smallest q_0.1 | no |
| SKO | largest augmented expected improvement | B at one point | smallest q_0.84 | yes |
| CKG | largest correlated knowledge gradient | B at one point | smallest prediction | yes |
| EQI | largest expected improvement of q_0.5 | groups of 10 at one point, while they pay | smallest q_0.5 | yes |
| TSSO | largest modified expected improvement | B, shared with old points | smallest sample mean | no |
| eTSSO | as TSSO | as TSSO, but B grows (Eq. 6) | smallest sample mean | no |

- MQ is the *minimum quantile* rule, the benchmark of the paper. SKO is *sequential kriging optimisation*, which the
  authors adapt to a noise that changes. CKG is the *correlated knowledge gradient*. EQI is the *expected quantile
  improvement*. TSSO is *two-stage sequential optimisation*, and eTSSO its extended form.
- MQ, SKO, CKG and EQI may return to an old point. TSSO and eTSSO always choose a new one.
- TSSO shares its runs by the *optimal computing budget allocation* (OCBA), a method of ranking and selection. Most runs
  go to points with a low sample mean and a high variance of this mean (§2.2.5, p. 282).
- SKO, CKG and EQI get the noise from its true law, applied to the prediction of f. For the inventory, a second kriging
  model of the sample variances gives it (§3.4, p. 285).

**The tests** (Tables 3–5, pp. 283–285).

| Function | Inputs | Range | Points to choose from | First design |
|---|---|---|---|---|
| Camelback | 2 | 7.3 | 1,000 | 20 points × 55 runs = 1,100 runs |
| Branin, rescaled | 2 | 6 | 1,000 | 20 points × 55 runs = 1,100 runs |
| Hartmann-6 | 6 | 3.3 | 10,000 | 60 points × 55 runs = 3,300 runs |
| Inventory: a simulated stock with two order levels | 2 | 8,584 | 1,000 | 20 points × 55 runs = 1,100 runs |

- *First design*: 10 points per input, spread over the box by a Latin hypercube, with 55 runs each (§3.3, p. 283).
- *Budget after it*: 550 runs (low) or 2,750 runs (high). B is 55, so this is 10 or 50 steps (§3.4, p. 285).
- *Total* (my arithmetic): 1,650 or 3,850 runs with 2 inputs; 3,850 or 6,050 runs with 6 inputs.
- *Level of the noise*: the standard deviation of one run, as a multiple of the range (Table 5; §3.4, p. 285):

  | Level | One run | Mean of 55 runs (my arithmetic) |
  |---|---|---|
  | light | 0.15 to 0.6 | 0.02 to 0.08 |
  | heavy | 1.5 to 6 | 0.2 to 0.8 |

- *Pattern of the noise*: normal law, with a standard deviation that is linear in f (§3.1, p. 283; App. B, Eqs. 10–11,
  p. 293). In the *best case* it is smallest at the optimum. In the *worst case* it is largest there (§3.4, p. 285).
- The inventory has its own noise. The paper gives no size for it and calls its pattern unknown (§3.4, p. 285).
- *Cases*: 24 for the three functions (level × pattern × budget × function), 2 for the inventory. Each search is
  repeated 100 times, and all algorithms start from the same data (§3.5, pp. 286–287).
- *Measure*: the *GAP*, the true f at the final point minus the true f at the optimum (§3.6, p. 287). With *perfect
  identification*, the last step returns the best of the points that were run (§4.3, p. 288).

**Results.** Smallest and largest median GAP of the six algorithms, in percent of the range (my measurement in
Figs. 7–10, C1, C2). The columns *perfect* assume perfect identification. The last two rows are my calculation with the
functions of Table 3 and uniform random points. *As many* means the first design plus one point per step: 30 or 70
points with 2 inputs, 70 or 110 with 6.

| Noise, pattern, budget | Camelback | perfect | Branin | perfect | Hartmann-6 | perfect |
|---|---|---|---|---|---|---|
| light, best case, low | 0.3–0.6 | 0.1–0.4 | 0.3–0.5 | 0.1–0.2 | 4–23 | 2–23 |
| light, best case, high | 0.1–0.3 | 0–0.1 | 0.2–0.3 | 0–0.1 | 0–19 | 0–19 |
| light, worst case, low | 1.2–2.2 | 0.3–1.1 | 0.8–1.7 | 0.2–0.3 | 4–26 | 2–26 |
| light, worst case, high | 1.1–1.2 | 0–0.3 | 0.5–1.2 | 0–0.2 | 0–24 | 0–23 |
| heavy, best case, low | 8–15 | 1.4–2.0 | 2.6–5.1 | 0.3–0.4 | 63–87 | 32–38 |
| heavy, best case, high | 5–13 | 0.3–1.5 | 2.5–4.9 | 0.1–0.4 | 58–85 | 27–35 |
| heavy, worst case, low | 14–20 | 2.0–2.1 | 5.1–7.4 | 0.3–0.5 | 53–78 | 32–37 |
| heavy, worst case, high | 14–17 | 1.0–2.1 | 4.9–6.1 | 0.1–0.5 | 39–66 | 21–35 |
| *One random point* | 28 | – | 11 | – | 88 | – |
| *Best of as many random points*, low; high | – | 2.6; 1.0 | – | 0.4; 0.1 | – | 34; 28 |

1. **The level of the noise matters most**, more than its pattern (§4.1, p. 287). In every case and for every algorithm,
   the median GAP with heavy noise is at least 2.6 times the one with light noise (my measurement).
2. **With heavy noise, more runs help little** (§4.1, p. 287). Five times more search runs lower the median GAP by 9 %
   in the middle case with heavy noise, and by 35 % with light noise (my measurement).
3. **With heavy noise and 6 inputs, no search gives a good final point** (my reading of Figs. 8 and 10). In the median,
   the final points lie 39 to 87 % of the range above the optimum. The best point that was run is about as good as the
   best of as many random points. So the search itself gained little. The authors, too, say that a high noise harms the
   search step (§4.3, p. 292).
4. **Noise that is largest at the optimum is usually worse** (§4.1, p. 287). TSSO and eTSSO are an exception on
   Hartmann-6 with heavy noise: 84 to 87 % in the best case, 39 to 55 % in the worst case (Fig. 8). My explanation: they
   take the smallest sample mean. In the best case the bad points have the largest noise, so they often have this mean.
5. **No algorithm is best everywhere** (§4.2, p. 287). SKO and CKG usually beat MQ; EQI does not (§4.2, p. 287; §5,
   p. 292). My count of the 24 cases by the median, where a difference below 0.2 % of the range is equal:

   | Against MQ | SKO | CKG | EQI | TSSO | eTSSO |
   |---|---|---|---|---|---|
   | better; equal; worse | 14; 6; 4 | 12; 5; 7 | 7; 7; 10 | 7; 6; 11 | 8; 7; 9 |

6. **The final choice loses much of what the search found** (§4.3, pp. 287–292). The table gives the share of the median
   GAP that perfect identification would remove (my calculation; median over the algorithms, patterns and budgets).
   Example: TSSO on Camelback, heavy noise, best case, high budget has 12.5 %, and 0.3 % with perfect identification.

   | Noise | Camelback | Branin | Hartmann-6 |
   |---|---|---|---|
   | light | 79 % | 79 % | 5 % |
   | heavy | 88 % | 92 % | 48 % |

7. **Choose by the model, not by the sample mean** (§4.3, p. 292; Figs. C3, E1, pp. 296, 298). The authors change only
   the final rule of TSSO, to the point with the smallest prediction of the GP. They find this almost always better.
   - My measurement in their 16 cases: the median is lower in 10, the 75th percentile in 13.
   - Heavy noise, best case, high budget: 12.5 → 7.7 % (Camelback) and 3.9 → 2.2 % (Branin).
   - Heavy noise, worst case: no gain. With the high budget, 13.7 → 14.0 % and 5.8 → 6.4 %.
8. **Searches that run more different points find better points.** Example: Hartmann-6, light noise, best case, high
   budget (medians, Figs. F3 and 10, pp. 300, 291):

   | | MQ | EQI | eTSSO | SKO | CKG | TSSO |
   |---|---|---|---|---|---|---|
   | different new points | 3 | 7 | 11 | 14 | 40 | 50 |
   | GAP with perfect identification | 19 % | 12 % | 1.6 % | 1.6 % | 0 % | 0 % |

   All 13 cases with the high budget show the same tendency (rank correlation of the two rows −0.74 to −1.00, my
   calculation). The authors give the number of points as one possible reason for the good search of TSSO (p. 292). The
   algorithms also differ in other ways.
9. **Replicates during the search do not help in general** (§4.3, p. 292). This holds for the OCBA of TSSO, and for EQI
   and eTSSO, which choose the number of runs as they go. With heavy noise EQI runs only 4 to 8 new points and eTSSO
   only 8, against 50 for TSSO (medians, high budget, Figs. F1–F3). The authors conclude: "None of the existing
   algorithms have an appropriate replication strategy" (§1, p. 281).
10. **Advice: end with ranking and selection** (§4.3, p. 292; §5, p. 292). It drops the bad points and finds a good one
    with few runs. The authors do not test it. Their argument: 10 steps with perfect identification beat 50 steps
    without it, for all algorithms on Camelback, Branin and the inventory. On Hartmann-6 they expect a gain with heavy
    noise only.
11. **Computing time** (Table 7, p. 287). One CKG search on Hartmann-6 takes about 24 hours, the other searches 17 to
    256 seconds.

**Limits that the authors name.**

- SKO, CKG and EQI know the noise much better here than in practice (§3.4, p. 285).
- No real method reaches perfect identification. It shows the largest possible gain (§4.3, p. 292).
- A good number of runs per point is hard to find when the optimum is unknown. More runs per point leave fewer points
  (§4.3, p. 292).
- Two questions stay open: how many runs to keep for the last step, and when to stop the search (§4.3, p. 292).

**My checks of the text against its figures.**

- The authors call Figs. 8 and 10 the same in most cases (p. 292). This holds for light noise only (statement 6).
- §5 (p. 292) says that all algorithms did worse in the worst case. Fig. 8 shows the exception of statement 4.
- The argument of statement 10 has one exception in the medians: CKG, Camelback, light noise, best case.
- The printed ranges are rough (my calculation from Table 3). On its printed domain, Camelback spans 6.77, not 7.3. On
  Hartmann-6 no GAP can exceed 3.02, which is 92 % of the printed range.

**What it does not cover.**

- One run per point: every point has at least 2 runs, and 55 in the first design.
- The effect of the number of runs per point: no algorithm is tested with two values of B.
- A constant noise, or a GP that assumes one: every model gets the noise of each point from its runs.
- The noisy expected improvement, on which the rules of our search build.
- Several objectives, a constraint other than the box, a second decision-maker, several runs at the same time.
- A simulator with more than 2 inputs: the inventory is the only one.

**Is the problem already solved?** No. The overlap is this: expensive noisy runs, few points, and a search with a GP. W1
has one objective and no follower. So it has no ε-best responses, no worst case over them and no sets of outcomes. Its
*worst case* is a pattern of the noise. The claim in `search_method_options.md` stands.

**Against record D4 and *The noise of a run*.**

- **Supported in part: no replicates during the search** (D4, (d)). See statements 8 and 9. But W1 tests neither one run
  per point nor a constant noise.
- **Supported as advice: new runs for the final policies** (D4, (d)). See statement 10. W1 gives no test and no number.
- **Confirmed: no work gives a minimum number of replicates.** The 55 runs are a choice (§3.3, p. 283).
- **Confirmed, with a scale: report the noise over the range** (D4, (c)). W1 sets its noise in this way (§3.4, p. 285).
  D4 also measures the noise against the standard deviation of the signal (C2). On that scale, a mean of 55 runs has 0.1
  to 0.7 with light noise and 1.2 to 6.9 with heavy noise (my calculation). C2 stops at 1.
- **Qualified: the two groups of the pilot, spare and scarce capacity** (D4, (c)). For W1 another contrast counts: the
  noise at the good points against the noise at the bad points (statement 4).
- **Supported in part: give the measured noise to the models** (D4, (d); *The noise of a run*). SKO and CKG know the
  noise at every point and usually beat MQ. EQI knows it too and does not.
- **Agrees: shared random numbers raise the error of a level** (D4, W2, statement 3; here §3.3, pp. 283, 285).
- **Right: record A3 on the noise settings of HRBO**, the search of Huo and others 2025 (near lines 282 and 504). W1 is
  the source of the two levels, 0.15 to 0.6 and 1.5 to 6 times the range, of the law linear in f, and of the two
  patterns (Table 5, p. 285; App. B, p. 293). The bound σ_c of HRBO is not in W1.

**Use for the study (my reading).**

- *The scale of W1 for our pilot.* One datum of the GP is mostly a mean of 55 runs in W1, and one run in our study. But
  we have 300 to 600 data, against at most 110 in W1. Suppose that only the total information counts: the variance over
  the number of runs. Then our searches match the 6-input cases of W1 as follows (rough, my arithmetic):

  | Noise of one of our runs, over the range | Case of W1 | Reading |
  |---|---|---|
  | about 3 to 24 % | light | the noise is not the main obstacle |
  | about 33 to 240 % | heavy | the search gains little over random strategies, and more runs help little |

- *If our noise is heavy*, first make one run less noisy, for example with a larger sample of the population or with the
  mean of several last iterations (D4, W3). Fewer knobs may help too. Replicates inside the search are not the remedy.
- *The ratio of the pilot looks worse than it is.* Six strategies have a smaller range than all strategies.
- *Final choice.* Our search takes the front and the ε-best responses from the posterior means. This agrees with
  statement 7. Never rank policies by the values of their single runs.
- *The reserve.* W1 supports it. But our reserve repeats only policies of the current front. A last step of ranking and
  selection compares all the good candidates, so also the policies just behind the front.
- *How many new runs?* W1 has no number. To see a difference δ_i between two policies at two standard errors, each needs
  about 8 (σ/δ_i)² runs, with σ the noise of one run: 2 runs if σ = δ_i/2, and 8 if σ = δ_i (my arithmetic).
- *Our answer is harder to identify.* W1 returns one point. We return a front, with a set of ε-best responses behind
  each policy. W1 gives no evidence for this case.
- *One constant noise in our GP.* W1 does not test it. If the pilot finds a noise that changes, follow D4: model it.
- *The rule that chooses the next run.* W1 gives no reason to change ours: none of its six rules is best everywhere.

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: the quote (p. 281); Table 5 and the budgets (p. 285); the smallest and the largest median with
  heavy noise in Fig. 8 (p. 289); what §4.3 says on replicates, on the changed final rule of TSSO and on ranking and
  selection (p. 292). Correct as recorded.
- The rows for random points on Hartmann-6 were calculated again with a separate script: 88 % for one random point, 34 %
  for the best of 70, 28 % for the best of 110. Same values.
- The conversion of the noise to our searches was repeated by hand: √(300/6,050) = 0.22 and √(600/3,850) = 0.39, so
  light noise is 0.15 × 0.22 = 3 % to 0.6 × 0.39 = 24 % of the range. Heavy noise is ten times this. Same values.

## Answer for the main agent

**In short** (my reading). W1 supports the plan of the study: different strategies during the search, the final choice
by the model, and new runs for the final policies. It contradicts nothing in D4. But it does not test one run per
strategy, and it gives no number of repeats.

**(a) Run a strategy again during the search?** W1 gives no reason to do so.

- The searches that ran more different points found better points (Figs. 9, 10, C2, D1, F1–F4; statement 8).
- The authors find the replicates of the six searches in general not helpful (§4.3, p. 292).
- *Limit*: four of the searches always use 55 runs per step. The authors chose this number to control the noise (§3.3,
  p. 283). It is not a result, and they never vary it.

**(b) How to choose the final strategy?** By the estimate of the GP, then with new runs of the best candidates.

- The smallest prediction beat the smallest sample mean in most cases (§4.3, p. 292; Figs. C3, E1; statement 7).
- With 2 inputs, perfect identification would remove 79 to 92 % of the median GAP (my calculation, statement 6).
- The authors advise to keep runs for a last step of ranking and selection. They leave its size open (§4.3, p. 292).

**(c) High noise?** It harms the search and the final choice (§4.1, p. 287; §4.3, p. 292).

- With 6 inputs and heavy noise, the median final point lies 39 to 87 % of the range above the optimum (Fig. 8). One
  random point lies at 88 %. Five times more search runs change little (§4.1, p. 287; statements 2 and 3).
- *Heavy* means 0.2 to 0.8 of the range for a mean of 55 runs. *Light* means 0.02 to 0.08 (§3.4, p. 285).

**(d) For the documents** (my advice).

- `search_method_options.md`, *The noise of a run*: add the scale of W1, statement 7, and the advice of statement 10.
- Noise pilot: keep the two groups of D4. In each group, include a strategy that looks good or lies near a limit.
  Report the noise of each output over its range, and read it on the scale of W1.
- `spec.tex`, *Search driver*: no change is needed. One choice stays open: whether the reserve also repeats policies
  just behind the front.

## Leads not read

Nothing below is a finding. W1 cites all of them except the last one.

- Picheny, Wagner, Ginsbourger 2013, *A benchmark of kriging-based infill criteria for noisy optimization*, Structural
  and Multidisciplinary Optimization 48, 607–626 (W1, p. 280). It has a constant, known noise and one run per visit. So
  it is the closest test of question (a). Open copy, not opened:
  https://hal.science/hal-00658212v1/file/benchmarkArticle.pdf.
- Boesel, Nelson, Kim 2003, *Using ranking and selection to "clean up" after simulation optimization*, Operations
  Research 51(5), 814–825 (W1, p. 292). The last step that W1 advises. It may give the size of our reserve.
- Hong, Nelson 2007, *Selecting the best system when systems are revealed sequentially*, IIE Transactions 39(7),
  723–734 (W1, p. 292). Ranking and selection inside each step of a search.
- Quan, Yin, Ng, Lee 2013, *Simulation optimization via kriging: a sequential search using expected improvement with
  computing budget constraints*, IIE Transactions 45, 763–780 (W1, p. 282). The source of TSSO.
- Picheny, Ginsbourger 2014, *Noisy kriging-based optimization methods: a unified implementation within the DiceOptim
  package*, Computational Statistics & Data Analysis 71, 1035–1053 (W1, p. 287). According to W1, its §4.3 treats the
  nearly singular matrices that repeated points can cause.
- Chen, Ankenman, Nelson 2012, *The effects of common random numbers on stochastic kriging metamodels*, ACM Transactions
  on Modeling and Computer Simulation 22(2), 7 (W1, p. 283). All our runs share the random numbers of the mode choice.
- *A tutorial on kriging-based stochastic simulation optimization*, arXiv:2502.05216 (web search, title only). A newer
  overview of the field, open access.
