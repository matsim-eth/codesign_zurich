# D3. When to call a point feasible under estimated constraints

Status: done (29 Dec 2026). Read: our records (R1–R13), and five web works in full (W1–W5). Web searches: 21.
Updated on 30 Dec 2026: W6 (PRBO) and W7 (CARBO), both read in full from their PDF files. Added: the two entries and a
comparison with rule (b). Updated: the short answer, the table of the rules and the list of the works not read.

## Question

In Bayesian optimisation (BO) with constraints that are themselves estimated from noisy evaluations, what are the
established rules for calling a point feasible when the search reports its final result, and when it computes the
Pareto front (below: the front)? The aim: a small model error must not make an infeasible point look feasible.

Our case:

- A search with Gaussian processes (GP) looks for policies x_M of a leader.
- A policy is feasible if G(x_M, x_O) ≤ 0 holds at every ε-best response x_O of a follower, that is, at every x_O
  whose profit Π(x_M, x_O) is within ε of the best.
- GPs estimate both Π and G from noisy simulations.
- With the posterior mean of G on the estimated set of ε-best responses, the search accepts now and then a policy that
  breaks the bound, because the best policies lie near G = 0 (Jira ZRT-80, the five seeds of the test game). The rule
  that the search uses is in `phase_1/spec.tex`, *Search driver*.

Two candidate rules:

- (a) a margin: mean + β σ ≤ 0;
- (b) a probability of feasibility from joint posterior samples of Π and G:
  P(for all x_O: Π(x_O) ≥ max Π − ε implies G(x_O) ≤ 0) ≥ p.

Sub-questions:

1. Which rule is established, under which name, with which usual level (β or p)?
2. For which use: inside the acquisition (the function that chooses the next run), or for the final recommendation?
3. Is there a published rule for a constraint that must hold on an estimated SET of responses, as in (b)?

## Short answer

- Both rules are established for one point. With a Gaussian posterior they are then the same rule: β = z_p (my derivation).
- (b) is named *probability of feasibility*, or *probabilistic constraint*. Level in the works read: mostly 0.95 (β = 1.64).
- (a) defines the *safe set* of safe Bayesian optimisation. The work read takes β = 2, which is 0.977 for each point.
- The level serves the final point and the front. In the acquisition, the probability is mostly a weight, without a level.
- On a **given** set: *conservative estimate*, one joint probability ≥ 0.95 (Azzimonti 2020). Pointwise 0.95 gave 0.87 there.
- On a **known** set that depends on the decision: CARBO (constrained adversarially robust BO) takes a margin for the
  final point, with β = 2 at every point of the set (W7, Eq. 14).
- On an **estimated** set, as in (b): PRBO (probabilistically robust BO) publishes the general form, under the name
  *joint probabilistic performance levels* (W6, Definition 1). One probability covers the posterior draws, and each draw
  gives its own points to test. The level in its test is 0.90 for the cost and the constraint together. This is 0.95 for
  the constraint alone (my derivation).
- This form with the ε-best responses of a second player: not found (17 searches, 29 Dec 2026), and not in W6 or W7.
- The level holds only under the model. A higher level, such as 0.99, may reduce this problem (Azzimonti 2020, §6).
- My advice: (b), p = 0.95, for the final policies and the front; a weight in the acquisition; new runs of the final policies.
- **W6 and W7 support this advice and do not change it** (30 Dec 2026). W6 has the form and the level of (b). W7 shows
  why the final policies need new runs: three designs passed its margin, and new simulations broke a constraint for two
  of them.

## Table of the rules

- Signs: G ≤ 0 is feasible. μ and σ are the posterior mean and standard deviation of the function G itself, without the
  noise of one run. pf = P(G ≤ 0) is the probability of feasibility. z_p is the p-quantile of the standard normal law.
- *States*: the work gives the rule as a method. *Uses*: the work only applies it.
- The codes R and W name the entries below.

| Rule and name | Formula | Level in the works read | Use | Source, with location |
|---|---|---|---|---|
| **Mean rule**: feasible in expectation | μ ≤ 0; for a Gaussian posterior, pf ≥ 0.5 | none | the current best point of the search; tried for the front | *States*: El Amri et al. 2023, §3, Eq. 8 (W5). *Uses*: Letham et al. 2019, as a baseline, §5.2, §7 (R1); Huo et al. 2025, when the runs end without a decision, Algorithm 2, line 6, p. 52 (R5). Qing et al. 2023 tried it for the front and call it aggressive, App. E.2 (W2) |
| **Probability of feasibility with a level**, or **probabilistic constraint** | pf ≥ p; for a Gaussian posterior, μ + z_p σ ≤ 0 | 0.95 (W1, §4.4; W2, App. E.2). 0.99 in the software Spearmint (R1, §7). R1 and R2 leave the level to the user | the final point and the front; in Gelbart et al. and in Spearmint also the current best point of the search | *States*: Gelbart et al. 2014, §1.5, Eqs. 4–6 (W1); Letham et al. 2019, §2.5 (R1); Eriksson and Poloczek 2021, §2, §3.1 (R2); Qing et al. 2023, for the front, App. E.2, Eq. 22 (W2). *Uses*: Garrido-Merchán and Hernández-Lobato 2020, §5, level not given (R3) |
| **Probability of feasibility as a weight** | (value of the point) × pf | no level | the acquisition; also one version of the final rule (R1, §2.5, Eq. 4) | *States*: Gelbart et al. 2014, §3.1, Eqs. 7–8 (W1); Letham et al. 2019, Eq. 5 (R1); Qing et al. 2023, Remark 1 (W2); El Amri et al. 2023, §3, Eq. 6 (W5); Paulson et al. 2021, §V, Eq. 22 (W6). As a sigmoid in each posterior draw: Daulton et al. 2021, App. I.1, Eq. 21 (R4). The probability alone, for a constraint at every point of a known set: Kudva et al. 2022, §5.8, Eq. 33 (W7) |
| **Margin**; the points that pass form the **safe set** (rule (a)) | μ + β σ ≤ 0 for every constraint | β = 2, which is 0.977 per point and per constraint (W3, §5.3) | the search, which runs only safe points; the reported point | *States*: Berkenkamp et al. 2020, §4.1, Eqs. 10 and 17; §4.3, Eq. 24 (W3) |
| **Margin at every point of a known set**, as a penalty: the smallest **penalised upper confidence bound** | the point has no penalty if μ + β σ ≤ 0 at every w in W(x), for every constraint; otherwise the penalty is ρ times the excess | β = 2 in the tests (W7, §5.1); the theory asks for more (W7, §4.2, Lemma 1) | the final point; the search uses μ − β σ in the same formula | *States*: Kudva et al. 2022, Algorithm 1, Eqs. 12 and 14 (W7) |
| **Conservative estimate** of a set | P(G ≤ 0 at every point of C) ≥ α, for a given set C | 0.95; the authors advise to compare with 0.99 and 0.995 (W4, §6) | the final answer, which is the set C; the choice of the next runs | *States*: Azzimonti et al. 2020, §2.1, Eq. 4 (W4) |
| **Joint probabilistic performance levels**, the general form of rule (b) (my derivation) | P(φ(x, w) ≤ 0) ≥ 1 − α, where w holds the posterior draw of the GP and φ is any function of the draw (Definition 1 with the thresholds at 0). The test: φ ≤ 0 in all N draws | 1 − α = 0.90 for the cost and the constraint together, which is 0.95 for the constraint alone (my derivation); N = 194 draws give the confidence 1 − 10⁻⁴ | every design that is evaluated; so also the final one (my reading) | *States*: Paulson et al. 2021, §IV, Definition 1, Theorem 1; §VI (W6) |
| **Chance constraint**, or reliability constraint | P(G(x, U) ≤ 0) ≥ 1 − α, with U a random input of known law | 0.95 (W5, §5.3, §5.4) | a part of the problem; it does not protect against the error of the model | *States*: El Amri et al. 2023, §2.1, Eq. 1 (W5). Huo et al. 2025 give this name to a level on the model's doubt, inside the acquisition: 0.90, Eqs. 18–21 (R5) |
| **Replication until the decision** | run x again until pf or 1 − pf is above 1 − ε_r | 0.95, with at most 50 runs per point (R5, p. 40); after that, the mean rule decides | to accept a new point as feasible during the search | *States*: Huo et al. 2025, Eqs. 35–36 (R5) |
| **Near-optimality robustness**, for known functions | G(x_M, x_O) ≤ 0 at every ε-best x_O | none: nothing is estimated | the definition of a feasible policy | *States*: Beck et al. 2023, Problem (9); Besançon et al. 2024, Eq. (3e) (R11) |
| **Rule (b) on the estimated set of responses** | P(for all x_O: Π(x_O) ≥ max Π − ε implies G(x_O) ≤ 0) ≥ p | none found | none found | A case of the general form of W6 (Definition 1; my derivation). With ε-best responses: not found as published (17 searches, 29 Dec 2026; not in W6 or W7). Its parts are published: the joint level (W4, Eq. 4), the joint draws (W5, §5.2, Eq. 20), a probability over all responses (Picheny et al. 2019, §3.1, R10), the probability over a known set that depends on the decision (W7, Eq. 33), and test points that differ from draw to draw (W6, Eq. 26) |
| **Rule (a) on the estimated set of responses** | u_G(x_O) ≤ 0 at every x_O with u_Π(x_O) ≥ max l_Π − ε; l and u are joint lower and upper bounds | none found | none found | My derivation, in R7. Not found as published. For a known set, it is the rule of W7 (Eq. 14) |

