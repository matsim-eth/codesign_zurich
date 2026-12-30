# D4. The noise of a simulation run: how to measure it and when to run a point again

Status: done (30 Dec 2026). Read in full from their PDF files: W1 (34 pages), W2 (conference version, 9 pages) and W3
(20 pages). The journal version of W2 was not read. Web searches: 4, for bibliographic data only.

## Question

One run of the simulation gives one noisy sample of the outputs of a strategy. The search fits a Gaussian process (GP)
to these samples: a statistical model that gives an estimate and its uncertainty at every point. A run takes hours.

- (a) When is it better to run the same point again (a *replicate*), and when a new point? Which criterion, with which
  formula and hypotheses? How many replicates does an estimate of the noise variance need?
- (b) How large is the noise of a run of MATSim, the transport simulator of the study?
- (c) What follows for our noise pilot: how many strategies, how many seeds per strategy, which quantities to report?
- (d) What follows for the search, which runs each strategy once and assumes a constant noise in the GP?

Words: the *signal* is the expected output as a function of the point. The *noise* is the random part of one run. The
*spread* is the standard deviation of an output across random seeds (`phase_1/spec.tex`, *Acceptance of the pilots*).

## Works

| Code | Work | Basis |
|---|---|---|
| W1 | Binois, Huang, Gramacy, Ludkovski 2019, *Replication or exploration? Sequential design for stochastic simulation experiments* | read in full, all 34 pages |
| W2 | Ankenman, Nelson, Staum 2008, *Stochastic kriging for simulation metamodeling* (conference version) | read in full, all 9 pages; the journal version of 2010 was not read |
| W3 | Horni, Charypar, Axhausen 2011, *Variability in transport microsimulations investigated for MATSim: preliminary results* | read in full, all 20 pages |

## W1. Binois, Huang, Gramacy, Ludkovski 2019: replication or exploration

**Bibliographic data.** M. Binois, J. Huang, R. B. Gramacy, M. Ludkovski, *Replication or exploration? Sequential
design for stochastic simulation experiments*, Technometrics 61(1), 7–23, 2019, doi:10.1080/00401706.2018.1469433
(volume, pages and DOI from a web search, 30 Dec 2026).

- File read: `binois2019_replication_or_exploration_arxiv1710.03206.pdf`, arXiv:1710.03206v2 of 25 Jan 2019, 34 pages.
  The PDF is kept outside git. The pages below are those of this file.
- Basis: read in full, all 34 pages, with appendices A and B (gradients and kernels). The journal version was not
  compared with it.

**Setting.**

- One run gives Y(x) = f(x) + noise. f has a GP prior with mean zero and kernel (covariance function) k. The noise is
  Gaussian, independent from run to run, with mean zero and variance r(x) (§2.1, p. 3).
- *Homoskedastic* noise: r is constant. *Heteroskedastic* noise: r changes with x.
- N runs lie at n ≤ N different points x̄_1, …, x̄_n. The point x̄_i has a_i ≥ 1 runs, its *replicates* (§2.1, p. 4).
- The aim is a model that is accurate on the whole domain D ⊂ R^d (§1, p. 2). The aim is not an optimum.
- The runs are chosen one at a time (§2.2, p. 5). Batches of runs are left for later research (§6, p. 24).

**Statements.**

1. **Means are enough.** The GP on the n averages, with the noise r(x̄_i)/a_i, gives the same predictions as the GP on
   the N single runs. The cost falls from O(N³) to O(n³) (§2.1, p. 4; from Binois, Gramacy, Ludkovski 2016).
2. **Criterion.** The integrated mean-square prediction error (IMSPE) is I_N = ∫_D v_N(x) dx, where v_N(x) is the
   posterior variance of f(x), without the noise of a new run (Eq. 2, p. 4). It depends on the points, not on the
   outputs (p. 5).
3. **Value of one more run.** Let K_n = (k(x̄_i, x̄_j) + δ_ij r(x̄_i)/a_i), w(x, x') = ∫_D k(x, z) k(x', z) dz and
   W_n = (w(x̄_i, x̄_j)).
   - I_N = ∫_D k(x, x) dx − tr(K_n⁻¹ W_n) (Lemma 3.1, Eq. 3, p. 7).
   - Again at the old point x̄_k: I_{N+1}(x̄_k) = I_N − tr(B_k W_n), with
     B_k = (K_n⁻¹)_{·,k} (K_n⁻¹)_{k,·} / (a_k (a_k + 1)/r(x̄_k) − (K_n⁻¹)_{k,k}) (Lemma 3.2 and Eq. 7, p. 8).
   - At a new point x̃: Eq. 5, p. 8.
