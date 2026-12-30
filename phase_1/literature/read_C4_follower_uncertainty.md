# Reading record C4: a bilevel problem with several objectives and an uncertain follower

Status: done (30 Dec 2026, Jira ZRT-35). One work, read in full, all 19 pages.

- Question: which parts of the target of the study (`phase_1/scoping.tex`, section *Target*) does the work have, and
  which parts does it lack?
- Every fact has its location. Pages are the printed ones: PDF page n is printed page 198 + n. *My reading*, *my check*
  and *my calculation* mark what the work does not say. A short script checked the calculations.
- Terms. In a *bilevel problem*, a leader decides first and a follower answers. A decision is *Pareto-optimal* if no
  other feasible decision is at least as good in every objective and better in one. The *Pareto front* is the image of
  these decisions in the space of the objectives.

## W1. Sinha, Malo, Deb, Korhonen, Wallenius 2016: several objectives and an uncertain follower

**Bibliographic data.** Sinha, A., Malo, P., Deb, K., Korhonen, P., Wallenius, J. *Solving Bilevel Multicriterion
Optimization Problems With Lower Level Decision Uncertainty*. IEEE Transactions on Evolutionary Computation 20(2),
199–217, April 2016, doi:10.1109/TEVC.2015.2443057 (online 9 June 2015, p. 199). File read:
`sinha2016_bilevel_multicriterion_lower_level_uncertainty.pdf`, the published version from IEEE Xplore, 19 pages; the
PDF is kept outside git.

**Evidence basis.** Read in full, all 19 pages (pp. 199–217), as text and as page images. The tables are images; they
were read on the rendered pages. Equations (3)–(5), Definitions 4–5 and Tables IV, VII, VIII, X, XI and XII were
checked on enlarged images, the other formulas on the page images. The works that it cites were not opened.

### Setting

| W1 | In the study |
|---|---|
| leader's decision x_u ∈ X_U ⊂ ℝⁿ | policy x_M ∈ X_M |
| follower's decision x_l ∈ X_L ⊂ ℝ^m | strategy x_O ∈ X_O(x_M) |
| F = (F_1, …, F_p), minimised | F, with k = p |
| G_k(x_u, x_l) ≤ 0, k = 1, …, K | G ≤ 0, with h = K |
| f = (f_1, …, f_q), minimised | −Π, with q = 1 |
| ξ ∈ Ξ, the follower's preferences | no counterpart |

- **The problem, Definition 1** (p. 202). For the vector f, *argmin* means the Pareto-optimal decisions of the follower.

      min_{x_u ∈ X_U, x_l ∈ X_L} F(x_u, x_l) = (F_1(x_u, x_l), …, F_p(x_u, x_l))
      s.t. x_l ∈ argmin_{x_l} {f(x_u, x_l) = (f_1(x_u, x_l), …, f_q(x_u, x_l)) : g_j(x_u, x_l) ≤ 0, j = 1, …, J},
           G_k(x_u, x_l) ≤ 0, k = 1, …, K.

- Definition 2 (p. 202) writes Ψ(x_u) for this set of answers, and the first constraint as x_l ∈ Ψ(x_u).
- What the leader knows: f and g, so she can compute Ψ(x_u) for every x_u (pp. 200, 203). She does not know which
  element of Ψ(x_u) the follower takes (p. 200). The follower sees the leader's decision without error (p. 204).
- This is the only uncertainty treated. Uncertain parameters of the model are left to later work (p. 201).
- All functions of the examples are given by formulas (Tables II, III, IX, XII, XIII).

### Statements

**1. Three problems** (§III, pp. 201–204).

| Problem | Who chooses x_l in Ψ(x_u) | Form | Location |
|---|---|---|---|
| Optimistic | the leader | Definition 1 | §III-A, pp. 201–202 |
| Known preferences | the follower; the leader knows ξ | Definition 3, with x_l = σ(x_u, ξ) | §III-B, p. 203 |
| Unknown preferences | the follower; for the leader, ξ is random | Eq. (3), item 3 below | §III-C, pp. 203–204 |