**If no point passes the level.** Qing et al. lower the level in steps of 0.05 (W2, App. E.2). Gelbart et al. choose the
next run by the product of the pf alone (W1, §3.2, Eq. 9). El Amri et al. take the point with the largest expected share
(W5, §3). Paulson et al. do as Gelbart et al. (W6, §V, p. 3637). Kudva et al. always return a design, the one with the
smallest penalised bound (W7, Eq. 14).

## Entries: our own reading records

Cited as the records state them (records in `phase_1/literature/`, state of 29 Dec 2026). The basis of each work is the
basis that its record gives. "pf" below means probability of feasibility.

The records gave no value for some levels. For those passages only, I opened four works again on 29 Dec 2026. These
facts carry the mark [re-opened].

### R1. Letham, Karrer, Ottoni, Bakshy 2019 (record D2, work 1; main text read in full, supplement not read)

- Rule for the **final point**, two versions (§2.5): (i) maximise (B − μ_f(x)) times the pf over the evaluated points,
  with B a baseline (Eq. 4); (ii) the best posterior mean among the points with pf ≥ 1 − δ.
- Rule **inside the acquisition**: expected improvement times the product of the pf of the constraints (Eq. 5); its
  noisy version integrates over the values at the observed points, so it needs no feasible incumbent (Eq. 6).
- Older rule for the **incumbent** (the best feasible point that the acquisition compares with): Gelbart et al. take
  the best mean among the points that meet each constraint with probability ≥ 1 − δ_j. Under high noise this replicates
  good points until feasibility is proven (§2.2). The software Spearmint asks for pf ≥ 0.99; with noisy constraints
  there was often no such point (§7).
- The objective and the constraints are assumed independent (§7).
- [re-opened: arXiv:1706.07094v2, HTML]
  - Version (ii) of the final rule asks for the level 1 − δ for all constraints together, or for each one (§2.5). The
    main text gives no value of δ. Its results are in the supplement, Fig. S10 (not read).
  - The paper confirms δ_j = 0.05 for the incumbent rule of Gelbart et al. (§2.2).
  - **A strict level seems to hurt inside the acquisition.** With noisy constraints, the method whose incumbent was feasible
    "in expectation" (the mean rule, §5.2) did better than Spearmint, whose incumbent needs pf ≥ 0.99. The authors
    name this as the main difference between the two (§7). This is their explanation of the result.

### R2. Eriksson, Poloczek 2021, SCBO (record D2, work 4; read in full)

- The noisy goal is defined as: the best expected objective among the points with pf ≥ 1 − δ (§2).
- Rule for the **final point**: the least posterior mean among the points with pf ≥ 1 − δ (§3.1, step 3).
- Rule **inside the search**: joint posterior samples of the objective and of all constraints on a candidate set; take
  the best candidate that is feasible in the sample (§3; §3.1, step 2c).
- All tests are noiseless (§4), so the paper gives no evidence on the noisy rule.
- [re-opened: arXiv:2002.08526v3, HTML] No value of δ. The user sets it by the context, for example by the aversion
  to risk (§2).

### R3. Garrido-Merchán, Hernández-Lobato 2020, PPESMOC (record D2, work 6b; read in part)

- Several objectives with constraints. The **final recommendation** keeps only points feasible "with high probability",
  and optimises the GP means on a grid (§5).
- [re-opened: arXiv:2004.00601v2, HTML] §5 gives no level. It points to Garrido-Merchán and Hernández-Lobato 2019 for
  the rule (not read). In the tests, a recommendation with one infeasible point counts as zero hypervolume (§5.1).

### R4. Daulton, Balandat, Bakshy 2021, qNEHVI (record D, paper 1; read in full)

- **Front under noise** (App. J): the evaluated designs that the posterior mean calls Pareto optimal. The record gives
  no feasibility rule for that front. This is the mean rule (my reading).
- **Inside the acquisition**: an improvement counts by a sigmoid of the constraint's value in each posterior sample
  (App. I.1, Eq. 21).
- The library BoTorch does the same: a smoothed feasibility indicator multiplies the utility (record D, *Library 1.
  BoTorch*, row *Outcome constraints*). Record D names no level for the final point, for BoTorch or for Ax.

### R5. Huo, Gu, Liu, Wang, Laporte 2025, HRBO (record A3, work 2; read in full)

- **Inside the acquisition**: a chance constraint, P(r(x) ≤ σ_c² | data) > 1 − ε_EI (Eqs. 18–21, p. 16).
- **Deciding feasibility by replication**: replicate the new point until P(feasible) > 1 − ε_r or P(infeasible) >
  1 − ε_r, or until a maximum number of runs (Eqs. 35–36, p. 23).
- **Evidence of the risk**: final solutions re-run 100 times: 5 of 10 were feasible for HRBO, 0 of 10 for the
  constrained BO baseline (Table 4, p. 41). In another test, on a queue, all 10 were feasible for both (Table E-1,
  p. 59).
- [re-opened: the PDF in `data/literature/huo2025/`; pages of the PDF file]
  - The levels in the test of Table 4: ε_EI = 0.1 and ε_r = 0.05, with 10 to 50 replications per point (p. 40).
  - A new point counts as feasible when P(feasible) > 1 − ε_r is finally met (p. 24). The final solution is the best
    one identified when the runs end (p. 40).
  - **Without a decision at the maximum number of runs, the mean rule decides**: the point is rejected if the posterior
    mean of the variance is above the limit, and accepted otherwise (Algorithm 2, line 6, p. 52, read on the rendered
    page).
  - So the 5 of 10 mixes two rules, the level 0.95 and the mean rule. It does not show that the level alone fails (my
    reading).
  - The authors conclude that a constraint in the acquisition alone is not enough. The test of feasibility and the
    allocation of the runs are crucial too (p. 41).

### R6. Horn, Dagge, Sun, Bischl 2017 (record D2, work 5; read in full, some tables not)

- A front read from noisy data is too optimistic (§3, challenge II; §4.3). The remedy tested: extra evaluations of each
  final Pareto point ("reinforced", §3.2). No constraints.
