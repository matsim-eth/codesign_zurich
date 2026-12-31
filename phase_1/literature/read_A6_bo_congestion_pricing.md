# A6. Bayesian optimisation for congestion pricing, and the numerical instability of its Gaussian process

Status: done (30 Dec 2026). Read: one work in full, all 28 pages. Web searches: 3, for the data of three leads only.

Works:

1. Huo, Liu, Chen, Cheng, Meng 2023, Transportation Research Part B 169, 1–28: read in full, appendices included.

How to read this record:

- A statement without a mark is the paper's, with its location.
- *My reading* marks an interpretation or a derivation of mine.
- *My check* marks a short computation of mine, with the paper's data or with functions of our search. The search itself
  was not run.
- Line numbers of our code: the package `phase_1/pipeline/src/zrt/` at commit `bebbeb988`. The files `models.py`,
  `players.py`, `driver.py` and `space.py` are in its folder `search/`.
- Libraries of our models: BoTorch 0.16.1 and GPyTorch 1.15.2, with linear_operator 0.6.2 and PyTorch 2.14.1. Another
  version may have other defaults.

## Question

- What does the paper search, with which model, which rule and how many evaluations?
- What is the instability of its title: its definition, its cause, the remedy and the evidence?
- Can the same instability occur in our search, and what in our code protects against it?

## 1. Huo, Liu, Chen, Cheng, Meng 2023

- **Reference.** J. Huo, Z. Liu, J. Chen, Q. Cheng, Q. Meng, *Bayesian optimization for congestion pricing problems: A
  general framework and its instability*, Transportation Research Part B: Methodological 169, 1–28, 2023,
  doi:10.1016/j.trb.2023.01.003.
- **File read.** The publisher's PDF of the published article, 28 pages. It is licensed, so it stays outside git.
- **Evidence basis.** Read in full, all 28 pages, with the appendices A to C. The formulas, the tables and the figures
  were read from images of the pages.

### Terms

- **Bayesian optimisation (BO)**: a search in which a statistical model of the evaluated points chooses the next point.
- **Gaussian process (GP)**: that model. At every point it gives an estimate, the posterior mean, and its uncertainty,
  the posterior variance.
- **Covariance matrix K_n**: the matrix of the kernel values between the n evaluated points. The kernel says how
  strongly the outcomes of two points go together.
- **Condition number** of K_n: its largest eigenvalue divided by its smallest one. It bounds how much a calculation
  with K_n can enlarge a small error.
- **float64**: the usual number format of a computer, with about 16 significant digits.
- **Noise term**: a positive constant on the diagonal of K_n. A model of noisy runs has one. The paper calls the same
  change *regularisation*, because there it only serves the calculation.
- **Cholesky factorisation**: it writes a matrix as L Lᵀ, with L triangular. It solves equations with a matrix without
  computing its inverse.

### Setting

One authority decides first, and the traffic then reacts (§1, p. 1). The problem is therefore bilevel.

| Item | In the paper | Location |
|---|---|---|
| Decision variables | tolls x on given links, x_l ≤ x ≤ x_u | Eqs. 1–2, p. 4 |
| Who reacts | the travellers only, by the equilibrium φ(x) of a lower problem | Eqs. 3–4, p. 4 |
| Objective | one: minimise f(x, φ(x), p), where p holds the given data | Eq. 1, p. 4 |
| Constraints | only the bounds of the tolls | p. 4 |
| Noise | none in the tests; if f is random, take the mean of repeated runs | §3, p. 4 |
| Test: variables | 6 tolls, each between 0 and 15 $ | §6.2.2, p. 15 |
| Test: network | Sioux Falls, 24 nodes and 76 directed links | §6.2.2, p. 15 |
| Test: objective | the total travel cost Σ_a t_a(v_a) v_a over all links a | Eq. 16, p. 15 |
| Test: reaction | static user equilibrium with fixed demand: route choice only | Eqs. 18–21, p. 15 |
| Test: travel time | t_a = 4 [1 + 0.15 (v_a / C_a)⁴], with flow v_a and capacity C_a | Eq. 22, p. 15 |
| Test: optimum | (3.81, 3.81, 0, 0, 4.38, 4.36) $, found by enumeration | p. 16 |