4. **When to run a point again** (Proposition 3.1, Eq. 8, p. 9). A replicate minimises I_{N+1} if, for every x̃ ∈ D,
   r(x̃) ≥ [k(x̃)ᵀ K_n⁻¹ W_n K_n⁻¹ k(x̃) − 2 w(x̃)ᵀ K_n⁻¹ k(x̃) + w(x̃, x̃)] / tr(B_{k*} W_n) − v_n(x̃),
   where x̄_{k*} is the best old point, k(x̃) = (k(x̃, x̄_i))_i and w(x̃) = (w(x̃, x̄_i))_i.
   - Hypotheses: the kernel, its parameters and the function r are known. The authors call this unrealistic (§2.1,
     p. 3). r may be constant or not.
   - The condition concerns the noise at the **new** points: a replicate wins when every new point is noisy enough.
   - Example (Fig. 1, p. 5; kernel in Appendix B.1, p. 30): 5 points, signal variance 1. The threshold lies between
     about 3 and 6 times the signal variance (read from the figure).
5. **Constant noise.** The condition can also hold for a constant r. But "replication in homoskedastic processes is
   most often at the edges of the input space" (§3.1, p. 9). It depends strongly on the design. The right level of
   replication is then a question for the whole domain, with a slightly higher level at the edges (§6, p. 24).
6. **Noise level.** Replicates are worth more as the ratio of signal to noise falls (§2.2, p. 5, credited to Wang and
   Haaland 2017; §6, p. 24). They show the noise directly, without the signal (§1, p. 2).
7. **Looking ahead** (§3.3, pp. 10–12). With a horizon h ≥ 1, the rule compares h + 1 sequences of the next h + 1 runs,
   each with one new point, and takes the first step of the best one. h = 0 compares the best new point with the best
   old one. h = −1 looks for a new point only (§4.3, p. 15). A larger h gives more replicates in the final design; the
   authors call this link weak (p. 12). Two rules set h: *Target* keeps n/N near a chosen ratio (Eq. 13, p. 15);
   *Adapt* draws h from the replicates that statement 9 finds missing (Eq. 15, p. 16).
8. **Noise model** (§4.1, pp. 12–13). A second GP models the log of r. All parameters of both GPs come from one joint
   maximum likelihood (the parameter values that make the data most probable). The R package is hetGP. Stochastic
   kriging (W2) uses the empirical variances instead; so it needs a minimum number of replicates. W1 gives no number
   for it.
   - A constant r, assumed for simplicity when the noise is not constant, can give worse predictions (§2.2, p. 6).
9. **Share of the runs among given points** (Eq. 14, p. 16, credited to Ankenman, Nelson, Staum 2010):
   a_i ≈ N √(r(x̄_i) K_i) / Σ_j √(r(x̄_j) K_j), with K_i = (K_n⁻¹ W_n K_n⁻¹)_{ii}. The points must be given. If every
   point first gets the same number of runs, a quiet point may already have more than it needs (p. 16; Fig. 3, p. 17).
10. **Precision of a variance from m runs at one point** (§4.2, p. 14). Take the mean of the squared deviations from the
    mean of the GP. Under Gaussian noise, m times this estimate over the true variance has a χ² law with m degrees of
    freedom. The log of the estimate has the variance Ψ₂(m/2), with Ψ₂ the trigamma function. The estimate exists even
    for m = 1.
    - My arithmetic: the standard deviation of the log variance is 2.2 for m = 1, 0.70 for 5, 0.47 for 10, 0.32 for 20.
11. **Small designs.** With few points, the maximisation of the likelihood can stop at a poor local solution. The
    authors start it again now and then from other values (§4.2, p. 14).

**Experiments.** RMSE is the root mean-square error of the predicted mean. The score judges the mean and the variance
together; a higher score is better (§5, pp. 16–17).

| Test | Setting | Result | Location |
|---|---|---|---|
| One known function of one input | noise variance (1.1 + sin 2πx)²; 500 runs; one design per rule | RMSE 0.081 and 0.082 with few replicates (h = −1 and 0; n/N = 0.98 and 0.41); 0.012 to 0.025 for the six other rules (n/N = 0.12 to 0.36) | §5.1, Fig. 4, pp. 17–18 |
| 1,000 random functions of one input | 200 runs; signal-to-noise ratio 1 on average; the log of the noise variance has a standard deviation of 7 | next table | §5.2, Fig. 5, pp. 18–19 |
| Epidemic model, 2 inputs | 10 points, then up to 500 runs one by one; 30 repeats; noise from zero to very large | RMSE almost the same for all rules; best scores with the most replicates (n/N near 0.2) | §5.3, Figs. 6–7, Table 1, pp. 19–22 |
| Inventory model | 500 to 2,000 runs; 30 repeats; higher signal-to-noise ratio | few replicates win: RMSE about 0.12 (h = −1, 0 and Adapt) against about 0.23 (Target with n/N = 0.2). Adapt used 1,086 points for 2,000 runs | §5.4, Fig. 9, pp. 22–23 |

Medians of the second test, read from Fig. 5 (p. 19):