- In the artificial test, the front was then much closer to the true one (§4.3). In the machine-learning test, this
  strategy was worse than a repeated random search (§5.2).

### R7. Chew, Nguyen, Low 2025, BILBO (record B, work 2; read in full)

- Bilevel BO with constraints. It works with confidence bounds l, u of every function, with
  β_t = 2 log(|F||X||Z| t² π²/(6δ)) (Definition 4.1).
- Feasible points for the **search**: every point whose upper bound allows feasibility, u_c ≥ 0 (Definition 4.3;
  feasible means c ≥ 0 there). This rule is optimistic: it keeps a point that may be feasible.
- Follower's answers for the **search**: all points with u_f(x, z) ≥ l_f(x, best answer) (Definition 4.5); also a
  version for ε-optimal answers (§4.1).
- The two sets choose the next query. A pessimistic variant is not treated (check in record B).
- **For us (my derivation): rule (a) on the estimated set.** Let l and u be bounds that hold for Π and G at all the
  responses together, at a fixed x_M. Accept x_M if u_G(x_O) ≤ 0 at every x_O with u_Π(x_O) ≥ max l_Π − ε.
  - If x_O is ε-best, then u_Π(x_O) ≥ Π(x_O) ≥ max Π − ε ≥ max l_Π − ε. So x_O is tested, and G(x_O) ≤ u_G(x_O) ≤ 0.
  - So an accepted policy is feasible whenever the bounds hold. If they hold with posterior probability ≥ p, the policy
    also passes rule (b) at level p. The converse can fail, so this version is stricter than rule (b).
  - It joins BILBO's set of plausible answers with the margin of W3. I did not find it as published.

### R8. Bai, Jin, Wang, Xiong 2021 (record B, work 1; read in full)

- The follower's ε-best-response set is estimated with a smaller tolerance, 3ε/4, from sample means (Algorithm 1). Then
  BR_{ε/2} ⊆ estimated set ⊆ BR_ε for all leader actions, with probability 1 − δ (Appendix C.3).
- So a published margin exists for the **set of responses** itself: a margin on ε. No constraints, no GP.
- **For us (my derivation): our margin must go the other way.** Their set can miss a part of BR_ε. A constraint at every
  ε-best response needs a set that contains BR_ε. If the error of the estimate of Π is at most e at every response, the
  tolerance ε + 2e is enough: if Π(x_O) ≥ max Π − ε, then the estimate at x_O is ≥ its maximum − (ε + 2e).

### R9. Marchesi, Trovò, Gatti 2020 (record B2, work 3; read in full)

- The follower's worst answer is computed on the lower confidence bound of a GP, not on its mean (§4). The answer
  returned is right with probability ≥ 1 − δ (Theorem 4.1); δ = 0.1 in the tests (§7.1). Zero-sum game, no constraints.

### R10. Picheny, Binois, Habbal 2019 (record B2, work 6; read in full)

- A probability of a statement about **all responses**, from the joint GP posterior: the probability of equilibrium
  P_E(x), "each player's action is the best among its alternatives" (§3.1, Eqs. 11–14). For many alternatives it is
  estimated from posterior draws (§3.1).
- **Final answer**: the design with the largest P_E (§3.2.3). A possible stopping rule: max P_E ≥ 1 − ε (§3.2.4).
- No constraints (§5).

### R11. The rule with known functions: a constraint at every near-optimal answer

- Beck, Ljubić, Schmidt 2023, Problem (9), p. 9 (record B3, work 1; read in part: pp. 1–29, 32, 36–43): the leader's
  constraints must hold for every ε-optimal answer of the follower.
- Besançon, Anjos, Brotcorne 2024, Eq. (3), constraint (3e) (record C2, S2; read in part): the same rule, named
  near-optimality robustness.
- Besançon et al. name the class of this constraint: a generalised semi-infinite constraint, with decision-dependent
  uncertainty (§2). To check it: maximise G over the near-optimal answers of the follower (§2, problem (5)).
- Both assume known functions, without noise. So they give the target, not a rule to test it with an estimated model.

### R12. Constants of the confidence bounds in the works of our records

- Sessa, Bogunovic, Kamgarpour, Krause 2020 (record B, work 5; read in full): β_t = 0.5 in practice, because the
  values of the theory are too conservative (§4.1).
- Dogan, Prestwich, O'Sullivan 2025 (record B2, work 9; read in full): weight 2 in the lower confidence bound (§4.1).
- Both use the bound to choose the next point, not to call a point feasible. So there is no single usual constant.

### R13. Audet, Dijon, Diouane 2026: the referee (record B2, work 4; read in full)

- After the search, a referee solves the follower's problem again at the claimed leader point. It revokes the claim if
  it finds an answer that is better by more than ε (§3.1, Definition 2). It can revoke a claim, but never certify it
  (§3.1). No noise.
- The cheap version checks only the last point (End-Point, §3.1).

## Entries: works read on the web

At most five works, as the brief asks. All read on 29 Dec 2026 as open HTML pages. No file was downloaded.

### W1. Gelbart, Snoek, Adams 2014: Bayesian optimization with unknown constraints

**Bibliographic data.** Gelbart, M. A., Snoek, J. and Adams, R. P. *Bayesian optimization with unknown constraints*.
arXiv:1403.5607v1, 22 Mar 2014, the only version (arXiv page). URL: `https://arxiv.org/html/1403.5607`.

**Evidence basis.** Read in full: §1–§5, the footnotes, Table 1, the reference list. Figures are images: captions only.
The proceedings version was not compared.

**Facts.**
- **Name of the rule: probabilistic constraint** (§1.5, Eq. 4). C(x) is the event "the constraint holds at x". The rule
  is Pr(C(x)) ≥ 1 − δ, with a minimum confidence 1 − δ that the user chooses.
- **It is the definition of the problem, so it holds for the solution.** Minimise E[f(x)] subject to
  Pr(C_k(x)) ≥ 1 − δ_k for every constraint k (§1.5, Eqs. 5–6). The text asks that a solution meets all of them (§1.5,
  after Eq. 5).
- **Per constraint or joint.** The main form has one level δ_k per constraint. A joint form, the probability that all
  constraints hold together, is named as another reasonable choice (§1.5, footnote 1). It is not developed.
- **Computation.** The constraint is a latent GP g_k with C_k(x) ⟺ g_k(x) ≥ 0. Then Pr(C_k(x)) is the Gaussian
  distribution function at the GP's mean and variance (§2.2). Objective and constraints are independent GPs (§2.1).
- **Inside the acquisition**, the rule has three roles:
  - the target t of the expected improvement is the best mean objective among the points that meet the probabilistic
    constraints (§1.2, last sentence before Eq. 2; §1.5, Eq. 6);
  - the expected improvement is multiplied by the product of the probabilities (§3.1, Eqs. 7–8). No threshold there;
  - if no point meets the rule, the acquisition is the product of the probabilities alone (§3.2, Eq. 9).
- **Levels used:** δ = 0.05 for every constraint in the test on Monte Carlo tuning (§4.4); 0.99 in the example of
  Figure 1 (panel f). The text gives no level for the tests of §4.2–§4.3. It gives no rule to choose δ: the user sets
  the balance of cost and risk (§5).
- The text reports no test of how often the final point is infeasible.

**For us (my reading).**
- For a constraint on one output with a Gaussian posterior, this rule **is** the margin rule (a):
  Pr(G(x) ≤ 0) ≥ p ⟺ mean + z_p σ ≤ 0, with z_p the p-quantile of the standard normal law. So β = 1.64 for
  p = 0.95 and β = 2.33 for p = 0.99.
- Footnote 1 is the closest hint, in this paper, of rule (b): one joint probability for several constraints at once. Our
  rule needs one constraint per answer x_O, and the set of answers is itself uncertain. The paper does not treat this.