- On noise the paper says: "f(·) is simply regarded as a deterministic function in this study" (§3, p. 4).
- *My reading*: φ(x) is one answer for each toll vector. The paper has no operator, no second firm, no tolerance ε, and
  no choice between the best and the worst answer.

### Statements: the search

1. **Model** (§3.1, pp. 4–6). The kernel is exp(−‖x − x′‖² / (2 l²)), the radial basis function (Eq. 6). One length
   scale l serves all the inputs. It comes from maximum likelihood (Eq. 7). The prior means are set to zero (p. 6).
2. **No noise term** (Eqs. 5–9). The posterior mean is K*ᵀ K_n⁻¹ Y_n (Eq. 9). Here K* holds the kernel values between
   the new point and the evaluated points, and Y_n holds the outcomes. The paper never mentions standardised outcomes.
3. **Rule for the next point** (§3.2, p. 6): the upper confidence bound for GPs (GP-UCB). It minimises
   μ_n(x) − γ σ_n(x) within the bounds, from several starting points (Eqs. 10–11). μ_n is the posterior mean. The text
   calls σ_n a variance. In the tests, γ = exp(−i/50) at iteration i (p. 15), with four starting points (pp. 15–16).
4. **Algorithm 1** (p. 16): n random first points, then one new point per iteration. It returns the minimiser of the
   posterior mean, not the best evaluated point.
5. **First design in the tests** (p. 16): ten initial points, drawn uniformly, and a search from each one. The number n
   is not given. *My reading*: each search starts from one point.
6. **Stop in the tests** (pp. 16–17): a point lies within 0.01 $ of the known optimum, or the best point has not changed
   for 20 iterations. The authors add that the optimum is not known in practice (p. 17).

### Statements: the instability

1. **Definition** (§1, p. 2; §4.1, p. 6). When some evaluated points are concentrated, the posterior mean becomes
   unstable. It shows *fluctuations* (it jumps) and *offsets* (it is deformed and misses the evaluated points).
2. **Example 1** (p. 6; Fig. 1, p. 5). One toll on a network of two links. With 12 points the curve is good. With a 13th
   point, so that 3.34, 3.35 and 3.42 are all evaluated, it jumps between about −15 and 87. The true value is about 24.
3. **Cause** (§4.1, pp. 6–7). Two near points give two almost equal rows of K_n, so K_n is almost singular. It then
   enlarges the rounding errors of float64.
4. **Analysis** (§4.1, p. 7). Hypotheses: this kernel, no noise term, and exactly one pair of points x_t, x_n that is
   closer than a critical distance. Let d = ‖x_t − x_n‖ → 0 (the paper writes ε_t; it is not the ε of our study).
   - Proposition 1 (p. 7; proof pp. 19–22): the determinant of K_n is of order d².
   - Proposition 2 (p. 7; proof pp. 22–23): in K_n⁻¹, the entries in the rows and columns t and n are of order 1/d. The
     four entries with both indices in {t, n} are of order 1/d².
   - Proposition 3 (p. 10; proof pp. 23–26): the rows t and n of K_n⁻¹ are opposite, up to a share of order d.
5. **Where the errors enter** (§4.2, pp. 7–9): in the products with K_n⁻¹, where large numbers of opposite sign cancel,
   and in the inversion. The fluctuations come from the products. The offsets come from both (Table 2, p. 8; p. 9).
6. **Earlier remedies** (§1.1, p. 3): a singular value decomposition, a two-stage process, and regularisation, the most
   common one. The authors name two limits of regularisation: it adds an error, and its constant is hard to choose.
7. **Their remedy, the improved GP (IGP)** (§5, pp. 9–10; Algorithms 2 and 3, pp. 16–17).
   - A matrix P replaces the row of a point by its scaled difference with the row of the nearest later point. It does so
     when their squared distance is below a critical value.
   - The formulas are rewritten with P K_n Pᵀ, P K* and P Y_n (Eqs. 12–15). A special sum adds similar numbers first.
   - In exact arithmetic, the model does not change, because no constant is added.
8. **No theorem** bounds the error of IGP. The evidence is numerical.

### Evidence, with numbers

MSE is the mean square error against a reference curve. The inversion error is the Frobenius norm of A⁻¹A − I, where A⁻¹
is the computed inverse (p. 12). This norm is the square root of the sum of the squared entries.