- σ: X_U × Ξ → X_L, σ(x_u, ξ) ∈ Ψ(x_u), is the follower's choice (Eq. (1), p. 203).
- Most works solve the optimistic problem (p. 201). W1 holds that it is not realistic (pp. 200–202).

**2. The follower's choice** (§IV, p. 205).

      σ(x_u, ξ) ∈ argmin_{x_l ∈ X_L} {V(f(x_u, x_l), ξ) : g_j(x_u, x_l) ≤ 0, j = 1, …, J},     (4)
      V(f(x_u, x_l), ξ) = Σ_{i=1}^{q} f_i(x_u, x_l) ξ_i.                                        (5)

- V: ℝ^q × Ξ → ℝ is the follower's value function. It turns the q objectives into one number; ξ holds the weights.
- W1 takes the linear form (5) as sufficient for most purposes (p. 205, after its reference [28]). One example uses
  V = f_1^{ξ_1} f_2^{ξ_2} (Table XIII, p. 215).
- 𝒟_ξ is the leader's prior distribution of ξ. In every example, ξ ∼ N(μ_ξ, Σ_ξ) (p. 205; Tables II, III, IX, XII,
  XIII). The leader knows the form of σ, but not the value of ξ (p. 204). Surveys and past actions of the follower give
  only approximate information on ξ (p. 200).
- The follower minimises V(·, ξ) exactly. W1 has no near-best answer.

**3. Step 1, the front** (Eq. (3), p. 204; Definition 4, p. 205).

      σ̄(x_u) = argmin_{x_l ∈ Ψ(x_u)} V(f(x_u, x_l), E[ξ]),
      min_{x_u ∈ X_U} F(x_u, x̄_l)  s.t.  x̄_l ∈ σ̄(x_u),  G_k(x_u, x̄_l) ≤ 0, k = 1, …, K.

- Its front is called POF-EVF: the Pareto-optimal front for the follower's expected value function (p. 204).
- Each policy has one outcome, the one under the mean preferences E[ξ]. The problem is deterministic, with one objective
  at the lower level (p. 205).
- So the front depends on 𝒟_ξ only through E[ξ], and not on Σ_ξ or α (my reading). It is not the front of the mean
  outcomes: in general, F(x_u, σ(x_u, E[ξ])) ≠ E[F(x_u, σ(x_u, ξ))] (my reading).

**4. Step 2, the set of likely outcomes** (Definition 5, pp. 205–206). Let α > 0 be a risk level and x*_u a solution of
step 1.

      Ξ_α ⊂ Ξ with P(ξ ∈ Ξ_α) ≥ 1 − α;  normal prior: Ξ_α = {ξ ∈ Ξ : (ξ − μ_ξ)′ Σ_ξ⁻¹ (ξ − μ_ξ) ≤ χ²(α)},
      C_α(x*_u) = {F(x*_u, x_l) ∈ ℝ^p : x_l ∈ σ(x*_u, ξ) for some ξ ∈ Ξ_α}.

- C_α(x*_u) is the leader's confidence region: a set of outcomes of one policy. It holds the realised outcome with the
  given probability (p. 206).
- It is estimated from N = 50 draws of ξ in Ξ_α, for a sample of policies of the front (p. 206; Table VII and text,
  p. 211). The examples use α = 0.01 (pp. 207–208, 212, 214).

**5. How the leader uses the two steps.**
- She looks at the front and at the regions together. She may prefer a policy with an acceptable trade-off that is less
  exposed to the uncertainty (pp. 205–206). No formula states this preference.
- The size of the regions changes a lot along the front (Example 2, p. 208).
- Constraints: at the end point A of the front of Example 1, the realised answer can break the leader's constraint. W1
  advises a policy "close to A but still feasible with a high probability" (p. 207), without a formula for it.