### W2. Qing, Moss, Dhaene, Couckuyt 2023: PF2ES, entropy search for the feasible Pareto front

**Bibliographic data.** Qing, J., Moss, H. B., Dhaene, T. and Couckuyt, I. *{PF}²ES: Parallel feasible Pareto frontier
entropy search for multi-objective Bayesian optimization*. arXiv:2204.05411, v1 of 11 Apr 2022, v2 of 21 Feb 2023
(arXiv page; it names no venue). URL: `https://arxiv.org/html/2204.05411`.

**Evidence basis.** Read in full: §1–§7, Appendices A–I, Tables 1–3, Algorithms 1–2, the footnotes; the reference list
skimmed. Figures are images: captions only.

**Facts.**
- Problem: several objectives and several unknown constraints g(x) ≥ 0, one level (§2.1, Eq. 1).
- **Rule for the reported front** (Appendix E.2, Eq. 22), named out-of-sample recommendation: search the whole design
  space for the Pareto set of the posterior **means** of the objectives, under one condition per constraint: the
  probability that the constraint's value exceeds a small margin η_c is at least C_Fea.
  - C_Fea = 0.95. If no point meets it, C_Fea is lowered in steps of 0.05.
  - η_c = 0.5 % of the observed range of the constraint. So the rule joins a probability level and a small margin on
    the value.
  - The text calls the rule conservative and model-based. It names two earlier works with a similar rule:
    Garrido-Merchán and Hernández-Lobato 2020 (our R3) and Ungredda and Branke 2021.
- **What the mean rule does.** The setting C_Fea = 0.5, η = 0 is the posterior-mean rule (my reading). The authors call
  it aggressive. They state that it covers the true front faster, that it can report infeasible points, and that the
  violation is often very small (order 1e-3) (Appendix E.2). They show no table for this statement; I read only the
  captions of the figures. Their advice: choose C_Fea and η by the violation that the application tolerates.
- The other way, in-sample recommendation, takes the front from the evaluated points (Appendix I.1).
- **Inside the acquisition**: no threshold. The probability of improvement is multiplied by the pf (Remark 1); the
  constraints are independent GPs (§2.2; Eq. 9). If no evaluated point is predicted feasible, the baseline EHVI-PoF
  maximises the pf first (Appendix E.3).
- Limits: the acquisition assumes observations without noise (§3.1, text after Eq. 5). The recommendation rests on the
  posterior mean, so it depends on the model's accuracy; a Bayesian version is named as future work (§6).
- My check: Eq. 22 prints 1 − Φ((m − η)/σ) ≥ C_Fea. With g ≥ 0 as the feasible side, the probability is
  Φ((m − η)/σ). So the printed sign is reversed. The text around it leaves no doubt about the aim.

**For us (my reading).**
- This is the closest published rule for our front: objectives by the mean, constraints by pf ≥ 0.95, checked one
  constraint at a time. It has no follower and no set of answers.
- It confirms our problem: the mean rule can report infeasible points, with small violations.
- The level holds for each policy alone. If a front has ten policies at 0.95 each, all ten are feasible with
  probability 0.60 when the errors are independent (my computation).

### W3. Berkenkamp, Krause, Schoellig 2020: safe Bayesian optimisation with several constraints (SafeOpt-MC)

**Bibliographic data.** Berkenkamp, F., Krause, A. and Schoellig, A. P. *Bayesian optimization with safety constraints:
safe and automatic parameter tuning in robotics*. arXiv:1602.04450, v3 of 7 Apr 2020 (stamp of the page). URL:
`https://arxiv.org/html/1602.04450`.

**Evidence basis.** Read in full: §1–§7 with the proofs, Algorithm 1, the footnotes; the reference list skimmed. Figures
are images: captions only. A journal version, if there is one, was not compared.

**Facts.**
- Problem: maximise f(a) subject to g_i(a) ≥ 0 for every constraint i. All functions are unknown and observed with
  noise (§2, Eq. 1).
- **The margin rule (a), and its name: the safe set.** The interval of each function is mean ± β_n^{1/2} · sigma (§4.1,
  Eq. 10). A point is in the safe set if the lower end of the interval is ≥ 0 for every constraint (§4.3, Eq. 24). For
  our sign, G ≤ 0, this is mean + β^{1/2} · sigma ≤ 0.
  - Eq. 24 is the practical version. The version of the theory also uses a Lipschitz constant (§4.1, Eq. 11).
- **Use 1, in the search:** only points of the safe set are evaluated (Algorithm 1; Eq. 15). Safety during the search is
  the aim of the method (§1).
- **Use 2, for the reported point:** the best parameters at any iteration are the point of the safe set with the highest
  lower bound of f (§4.1, Eq. 17). So the margin acts on the constraints and on the objective.
- **β from the theory** (§4.2, Lemma 1, Eq. 18): β_n^{1/2} = B + 4σ·sqrt(γ_{(n−1)|I|} + 1 + ln(1/δ)). B bounds the norm of
  the function, σ is the noise level, γ is the information capacity of the kernel. The intervals then hold for all
  points, all functions and all iterations **together**, with probability ≥ 1 − δ.
- **β in practice** (§4.3): the value of the theory may be too conservative. A constant may be used. This bounds, roughly,
  the failure probability of each iteration, not of the whole run.
- **Level used:** β^{1/2} = 2 in the tests on a real quadrotor (§5.3). Figure 2 also shows 2 sigma.
- **Guarantees:** every evaluated point meets the constraints, with probability ≥ 1 − δ (Theorem 1; Lemma 2 for the
  practical safe set). After enough iterations, the reported point is within ε of the best point that can be reached
  safely (Theorem 1, part 2).
- **Condition on the model** (§5.2): the kernel parameters are fixed before the tests. With a maximum-likelihood fit
  during the search, the interval is not guaranteed to contain the true function.
- **External variables** ("contexts", §3.3, §4.2.1): the constraint is guaranteed at the context of the current iteration
  (Theorem 2, part 1). The rule does not ask that the constraint hold at all contexts at once (my reading).
- Result: the text reports that no unsafe point was evaluated in the tests of §5.3 and §5.5.

**For us (my reading).**
- Rule (a) is a published method for both uses: the search and the reported point. The constant in this work is 2.
- A constant of 2 is a level **per point and per constraint**: 97.7 % for a Gaussian posterior. It is not the level of
  a whole set of answers. The bound of Lemma 1 holds for all points together, so it covers a set, but it is wide.
- The search in our study has no safety need: an infeasible simulation costs only time. So the margin is needed for the
  report and for the front, not for the choice of the next run.

### W4. Azzimonti, Ginsbourger, Chevalier, Bect, Richet 2020: conservative estimates of an excursion set

**Bibliographic data.** Azzimonti, D., Ginsbourger, D., Chevalier, C., Bect, J. and Richet, Y. *Adaptive design of
experiments for conservative estimation of excursion sets*. arXiv:1611.07256, v6 of 4 Feb 2020 (stamp of the page). URL:
`https://arxiv.org/html/1611.07256`.

**Evidence basis.** Read in full: §1–§6, Appendices A and B, Tables 1–3, the footnotes; the reference list skimmed.
Figures are images: captions only. The supplementary material (a PDF) was not read. A journal version was not compared.

**Facts.**
- Object: the set Γ of the inputs whose output is on the good side of a threshold (§1, Eq. 1). In the test case, Γ is the
  set of safe configurations, where the output is at most a limit (§5, Eq. 11). A GP models the function from noisy
  observations (§2, Eq. 2).
- **Pointwise rule** (§2.1, Eq. 3): keep the points x with P(x ∈ Γ) ≥ ρ. This is the pf, with a level ρ. The set is named
  Vorob'ev quantile. The level ρ = 0.5 is not conservative (§2.1). For a Gaussian posterior it is the mean rule (my check).