| Test | Result | Location |
|---|---|---|
| sin, 9 points, some 0.001 apart: IGP against GP | inversion error 8.9·10⁻¹³ against 0.19 | Table 3, p. 12 |
| the same points: IGP against regularisation, on [1, 5] | MSE 5.6·10⁻¹⁰ against at best 2.3·10⁻⁸ | Table 4, p. 13 |
| the same on [0, 10], beyond the points | MSE 2.7·10⁻¹⁰ against at best 6.7·10⁻⁴ | Table 4, p. 13 |
| Sioux Falls, BO with the plain GP, 10 initial points | mean error 3.66 $ in the tolls, 7851 min in cost | pp. 17–18 |
| the same, 10 repeats with new starting points of the rule | unstable in 5 to 10 of the 10 repeats | Table 6, p. 16 |
| BO with IGP against BO with regularisation, 15 searches | mean distance to the optimum 0.015 against 1.017 $ | p. 18 |
| BO with IGP against a genetic algorithm, 10 repeats | 34 against 850 solutions of the lower problem | p. 18; Fig. 9 |
| BO with IGP against the sensitivity analysis method | 15.9 % of its number of iterations | p. 18 |

- Table 6 adds up to 75 unstable searches of 100 (my sum). The repeats differ only in the random starting points.
- BO with regularisation failed in 3 of 5 repeats, and such failures came from all three initial points (p. 18). The
  paper does not give the constant of this test. It gives no critical value of IGP for Sioux Falls either.
- The genetic algorithm only had to come within 1 $ of the optimum, BO with IGP within 0.015 $ (p. 18).

### My checks of the paper's numbers

1. **The cause holds.** For the 9 points of Table 3, the condition number of K_n is 4·10²¹ in exact arithmetic. In
   float64, the standard inverse of Python's library numpy stops: the matrix counts as singular.
2. **The reference curve of Table 4 is not the exact GP.** I reproduce the column [0, 10] within 13 %, for constants
   from 10⁻⁴ to 10⁻⁹, only if the reference starts from K_n already rounded to float64. Against the exact GP, the MSE
   on [0, 10] is 1.1·10⁻² for IGP and 0.8 to 0.9·10⁻² for constants from 10⁻⁷ to 10⁻⁹. So the lead of IGP beyond the
   points disappears.
3. **The large errors for tiny constants come from the explicit inverse.** At the evaluated points, Table 4 prints an
   MSE from 4.4·10⁻⁹ to 135 for constants from 10⁻¹² to 10⁻¹⁶. With a Cholesky factorisation it stays below 3·10⁻¹⁴.
   On [1, 5], regularisation then reaches 2·10⁻¹⁰ (constant 10⁻¹⁵), and IGP 9·10⁻¹⁰, both against the exact GP.
4. **Not reproduced.** The inversion error of IGP is 2.5·10⁻³ in my float64 run, not 8.9·10⁻¹³ (Table 3). The exact
   value of Example 2 at x = 3 is 0.18, not 0.0529 (p. 8). The cost functions printed for Example 1 do not give Fig. 1.
5. **Not explained.** A full grid of 0.01 $ in six tolls has about 10¹⁹ points. The paper does not say how the
   enumeration (p. 16) avoided them.

### What the paper does not cover

- An operator or any other firm that answers with its own optimum. Several objectives. Sets of answers or of outcomes.
- Noise: no test has it. The paper says nothing on how the instability or IGP behaves with noisy runs.
- A simulation: its traffic model is a static equilibrium. The word "simulation" describes only the works of others.
- Constraints beyond the bounds, and high dimension: both are named as future work (pp. 18–19).
- A second network of more than two links. A rule for the constant, or for the critical value of IGP.

### Use for the study: what overlaps with our problem

| Feature | This paper | Our study |
|---|---|---|
| A policy maker, searched by BO on top of a traffic model that reacts | yes | yes |
| Several objectives of the policy maker | no, one | yes |
| A follower with its own profit | no, travellers in equilibrium | yes, the operator |
| Answers within ε of the best, and the worst case over them | no | yes |
| Noisy, expensive runs | no, a deterministic equilibrium | yes |
| Sets of worst outcomes compared | no, one number per policy | yes |

### Use for the study: the instability in our search

**The fitted models and their means are safe** (my reading, with my check below).