- Second practical problem, a chief executive and the head of a branch (Table XIII, p. 215): for policies 4 and 5, no
  answer in Ψ(x_u) gives an outcome much worse than the front, so the leader may choose there (p. 216; Fig. 13,
  p. 215). The sets are compared by eye.

**6. Existence** (two remarks, without proof).
- Optimistic problem (Remark 1, p. 202). Let all functions be lower semicontinuous and locally Lipschitz, and let
  {(x_u, x_l) : G_k(x_u, x_l) ≤ 0 ∀k, x_l ∈ Ψ(x_u)} be non-empty and compact. Then a solution exists.
- Known preferences (Remark 2, p. 203). Let {(x_u, x_l) ∈ X_U × X_L : G_k(x_u, x_l) ≤ 0 ∀k} be compact, and Ψ closed
  convex-valued and lower semicontinuous. Then Ψ has continuous selections (Michael's theorem). If also the feasible set
  is non-empty and F is lower semicontinuous, a solution exists. My check: the theorem gives some continuous
  selections. The remark does not show that the follower's σ(·, ξ) is one of them.
- W1 states nothing on existence for Eq. (3) or for Definitions 4–5.

**7. Method and cost** (§V, pp. 208–211; §VI-A, pp. 211–213).
- Step 1 uses m-BLEAQ (multiobjective bilevel evolutionary algorithm based on quadratic approximations). An evolutionary
  algorithm improves a population of trial solutions. Let n be the number of leader variables. Above
  (n + 1)(n + 2)/2 + n known answers, a quadratic function of x_u replaces σ̄ (Table IV, p. 209; Eq. (6), p. 210).
- An approximated answer is never accepted as a final solution (p. 209).
- A policy is ranked by one vector, F(x_u, x̄_l): by its rank among the non-dominated points and its distance to its
  neighbours. An infeasible policy is ranked by the sum of its violations (p. 210).
- Step 2 finds the answers for the 50 draws in one run of NSGA-II (non-dominated sorting genetic algorithm II), an
  evolutionary algorithm for several objectives (Table VIII, p. 211). Population 50 and 200 generations (p. 211): about
  10,000 follower evaluations per policy (my arithmetic).
- Step 1 in numbers: medians of 21 runs (Tables X–XI, p. 213). DS1 and DS2 are modified test problems of Deb and Sinha
  (Table IX, p. 212). H-BLEMO (hybrid bilevel evolutionary multiobjective optimisation) is their earlier method. IGD,
  the inverted generational distance, measures the distance to the known front; smaller is better (p. 212).

| Problem (variables) | Leader evaluations, m-BLEAQ | Follower evaluations, m-BLEAQ | IGD, m-BLEAQ | IGD, H-BLEMO |
|---|---|---|---|---|
| Example 1 (3) | 5,035 | 91,344 | 0.0015 | 0.0049 |
| Example 2 (10) | 6,464 | 77,653 | 0.0013 | 0.0046 |
| DS1 (10) | 22,223 | 345,345 | 0.0069 | 0.0121 |
| DS2 (10) | 25,364 | 411,445 | 0.0079 | 0.0134 |
| DS1 (20) | 34,110 | 475,374 | 0.0435 | 0.1106 |
| DS2 (20) | 36,439 | 643,833 | 0.0623 | 0.1321 |

- All runs: 4,410 to 46,043 leader and 59,453 to 688,239 follower evaluations. H-BLEMO needs 4.77 to 6.16 times the
  leader evaluations and 2.42 to 3.36 times the follower evaluations (medians; Table XI, p. 213).

**8. A regulator and a firm: gold mining in Kuusamo** (§VI-B, pp. 213–214; Table XII). The government sets a tax τ ≥ 0
per unit. The mine chooses the amount q ≥ 0. Both maximise; α, β, γ, δ, φ, k and η are constants of this example only.

      F_1 = τq (tax revenue),  F_2 = −kq (damage to the environment),
      f_1 = π(τ, q) = (α − βq)q − (δq² + γq + φ) − τq ≥ 0 (profit),  f_2 = −ηq (reputation),
      V = ξ_1 f_1 + ξ_2 f_2,  ξ ∼ N((1, 1), diag(0.25, 0.25)),  k = η = β = γ = δ = 1, α = 100, φ = 0.

- Fig. 11 (p. 214) draws the front and, for five taxes, the outcomes of all answers in Ψ(τ) and the 50 sampled points
  of the 99 % region.

**9. Slips in W1** (my checks).
- Example 2 has 15 variables on p. 207 and 10 in Table X (p. 213).
- p. 214 says that the realised point may be worse than the expected one in both objectives. With Table XII, this cannot
  happen at one tax τ > 0: a smaller q lowers the revenue, but also the damage. The realised point is worse than the
  points of other taxes.
- Definition 2 prints f_2 for f_q (p. 202). χ²(α) is not defined (p. 205).

### Our problem against the paper

| Part of our problem | In the paper? | Location |
|---|---|---|
| Several leader objectives | **Yes**: p; two in every example | Definition 1, p. 202; Tables II, III, IX, XII, XIII |
| A follower with one objective, its profit | **No**: q; two in every example | Definition 1, p. 202; the same tables |
| A leader who does not know the answer | **Yes**: she does not know ξ | §III-C, pp. 203–204 |
| Answers within ε of the best value | **No**: V(·, ξ) is minimised exactly | Eq. (4) and Definition 4, p. 205 |
| Worst case over the possible answers | **No**: the answer under E[ξ] | Eq. (3), p. 204; Definition 4, p. 205 |
| A set of outcomes per policy | **In part**: C_α, on the front only | Definition 5, pp. 205–206; Table VII, p. 211 |
| Only the worst outcomes of the set (O_ε) | **No** | whole text |
| Policies ranked by their sets (⊑) | **No**: by one vector; sets compared by eye | p. 210; pp. 205–207, 214, 216 |
| A tolerance δ on the objectives | **No** | whole text |
| Constraints that depend on the answer | **Yes**: G_k(x_u, x_l) ≤ 0 | Definition 1, p. 202 |
| Constraints at every answer (Q_ε) | **No**: at one answer; more only in words | Definition 4, p. 205; p. 207 |
| Noisy runs | **No** | p. 201; Tables II, III, IX, XII, XIII |
| Expensive runs, some hundred in all | **No**: thousands of leader evaluations | Table XI, p. 213 |
| Bayesian search, Gaussian processes | **No**: evolutionary, quadratic models | Table IV, p. 209; Eq. (6), p. 210 |
| A public leader and a firm that seeks profit | **Yes**, in one small example | Table XII, p. 214 |

### What it does not cover

- No pessimistic or robust rule, and no near-best follower.
- No order between two regions C_α(x_u) and C_α(x′_u), no front of regions, and no region for a policy outside step 1.
- No formula for the probability that the constraints hold, and no mean, quantile or other risk measure of F over ξ.
- No noise, no simulator, no Gaussian process, no Bayesian search.
- No existence, convergence or error result for the two steps.
- No advice on the choice of α.

### Use for the study

**What the work says.**
- It is not realistic that the leader chooses the follower's answer (pp. 200–202). In Example 2, the front with the
  follower's own choice lies away from the leader's ideal front (p. 208, Figs. 7–8).
- The uncertainty about the answer can cost the leader a lot (p. 204). It changes along the front, so the leader should
  know it for each policy (pp. 205–206, 208).

**My reading and my calculations.**

1. *The two uncertainties differ.* In W1, the leader does not know the follower's goal, that is, the weights ξ. In our
   rule, the city knows the goal, the profit, but not how close to the best profit the operator stays. With q = 1 and
   ξ_1 > 0, the uncertainty of W1 disappears: C_α(x_M) ⊆ F(x_M, BR_0(x_M)) for every α.
2. *Our rule covers the uncertainty of W1 when ε is large enough.* Let the operator maximise ξ_1 Π + ξ_2 h, with
   ξ_1 > 0, ξ_2 ≥ 0 and h a second goal. Compare its answer x_O to x_M with a maximiser of Π(x_M, ·). Then:

       Π(x_M, x_O) ≥ max Π(x_M, ·) − (ξ_2/ξ_1)(sup h(x_M, ·) − inf h(x_M, ·)).

   If ε is at least this loss for every ξ ∈ Ξ_α, then C_α(x_M) ⊆ F(x_M, BR_ε(x_M)), so C_α(x_M) ⊑ O_ε(x_M). This gives ε
   a concrete meaning: the profit that the operator gives up for a goal that the city does not know. In the mining
   example, the loss is r²/8 with r = ξ_2/ξ_1, for every tax at which the mine still works. The sampled points of
   Fig. 11 stop at r ≈ 4.5 (read from the figure). This is ε ≈ 2.5: 0.8 % of the best profit at point 5, and about 27 %
   at point 1.
3. *One policy has many worst outcomes already in the mining example.* Take the profit as the only goal of the mine, and
   F = (−τq, q), minimised. Let w = √(ε/2) < 24.75 and 0 < τ < 99. Then BR_ε(τ) holds the q ≥ 0 with π(τ, q) ≥ 0 and
   |q − (99 − τ)/4| ≤ w. The smallest q gives the worst revenue, the largest q the worst damage, and no two outcomes
   are comparable. So O_ε(τ) = F(τ, BR_ε(τ)). Let l(τ) = min BR_ε(τ). Then, for 0 < τ, τ′ < 99:

       O_ε(τ′) ⊑ O_ε(τ) ⟺ τ′ ≥ τ ∧ τ′ l(τ′) ≥ τ l(τ),     P_ε = [49.5 − 2w, 99 − 4w) ∪ [99, ∞).

   From the tax 99 on, the mine is closed. The componentwise maximum of the worst outcomes gives the same front here.
4. *The two steps of W1 do not give the pessimistic front.* In the mining example, the front of W1 starts at the tax 49
   (at 49.5 with the profit as the only goal). P_ε starts at the tax 47.3 for ε = 2.5, and at 39.5 for ε = 50 (16 % of
   the best profit at the tax 49). Step 1 drops the taxes below 49, and step 2 looks only at the policies of step 1.
5. *The constraints need a margin.* At the point A of Example 1 (x_u = 0.7975), the constraint is active for the answer
   under E[ξ]. The realised answer satisfies it with probability 1/2 only. Probability 0.95 needs x_u ≤ 0.771; every
   ξ ∈ Ξ_0.01 needs x_u ≤ 0.753; every answer in Ψ(x_u) needs x_u ≤ 0.707.
6. *A sample of answers gives too small a set.* In Fig. 11, the realised answer lies beyond the 50 sampled points with
   probability 6 %, not 1 %. The exact C_0.01(τ) even reaches q = 0, because Ξ_0.01 contains values of ξ_1 near 0. An
   estimate of W_ε from a finite list of strategies has the same defect.
7. *Draws of our profit model are not draws of ξ.* The best answers under many draws of the Gaussian process also form a
   set. That set shows what we do not know yet, and it shrinks with more runs. BR_ε does not.
8. *The method is out of reach for our runs* (item 7 of *Statements*). It could run only on fitted models.

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: Eq. (3) (p. 204); Eqs. (4) and (5), Definition 4 and Definition 5 (p. 205); Tables X and XI
  (p. 213); Table XII (p. 214). Correct as recorded.
- The words *worst*, *pessimistic*, *robust* and *noise* do not occur in the text of W1 (search of the text layer).
- *Use*, item 2: the inequality and the loss r²/8 were derived again by hand. Correct.
- *Use*, item 3: the two statements were proved again by hand. A separate script compared all pairs of taxes on a grid
  of step 1, with the exact set order. The unbeaten taxes below 99 are 47 to 94 for ε = 2.5, and 40 to 78 for ε = 50.
  The closed form gives [47.26, 94.53) and [39.5, 79).
- The two open points of the reading were settled in Dogan and Prestwich 2024 (open access, §4.2):
  - Its Table 7 quotes the values of m-BLEAQ and H-BLEMO from W1: all five counts of H-BLEMO are the median of m-BLEAQ
    times the ratio of W1 (for example, 6,464 × 6.16 = 39,818). So it compares its noisy runs with runs without noise.
  - Its Table 7 has 0.0134 for H-BLEMO on its Example 2 with 10 variables, where W1 has 0.0121. The slip is in its table.
  - Its Table 5 adds ξ to the leader's objectives. So the noise in our records B and C is right. Only the covariances
    come from W1, where they belong to the follower's weights.

## Answer for the main agent

- **Is our problem solved there? No.** W1 has several leader objectives, a leader who does not know the answer,
  constraints that depend on the answer, and a set of outcomes for some policies. It lacks the ε-best answers, the worst
  case, an order between sets, constraints at every answer, noise, expensive runs and a Bayesian search (table above).
- **The claim of `search_method_options.md` holds**, also its last part: W1 does not compare sets of worst outcomes. One
  addition is fair: W1 attaches a set of likely outcomes to policies of its front and compares these sets by eye.
- **Proposed row for *The closest works***:

| Work | What it has | What it lacks | Record |
|---|---|---|---|
| Sinha and co-authors 2016 | several leader objectives; unknown follower preferences; a set of likely outcomes for policies of the front | the worst case and ε: policies are ranked by the answer under the mean preferences; noise and expensive runs | C4, W1 |

- **The target does not change.** W1 supports two of its parts: a front in which the leader picks the answer is not
  realistic (pp. 200–202); a policy should stay feasible with a high probability (p. 207), as with Q_ε and the margin.
- **An option that Decision 1 does not list**: the front under the mean preferences, then a set of likely outcomes for
  its policies (Definitions 4–5, pp. 205–206). I do not recommend it: it needs a prior distribution of the operator's
  goals, gives no worst case, and can miss policies of P_ε (*Use*, item 4).
- **A reading of ε for the reports** (*Use*, item 2): the profit that the operator gives up for a goal that the city
  does not know. It makes the first reading in record L2, W1 (p. 365) concrete. It is my derivation.
- **A check for the code** (*Use*, item 3): the mining example, with profit only, has P_ε in closed form. It can test
  the set order and O_ε next to the test game.
- **For the figures of the reports**: Figs. 6, 8, 11 and 13 show a front with the set of outcomes of a few policies, as
  Decision 1 asks. State how the ε-best responses were sampled (*Use*, item 6).
- **Points of our other records that W1 settles** (added there at their place on 30 Dec 2026):
  - C3, work 2; C, source 3; B, work 4; B2, work 7b: the values of m-BLEAQ and H-BLEMO in Table 7 of Dogan and Prestwich
    2024 are the medians of W1, measured without noise (IGD: Table X; evaluations: Table XI, for H-BLEMO the median times
    the ratio). They count the leader evaluations only.
  - C, source 4: the review groups W1 with works on optimistic and pessimistic fronts. W1 has no pessimistic front.
  - C2, work 3: W1 is a second work with a rule between optimistic and pessimistic for several leader objectives.

## Leads not read

All three have a low priority. The numbers in brackets are those of the reference list of W1.

- An and co-authors 2013, Interfaces 43(5), 400–420 ([2]). By its title, a patrol plan based on quantal response, a
  model of a follower that does not always take its best answer. Known from the title only.
- Korhonen, Silvennoinen, Wallenius, Öörni 2012, European Journal of Operational Research 219(2), 360–367 ([28]). W1
  cites it for the linear value function (p. 205). Not needed while the operator has one goal.
- Sinha, Malo, Deb 2015, conference EMO 2015, 426–443 ([41]). The earlier version of m-BLEAQ for several objectives
  (p. 208, footnote 1). Already in record C3, work 2, not read.