- **Joint rule, and its name: conservative estimate at level α** (§2.1, Eq. 4). Take the largest set C, in a family of
  sets, such that P(C ⊂ Γ) ≥ α. This is one joint probability: **every** point of C is on the good side. The authors
  attribute the notion to French and Sain 2013 and to Bolin and Lindgren 2015 (not read by me).
- **A pointwise level does not give the joint level** (§2.1, Table 1, one example with 10 evaluations, estimated from 100
  posterior draws):

  | Pointwise level ρ | Joint probability that the whole set is inside Γ |
  |---|---|
  | 0.50 | 0.07 |
  | 0.95 | 0.87 |
  | 0.987 (the conservative estimate at α = 0.95) | 0.95 |

- **Computation** (§2.1): replace C by many points of C. Compute the joint Gaussian probability that all of them are on
  the good side. Posterior draws of the function are named as an alternative way.
- **Level used:** α = 0.95 in all tests (§4, Table 3; §5; §6). The authors advise to test other levels too, such as 0.99
  and 0.995, and to compare (§6).
- **Use:** the final answer is the set itself, the region that is declared safe (§1, §5). The rule also drives the choice
  of the next runs: they reduce the part of Γ that the estimate misses (§3.2, Definition 2). There is no objective to
  optimise and no second player.
- **Limit** (§6): the control of false positives holds under the GP model. With a poor model, the estimate is not
  necessarily conservative. For a fixed model, a higher level may reduce this problem. The tests use maximum-likelihood
  hyperparameters; a fully Bayesian treatment would be more conservative (§3.2, §6).

**For us (my derivation).**
- Write B for the set of ε-best responses and Γ for the set of responses with G ≤ 0, at a fixed x_M. Rule (b) is
  P(B ⊂ Γ) ≥ p. This is the condition of Eq. 4, with one change: B is random too, because Π is estimated.
- With B fixed (the set estimated from the mean of Π), the condition is exactly the one of this paper. So the joint
  probability over a **given** set is published, under the name conservative estimate. The level in that work is 0.95.
- A margin with β = 1.64 at each response is a pointwise level of 0.95. On the example of Table 1 the joint level is then
  0.87. To reach 0.95 the example needs ρ = 0.987, which is β = 2.23 (my computation).

### W5. El Amri, Le Riche, Helbert, Blanchet-Scalliet, Da Veiga 2023: BO with chance constraints (EFISUR)

**Bibliographic data.** El Amri, R., Le Riche, R., Helbert, C., Blanchet-Scalliet, C. and Da Veiga, S. *A sampling
criterion for constrained Bayesian optimization with uncertainties*. arXiv:2103.05706, v4 of 11 Dec 2023 (stamp of the
page). The page names SMAI Journal of Computational Mathematics, vol. 9, pp. 285–309, 2023, as the place of publication.
URL: `https://arxiv.org/html/2103.05706`.

**Evidence basis.** Read in full: §1–§6, Appendices A and B, the footnotes, the reference list. Figures are images:
captions only. The journal version was not compared.

**Facts.**
- Problem: choose x to minimise a mean cost, under constraints g_i(x, U) ≤ 0. U is a random input with a known law. The
  constraints must hold together with probability at least 1 − α over U (§2.1, Eq. 1).
- **Name of the rule: chance constraint, or reliability constraint** (§1; §2.1). The probability is over the random input
  U. It is a part of the problem. It is not the doubt of the model.
- **The GPs are built on the joint space of x and u** (§2.2). For one draw of the GPs, the constraint at x is one number:
  1 − α minus the share of the values u at which all constraints hold. This number C(x) is random, and not Gaussian (§2.2).
- **Inside the acquisition:** the expected improvement is multiplied by P(C(x) ≤ 0), the probability under the GP that x
  meets the chance constraint (§3, Eq. 6 and the text after it). No threshold there.
- **Computation of P(C(x) ≤ 0) by joint draws** (§5.2, Eq. 20): draw N functions from the GP on M values of u, at a fixed
  x. In each draw, check the condition over all the M values. The probability is the share of the draws that pass.
  N = 1000 and M = 300 by default.
- **Rule for the current best feasible point:** the least mean cost among the evaluated points at which the constraint
  holds **in expectation**, E[C(x)] ≤ 0 (§3, Eq. 8). So this rule uses no confidence level on the model. The results of the
  tests are given for this point (§5.3, Figure 4; §5.4, Figure 6). If no point passes, the point with the largest
  expected share is taken (§3, after Eq. 9).
- **Levels used:** α = 0.05 in both tests (§5.3, §5.4).
- **How good is the expectation rule** (§5.3, Figure 4, by an independent Monte Carlo check): from iteration 25, all the
  points reported by the full method meet the chance constraint. With values of u chosen at random, some do not.
- **Check of the final point** (§5.4, Figure 9): 500 repeats of the estimate with N = 1000 and M = 1000 on the final GPs.
  The target 0.95 lies below the confidence interval of the estimates. So the authors accept the point.
- Worst-case constraints over a **known** set of values are named as the way to go when no law of U is known (§1). The
  paper does not develop them.
- The runs of the simulator have no noise in the model of §2.2 (my reading: the GPs are conditioned on the exact values).

**For us (my derivation).**
- The computation of Eq. 20 has the structure of rule (b): GPs on the joint space, a fixed policy, joint draws over the
  second input, one yes-or-no answer per draw, then the share of the draws that pass. To get rule (b), replace the test in
  each draw by: "G ≤ 0 at every x_O that is ε-best **in this draw**".
- The difference: the law of U is known and does not depend on x. Our set of responses depends on x_M, and it is itself
  estimated, through Π.
- On names: in this work "chance constraint" speaks of a random input. In rule (b) nothing is random but the model. So
  "probability of feasibility" is the clearer name for rule (b).

## Entries: works read from PDF files

Two works, the near leads of the search of 29 Dec 2026. Read on 30 Dec 2026. The PDF files are kept outside git. Six web
searches on 30 Dec 2026 checked the bibliographic data only.

### W6. Paulson, Shao, Mesbah 2021: probabilistically robust Bayesian optimisation (PRBO)

**Bibliographic data.** Paulson, J. A., Shao, K. and Mesbah, A. *Probabilistically robust Bayesian optimization for
data-driven design of arbitrary controllers with Gaussian process emulators*. 60th IEEE Conference on Decision and
Control (CDC), Austin, Texas, December 2021, pp. 3633–3639. The PDF shows no DOI, and the web searches found none. The
page of the paper is `https://ieeexplore.ieee.org/document/9683046`. File read: `prbo_par10327655.pdf`, 7 pages, the
published pages, from the public repository of the US National Science Foundation
(`https://par.nsf.gov/servlets/purl/10327655`).

**Evidence basis.** Read in full, all 7 pages: §I–§VII, Algorithm 1, the proof of Theorem 1, Figures 1–3, the reference
list.

**Facts.**
- Problem (§II, Eq. 5, p. 3634): choose the parameters θ of a controller. Minimise the worst cost, max over w of
  φ_1(θ, w), under φ_i(θ, w) ≤ 0 **for every w** in a set W, for i = 2, …, P. The authors name the class: semi-infinite
  programming.
- **The second variable w contains the doubt of the model** (§II, p. 3634): w holds the initial state, the disturbances
  and f|D. f|D is a random function, drawn from the posterior of a GP of the unknown dynamics. In the test, there is no
  disturbance and the initial state is fixed (§VI, pp. 3637–3638). So the GP is the only random part there.
- That GP is trained once, before the search, on 300 measurements (§VI, p. 3637). The search adds no measurement to it
  (§V, steps 1–4, p. 3637).
- **Name of the rule: joint probabilistic performance levels** (§IV, Definition 1, Eq. 18, p. 3636). The numbers
  γ_1, …, γ_P have this name, with violation probability ε, if Pr(φ_i(θ, w) > γ_i for some i) ≤ ε at the given θ. This ε
  is a probability. It is not our ε.