- Our model has a noise term σ² ≥ 10⁻⁴, and its kernel has variance 1, both on the standardised scale. The eigenvalues
  of K_n + σ²I then lie between σ² and n + σ². So the condition number is at most 1 + n/σ², which is 6·10⁶ for 600
  runs. float64 fails near 10¹⁶.
- Proposition 1 needs a matrix without noise term. With σ² > 0, the determinant does not go to zero.
- The line numbers of our code in this file are those of the commit `492cbe055` (30 Dec 2026).

| Protection | Where in our code | Enough alone? |
|---|---|---|
| Noise term, estimated, at least 10⁻⁴ | `models.py`, `fit_gp`, line 15; the floor is BoTorch's default | yes |
| Outcomes standardised for the fit | `models.py`, `fit_gp`, line 15 | no; it gives the floor its meaning |
| Cholesky factorisation; no inverse of K_n | in the library: the fit (`fit_gp`, line 17) and each prediction | no |
| float64 | `space.py`, line 19; `models.py`, `fit_gp`, lines 13–14 | no; the paper fails in float64 |
| No design twice | `driver.py`, `_key` and `_take`, lines 141–164 | no; near designs pass, reserve runs repeat |
| Each policy once | `driver.py`, `_seen_policies`, lines 132–137 | no; near policies pass |
| Failures caught | `driver.py`, `_refit`, lines 124–130; `_next_profiles`, lines 216–232 | no; a wrong value passes |

*My check* of `fit_gp`. The points are scaled to [0, 1], and the outcomes have no noise. The rounding error is the
largest error of the posterior mean against 60 digits. In the last row, it is the difference between two algorithms.

| Data | Condition number, without and with the noise term | Rounding error |
|---|---|---|
| the paper's 9 points (Table 3) | 1·10¹⁷ and 6.5·10³ | 4·10⁻¹⁵ |
| the paper's 13 points (Example 1) | 5·10¹⁷ and 1.5·10⁴ | 2·10⁻¹⁴ |
| 150 points, 6 inputs: 25 exact repeats, 25 pairs about 10⁻⁹ apart | 7·10¹⁹ and 9·10⁵ | 5·10⁻¹³ |

- The models of the policies (`players.py`, `propose`, line 375, and `_propose_violation`, line 397) learn from
  estimates of the other models, so their data have no run noise, as in the paper. There the floor 10⁻⁴ is the only
  protection. It blurs the outcome by about 1 % of its spread, the standard deviation of the outcome over the data.
- The container and the fixed arithmetic repeat a result to the last digit. They do not make an unstable result right.

**The joint draws** (`players.py`, `_joint_draws`; my reading and my checks).

- The verdict on the constraints draws random curves of the profit and of each constraint. A draw covers all the
  candidate answers at once: 512 evenly spread points and the evaluated ones (`best_response_draws`, line 156;
  `_g_max_draws`, line 276).
- The covariance matrix of a draw has no noise term. It is almost singular, as in the paper. In all my tests its first
  Cholesky factorisation failed. The library then adds a constant to the diagonal, first 10⁻⁸. It calls the constant
  *jitter*. This is the paper's regularisation.
- By default, this constant counts in the squared unit of the outcome, not on the standardised scale. The draws are then
  too wide by the factor √(1 + (10⁻⁴/s)²), where s is the posterior standard deviation at the candidate, in the unit of
  the outcome.
- A constraint enters in the unit of its metric (`flow.py`, line 914). The share of congested link-hours is a metric of
  `scoping.tex`. Such a share may have a small spread between runs (my assumption).
- *My check* of the default: 150 runs of a test function, 512 candidates, 1024 draws. The last column stands for the
  test of a policy.

| Spread of the outcome, in its unit | Factor of the width of the draws | Share of draws with all values below a bound |
|---|---|---|
| 0.05, 1, 1000 | 0.99 to 1.01 | 0.91 |
| 0.01 | 0.99 to 1.05 | 0.91 |
| 0.001 | 1.2 to 2.9 | 0.66 |
| 0.0001 | 6.5 to 28 | 0.00 |