| Model and design (200 runs) | RMSE of the mean | Score | RMSE of the log noise |
|---|---|---|---|
| Noise GP, runs chosen one by one | 0.19 | 70 | 1.4 |
| Noise GP, 40 points with 1 to 10 runs each, at random | 0.22 | 135 | 0.5 |
| Constant noise, 200 points with one run each | 0.26 | −110 | 4.0 |
| Constant noise, runs chosen one by one | 0.26 | −110 | 4.0 |
| Noise GP, 200 points with one run each | 0.31 | 75 | 1.2 |

- The differences of the RMSE between neighbours in this order are significant, except between the two rows with
  constant noise (p = 0.0956) (p. 19).
- So replicates helped most to learn the noise: the best noise estimate and the best score came from the design with 1
  to 10 runs per point (p. 19).

**Two slips in the text (my checks).**

- p. 13: the estimate of the process variance has one factor N⁻¹ too many before the sum. I compared it with the full
  likelihood on an example.
- p. 17: the text gives n/N = 0.12 to the rule Adapt. In Fig. 4 this value belongs to h = 4, and Adapt has 0.354.

**What it does not cover.**

- No optimisation, no constraint, no choice between final candidates. For replicates in Bayesian optimisation it only
  names two works, both of 2017 (§1, p. 2; *Leads not read*).
- No batches of runs. No runs that share random numbers: the noise is independent from run to run (§2.1, p. 3).
- One output only. No number of replicates that would be enough to estimate a variance.

**Use for the study (my reading).**

- **With constant noise and a smooth kernel, a new point is at least as good as a replicate** for the accuracy on the
  whole domain. Reason: I_{N+1}(x̃) is then one smooth function of x̃, and at an old point it equals the value of the
  replicate. So an old point inside D is the best choice only if the gradient is zero there, which is a special case. At
  an edge, no zero gradient is needed. This agrees with statement 5.