- **Computation** (§II, Eq. 7, p. 3634; §IV, Theorem 1, Eqs. 19–20, p. 3636): draw w independently N times. Take as γ_i
  the largest φ_i(θ, w) over the N draws. If N ≥ log(P/δ) / log(1/(1 − ε/P)), then the γ_i are joint probabilistic
  performance levels, with confidence at least 1 − δ over the draws.
  - Hypotheses of Theorem 1: finitely many functions φ_i; independent draws from the law of w; θ is given. It asks
    nothing about continuity, convexity, the law of w or the size of W (§IV, pp. 3636–3637).
  - The proof gives each function the share ε/P of the violation, and the share δ/P of the doubt (p. 3636).
- **Rule for a feasible design** (§VI, p. 3638): Eq. 18 holds for ε = 0.1 and δ = 10⁻⁴. The test is γ_2 ≤ 0: the
  constraint holds in **all** N = 194 draws. So the test does not certify every w. It certifies a probability of at
  least 1 − ε over w (my reading).
- **The test inside one draw** (§VI, Eq. 26, p. 3638): φ_2 is the largest violation of the two bounds over all time
  steps, along the path of states that this draw gives. So each draw has its own set of points at which the bounds are
  tested (my reading). The bounds themselves are known functions.
- **Inside the acquisition: a weight, without a level** (§V, Eq. 22, p. 3637). The values γ_i at the evaluated designs
  are the data of new GPs over θ. The acquisition is a usual one, times the product of the probabilities that the worst
  case of each constraint is ≤ 0. Without a feasible design, the product alone can be used. The test uses another
  algorithm, named ADMMBO (§VI, p. 3638).
- **Final point:** the text states no rule for it. Figure 2 follows the least estimated worst cost among the feasible
  designs, over 40 iterations (p. 3638). So the final design is the feasible one with the least γ_1 (my reading).
- **Check of the final point** (§VI, pp. 3638–3639, Figure 3): 194 draws of the GP, and all of them meet the bounds. A
  nominal design, used for comparison, breaks them. The text reports no run of the final design on the true system,
  although the test knows this system (Eq. 23).
- **Limits.** The functions of a GP are not bounded, so a worst case over all of them is not defined. The authors cut
  the draws to a confidence region (§III-C, Remark 2, p. 3636). They do not give its size. They state that the method
  needs no later check of the final design (§I, p. 3633; §VII, p. 3639). This holds under the GP only (my reading).

**For us (my derivation).**
- **Rule (b) is a case of Definition 1.** Take θ = x_M and w = one joint draw of Π and G. Take one function, P = 1:
  φ(x_M, w) is the largest G_j over all constraints j and over all x_O that are ε-best **in this draw**. Rule (b) at
  level p is then Eq. 18 with γ = 0 and violation probability 1 − p.
- So a published rule has the form of rule (b): one probability over the posterior draws of a GP, and in each draw the
  constraint must hold at every point of a set that this draw gives. Two parts of rule (b) are not in the paper: the set
  is not a set of near-optimal answers of a second player, and the constraint functions are not estimated.
- **The level agrees with ours.** The 0.90 covers the cost and the constraint together. For the constraint alone, the
  proof gives 0.95, because ε/P = 0.05, with confidence 1 − 5·10⁻⁵.
- **"All draws pass" is stricter than its level.** A design that meets the constraint with probability 0.99 passes all
  194 draws only with probability 0.14. The chance is one half at 0.996 (my computation).
- **Our test accepts a share of the draws.** It asks that 0.95 of 1024 draws pass (`zrt.search.players`,
  `_FEASIBILITY_DRAWS`). With independent draws, a policy whose true probability is 0.94 passes with probability 0.09,
  and one with 0.93 with probability 0.005 (my computation). So the number of draws adds an error of about 0.007 to the
  share, one standard deviation. Our draws come from a Sobol sequence and are not independent, so these numbers are a
  guide only.
- **The split of the level has a precedent.** The proof gives each function the share ε/P. Our acquisition gives each
  constraint the share (1 − p)/h (`phase_1/spec.tex`, *Constraints of the acquisition*).
- **The two layers of our search have a precedent.** PRBO makes one number per constraint from the draws, the largest
  value. It fits a new GP over θ to these numbers, and weights the acquisition by the probability that they are ≤ 0. Our
  search has the same two layers. Its number is a quantile over the draws, the q_j of `phase_1/spec.tex`.
- **What Theorem 1 does not cover:** its θ is given before the draws. The paper does not discuss that the final design
  is chosen after them. With new draws at each iteration, the doubts add up to at most 40 · 10⁻⁴ = 0.004 for the 40
  iterations (my computation).

### W7. Kudva, Sorourifar, Paulson 2022: constrained adversarially robust Bayesian optimisation (CARBO)

**Bibliographic data.** Kudva, A., Sorourifar, F. and Paulson, J. A. *Constrained robust Bayesian optimization of
expensive noisy black-box functions with guaranteed regret bounds*. AIChE Journal 68(12), e17857, 2022,
doi:10.1002/aic.17857, open access. File read: `carbo_par10394899.pdf`, 20 pages, the published version, from the public
repository of the US National Science Foundation (`https://par.nsf.gov/servlets/purl/10394899`).

**Evidence basis.** Read in full, all 20 pages: §1–§7, Algorithm 1, the proofs, Tables 1–2, Figures 1–5, the reference
list. The code of the authors, named on p. 19, was not opened.

**Facts.**
- Problem (§2, Eq. 1, p. 3): choose a design θ. Minimise the worst cost, max over w of f(θ, w), under g_i(θ, w) ≤ 0
  **for every w** in a set W(θ), for i = 1, …, m. The authors name the class: generalised semi-infinite programming.
- **The set W(θ) may depend on the design, but it is known** and compact (Assumption 1, item 1, p. 3). The authors read
  w as the move of an adversary who plays after the design (§2, p. 3).
- One GP per function, over θ and w together (§3.1, p. 5). The runs have Gaussian noise (Assumption 1, item 5, p. 4).
- Bounds at each pair (θ, w): UCB = μ + β^{1/2} σ, the upper one, and LCB = μ − β^{1/2} σ, the lower one (Eq. 9, p. 6).
- **Rule for the final point, and its name: the smallest penalised upper confidence bound** (Algorithm 1, line 10,
  Eq. 14, p. 6). Among the designs that were run, take the one with the least value of
  max_w UCB_f(θ, w) + ρ · Σ_i max(0, max_w UCB_gi(θ, w)).
  - A design has no penalty exactly when the upper bound of every constraint is ≤ 0 **at every w** in W(θ).
  - It is a penalty, not a strict condition. The rule returns a design also when all designs have a penalty (my
    reading).
  - Eq. 14 uses, for each design, the data before its run. A variant uses the last data for all designs (Remark 4,
    p. 11). The reactor test below uses the variant (Eq. 39, p. 17).
- **In the search, the lower bound** (Eqs. 12, 13 and 15, pp. 6–7): the next design minimises the same sum with LCB in
  the place of UCB. So a design that may be feasible stays in the search. Then each function is run at the w with its
  largest UCB. The authors reject the mean for the search: with few data, it can cut off a large part of the feasible
  region (§3.2, p. 7).
- **Guarantee of the bounds** (§4.2, Lemma 1, p. 9): they hold at all pairs (θ, w), all iterations and all functions
  **together**, with probability at least 1 − α.
  - Hypotheses: a finite number |X| of pairs; functions drawn from the GPs; known kernel parameters (§5.2, p. 12);
    β_t = 2 log((m + 1) |X| t² π² / (6α)). Compact convex sets need a larger β_t (§5.1, Eq. 28, p. 12).