- The largest value over the answers grows, so a feasible policy can look infeasible. This direction is certain for a
  fixed set of answers whose means all meet the constraint, if no two of their values have a negative correlation
  (Slepian's inequality; my derivation). An answer whose mean breaks the constraint works the other way: wider draws
  meet the bound more often. If such an answer is only rarely ε-best, the probability of feasibility can also rise.
- Totals in CHF or in km have a large spread. The default is right for them up to a spread of 10⁵. At 10⁶, it is too
  small: the factorisation fails at every try, and the library changes to another method (check of the main session).
- **The search multiplies the constant by the variance of the outcome** (Jira task *Random draws of constraints with
  small values*). The factor is then 0.99 to 1.01, and the share of draws below a bound is the same, for every spread
  from 0.0001 to 10⁶ (check of the main session).
- The rule for the next policy is qLogNEHVI, the logarithm of the noisy expected hypervolume improvement. It smooths a
  constraint over a width of 10⁻³ in the unit of the constraint. Two objectives alone gave the same policies in every
  unit (my check, 40 policies). With a constraint in its own unit, the choice gets worse below a spread of 0.003 (check
  of the main session). So the search divides each constraint by the standard deviation of its values over the policies
  tried, and its unit does not matter (Jira task *Constraints in any unit: the choice of the next policies*).

### What our records say about this paper

| Record | Statement | Verdict |
|---|---|---|
| A3, work 3; A, leads; `search_method_options.md` | the bibliographic data | right; "not read" is out of date |
| A3, *Needs a download* | it may say how a GP behaves on traffic simulations | it does not; the row can go |
| A, entry 3; C3, work 3 | cited as a way to reduce the number of simulations | fair |

The three files of the first two rows were brought up to date on the same day.

## Checks by the main session (30 Dec 2026)

- The paper, checked in the PDF: the sentence on the deterministic function (p. 4); the definition of the instability
  (p. 2); Table 6, whose entries add up to 75, Algorithms 1 and 2, and the optimum (p. 16); the error of 3.66 $ (p. 17);
  the figures 34, 850, 0.015, 1.017 and 15.9 % (p. 18). Correct as recorded. In the text layer, the words *noise* and
  *multi-objective* occur in the reference list only.
- The bound on the condition number was derived again by hand: the kernel has variance 1, so the largest eigenvalue of
  K_n is at most n. Correct.
- The default constant in `_joint_draws` was tested with a separate script: `fit_gp` and `_joint_draws` unchanged, another
  test function, 150 runs with noise, 512 candidates, 1,024 draws. The draws were at most 1 % too wide for a spread of
  0.05 or more, at most 6 % for 0.01, up to 1.4 times too wide for 0.003, up to 2.9 times for 0.001 and up to 9 times
  for 0.0003. A share of 0.92 of the draws below a bound became 0.91, 0.89, 0.58 and 0.00 for the last four spreads.
  This confirms the entry.
- What counts is the posterior standard deviation s of the constraint at the candidates, in the unit of the constraint.
  With the default constant, the draws are right to 6 % for s ≥ 3·10⁻⁴.
- The two constants, compared on one test function with 662 candidates, for spreads of the outcome from 0.0001 to 10⁶.
  The width is the standard deviation of the draws over the right one. The right share of draws below the bound is 0.92.

  | Spread of the outcome | Default constant: width of the draws, share | Constant times the variance: width, share |
  |---|---|---|
  | 0.0001 | 2.8 to 9.6, 0.02 | 0.99 to 1.01, 0.92 |
  | 0.001 | 1.03 to 1.39, 0.90 | 0.99 to 1.01, 0.92 |
  | 0.01 | 0.99 to 1.02, 0.91 | 0.99 to 1.01, 0.92 |
  | 1 to 10⁵ | 0.99 to 1.01, 0.92 | 0.99 to 1.01, 0.92 |
  | 10⁶ | 0.95 to 1.06, 0.91; all tries fail | 0.99 to 1.01, 0.92 |

- With the constant times the variance, an outcome in another unit gives the same draws in this unit, to the last digit,
  if the factor between the units is a power of two (tests of the package, `tests/test_search.py`).
- The rule for the next policy, with two objectives and one constraint, 40 policies in each of 12 data sets, 4 proposals
  each: 1 of 48 proposals broke the bound for a constraint with a spread of 1, none for 0.05, 0.01 and 0.003, and 21 for
  0.001. With each constraint divided by the standard deviation of its values, 1 of 48 for a spread of 1 and 1 of 48 for
  0.001 (31 Dec 2026). The factor 0.001 makes rounding errors, and these move some of the policies: 24 of the 48 are
  the same in both units within 10⁻⁶ of the range of each knob, 32 within 0.01.

## Answer for the main agent

1. **The claim to test stands for this work.** It overlaps in one point: a Bayesian search for a policy on top of a
   traffic model that reacts. It has one objective, travellers in equilibrium, no ε, no worst case, no noise, no sets.
2. **The instability is numerical.** A GP without noise term, evaluated points very near each other, and the rounding of
   float64 give a curve that jumps (§4, pp. 6–9). It says nothing about traffic or about noisy simulations.
3. **Our models do not have it.** The decisive protection is the noise term of at least 10⁻⁴ (`models.py`, `fit_gp`,
   line 15). It keeps the condition number below about 6·10⁶ for 600 runs. On the paper's own points, the rounding error
   of our posterior mean is at most 2·10⁻¹⁴ (my check). We do not need the authors' improved GP.
4. **The joint draws behind the verdict on the constraints need the constant of the paper, in the right unit**
   (`players.py`, `_joint_draws`). The default constant of the library depends on the unit of the outcome (my check).
   - A constraint with a spread of 0.01 or more in its own unit: the draws were at most 5 % too wide.
   - A spread of 0.001: 1.2 to 2.9 times too wide. A probability of 0.91 became 0.66.
   - The error mostly goes to the safe side: it rejects feasible policies. The entry gives the exact condition.
5. **The search multiplies the constant by the variance of the outcome.** The verdict does not depend on the unit. The
   rule that chooses the next policy uses each constraint divided by the standard deviation of its values, so the unit
   does not matter there either.
6. **If the models later receive the measured noise of a run** (`train_Yvar`), the floor becomes 10⁻⁶, GPyTorch's
   default. The condition number is then at most 6·10⁸ for 600 runs. This is still safe (my reading).
7. **Do not use its evaluation count for our budget.** The 34 evaluations in 6 dimensions (p. 18) are for one
   deterministic objective, and the search stops because it knows the optimum.
8. **It supports several seeds for each test** (my reading). From the same initial point, other random starting points
   of the rule made a search stable or unstable (Table 6, p. 16).
9. **Do not cite its Table 4 against a noise term.** The reference curve is not the exact GP, and the explicit inverse
   causes the large errors for tiny constants (my checks 2 and 3).
10. **Records**: no statement about this paper was wrong. The rows that called it "not read" were updated on the same
    day (table above).

## Leads not read

Web searches gave the data of the first three works. Except for the first work, nothing below is a finding.

- **Lou, Yin, Lawphongpanich 2010**, *Robust congestion pricing under boundedly rational user equilibrium*,
  Transportation Research Part B 44(1), 15–28, doi:10.1016/j.trb.2009.06.004. Not cited in the paper. Read in full on
  30 Dec 2026: record A7. It has the pessimistic rule over near-best answers, for one objective.
- **Di, Liu, Ban 2016**, *Second best toll pricing within the framework of bounded rationality*, Transportation
  Research Part B 83, 74–90, doi:10.1016/j.trb.2015.11.002. Cited in §1, p. 1. By its abstract, it asks the same
  question for the best and for the worst flow. No record of ours holds it.
- **Eikenbroek, Still, van Berkum, Kern 2018**, *The boundedly rational user equilibrium: A parametric analysis with
  application to the network design problem*, Transportation Research Part B 107, 1–17, doi:10.1016/j.trb.2017.11.005.
  Not cited in the paper: it came with the same web search. By the search result, it asks when a second-best toll exists
  under bounded rationality. Open copy, not opened: https://ris.utwente.nl/ws/files/19523723/boundedly.pdf.
- **Gramacy, Lee 2012**, *Cases for the nugget in modeling computer experiments*, Statistics and Computing 22(3),
  713–722. Cited in §1.1, p. 3. By its title, it defends a noise term. This matters for our models of the policies.
- **Fakhrmoosavi et al. 2022**, Transportation Research Part C 139, 103663. Cited in §1.1, p. 3: a stochastic framework,
  solved with BO, for the effects of connected and autonomous vehicles on large traffic networks.
- Already leads in record A3: Zhong et al. 2021; Tay and Osorio 2022; Liu, Jiang, Azevedo (A3 holds the arXiv version of
  2020, the paper cites the conference version of 2021).