- **How much a replicate loses there** (my calculation with Eqs. 5 and 7, which I first checked on Fig. 1). Constant
  noise, one run per point, Gaussian kernel exp(−|x − x'|²/θ) on [0, 1]^d, known parameters. The gain is the fall of the
  IMSPE by one more run. The table gives the gain of the best replicate as a share of the gain of the best new point, as
  the mean of five space-filling designs. The new point won in all 75 cases.

  | Inputs, points, θ | r = 0.01 of the signal variance | 0.1 | 0.5 | 1 | 5 |
  |---|---|---|---|---|---|
  | 2 inputs, 20 points, 0.09 | 6 % | 20 % | 51 % | 69 % | 95 % |
  | 4 inputs, 40 points, 0.25 | 3 % | 13 % | 36 % | 51 % | 83 % |
  | 6 inputs, 60 points, 0.49 | 3 % | 14 % | 36 % | 50 % | 81 % |

- The saving of computing time by replicates does not matter for us: a GP on 600 runs is cheap, and one run takes hours.
- W1 gives no rule for the check of the final policies. There, the question is one point, not the whole domain.

## W2. Ankenman, Nelson, Staum 2008: stochastic kriging, conference version

**Bibliographic data.** B. Ankenman, B. L. Nelson, J. Staum, *Stochastic kriging for simulation metamodeling*,
Proceedings of the 2008 Winter Simulation Conference, eds. S. J. Mason, R. R. Hill, L. Mönch, O. Rose, T. Jefferson,
J. W. Fowler, pp. 362–370, doi:10.1109/WSC.2008.4736089 (DOI from a web search, 30 Dec 2026).

- File read: `ankenman2008_stochastic_kriging_wsc2008.pdf`, 9 pages. The PDF is kept outside git. The pages below are
  those of the proceedings.
- Basis: the conference version read in full, all 9 pages. The journal version (Operations Research 58(2), 371–382,
  2010, doi:10.1287/opre.1090.0754) was **not read**.

**Setting.**

- *Kriging* is another name for the prediction with a GP. *Stochastic kriging* is kriging for a noisy simulation.
- Run j at the point x gives Y_j(x) = f(x)ᵀβ + M(x) + ε_j(x) (Eq. 3, p. 363). M is a random field with mean zero: the
  uncertainty about the surface. ε is the noise of the simulation, with variance V(x). Only a constant trend β₀ is
  treated.
- A design is a list of pairs (x_i, n_i), i = 1, …, k: the point x_i gets n_i replicates (p. 363).
- The aim is a map of the output over the whole design space (§1, p. 362). The aim is not an optimum.
- Assumption 1 (p. 365): M is a stationary Gaussian field; the noise at x_i is independent from run to run with the law
  N(0, V(x_i)); it is independent between points and independent of M.

**Statements.**

1. **The noise changes with the point.** The authors expect that the variance of a simulation output usually changes
   much over the design space (§1, p. 362).
2. **Predictor with known parameters** (Eq. 6, p. 364). Let Σ_M be the covariance of M at the points and Σ_ε the
   covariance of the averaged noise. Then Ŷ(x₀) = β₀ + Σ_M(x₀, ·)ᵀ [Σ_M + Σ_ε]⁻¹ (Ȳ − β₀ 1). The noise raises the
   mean-square error (MSE) of the prediction (Eq. 7, p. 364).
3. **Shared random numbers raise the error of a predicted level.** *Common random numbers* are the same random numbers
   in the runs at different points. They give the noise a correlation ρ > 0 between points.
   - Example with two points, n replicates each, constant V, signal variance τ², correlation r₁₂ between the points and
     r₀ with the new point: MSE = τ² (1 − 2τ² r₀² / ((1 + r₁₂) τ² + (1 + ρ) V/n)) (Eq. 10, p. 364). It grows with ρ.
   - Their purpose is a smaller variance of the **differences** between points (p. 363). For the level, they do not
     help in general (p. 365). With a trend term in the model they may become useful (§5, p. 369).
4. **Noise variance from replicates** (§3.1, p. 365). V(x_i) is replaced by the sample variance
   S²(x_i) = Σ_j (Y_j(x_i) − Ȳ(x_i))² / (n_i − 1) (Eq. 12). A second kriging model, V(x) = σ² + Z(x) (Eq. 11), gives V
   at the other points; it treats the values S² as exact. The effect is slight if the n_i are not too small.
5. **No bias** (Theorem 1, p. 366). Under Assumption 1, with β₀ and Σ_M known, the predictor stays unbiased when the
   estimates of V(x_i) replace the true values.
6. **How many replicates are enough for V?** (p. 366). The paper asks this question and gives no minimum number. It
   gives an example: k points with equal correlations r, a new point with the correlation r₀ to each, constant V, n
   replicates per point, one common estimate V̂ with (n − 1) V̂/V ~ χ²_{n−1}.
   - For n = 10, the estimate of V raises the MSE by at most about 6 %, for V/τ² up to 500 (Eqs. 14–15, Fig. 1).
   - The loss vanishes as n grows. The authors conclude that it is typically small.
7. **The other parameters** (§3.2, pp. 366–367). β₀, τ² and the correlation parameters come from maximum likelihood,
   with the noise variances **given** from the replicates, not fitted (Eqs. 16–17). The reported MSE (Eq. 19) has a term
   for the uncertainty of β₀, and none for the uncertainty of V.
8. **Share of N runs among given points** (§3.3, p. 367). The integral of the MSE over the design space is minimised,
   with Σ_M and V known. For a large N: n_i ≈ N √(V(x_i) C_i) / Σ_j √(V(x_j) C_j), with C_i = [Σ_M⁻¹ W Σ_M⁻¹]_{ii} and W
   the matrix of the integrals of products of correlations (Eq. 23). Noisy points and central points get more runs. This
   is the formula of W1, statement 9.
9. **Two stages** (pp. 367–368). Stage 1: m points that fill the space, with n₀ replicates each; then fit V and the
   signal. Stage 2: choose more points and share the other N − m n₀ runs. The paper gives no value for m and n₀.
10. **Example: a queue with one server** (§4, pp. 368–369). The input is the arrival rate, the output the mean number of
    customers over 1,000 time units.
    - Stage 1: 4 points with 20 replicates each. The variance at the rate 0.9 is still badly wrong: about 15 (read from
      Fig. 3) against the true 34 (formula of p. 368).
    - Stage 2: 500 runs on 7 points. The best shares are 2, 80, 11, 81, 33, 165 and 128 runs.
    - Several points had too many runs from stage 1: "always a danger when the initial sample size has to be selected
      arbitrarily" (p. 368).
11. **Limits that the authors name** (§5, p. 369). The GP described the variance less well than the mean. A joint model
    of the mean and the variance is left open. All examples have one input.

**What it does not cover.**

- No optimisation and no constraint.
- No rule that compares one more replicate with one new point. Stage 2 names no algorithm for the new points.
- No estimate of the noise from single runs: Eq. 12 divides by n_i − 1, so every point needs at least 2 runs.
- p. 367 calls V once the variance function of the surface. This is a slip: V is the variance of the simulation noise.

**Use for the study (my reading).**

- **The recipe fits the pilot, not the search.** With one run per strategy, Eq. 12 has no value. The pilot is a stage 1
  with replicates. Its variance can then enter the search as a known noise, if the noise is nearly constant.
- **An imprecise variance costs little in the prediction.** I computed Eq. 15 over Eq. 14 for r = 0 and r₀² at 95 % of
  its bound; this choice reproduces the curves of Fig. 1. The table gives the growth of the MSE. The *degrees of
  freedom* of a pilot are the number of strategies times (seeds per strategy − 1).

  | V/τ²: noise variance of one run over signal variance | 0.1 | 1 | 5 | 22 |
  |---|---|---|---|---|
  | 2 replicates per point, V from these 2 runs | 3 % | 21 % | 65 % | 172 % |
  | 3 replicates per point | 1 % | 11 % | 28 % | 53 % |
  | 5 replicates per point | below 0.5 % | 4 % | 11 % | 17 % |
  | 10 replicates per point | below 0.1 % | 1 % | 4 % | 6 % |
  | 1 run per point, constant V from a pilot with 5 degrees of freedom | 2 % | 9 % | 12 % | 8 % |
  | 1 run per point, pilot with 10 degrees of freedom | 1 % | 5 % | 4 % | 2 % |
  | 1 run per point, pilot with 20 degrees of freedom | 0.5 % | 2 % | 2 % | 1 % |

- **It costs more in a claimed probability.** In the same example with 1 run per point, a one-sided bound that claims
  95 % holds with a true probability of 85 % (1 degree of freedom), 93 % (5), 94 % (10) or 94 % (20). Each number is the
  worst of five values of V/τ² from 0.01 to 22.
- **Shared random numbers in our runs.** All runs use the same random numbers in the mode choice, and the same reference
  run. The study counts both as part of the definition of the outputs, not as noise. Statement 3 shows the price: the
  comparison of two strategies becomes sharper, but a level (a constraint with a fixed limit) holds only for these
  random numbers. More strategies do not remove this common part; only other random numbers show its size.

## W3. Horni, Charypar, Axhausen 2011: how much MATSim results vary with the seed

**Bibliographic data.** A. Horni, D. Charypar, K. W. Axhausen, *Variability in transport microsimulations investigated
for MATSim: preliminary results*, Institute for Transport Planning and Systems, ETH Zurich, April 2011; paper of the
Swiss Transport Research Conference (STRC) 2011.

- File read: `horni2011_variability_matsim_strc.pdf`, 20 pages: a cover and 19 numbered pages. The PDF is kept outside
  git. The pages below are the printed numbers. The PDF names no conference; the site of the conference holds the file
  (web search, 30 Dec 2026).
- Basis: read in full, all 20 pages. Numbers from a figure are read from its image, to about 0.2 percentage points.
- The authors call the results preliminary (p. 1; §4, p. 12). A later working paper on the same question exists; it was
  **not read** (*Leads not read*).

**Setting.**

- *Scenario*: a 10 % sample of the car traffic that crosses a circle of 30 km around the centre of Zurich, on an average
  weekday. It has almost 68,000 agents and 60,492 directed links (§2.1, p. 7).
- *Choices of the agents*: time, route, and the destination of shopping and leisure. Only car traffic is modelled (§1.4,
  p. 5; §2.1, p. 7). The utility of a destination has a random error term (§1, p. 2).
- *Source of the randomness*: the random seed only. 10 runs have the same input and different seeds (§3.3, p. 10). The
  seeds of all choices change together (§2.1, p. 7).
- *Iterations*: 100. In each one, 20 % of the agents choose destination and route again, and another 20 % choose their
  times again (§3.3.1, p. 10).
- *Measure*: the sample standard deviation over the 10 runs, in percent of the mean.

**Statements.**

1. **Size of the noise**, by level of aggregation:

   | Output | Level | Standard deviation over the 10 runs | Location |
   |---|---|---|---|
   | Mean score (utility) of the executed plans, iteration 100 | all agents | 0.230 for a mean of 180.871: 0.127 % | §3.3.1, p. 10 |
   | Score of the executed plan of one agent, iteration 100 | person | median 0.9 %; middle half of the agents 0.6 to 1.6 %; upper whisker 3.2 % | Fig. 6, p. 15 |
   | Volume of one link in one hour, iteration 100 | link and hour | median 11.2 % (7–8 h), 13.1 % (11–12 h), 9.2 % (17–18 h); upper quartile 14 to 21 % | Fig. 4(a), p. 14 |
   | Same volume, mean of the iterations 96 to 100 | link and hour | median 3.1 %, 6.5 %, 4.2 %; upper quartile 5 to 11 % | Fig. 4(b), p. 14 |

2. **Real traffic, for comparison.** The hourly counts of one link in the region of Zurich vary between working days
   with a median standard deviation of 8 to 9 % over the year, and of 4 to 8 % inside one month (Fig. 1, p. 11).
3. **Aggregation.** A sum or a mean over more agents has less variance in general. But it loses resolution, and a mean
   over very different areas adds systematic variance (§1.1, p. 2).
4. **Noise inside one run.** The mean over the last 5 iterations at least halves the spread of the link volumes (p. 10).
   So much of it comes from the changes between iterations of the same run. The authors name two possible causes: the
   system is far from a stable state, or too many agents change their plans in each iteration (p. 10; §4, p. 12).
   - My arithmetic: the three medians fall by the factors 0.28, 0.50 and 0.45. The mean of 5 independent values gives
     0.45.
5. **One run.** "[R]elying on a single simulation run is at least questionable" (§1.1, p. 2). It need not be a problem
   if the results are given at a suitable level of aggregation (p. 2).
6. **Error of a mean over n runs**: σ̂/√n, with σ̂ the standard deviation over the runs (Eq. 1, p. 8).
7. **Number of runs.** The paper recommends no number. It leaves this for the time when the module of the destination
   choice is verified (§4, p. 12). It reports that studies of other simulators found a small number of runs enough, at
   the resolution they studied (§1.1, p. 3).
8. **Two kinds of randomness** (§1.2, pp. 3–4). Random terms that stand for unobserved behaviour are a wanted part of
   the model. Randomness of the algorithm, for example runs that stop at different local optima, should be as small as
   possible.
9. **Little noise is not always good** (§1.5, p. 6). If the real behaviour has much unobserved variability, a model that
   needs few runs does not show it.

**What it does not cover.**

- No mode choice, so no mode shares. No PT (public transport), no robotaxi, no money.
- No total distance, travel time or emission. The total distance is only named as an example of an output (§2.3, p. 8).
- One set of inputs: it does not say if the noise changes with a policy.
- No comparison of two policies, with equal or with different seeds. So it does **not** support the claim that equal
  seeds isolate the effect of a policy. Another paper cites it for this claim (record A4, *Noise and seeds*).
- It does not separate the choices as sources of the noise, because their seeds change together.
- It does not say which links Figure 4 uses. The numbers of the count stations are missing in the text (p. 9).
- One sample size only, 10 %. Other sizes are left for later work (§3.3, p. 10; p. 13).

**Use for the study (my reading).**

- **The noise depends strongly on the level of aggregation.** The same runs give 0.1 % for the mean over all agents and
  about 10 % for one link in one hour. A metric for the whole city can be almost exact. A metric for a zone, an hour or
  a small group can be very noisy. The numbers of the robotaxi (rides, profit) come from few agents, so the 0.1 % does
  not hold for them.
- **Percent of the mean is not the measure that the search needs.** The search needs the spread relative to the changes
  of the metric between strategies.
- **The last iteration alone is noisy.** Our metrics come from the last iteration of a run. In W3, a mean over the last
  5 iterations costs no new run and halves the spread of the link volumes.
- **Our spread may be smaller.** In W3, up to 40 % of the agents change their plan in each iteration. In our runs, this
  share falls over the last 30 iterations, so less noise may come from the changes between iterations.
- **Precision of these numbers** (my arithmetic). With 10 seeds, a standard deviation has a relative standard error of
  about 1/√(2 · 9) = 24 %.

## My calculations for the pilot and the search

They are not in the works. The noise is Gaussian in both.

**C1. Size of a pilot with K strategies and m seeds each.** Every strategy uses one run for its own mean. So
K (m − 1) degrees of freedom remain for the noise. The relative standard error of a standard deviation is about
1/√(2 · degrees of freedom). The last column is the 95 % quantile of the largest over the smallest standard deviation of
the K strategies, when the noise is constant.

| K × m | Runs | Degrees of freedom | Error of the pooled standard deviation | Error of the one of a single strategy | Largest over smallest, by chance |
|---|---|---|---|---|---|
| 1 × 10 | 10 | 9 | 24 % | 24 % | – |
| 4 × 5 | 20 | 16 | 18 % | 35 % | 4.5 |
| **6 × 5** | **30** | **24** | **14 %** | **35 %** | **5.4** |
| 10 × 3 | 30 | 20 | 16 % | 50 % | 23 |
| 8 × 5 | 40 | 32 | 12 % | 35 % | 6.1 |
| 4 × 10 | 40 | 36 | 12 % | 24 % | 2.5 |

- Two groups of strategies test a constant noise better. With 6 × 5, take the pooled standard deviation of 3 strategies
  and of the 3 others. If the noise is constant, one is more than 1.8 times the other in only 5 % of the cases.
- Time: the last run without the robotaxi (41 iterations, 10 % sample) took 1 h 34 min on 48 cores (`phase_1/spec.tex`,
  *Experiments*). At this speed, 45 runs one after the other take about 70 hours. A run with the robotaxi takes longer:
  24 min against 11 min in the test with 2 iterations.

**C2. A constant noise found from single runs by the GP of the study.**

- *Model*: `SingleTaskGP` of BoTorch 0.16.1 with standardised outputs, as in `zrt.search`, with no noise given. The
  library then puts a prior on the noise variance: a log-normal law with the median e⁻⁴, which is 1.8 % of the variance
  of the outputs (read in its code).
- *Test*: random smooth functions of 6 inputs on [0, 1]⁶ with signal variance 1 and the length scale ℓ of a Gaussian
  kernel; constant noise; one run at each point of a Sobol design; 40 draws per case.
- *Two results*: the estimated over the true standard deviation of the noise (median); and the share of the points
  **already run** where the true mean lies below the bound that claims 95 %. The bound is the posterior mean + 1.645
  posterior standard deviations. The last column repeats this share with the noise given by a pilot with 24 degrees of
  freedom.

| Runs | Standard deviation of the noise over the one of the signal | Estimated over true noise, ℓ = 0.5; 1.5 | True share for a claimed 95 %, ℓ = 0.5; 1.5 | Same, with the noise of the pilot |
|---|---|---|---|---|
| 60 | 0.1 | 0.69; 0.69 | 88 %; 85 % | 94 %; 93 % |
| 60 | 0.3 | 0.25; 0.14 | 66 %; 65 % | 93 %; 93 % |
| 60 | 1 | 0.11; 0.09 | 57 %; 56 % | 91 %; 94 % |
| 150 | 0.1 | 0.66; 0.93 | 88 %; 94 % | 94 %; 94 % |
| 150 | 0.3 | 0.67; 0.91 | 82 %; 92 % | 94 %; 94 % |
| 150 | 1 | 0.12; 0.88 | 74 %; 85 % | 91 %; 95 % |
| 300 | 0.1 | 0.94; 1.00 | 93 %; 95 % | 94 %; 94 % |
| 300 | 0.3 | 0.97; 0.99 | 94 %; 94 % | 94 %; 93 % |
| 300 | 1 | 0.98; 0.97 | 91 %; 93 % | 92 %; 93 % |

- With few runs, the GP takes noise for signal: it follows the noisy values and claims too much at the points already
  run.
- At new points, the share is 91 to 97 % with the noise found by the GP, and 91 to 96 % with the noise of the pilot. But
  a high noise raises the error there: with 60 runs, noise 1 and ℓ = 1.5, the RMSE is 0.67 against 0.44 with the pilot.
- The prior is not the only cause. Without it (60 runs, 10 draws per case), the median is better in 3 of 4 cases. But
  single estimates still fall to about 1 % of the truth. Few single runs do not separate the noise from the signal.
- Limit: these are smooth random functions, not our simulator. The numbers show a risk, not the size of our error.

## Answer for the main agent

**(a) The same point again, or a new point?**

- *Criterion* (W1, Proposition 3.1, Eq. 8, p. 9): run the best old point again if this lowers the IMSPE at least as much
  as every new point. The IMSPE is the posterior variance of the signal, integrated over the domain.
- *Hypotheses*: Gaussian noise, independent between runs; kernel, parameters and noise level known; the level constant
  or not; one run at a time. In words: replicates pay where the noise is high against the signal (W1, p. 5, p. 24).
- *Constant noise*: replicates pay mostly at the edges of the domain (W1, p. 9, p. 24). In my calculation (W1, *Use*) a
  new point always won. A replicate gave 3 % of its gain for a noise variance of 1 % of the signal variance, and 50 %
  for equal variances (6 inputs, 60 points).
- *Given points*: share the runs in proportion to √(V_i C_i), with V_i the noise variance and C_i the weight of the
  point for the whole domain (W1, Eq. 14, p. 16; W2, Eq. 23, p. 367).
- *Minimum number of replicates*: no work gives one. In an example of W2, with 10, the estimated variance raises the
  mean-square error by at most about 6 % (Fig. 1, p. 366). But in its queue example, 20 replicates gave a variance of
  about 15 where the true one is 34 (Fig. 3, p. 369).
- *Limit*: both criteria want a good map of the whole domain. No optimisation, no constraint, no final check.

**(b) The noise of MATSim** (W3: 10 seeds, 10 % sample of the car traffic of Zurich, 68,000 agents, 100 iterations)

- All agents: the standard deviation of the mean score is 0.127 % of the mean (p. 10). One agent: median 0.9 % (Fig. 6).
- One link in one hour: median 9 to 13 % in the last iteration, 3 to 6.5 % for the mean of the last 5 (Fig. 4, p. 14).
- Source: the seeds of the time, route and destination choice, changed together (p. 7). No mode choice, no robotaxi.
- W3 compares no policies. So it does not show that equal seeds isolate the effect of a policy.

**(c) The noise pilot**

- *The works*: the variance usually changes over the design space (W2, p. 362). A first stage with equal replicates can
  waste runs at quiet points (W1, p. 16; W2, p. 368). No work recommends a number of strategies or of seeds; the example
  of W2 has 4 points with 20 runs each (p. 368).
- *Size (my reading)*: 6 strategies × 5 seeds, 30 runs, 24 degrees of freedom. This gives the pooled standard deviation
  to about 14 % (C1). With 20 or more, a bound that claims 95 % holds with at least 94 % (W2, *Use*).
- *Strategies (my reading)*: two groups of three, with spare and with scarce capacity (a small fleet, congested roads),
  because the noise can grow where capacity is scarce (record A4). Compare the two groups, not the six values (C1).
- *Two parts that the seeds do not show*: 5 runs with free random numbers of the mode choice at each of two strategies;
  5 more reference runs, which every strategy run can use again. In all 45 runs, at least 70 hours on 48 cores (C1).
- *To report*, for Π and for each F and G (my reading):

  | Quantity | Use |
  |---|---|
  | pooled standard deviation, with its degrees of freedom | noise of the GPs, δ_i, size of the reserve |
  | this value over the range of the means of the strategies | is one run per strategy enough? |
  | ratio of the two groups | constant noise or not |
  | standard deviation for the last iteration, and for the mean of the last 5 | several iterations or one (W3, Fig. 4) |
  | the parts of the mode choice and of the reference run | what the seeds do not show |
  | correlation of the noise between the outputs | the study fits one independent GP per output |

**(d) One run per strategy and a constant noise**

- W2 has no way without replicates: Eq. 12 needs 2 runs per point, and the likelihood gets the noise as given (§3.2).
- W1 lets a GP infer the noise from all runs. But only replicates show it without the signal (§1, p. 2). With few points
  the likelihood can stop at a poor solution (§4.2, p. 14). Where the noise changed strongly, a GP with constant noise
  gave the worst score and the worst noise estimate, with single runs or not (Fig. 5, p. 19).
- *The study's GP finds too little noise in few runs* (C2, 6 inputs). With 60 runs it found 9 to 69 % of the standard
  deviation. A claimed 95 % at the strategies already run was then 56 to 88 %; with the noise of a pilot, 91 to 94 %.
- *Advice (mine)*: give the pooled variance of the pilot to the GP as known noise (`train_Yvar`, record D) if the two
  groups agree. Otherwise model the log of the variance, as W1 does (§4.1), and give the predicted values.
- *Replicates in the search (mine)*: none while the noise is small and constant. The reserve runs the final answers
  again with new seeds; W1 and W2 have no rule for this step (see records A3, item 14, and D3).

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: Proposition 3.1 with Eq. 8 and the sentence on constant noise (p. 9); the risk of a poor
  local solution with few points (p. 14); the horizon and n/N of each design in Fig. 4, against the text of p. 17
  (p. 18); the test of significance with p = 0.0956 (p. 19); the edges and the batches (p. 24). Correct as recorded.
- W2, checked in the PDF: Fig. 1 and the text on the inflation (p. 366); the queue example, its shares of the runs and
  the danger of a first sample size that is chosen arbitrarily (p. 368); the variance of Fig. 3 (p. 369). The true value
  at the rate 0.9 follows from the formula of p. 368: 2 · 0.9 · 1.9 / (1000 · 0.1⁴) = 34.2. Correct as recorded.
- W3, checked in the PDF: the scenario and the seeds (p. 7), the mean score and the shares of the agents that plan again
  (p. 10), the medians of Fig. 4 (p. 14). A search of its whole text for *seed* and *policy* finds no comparison of
  policies. Correct as recorded.
- C2 repeated with a separate script: 60 runs, 6 inputs, 20 draws per case. The estimated over the true standard
  deviation is 0.69 and 0.75 for the noise 0.1, 0.25 and 0.16 for 0.3, and 0.11 and 0.09 for 1 (ℓ = 0.5; 1.5). A claimed
  95 % holds in 88 %, 65 to 67 % and 57 % of the cases, and in 92 to 95 % with the noise of the pilot. This agrees with the
  table.

## Leads not read

Nothing below is a finding. The first lead comes from the web search; the works W1 and W3 cite the others.

| Lead | Cited in | Why it matters |
|---|---|---|
| *Variability in transport microsimulations investigated with the multi-agent transport simulation MATSim*, working paper 692, ETH Zurich, August 2011, doi:10.3929/ethz-a-006686329 | web search only | (b), (c): a later paper on the question of W3; its abstract, as the search showed it, names link volumes and little variability between runs; open access |
| Castiglione, Bradley 2003, *Systematic investigation of variability due to random simulation error in an activity-based microsimulation forecasting model*, Transportation Research Record 1831, 76–88 | W3, p. 2 | (c): the number of runs that give stable results when only the seeds change |
| Cools, Kochan, Bellemans, Janssens, Wets 2011, *Assessment of the effect of micro-simulation error on key travel indices: evidence from the activity-based model FEATHERS*, 90th Annual Meeting of the Transportation Research Board | W3, p. 2 | (c): the same question for another simulator |
| Hackney 2009, *Integration of social networks in a large-scale travel behavior microsimulation*, PhD thesis, ETH Zurich, from p. 128 | W3, p. 3 | (b): small groups of MATSim runs with different seeds |
| Ankenman, Nelson, Staum 2010, *Stochastic kriging for simulation metamodeling*, Operations Research 58(2), 371–382 | W1, p. 2 | (a), (d): the journal version of W2, perhaps with advice on the first number of replicates |
| Binois, Gramacy, Ludkovski 2016, *Practical heteroskedastic Gaussian process modeling for large simulation experiments*, arXiv:1611.05902 | W1, p. 2 | (d): the noise GP that needs no minimum number of replicates |
| Horn, Dagge, Sun, Bischl 2017, *First investigations on noisy model-based multi-objective optimization*, Evolutionary Multi-Criterion Optimization, 298–313, Springer | W1, p. 2 | (a): replicates in Bayesian optimisation with several objectives, as in the study |
| Jalali, Van Nieuwenhuyse, Picheny 2017, *Comparison of Kriging-based algorithms for simulation optimization with heterogeneous noise*, European Journal of Operational Research 261(1), 279–301 | W1, p. 2 | (a): replicates in optimisation when the noise changes |
| Chen, Zhou 2017, *Sequential design strategies for mean response surface metamodeling via stochastic kriging with adaptive exploration and exploitation*, European Journal of Operational Research 262(2), 575–585 | W1, p. 2 | (a): other criteria for a replicate or a new point, on a finite set of candidates |