- **Guarantee of the final point** (§4.3, Theorem 3, p. 11): it converges to the set of best robust designs, with
  probability at least 1 − α, when the number of iterations grows without limit.
  - Further hypotheses: a best robust design exists, and at each such design a regularity condition holds, the
    Mangasarian–Fromovitz constraint qualification (Assumption 3, p. 4); ρ is at least a threshold, which is unknown
    before the search (§4.1, Theorem 1, p. 8; §5.4, p. 12).
  - After T iterations, the excess of the worst cost plus the penalty of the final point is at most sqrt(β_T Ψ_T / T),
    with the same probability (§4.2, Theorem 2, Eq. 23, p. 10; proof of Theorem 3, p. 11). Ψ_T depends on the kernels
    and on the noise. For common kernels it grows more slowly than T.
  - So the final point can still have a small violation after T iterations. The paper gives no probability that it has
    none (my reading).
- **Level used** (§5.1, p. 12): β_t = 4, so β^{1/2} = 2, which is 0.977 per point (my computation). The authors say
  that the values of the theory are often too conservative in practice. Also: ρ = 10³ (§5.4, p. 12), and kernel
  parameters from maximum likelihood (§5.2, p. 12).
- **Advice for the final choice** (§5.7, p. 13): report a ranked list of designs, not one. At each good design, spend
  extra runs on a standard BO over w, to improve the estimate of the worst cost and of each constraint near its limit.
  If the constraints are essential, prefer a design whose worst upper bound is not too close to 0.
- **The joint probability over the set, as an acquisition** (§5.8, Eq. 33, p. 14): if feasibility is critical and the
  runs are few, choose the θ with the largest product over i of P(g_i(θ, w) ≤ 0 at every w in W(θ)). There is no level.
  The tests of §6 do not use it. A search that starts with it and then goes back to Eq. 12 is left to future work.
- **Test on a known function** (§6.1, pp. 14–16): 5 repeats. The final points come close to the true robust solution
  (Figure 3). The text does not count the infeasible ones.
- **Test on a reactor simulator** (§6.2, pp. 15–18): one search, with 10 random points and 90 iterations. The ten best
  designs have upper bounds below 0 for both constraints (Table 2, p. 17). The authors then ran the simulator at 200
  random values of w, for each of the first three designs (p. 17). **A constraint was broken** at about 2 % of the
  values for the first design, at 0.5 % for the second, and at none for the third (p. 18).
  - The authors read this as a match with Table 2 (p. 18). The order matches: the margin of the first constraint grows
    from the first design to the third. But the bounds of Table 2 predict no violation at all (my reading).
  - The text of §6.2 names no noise of the simulator. So the violations come from the error of the GP, or from a search
    over w that missed the worst value (my reading).
- One objective only. Several objectives are future work (§7, p. 19).

**For us (my derivation).**
- With a known profit Π, our problem with one objective would be a case of theirs: W(θ) = BR_ε(x_M). Our Π is
  estimated, so our set is not known. This breaks their Assumption 1, item 1.
- **Their final rule is rule (a) at every point of a known set.** With the β_t of Lemma 1, a design without penalty is
  feasible at every w with probability at least 1 − α. The constant 2 does not give this. For 10⁶ pairs, two
  constraints, t = 90 and α = 0.05, Lemma 1 asks for β^{1/2} = 7.4 (my computation).
- **A level under the model is not enough.** In the reactor test, three designs passed the margin at every w, and the
  simulator broke a constraint for two of them. It is one search only, but it supports new runs of the final policies.
- **Eq. 33 is the probability of rule (b) for a known set**, one constraint at a time. With an estimated set, the
  product over the constraints is not exact: the constraints share the same random set.
- **Do not copy Eq. 34 (p. 14).** It computes the probability of Eq. 33 with one standard normal number for all w. This
  is right if the errors of the GP at all w are perfectly correlated. In general it gives the smallest pointwise
  probability over w, which is an upper bound of the joint probability. In my example with 41 values of w, Eq. 34 gives
  0.94. Joint draws give 0.93 when the errors are correlated over long distances, and 0.52 when they are correlated
  over short ones. Our search draws the GP jointly over all candidate responses, so it does not have this error.
- **The reserve runs.** Our reserve repeats the known worst responses of the policies of the front
  (`phase_1/spec.tex`, *Search driver*). The advice of §5.7 goes further: at a final policy, also search for a worse
  response.
- **The acquisition.** W7 is optimistic in the search and pessimistic in the final choice. Our search puts the
  pessimistic q_j into the acquisition, as W6 does with its largest value. So both ways are published. W7 gives a
  reason to compare them: with few data, even the mean cuts off a large part of the feasible region (§3.2, p. 7). A
  pessimistic value cuts off more (my derivation).

### W4, W6, W7 and rule (b) side by side (my derivation)

At a fixed decision, let B be the set of points at which the constraint is tested, and Γ the set of points at which it
holds.

| Rule | B | Γ | Condition | Level |
|---|---|---|---|---|
| Conservative estimate (W4) | given | estimated | P(B ⊂ Γ) ≥ level | 0.95 |
| PRBO, in its test (W6) | the path of states of each draw | known | P(B ⊂ Γ) ≥ level | 0.95 for the constraint alone |
| CARBO, final point (W7) | given; it may depend on the design | estimated | μ + 2σ ≤ 0 on B, or a penalty | 0.977 per point |
| CARBO, Eq. 33 (W7) | given; it may depend on the design | estimated | the largest P(B ⊂ Γ) | none |
| Rule (b) | the ε-best responses of each draw | estimated | P(B ⊂ Γ) ≥ level | 0.95 |

- Each half of rule (b) is published: an estimated Γ with a given B (W4, W7), and a random B with a known Γ (W6).
- Definition 1 of W6 allows any function of the draw, so it covers rule (b), where both B and Γ are random.

## Checks by the main session (30 Dec 2026)

- W6 (PRBO), checked in the PDF: Definition 1 with Eq. 18 (p. 3636); Theorem 1; the test with 194 draws and the level
  0.90 for the cost and the constraint together (p. 3638). Correct as recorded.
- W7 (CARBO), checked in the PDF: Eqs. 12 and 14 with β = 2 (p. 6); the test on the reactor simulator, where two of the
  three final designs broke a constraint in new runs (pp. 17–18). Correct as recorded.

## Search log

- **Our records.** All files of `phase_1/literature/` were searched for *feasib*, *constraint*, *probab*, *chance* and
  *semi-infinite* (29 Dec 2026). No record holds a rule for a constraint on an estimated set of responses. The nearest
  are R7, R8, R10 and R11.
- **Web.** 21 searches on 29 Dec 2026 with the built-in web search, a service limited to the United States. The results
  served only to choose what to read. The last column rests on titles and snippets, except for the works read.
- *Aim*: "levels" is the search for names and levels (4 searches). "Set" is the search for a constraint that must hold on
  a set of responses or of uncertain values (17 searches).
- Numbers such as 2105.13245 are arXiv numbers. PAR is the public repository of the US National Science Foundation.

| No. | Aim | Query | Leads | Result |
|---|---|---|---|---|
| 1 | levels | Bayesian optimization unknown noisy constraints final recommendation point feasible with probability at least 1-delta posterior mean Gaussian process | 2105.13245, 2310.08751, 1910.07003, 2312.03212 | leads only |
| 2 | set | bilevel Bayesian optimization pessimistic constraint must hold for all near-optimal lower-level solutions Gaussian process posterior samples probability of feasibility | works of our records; 2612.15004 | no match |
| 3 | set | conservative estimate excursion set Gaussian process joint probability set contained in feasible region control false positives alpha 0.95 adaptive design | 1611.07256 (W4), 2605.29516, 2310.07315, 2105.11357 | match for a given set |
| 4 | set | Stackelberg game Bayesian optimization leader constraint must hold under estimated follower best response set Gaussian process confidence bounds robust feasible noisy | 2504.03745, 2007.05271 (record B), 2510.01387 | no match |
| 5 | set | robust constrained Bayesian optimization worst-case constraint over uncertainty set all environments Gaussian process feasible with high probability reported solution | CARBO (PAR 10394899), PRBO (PAR 10327655), ARBO (PAR 10329802), 2006.08222, 2204.00527, 2405.19059, 2510.03893 | near leads, not read |
| 6 | levels | noisy constrained multi-objective Bayesian optimization identify feasible Pareto set final recommendation probability of feasibility threshold 0.95 simulation | 2204.05411 (W2), 2411.03641, PAR 10618152, 1609.01051, 2303.13034 | match for the front |
| 7 | levels | safe Bayesian optimization multiple constraints confidence bounds beta = 2 in practice safe set final reported optimum best lower bound within safe set | 1602.04450 (W3), 10.1007/s10994-021-06019-1, 2609.09403, 2501.12969, 2306.17815, 2512.11580, 2402.15347 | match for the margin |
| 8 | set | semi-infinite constrained Bayesian optimization Gaussian process constraint for all values of uncertain parameter joint posterior sampling probability of feasibility worst case constraint violation | 2103.05706 (W5), PRBO, CARBO, PAR 10482896, 2204.00527, 2101.08743 | match for a random input |
| 9 | set | safe learning Stackelberg game leader constraints depend on unknown follower response Gaussian process high probability constraint satisfaction incentive design | 2504.03745, 2007.05271, 2210.03852, 2405.18209, 2202.04786 | no match |
| 10 | set | Gaussian process posterior probability that a constraint holds on the set of near-optimal solutions "epsilon-optimal" set estimation joint samples level set of maximizers constraint feasibility | 2402.16811, 2605.22561, 1901.03134 | no match |
| 11 | set | pessimistic bilevel optimization black-box Gaussian process coupling constraints epsilon-optimal follower set robust 2026 arXiv Bayesian optimization | as in search 2 | no match |
| 12 | set | Bayesian optimization minimax constrained final recommendation "lower confidence bound" pessimistic worst-case over perturbation set StableOpt reported point adversarially robust | 1810.10775, 2302.08612, 2606.19230, 2503.14015 | no match |
| 13 | set | robust constrained Bayesian optimization constraint must hold for all values of uncertain variable worst-case constraint Gaussian process confidence bounds recommended point feasible arXiv | CARBO, PRBO, 2405.19059, 2006.08222, 2204.00527, 2302.08612 | near leads, not read |
| 14 | set | Bayesian optimization constraint satisfied for every scenario "for all" w in W unknown constraint GP upper confidence bound max over w feasible recommendation semi-infinite robust feasibility high probability (only arxiv.org, proceedings.mlr.press, openreview.net) | 2607.23448, 2310.08751, 2411.03641, 2005.05067, 2511.15315, 2204.00527, 2606.19230, 2603.05885 | no match |
| 15 | set | Gaussian process surrogate leader-follower design problem upper-level constraint must hold for all near-optimal follower decisions "probability of feasibility" epsilon-optimal follower set posterior samples | 2412.18518 and 2502.02121 (record B), 2209.09404, 2012.01388, 10.1007/978-3-031-26438-2_32 | no match |
| 16 | set | Bayesian optimization equilibrium constraints epsilon-equilibrium set unknown payoff functions Gaussian process mechanism design constraint satisfied at all approximate equilibria high probability confidence bounds | 2405.08318, 1804.10586, 2502.14078, Tay et al. 2023 (PMLR 206) | no match |
| 17 | levels | Bayesian optimization final recommendation infeasible under noisy constraints probability of feasibility threshold calibration posterior overconfident "identification step" constrained benchmark | 2105.13245, 2312.03212, 2306.17815, 2512.17569, PAR 10482895, PAR 10668816 | leads only |
| 18 | set | generalized semi-infinite programming black-box Gaussian process Bayesian optimization index set depends on decision variable constraint for all y in Y(x) expensive simulation | CARBO, 10.1007/s12532-025-00280-4, 2502.01075, 2608.27707 | no match |
| 19 | set | Gaussian process probability that near-optimal set (epsilon-optimal region) is contained in feasible region, constraint on near-optimal set, joint posterior sampling of objective and constraint, robust to suboptimal decision | PAR 10618146, 2505.11323, 2502.06789, 1904.09632, 2310.08751 | no match |
| 20 | set | robust Bayesian optimization decision-dependent uncertainty set Gaussian process constraint must hold for all uncertain values, uncertainty set depends on the design variable | 2006.08222, CARBO, ARBO, 2405.19059, 2504.03172 | no match |
| 21 | set | chance-constrained bilevel optimization Gaussian process surrogate uncertain lower-level response set, upper-level constraint satisfied with probability at least 0.95 for near-optimal lower-level solutions, reliability bilevel Bayesian optimization | 2412.18518, 2103.05706 (W5), 2204.00527, 2111.05589, 2610.19027, 2103.10832 | no match |

## Not read, with the reason

"Limit" means the limit of five web works in the brief. The second column rests on search results or on works read here. It
is not a claim about the content of the unread work.

| Work | Why it may matter | Reason |
|---|---|---|
| ur Rehman and Langelaar 2017, *Expected improvement-based infill sampling for global robust optimization of constrained problems*, Optimization and Engineering 18(3), 723–753 | the authors of W7 name it as the only other method they know for a constraint that must hold in the worst case (W7, §1, p. 3) | named by W7; not in the brief of 30 Dec 2026 |
| Paulson and Mesbah 2020, *Data-driven scenario optimization for automated controller tuning with probabilistic performance guarantees*, IEEE Control Systems Letters 5, 1477–1482, arXiv:2011.07445 | it bounds the probability of a violation when the final design is chosen from candidates (W6, §I, p. 3633). Theorem 1 of W6 does not treat this choice | named by W6; not in the brief of 30 Dec 2026 |
| ARBO, `https://par.nsf.gov/servlets/purl/10329802` | robust BO with confidence bounds. It does not treat constraints (W7, §1, pp. 2–3) | PDF only, and downloads were not allowed; limit |
| Wiebe et al. 2022, doi:10.1007/s10107-021-01762-8, arXiv:2006.08222 | sets of uncertainty that depend on the decision, built from a GP | limit |
| Ungredda and Branke, arXiv:2105.13245 | a rule for the final point; Qing et al. name it as similar to theirs (W2, App. E.2) | limit |
| Bogunovic et al. 2018, arXiv:1810.10775 | the reported point in a worst case over perturbations | limit |
| arXiv:2310.08751, 2411.03641, 2005.05067 and 2204.00527 | other rules with confidence bounds or chance constraints | limit |
| Wilson, arXiv:2402.16811 | a level on near-optimality, to stop a search | limit |
| Fiedler et al., arXiv:2403.12948; Inatsu et al., arXiv:2201.13112 | the constant β in practice; chance constraints with an uncertain law. I know both from memory only: no search returned them | limit |
| French and Sain 2013; Bolin and Lindgren 2015 | the origin of the conservative estimate (W4, §2.1) | limit |
| Garrido-Merchán and Hernández-Lobato 2019 | the source of the final rule of R3 (§5) | limit |
| Supplement of Letham et al. 2019 | Fig. S10 shows the results of the final rule with a level (R1, §2.5) | not opened; the main text was opened again for one passage only |
| Source code of Ax | its default rule for the final point | not checked; record D names no level |

**PRBO and CARBO are read** (30 Dec 2026, W6 and W7). They answer the question that made them the first leads: the joint
probability over a **known** set exists inside a constrained search, as an acquisition without a level (W7, Eq. 33). The
row of rule (b) in the table gives the result.

**To retrieve next, if the study needs one more source:** ur Rehman and Langelaar 2017.
