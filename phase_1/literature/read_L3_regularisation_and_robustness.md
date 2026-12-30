# Reading record L3: ε-regularised Stackelberg problems, robust bilevel optimisation, and a set-valued matrix game

Status: done (30 Dec 2026).

Works, in the order of reading:

| Work | Short name | Evidence basis |
|---|---|---|
| W1 | Beck, Ljubić, Schmidt: robust bilevel optimisation, a brief introduction | read in full, all 11 pages |
| W2 | Beck, Bienstock, Schmidt, Thürauf: an ill-behaved bilevel problem | read in full, all 16 pages, with the appendices; the authors' code not opened |
| W3 | Caruso, Lignola, Morgan: regularisation and approximation in Stackelberg games | read in full, all 60 PDF pages; the originals that it cites were not read |
| W4 | Hamel, Löhne: zero-sum matrix games with vector payoffs, by set optimisation | read in full, all 30 pages, with the appendix |

The notation of the study (X_M, X_O, Π, F, G, BR_ε, O_ε, Q_ε, P_ε, P_{ε,δ}, ⊑) is the one of `phase_1/scoping.tex`,
section *Target*. Assumption (A) is the one of record L1: every X_O(x_M) is non-empty and compact, and Π(x_M, ·) and
F(x_M, ·) are continuous.

## Entries

### W1. Beck, Ljubić, Schmidt 2022: a brief introduction to robust bilevel optimisation

**Bibliographic data.** Beck, Y., Ljubić, I., Schmidt, M. *A Brief Introduction to Robust Bilevel Optimization*.
arXiv:2211.16072v2, 24 Jan 2023 (date on page 1: January 25, 2023). Published version, from the first author's list of
publications (web search, 30 Dec 2026, metadata only): SIAG on Optimization Views and News 30(2), 1–10, 2022. File read:
`beck2023_brief_intro_robust_bilevel_arxiv2211.16072.pdf`, version 2, 11 pages; the PDF is kept outside git.

**Evidence basis.** Read in full, all 11 pages. Pages 2–6, 8 and 9 were also read as images, because the text layer
loses the symbols.

**Setting** (§2, pp. 2–3). One leader (variables x ∈ X) and one follower (variables y ∈ Y). The follower solves
min_{y∈Y} f(x, y) s.t. g(x, y) ≥ 0, with solution set S(x). One leader objective F : ℝ^{n_x} × ℝ^{n_y} → ℝ, minimised.
Leader constraints G(x) ≥ 0 only: the text excludes coupling constraints, that is, leader constraints that depend on y
(p. 2). X̄ = {x ∈ X : G(x) ≥ 0}. In the study's notation: x = x_M, y = x_O, f = −Π.

**Statements: the kinds of uncertainty.**
- Data uncertainty: some data of the problem are not known exactly (§1, p. 1; §2.1, p. 3). In robust optimisation the
  unknown data u take values in a given set 𝒰, usually compact (p. 3).
- Decision uncertainty: the leader is not sure about the reaction of the follower, or the follower is not certain about
  the leader's decision that it observes (§1, p. 2; §5, p. 9). It does not exist with one decision maker (p. 2).
- The article treats data uncertainty only. For decision uncertainty it gives pointers, no formulas (p. 2; §5, p. 9).

| Kind | What is uncertain | Who knows what, and when | Definition in the article | Location |
|---|---|---|---|---|
| Certain data, optimistic | nothing | the leader picks the answer among the optimal ones | min_{x∈X̄} min_{y∈S(x)} F(x, y), Eq. (3) | §2, p. 2 |
| Certain data, pessimistic | which optimal answer comes | the leader expects the worst one | min_{x∈X̄} max_{y∈S(x)} F(x, y), no number | §2, p. 2 |
| Data, here-and-now follower | u ∈ 𝒰 in the follower's data | order (7): leader x, follower y = y(x), then u is known; the follower protects itself against u | Eq. (3) with S(x) = argmin_{y′∈Y} {max_{u∈𝒰} f(x, u, y′) : g(x, y′) ≥ 0} | §2.1.1, p. 3 |
| Data, wait-and-see follower | u ∈ 𝒰 in the follower's data | order (8): leader x, then u is known, then follower y = y(x, u); only the leader is without u | "min_{x∈X̄} max_{u∈𝒰}" F(x, y) s.t. y ∈ S(x, u), Eq. (9); S(x, u) solves min_{y∈Y} f(x, u, y) s.t. g(x, u, y) ≥ 0 | §2.1.2, p. 4 |
| Decision, near-optimal follower | the follower may answer with a sub-optimal y | the leader does not know which one, and protects itself | none; pointer to Besançon and others 2019 | §5, p. 9 |
| Decision, hostile follower | nothing: the leader knows that the follower plays against it | the pessimistic problem; called an extreme case of the row above | as in row 2; pointer to Wiesemann and others 2013 | §5, p. 9 |
| Decision, unknown cooperation | the degree of cooperation of the follower | the leader does not know it | none; pointers to Aboussoror and Loridan 1995, Mallozzi and Morgan 1996 (cases between the two rules) | §5, p. 9 |
| Decision, limited observability | the leader's decision, as the follower sees it | the follower protects itself against all leader decisions in a set around its observation | none; pointers to Bagwell 1995, van Damme and Hurkens 1997, Beck and Schmidt 2021 | §5, p. 9 |
| Decision, limited resources | the method that the follower uses to solve its problem | the leader does not know which heuristic | none; pointer to Zare and others 2020 | §5, p. 9 |

- The quotation marks in (9) mark that S(x, u) may hold several answers. So the optimistic and the pessimistic rule must
  also be told apart in the robust problem (p. 4). The pessimistic robust problem protects the leader against both: the
  unknown lower-level data and the unknown cooperation of the follower (p. 4).
- Name of the near-optimal case: "near-optimal robust bilevel models" (§5, p. 9). The article does not use the noun
  near-optimality robustness, and it writes no set of near-optimal answers.

**Statements: the example** (§3, pp. 4–6). F(x, y) = x + y, with x − y ≥ −1 and 3x + y ≥ 3; the follower minimises −0.1y
s.t. −2x + y ≥ −7, −3x − 2y ≥ −14, 0 ≤ y ≤ 2.5. Then the follower's cost becomes (−0.1 + u)y with |u| ≤ 0.5.

| Case | Solution | Value of F (my computation) |
|---|---|---|
| Certain data, both rules | (1.5, 2.5) | 4 |
| Here-and-now follower | (1, 0) | 1 |
| Wait-and-see follower, both rules | x = 1.5; y = 2.5 for u < 0.1 and y = 0 for u > 0.1 | at most 4 |

- The solution x = 1 for the here-and-now follower is not feasible for the wait-and-see follower (p. 5): for u < 0.1 the
  follower answers y = 2.5, and x − y ≥ −1 then needs x ≥ 1.5.
- At u = 0.1 every feasible y is optimal, so the rule decides: feasible for x ≥ 1 (optimistic) or x ≥ 1.5 (pessimistic)
  (p. 6).

**Statements: complexity and methods, from other works** (§4, pp. 6–8). For a bilevel continuous knapsack problem with a
wait-and-see follower and the pessimistic rule, the type of 𝒰 sets the difficulty: polynomial time for a discrete 𝒰 and
for independent intervals, NP-hard for a product of discrete sets, a polytope or a p-norm ball with p ∈ [1, ∞) (Buchheim
and Henke 2020, 2022; p. 7). Taking the convex hull of 𝒰 can change the problem, unlike in robust optimisation with one
level (p. 7). For the NP-hard variants, even evaluating the leader's objective is NP-hard (p. 7). A branch-and-cut
method exists for a Γ-robust knapsack interdiction problem with up to 55 items (p. 8).

**What it does not cover.** No near-optimal set, no tolerance ε, no existence or convergence theorem, no leader with
several objectives, no general theory of coupling constraints (the example has two), no stochastic model, no simulator,
no noise, no surrogate model.

**Use for the study (my reading).**
- *Which kind is our rule?* The rule "all ε-best responses" is the near-optimal follower of §5 (decision uncertainty),
  with the pessimistic rule of §2: the worst case is taken over the near-optimal answers, for F and for G. W1 gives
  the name and one pointer. The formula is Problem (9) of the longer survey by the same authors (record B3, work 1), and
  the name *near-optimality robustness* comes from Besançon and others (record C2, S2). Cite these two, not W1.
- *Our rule is also a data-uncertainty rule (my derivation, not in W1).* Let the operator maximise a profit function Π̃
  that the city knows only up to ε/2. Then the possible answers are exactly BR_ε(x_M):

      BR_ε(x_M) = ⋃ { argmax Π̃(x_M, ·) : Π̃(x_M, ·) continuous, sup |Π̃(x_M, ·) − Π(x_M, ·)| ≤ ε/2 }.

  "⊇": if x_O maximises Π̃ and x* maximises Π, then Π(x_O) ≥ Π̃(x_O) − ε/2 ≥ Π̃(x*) − ε/2 ≥ Π(x*) − ε. "⊆": with
  M = max Π and β = M − ε/2 − min{Π(x_O), M − ε/2}, the function min{M − ε/2, Π + β} is within ε/2 of Π, and x_O
  maximises it. (All functions at x_M. Checked numerically on 20,000 random finite cases.)
  So our rule is Problem (9) of W1 with the pessimistic rule for ties and 𝒰 = the functions within ε/2 of Π.
  The same ε covers an operator that does not optimise exactly and a city that knows the profit only up to ε/2.
- *Which timing?* The wait-and-see one, (8): the operator knows its profit, the city does not. The noise of one run is
  different: Π, F and G are expected values over the seed, so the noise is an error of our estimates, not an uncertainty
  that a player faces.
- *Not our case*: the here-and-now follower (the operator would protect itself against u) and limited observability (the
  operator sees the policy exactly).
- *The example warns about the choice of the model*: a policy that is optimal under one timing can violate a constraint
  under the other (p. 5).

### W2. Beck, Bienstock, Schmidt, Thürauf 2023: a small tolerance in the lower level, a large error for the leader

**Bibliographic data.** Beck, Y., Bienstock, D., Schmidt, M., Thürauf, J. *On a Computationally Ill-Behaved Bilevel
Problem with a Continuous and Nonconvex Lower Level*. arXiv:2202.01033v5, 3 May 2023 (date on page 1: May 4, 2023).
Published version (web search, 30 Dec 2026, metadata only): J. Optim. Theory Appl. 198, 428–447, 2023,
doi:10.1007/s10957-023-02238-9. File read: `beck2022_ill_behaved_bilevel_arxiv2202.01033.pdf`, version 5, 16 pages; the
PDF is kept outside git.

**Evidence basis.** Read in full, all 16 pages, with the appendices A and B. Pages 1–12 and 15 were also read as images.
The authors' Python code (link on p. 7) was not opened; I recomputed the numbers (below).

**Setting** (§2, pp. 2–4). One leader, x ∈ [x̲₁, x̄₁] × [x̲₂, x̄₂], 1 ≤ x̲_i < x̄_i. One follower, y ∈ ℝ^{n+2}. Both
maximise. No leader constraint depends on y.

    Leader, Eq. (1):    max F(x, y) = x₁ − 2y_{n+1} + y_{n+2}   s.t. y ∈ S(x)
    Follower, Eq. (2):  max f(x, y) = y₁ − y_n (x₁ + x₂ − y_{n+1} − y_{n+2})
                        s.t. y₁ + y_n = 1/2,  y_i² ≤ y_{i+1} (i = 1, …, n − 1),  y_i ≥ 0 (i = 1, …, n),
                             y_{n+1} ∈ [0, x₁],  y_{n+2} ∈ [−x₂, x₂]

The follower's feasible set is convex and compact and has a Slater point, that is, a point that meets every inequality
strictly (p. 3). Its objective is not concave: it has products of two variables (p. 4).

**Statements: the exact problem** (§3, pp. 4–5; appendices A and B, pp. 14–16).
- Results 1 and 2: y_n > 0 at every feasible y, and the follower has exactly one optimal answer for every x. It has
  (y_{n+1}, y_{n+2}) = (x₁, x₂). So the optimistic and the pessimistic rule agree.
- Result 3: the unique solution is x* = (x̲₁, x̄₂), with value −x̲₁ + x̄₂.
- Two regularity conditions also hold: the linear independence constraint qualification (gradients of the active
  constraints independent; appendix A) and strict complementarity (appendix B).

**Statements: the problem with a tolerance** (§4, pp. 5–7).
- Definition 1 (p. 5): a point is ε-feasible if it meets every linear constraint exactly and violates each nonlinear
  constraint by at most ε. The tolerance is on the CONSTRAINTS of the follower, not on its objective. The follower still
  maximises exactly, over the enlarged set.
- Results 4 and 5 (p. 6): if ε ≥ 2^(−2^(n−1)), then y_n = 0 becomes possible for every x. The follower's value is then
  1/2, the best possible, and does not depend on y_{n+1} and y_{n+2}. So the follower has many optimal answers.
- Result 6 (pp. 6–7), for ε ≥ 2^(−2^(n−1)):

| Problem | Solution x | Value for the leader | Distance to the exact x | Distance to the exact value |
|---|---|---|---|---|
| Exact | (x̲₁, x̄₂) | −x̲₁ + x̄₂ | | |
| Tolerance, optimistic | (x̄₁, x̄₂) | x̄₁ + x̄₂ | x̄₁ − x̲₁ | x̄₁ + x̲₁ |
| Tolerance, pessimistic | (x̲₁, x̲₂) | −x̲₁ − x̲₂ | x̄₂ − x̲₂ | x̄₂ + x̲₂ |

- The errors do not depend on ε. They grow without limit with the box of the leader (p. 7).
- Size of the example (p. 7): n ≥ log₂(log₂(1/ε²)) is enough. A tolerance of 1e−8 fails for n = 6: a follower with
  8 variables and 16 constraints, all coefficients 1, polynomials of degree at most 2. (My recomputation gives 5.73 for
  this bound, and the same counts.)
- Order of the quantifiers (my reading of p. 6): for each ε there is a problem that fails. The paper does
  not say that one fixed problem fails for every ε.

**Statements: linear case** (§5, pp. 7–12). Problem (6): min c_xᵀx + c_yᵀy s.t. Ax ≥ a, y ∈ argmin{dᵀȳ : Cx + Dȳ ≥ b}.
- Hypotheses (p. 7): {(x, y) : Ax ≥ a, Cx + Dy ≥ b} is non-empty and compact, every feasible x has a feasible y, and
  {x : Ax ≥ a} is bounded. Also 0 < ε < 1 (p. 8).
- Theorem 2 (p. 11): let (x̂, ŷ, ẑ) meet the leader's constraints, the follower's constraints and its dual ones up
  to ε, with a duality gap of at most ε and ẑ within ε of a dual basic point. Then there is a bilevel feasible (x*, y*)
  with ‖(x*, y*) − (x̂, ŷ)‖_∞ ≤ εκ₅ and a difference in the leader's value of at most εκ₆. Both κ₅ and κ₆ have a size
  that is polynomial in the size of the data.
- A small tolerance gives a small error near a feasible point, not a statement about the optimal point (abstract, p. 1;
  p. 12). Whether this holds for a convex follower's problem is left open (§6, p. 12).

**The authors' conclusion** (§6, p. 12). Problems with a continuous nonconvex follower need great care, and "ex-post
checks may be needed". They propose no other remedy.

**What it does not cover.** No tolerance on the follower's objective in the nonlinear example (only in the linear case,
condition (iv) of Theorem 2), no leader constraint that depends on y in that example, one leader objective, no noise, no
surrogate model, no regularisation, no convergence result for ε → 0.

**Use for the study (my reading).**
- *Their ε is not our ε.* Theirs relaxes the follower's constraints. Ours relaxes its optimality. In our study the set
  X_O(x_M) has simple bounds, which hold exactly. So their mechanism does not enter through the constraints.
- *The cause is general: a follower that is almost indifferent.* At the exact optimum the variables that matter for the
  leader, y_{n+1} and y_{n+2}, have weight y_n* ≈ 2^(−2^(n−1)) in the follower's objective. For n = 6 this is 2.3e−10.
- *The example fails with our ε too (my derivation).* Keep the constraints exact and let the follower answer within ε of
  its best value. The loss of (y_{n+1}, y_{n+2}) is y_n*(x₁ + x₂ − y_{n+1} − y_{n+2}). So the worst value for the
  leader is −x₁ + x₂ − min{ε/y_n*, 2x₂}, and the pessimistic solution jumps from (x̲₁, x̄₂) to (x̲₁, x̲₂) at
  ε = (x̲₂ + x̄₂)y_n*. With n = 6 and the box [1, 10]², the jump is at ε = 2.6e−9 (checked on a grid with 60 digits). At
  the exact solution x = (1, 10) the leader expects 9, and a follower that gives up 5e−9 of its value leaves it −11.
- *Meaning for the ε-best responses from a Gaussian process:*
  1. An error in the profit does not bound the error in F and G. A lever of the operator that hardly changes
     its profit can change F and G much. This is the risk to look for in our runs.
  2. With an error of at most η in the estimated profit Π̂, the sets are nested: BR_{ε−2η}(Π) ⊆ BR_ε(Π̂) ⊆ BR_{ε+2η}(Π),
     for ε ≥ 2η (one line from the definition). So ε must be clearly larger than the error of the profit model near its
     maximum. With ε near 2η, the estimated set can miss answers that are bad for the city.
  3. With a fixed ε > 0, our target P_{ε,δ} is not an approximation of the exact rule. The pessimistic set over all
     ε-best responses contains the answers on which the exact rule fails. The example is an argument for the rule, and
     against the fallback "one best evaluated operator point".
  4. Check after the search, as the authors ask: for each policy of the front, report the range of F and G over the
     estimated BR_ε, and recompute the front with a larger ε. A large change marks a policy whose result depends on ε.
  5. A steep profit protects us (my derivation): if Π(x_M, x_O) ≤ max Π − c·dist(x_O, BR₀(x_M)) and F is L-Lipschitz in
     x_O, then each ε-best outcome is within Lε/c of an outcome of BR₀. This is a nonlinear form of Theorem 2. A flat
     profit (small c) gives no such protection.

### W3. Caruso, Lignola, Morgan 2019/2020: pessimistic and optimistic Stackelberg problems, regularised

**Bibliographic data.** Caruso, F., Lignola, M. B., Morgan, J. *Regularization and Approximation Methods in Stackelberg
Games and Bilevel Optimization*. Working Paper 541, Centre for Studies in Economics and Finance (CSEF), Naples,
September 2019, version of September 2020. Published version (web search, 30 Dec 2026, metadata only): chapter 4 of
Dempe, Zemkoho (eds), *Bilevel Optimization*, Springer Optimization and Its Applications 161, 77–138, 2020,
doi:10.1007/978-3-030-52119-6_4. File read: `caruso2020_regularization_stackelberg_csef541.pdf`, 60 PDF pages; the
PDF is kept outside git. The page numbers below are the printed ones (PDF page minus 6).

**Evidence basis.** Read in full, all 60 PDF pages (printed pp. 1–54, with the list of 113 references). The pages with
formulas were read as images, because the text layer loses the symbols. The work is a survey: it gives most results
without a proof and cites the original paper of each. I did not read these originals. Numbers in square brackets, such
as [75], are its reference numbers.

**Setting** (§1, pp. 1–3; §3, p. 19). One leader and one follower, one payoff each, both MINIMISED (p. 1).

| W3 | The study |
|---|---|
| leader's action x ∈ X, payoff L(x, y) | policy x_M, one objective of the city (k = 1) |
| follower's action y ∈ Y, payoff F(x, y) | response x_O, minus the profit: W3's F is −Π, not the study's F |
| K(x) = {y ∈ Y : g_i(x, y) ≤ 0, i = 1, …, k}, Eq. (2), p. 19 | X_O(x_M) |
| M(x) = argmin_{y∈K(x)} F(x, y) | BR₀(x_M), the exact best responses |
| leader constraints that do not depend on y (p. 3; p. 19) | no counterpart: the study's G depends on x_O |

X and Y are non-empty subsets of Euclidean spaces (p. 19). Two terms. A function e is lower semicontinuous if
e(x) ≤ lim inf e(x_n) for every x_n → x. A set-valued map T is lower semicontinuous if, for every x_n → x, every
y ∈ T(x) is a limit of points y_n ∈ T(x_n) (Definition 3.1, p. 20).

**Statements: the problems and their names** (§1).

| Name | Definition | Location | Origin, as W3 says |
|---|---|---|---|
| Stackelberg problem (SP) | min_x L(x, m(x)), when M(x) = {m(x)} | Definition 1.1, pp. 2–3 | von Stackelberg 1934 [109] |
| Weak Stackelberg or pessimistic problem (PB) | min_x sup_{y∈M(x)} L(x, y). Its infimum w is the *security value* | Definition 1.2, p. 4 | Leitmann 1978 [46] |
| Strong Stackelberg or optimistic problem (OB) | min_x inf_{y∈M(x)} L(x, y), with infimum s | Definition 1.3, pp. 4–5 | names weak and strong: Breton, Alj, Haurie 1988 [20] |
| Intermediate Stackelberg problem (IS_D) | min_x Σ_i p_i(x) L(x, y_i(x)); p_i(x) = the probability that the leader gives to the best response y_i(x) | Definition 1.4, p. 7 | Mallozzi, Morgan 1995, 1996 [84, 82] |
| Subgame perfect Nash equilibrium | (x̄, φ) with φ(x) ∈ M(x) ∀x and x̄ ∈ argmin_x L(x, φ(x)) | Definition 1.5, pp. 8–9 | Selten 1965 [101] |

The intermediate value always lies between s and w (p. 8). The strong-weak problem of Aboussoror and Loridan 1995 [3]
puts weight only on the best and on the worst answer (p. 7).

**Statements: what fails without ε** (§2, §3.1).
- (SP) has a solution if X and Y are compact subsets of Euclidean spaces and L and F are continuous (p. 12). The same
  hypotheses give a solution of (OB) (p. 16).
- They do not give a solution of (PB), even in finite dimension (p. 14). W3 calls (PB) "the worst-behaved among the
  problems" that it treats (p. 14).
- Example 2.1 (pp. 14–15): X = Y = [−1, 1], L = −x + y, F = −xy. The worst value e(x) = sup_{y∈M(x)} L(x, y) is −x − 1
  for x < 0 and −x + 1 for x ≥ 0. So w = −1 is not attained.
- **The cause** (p. 19): in this example e is not lower semicontinuous, and M is not lower semicontinuous. W3 calls the
  first a possible consequence of the second.
- **The values are not stable either** (Example 2.2, pp. 15–16): X = Y = [−1, 1], L = x + y, F = 0, F_n = y/n,
  L_n = L + 1/n. The payoffs converge, but the pessimistic values −2 + 1/n tend to −2, while w = 0. So a very small
  change of the follower's payoff can change the pessimistic value by a fixed amount.

**Statements: the ε-regularised pessimistic problem** (§3.1.1, pp. 20–22). For ε > 0:

    M^ε(x) = {y ∈ K(x) : F(x, y) ≤ inf_{K(x)} F(x, ·) + ε}     (p. 20)     the study's BR_ε
    M̃^ε(x) = {y ∈ K(x) : F(x, y) < inf_{K(x)} F(x, ·) + ε}     (p. 21)     the strict version
    W^ε  = argmin_x sup_{y∈M^ε(x)} L(x, y),  value w^ε           (p. 22)     approximate solutions
    W̃^ε  = argmin_x sup_{y∈M̃^ε(x)} L(x, y),  value w̃^ε           (p. 22)     strict approximate solutions

Only the follower is allowed to be ε-suboptimal. The leader still minimises exactly. In the study's terms, W^ε = P_ε for
k = 1 without constraints G.

- Example 3.1 (pp. 20–21, from [57, Example 2.3]): on [0, 1]², with F = −y² + (1 + x)y − x and ε < 1/4, M^ε(x) contains
  y = 1 for x ≤ ε, and it is [0, α(x)] with α(x) < 1/2 for x > ε. So the NON-strict map M^ε is not lower semicontinuous
  at x = ε. The strict map M̃^ε is. W3 says that strict inequalities are the right way to get this property (p. 21).

Hypotheses on the follower's constraints (Lemma 3.2, p. 21, from Bank and others 1983 [13]):
- C1: each g_i is lower semicontinuous on X × Y. C2: each g_i(·, y) is upper semicontinuous on X, for every y.
- C3: Y is convex; each g_i(x, ·) is strictly quasiconvex and upper semicontinuous on Y, for every x. (For the
  definition of strict quasiconvexity, W3 refers to [13] and does not print it.)
- C4: for every x there is a y ∈ Y with max_i g_i(x, y) < 0.
- H1: F(x, ·) is strictly quasiconvex on K(x), for every x (Lemma 3.4, p. 22).

| Statement of W3 | Hypotheses, in full | Conclusion | Original, as W3 cites it |
|---|---|---|---|
| Lemma 3.1, p. 20 | L lower semicontinuous on X × Y; T lower semicontinuous on X | x ↦ sup_{y∈T(x)} L(x, y) is lower semicontinuous | Berge 1959 [16]; Aubin, Frankowska 1990 [6] |
| Lemma 3.3, p. 22 | C1–C4; X closed; Y convex and compact; F continuous on X × Y | the strict map M̃^ε is lower semicontinuous | Lignola, Morgan 1995 [61, Theorem 4.3] |
| Lemma 3.4, p. 22 | those of Lemma 3.3, and H1 | the non-strict map M^ε is lower semicontinuous | [61, Theorem 5.4] |
| **Proposition 3.1, p. 22: existence** | X compact; L lower semicontinuous on X × Y; and (a) those of Lemma 3.3, or (b) those of Lemma 3.4 | (a) W̃^ε ≠ ∅ ∀ε > 0; (b) W^ε ≠ ∅ ∀ε > 0 | none given; it follows from Lemma 3.1 |
| **Proposition 3.2, p. 23: limit** | those of Lemma 3.3; L upper semicontinuous on X × Y | w̃^ε → w and w^ε → w for ε → 0 | Lignola, Morgan 2017 [57, Corollary 2.2] |
| Proposition 3.3, pp. 23–24: stability at a fixed ε | X compact; Y convex and compact; F_n → F and g_{i,n} → g_i continuously; L lower semicontinuous; C1–C4; C3 and C4 for each g_{i,n}; lim sup L_n(x_n, y_n) ≤ L(x, y) for (x_n, y_n) → (x, y) | every limit point of approximate solutions x_n ∈ W_n^ε lies in W^ε, Eq. (4), ∀ε > 0 | [61, Theorem 7.6] |

*F_n → F continuously* means F_n(x_n, y_n) → F(x, y) for every (x_n, y_n) → (x, y) (Proposition 2.1, p. 13).

- After Proposition 3.2, W3 remarks that M^ε need not be lower semicontinuous for the limit of the values (p. 23).
- For the strict solutions W̃^ε, W3 says that a stability result like Eq. (4) cannot be proved in general (p. 24).
- *Who did what* (p. 15): W3 credits the ε-approximate solutions to Loridan and Morgan: [75] (1989), with existence
  under mild convexity of the follower's payoff, and [77] (1990), under quasiconvexity. The strict ones are in [76]
  (1992), with existence without convexity. All three need constraints that do not depend on x. Lignola and Morgan 1995
  [61] treat every kind of constraint. A first attempt on stability by approximate solutions is older: Molodtsov and
  Fedorov 1973 [89] (p. 16).

**Statements: inner regularisation and viscosity solutions** (§3.1.2, pp. 24–27).
- Definition 3.2 (p. 24, from [57, Definition 2.1]): a family {T^ε : ε > 0} of maps X ⇉ Y is an *inner regularization*
  of the follower's problems if three conditions hold.
  - R1: M(x) ⊆ T^ε(x) ⊆ T^η(x) for 0 < ε < η.
  - R2: if x_n → x and ε_n ↓ 0, every limit point of points y_n ∈ T^{ε_n}(x_n) lies in M(x).
  - R3: every T^ε is lower semicontinuous.
- The strict maps M̃^ε form one under the hypotheses of Lemma 3.3, the maps M^ε under those of Lemma 3.4 (Proposition
  3.4, p. 25, from [57, Corollary 2.1]). Versions that also relax the constraints of the follower by ε: Propositions 3.5
  and 3.6 (pp. 25–26, arguments from Lignola, Morgan 2019 [56]).
- Definition 3.3 (p. 26, from [57, Definition 2.2]): x̄ is a *viscosity solution* of (PB) if, for every ε_n ↓ 0, there
  are solutions x_n of the T^{ε_n}-problems with a subsequence x_n → x̄, and their values converge to w.
- Theorem 3.1 (p. 26, from [57, Proposition 4.1]): a viscosity solution exists if {T^ε} is an inner regularization, X
  and Y are compact, and L is continuous on X × Y. **False as printed**: two sequences ε_n can lead to two different
  policies, so no x̄ serves every sequence. It is true with "for some ε_n ↓ 0" in Definition 3.3 (record L4, W2, *Do
  not cite as printed*; added 30 Dec 2026).
- Example 3.2 (pp. 26–27): the regularised solution is x = √ε, with value −1 + 2√ε → w = −1. The viscosity solution is
  x = 0, where the exact worst value is e(0) = 1.

**Statements: the optimistic problem** (§3.2, pp. 27–29). The ε-sets are also used there, for stability only.
- Proposition 3.7 (p. 28, from Lignola, Morgan 1997 [60, Theorem 3.2]): under the hypotheses of Lemma 3.3 and with L
  lower semicontinuous, the values converge to s, and limit points of ε-solutions solve (OB).
- Proposition 3.8 (p. 28, from [60, Theorem 5.6]): the analogue of Proposition 3.3. Here H1 is in the hypotheses.
- **The order of the limits matters** (p. 28): first the payoffs converge, then ε → 0. Example 3.4 (pp. 28–29) with
  F_n = y/n: the solution is nε/2 for nε ≤ 1 and the right one, 1/2, for nε > 1.

**Statements: regularised payoffs** (§4, pp. 32–46). A small term added to the follower's payoff makes its answer
unique: ‖y‖²/(2λ_n) (Tikhonov, §4.1) or a proximal term (§4.2). F(x, ·) must be convex on a convex compact Y.
- The regularised problems have solutions (Propositions 4.3, p. 35, and 4.5, p. 42). Their limits are in general neither
  pessimistic nor optimistic solutions (Remark 4.3 and Example 4.3, p. 36; p. 42).
- A limit (x̄, ȳ) with the Tikhonov term satisfies only L(x̄, ȳ) ≤ w and ȳ ∈ M(x̄) (Proposition 4.4, pp. 35–36, from
  Loridan, Morgan 1992 [78]). W3 calls it a *lower Stackelberg equilibrium pair* (Definition 4.1, p. 36).
- Molodtsov 1976 [88] approximates (PB) by optimistic problems; Loridan and Morgan 1996 [79] extend this (p. 37).

**What it says on the choice of ε.** Nothing on its numerical value. ε stays fixed and positive, or it tends to 0. The
only guidance is a remark on Example 3.4 (p. 29): the limit is right if ε_n tends to 0 at the first order in 1/n. My
reading: ε_n must be at least 1/n, the size of the payoff error; with nε_n < 1 the solution is nε_n/2 and not 1/2.

**What it does not cover.** No leader with several objectives: the text says that its players have one objective each
(§5, p. 46). For several objectives it lists only games whose FOLLOWER has a vector payoff, and calls new regularisation
results for the extensions that it lists interesting (§5, pp. 46–47). No leader constraint that depends on y. No error
bound for a given ε, no noise, no simulator, no surrogate model.

**My checks (scripts in the scratch folder, not kept).**
- Examples 2.1, 2.2, 3.1, 3.2 and 3.4 recomputed on grids: they agree with the text.
- *The effect of ε in Example 2.1*: under the ε-rule the solution is x = −√ε with worst value −1 + 2√ε. The leader stays
  at a distance from x = 0, where the follower is indifferent. The price is 2√ε.
- *Example 2.2 with the ε-rule*: the error is η = 1/n. The value is right exactly when ε ≥ 2/n = 2η; for a smaller
  ε it is −2 + nε + 1/n.
- **Proposition 3.3, as printed, lacks H1.** Take Example 3.1 with ε = 0.1, L = max{0, y − 1/2}, one constraint
  g = (y − 1/2)² − 1, and constant sequences. All the printed hypotheses hold. But the worst value is 1/2 for x ≤ ε and
  0 for x > ε. So W^ε = (ε, 1], and its limit point x = ε is not in it. With H1 this example is excluded (Lemma 3.4).
  Cite Proposition 3.3 only with H1, or read [61, Theorem 7.6] first.
- **H1 cannot be dropped in Proposition 3.1 (b).** The same F and ε with L = x + 10·max{0, y − 1/2} give the worst value
  x + 5 for x ≤ ε and x for x > ε. The infimum ε is not attained, so W^ε = ∅. The strict version has the solution x = ε.
- The remark on p. 23, that no convexity is asked of g_i, F and L, does not fit C3, which asks strict quasiconvexity of
  g_i(x, ·). It is right for F and L.

**Use for the study (my reading).**
- *Our rule has a name and a source.* For k = 1 and no G, P_ε is the set W^ε of approximate solutions of the weak
  Stackelberg problem, after Loridan and Morgan. Our set BR_ε is the non-strict one.
- *Strict or non-strict.* Proposition 3.1 needs H1 for the non-strict set. In our notation H1 asks that Π(x_M, ·) is
  strictly quasiconcave and that the set of responses is convex. We cannot assume either: the number of vehicles is an
  integer. So P_ε can be empty, as record C2 found (*My checks*, item 2). With the strict set {Π > max Π − ε}, existence
  needs no convexity of the payoffs. This answers the question left open in records C2 and B3: both sets are in the
  literature, with these different hypotheses.
- *The two sets differ little (my derivation).* For a fixed policy, the worst value under the strict set is the limit
  from the left, in ε, of the worst value under BR_ε. The value under BR_ε is its own limit from the right. The worst
  value is monotone in ε, so the two differ for at most countably many ε. With an estimated profit, the difference has
  no practical meaning.
- *Our δ is another repair.* The tolerance δ on the city's comparison (record L1, *The claim*) gives existence and
  domination with BR_ε non-strict. It needs no continuity and no compactness in x_M. W3 has nothing of this kind: its
  leader minimises exactly. So record L1's claim is not in W3.
- *k > 1 without δ (my derivation, for the gap "Existence for k > 1" of record C2).*
  - Hypotheses: X_M compact; X_O(·) continuous with non-empty compact values; Π, F, G jointly continuous; ε > 0.
  - Notation: B̃(x) = the strict set; Ã(x) = F(x, B̃(x)); Q̃ = {x : G(x, ·) ≤ 0 on B̃(x)}, assumed non-empty;
    x′ ≼ x ⟺ Ã(x′) ⊆ cl Ã(x) − ℝ^k_+ (the order ⊑ between the closures).
  - Claim: below every policy of Q̃ there is a ≼-minimal policy of Q̃.
  - Proof: B̃ is lower semicontinuous (record C2, *My checks*, item 3), and so is Ã. So {x′ : Ã(x′) ⊆ C} is closed for
    every closed C. The set cl Ã(x) is compact, so cl Ã(x) − ℝ^k_+ is closed. So Q̃ and all sets {x′ ∈ Q̃ : x′ ≼ x} are
    closed in X_M. The relation ≼ is reflexive and transitive. By compactness every chain has a lower bound, and Zorn's
    lemma gives the claim.
  - For k = 1 this is Proposition 3.1 (a), with L continuous. The method is the one of Kuroiwa's existence theorem
    (record L1, W3, Theorem 2.10). So the strict set would give a non-empty P_ε for every k, at the price of continuity
    in x_M, which we cannot check for a simulator. Record L2 (*My checks*, item 10) derives the same claim separately,
    for X_O(x_M) = X_O.
- *The limit ε → 0 (my derivation).* For k = 1 and no G, w^ε → w holds under assumption (A) alone. By compactness, the
  worst value over BR_ε(x) decreases to the worst value over BR₀(x), and the two infima, over ε and over x, commute.
  This part is published: Loridan and Morgan 1996, Proposition 5, pp. 269–270 (record L4, W1; added 30 Dec 2026).
  With G the limit can fail. If G = 0 at the best response and G > 0 at every near-best one, the policy is feasible for
  ε = 0 and for no ε > 0. So report ε with every front, and do not read P_{ε,δ} as an approximation of the exact rule.
- *Choice of ε.* Let the profit model have an error of at most η. If ε ≥ 2η, the estimated set BR_ε(Π̂) contains every
  exact best response; with a smaller ε this can fail (W2, *Use for the study*). Example 2.2 shows the damage: with
  ε < 2η the computed worst value is far from the true one, although both payoffs are almost exact.
- *Do not make the operator's answer unique by a small penalty or a tie-break.* The limits are not pessimistic solutions
  (Remark 4.3).
- *Several operators later*: W3 gives the Nash analogue of BR_ε, {y : F_j(x, y) ≤ inf F_j(x, ·, y_−j) + ε ∀j} (p. 31).

### W4. Hamel, Löhne 2017/2018: a zero-sum matrix game with vector payoffs, solved with a set order

**Bibliographic data.** Hamel, A. H., Löhne, A. *A Set Optimization Approach to Zero-Sum Matrix Games with
Multi-Dimensional Payoffs*. arXiv:1701.08514v1, 30 Jan 2017. Published version (web search, 30 Dec 2026, metadata
only): Math. Methods Oper. Res. 88(3), 2018, doi:10.1007/s00186-018-0639-z. Record C2 gives the pages 369–397; the
search did not confirm them. File read: `hamel_loehne2018_set_optimization_matrix_games_arxiv1701.08514.pdf`,
version 1, 30 pages; the PDF is kept outside git.

**Evidence basis.** Read in full, all 30 pages, with the appendix and the 39 references. The pages were read as images,
because the text layer loses the symbols. Numbers in square brackets, such as [22], are its reference numbers.

**Setting** (§2, pp. 4–6). Two players, a matrix of vectors g_ij ∈ ℝ^K. Player I picks a row and loses g_ij. Player II
picks a column and gains g_ij. They choose independently (p. 4). They may mix: p ∈ P and q ∈ Q are vectors of
probabilities; the expected loss is v(p, q) = Σ_ij p_i g_ij q_j (p. 5). Only the componentwise order is known: player I
wants less loss, player II wants more gain (p. 5). So a strategy p gives a SET of possible losses, the convex polytope
v_I(p) = {v(p, q) : q ∈ Q} (Eq. (2.1), p. 6).

| W4 | The study |
|---|---|
| player I, p ∈ P | the city, x_M ∈ X_M |
| player II, q ∈ Q, a fixed set | the operator, x_O ∈ BR_ε(x_M), a set that changes with x_M |
| v(p, q), the loss of player I | F(x_M, x_O), minimised |
| Max v_I(p), the maximal points of v_I(p) | O_ε(x_M), the front of worst outcomes |
| V_I(p) ⊆ V_I(p′), with V_I(p) = v_I(p) − ℝ^K_+ (p. 7) | O_ε(x_M) ⊑ O_ε(x′_M) |
| MIN(I), the minimal strategies | P_ε |

**Statements: the solution concept** (§2, pp. 6–12; appendix, pp. 28–30).
- Set relations (p. 28), here with the cone C = ℝ^K_+. Lower type: B ⊆ A + C. Upper type: A ⊆ B − C. The upper type is
  the study's 𝒜 ⊑ ℬ. The names L-type and U-type are on p. 16.
- **Definition 2.4 (p. 7).** p̄ ∈ P is *minimal* for player I if there is no p ∈ P with V_I(p) ⊆ V_I(p̄) and
  V_I(p) ≠ V_I(p̄). MIN(I) is the set of these strategies. W4 calls such a strategy a "worst case insurance" (p. 7).
- For compact sets, it is enough to compare the maximal points: A is below B if and only if Max A ⊆ Max B − C (p. 29).
- V_I(p) is a supremum over q, so player I minimises its worst loss (p. 8). For K = 1, a minimal strategy
  is a minimax strategy (Remark 2.5, p. 7).
- A minimal strategy does not depend on what player II chooses (p. 7).
- **Theorem 2.8 (p. 9).** For every p ∈ P there is a p̄ ∈ MIN(I) with V_I(p̄) ⊆ V_I(p). So MIN(I) ≠ ∅, and it has the
  domination property. Proof: P is compact and V_I is *level-closed*, that is, {p : V_I(p) ⊆ A} is closed for every A
  in the space of values of V_I (Lemma 2.9, p. 9). These two facts are enough for every map from a compact space into a
  partially ordered set: Proposition 5.15 of Heyde and Löhne 2011 [22], as W4 quotes it on p. 9.
- Player II has the dual concept, with the lower type (Definition 2.6, p. 8). Pairs (p, q) that are minimal, maximal and
  in equilibrium after Shapley always exist (Definition 2.13 and Theorem 2.14, p. 11).

**Statements: comparison with other concepts** (§3, pp. 13–20).

| Other concept | What W4 shows | Location |
|---|---|---|
| Vector criterion: minimal points of the union of all worst points | a different set of strategies; it gives no bound on the worst payoffs | §3.1, pp. 13–14; Examples 3.1 and 3.2 |
| One weighted sum of the components (Shapley solutions) | it can give a strategy that is not minimal (Example 3.4), and it misses minimal strategies (Example 3.5) | §3.2, pp. 14–16 |
| Both set relations together, LU-type (Maeda 2015 [28]) | every strategy can become optimal, where the upper type leaves only one (Example 3.6). Loss and gain force the choice: upper type for the player who loses, lower type for the one who gains | §3.3, pp. 16–17 |
| Pareto optimal security strategies, POSS (Ghose, Prasad 1989 [18]): the smallest componentwise maximum of the losses | different from the minimal strategies in general, and in many cases too conservative (p. 20) | Definition 3.7, p. 18; Example 5.1 with Figure 5.2, pp. 23–25 |

- **Theorem 3.11 (p. 19).** Let w bound all losses of some strategy from above, componentwise. Then no loss y of
  a minimal strategy has y ≥ w and y ≠ w. So no worst case of a minimal strategy is strictly worse than a bound of POSS.
- W4 warns that an existence theorem does not justify a concept. The concept must not leave too many optimal strategies,
  and it needs a clear interpretation (p. 17).

**Statements: computation** (§4, pp. 20–23; §5, pp. 23–25). One linear program tests whether p̄ is minimal: its value is
zero if and only if p̄ ∈ MIN(I) (Theorem 4.3, p. 22). MIN(I) comes from such tests on a grid of P. A game with K = 5 and
5 × 5 vectors takes 514 s on average with the grid step 1/20 (Table 5.2, p. 24).

**What it does not cover.** No order of play: the words leader and follower do not occur. One remark is close: if player
II knows p̄, it picks a maximal point of v_I(p̄) (p. 6). No payoff of its own for player II, so no best responses and
no ε. No tolerance on the comparison, no constraints, no noise. Payoffs are linear in p and in q. The extensions that
W4 announces are other cones and other orders (pp. 25–26).

**My checks (scripts in the scratch folder, not kept).**
- Example 2.7 recomputed on a grid: MIN(I) = {0 ≤ p₁ ≤ 1/3}, as printed.
- **A misprint on p. 6.** The definition of the upper relation between v_I(p) and v_I(p′) has its sides exchanged. As
  printed, it contradicts Proposition 2.2 (p. 6) and the definition on p. 28. Cite Definition 2.4 or p. 28.
- **The matrix of Example 5.1 (p. 23) does not fit the figures.** With the printed matrix I find 9 minimal strategies on
  the grid of step 1/10, one of them (0, 1, 0). W4 reports 7, and Figure 5.1 does not show (0, 1, 0). With (−2, 2) in
  place of (2, −2) in row 2, column 1, I find exactly the 7 strategies of Figure 5.1, and the corner of the POSS bounds
  of Figure 5.2. So this entry is probably a misprint. I did not see the journal version.
- With the entry (−2, 2), none of the 7 minimal strategies is a POSS strategy. For each of the 7, some strategy has a
  componentwise maximum that is smaller in both components, by 0.04 to 1.24. The losses in the matrix go from −7 to 6.

**Use for the study (my reading).**
- *A case in which the two concepts coincide.* Let X_M = P, X_O(x_M) = Q, F = v, no G, no δ. Let every response be
  ε-best, for example because ε is at least the range of the profit. Then BR_ε(p) = Q and O_ε(p) = Max v_I(p). So
  O_ε(p) ⊑ O_ε(p′) ⟺ V_I(p) ⊆ V_I(p′), and P_ε = MIN(I). In general P_ε is W4's concept with BR_ε(x_M) in place of Q and
  Q_ε in place of P. For k = 1 without G, it is W3's W^ε. So P_ε joins W3's rule and W4's order.
- *The order of play.* W4's game is simultaneous. But MIN(I) uses only the worst case of player I, so it fits a city
  that moves first against a hostile operator. That is the extreme case of our rule: the profit plays no role in it.
- *Support for ⊑.* The argument of p. 17 holds for the city: it minimises and wants a worst-case guarantee, so it must
  compare its sets of outcomes by the upper type.
- *Support for O_ε.* By the equivalence of p. 29, comparing the fronts O_ε(x_M) is the same as comparing all outcomes
  F(x_M, BR_ε(x_M)), because these sets are compact under assumption (A).
- *What is harder for us.* In W4, Q does not depend on p, so V_I is level-closed and existence holds. BR_ε(x_M) changes
  with x_M, and level-closedness can fail (W3, *My checks*, the example against Proposition 3.3).
- *Existence with the strict set, by a published proposition.* Take the hypotheses and the notation of W3, *Use for the
  study*, *k > 1 without δ*. The map x ↦ cl Ã(x) − ℝ^k_+ is level-closed on the compact Q̃. So Proposition 5.15 of [22]
  gives existence and domination for every k. Read [22] before citing it for this.
- *Pure and mixed responses.* W4 compares convex hulls, as player II can mix. The operator picks one response, so we
  compare the outcomes themselves. So fewer policies are comparable. In Example 3.6, {(0, 0)} is better than the segment
  between (2, −1) and (−1, 2). Under ⊑ it is not better than the two end points alone.
- **The search uses the POSS criterion.** By `spec.tex`, *Search driver*, the next policies are chosen with s(x_M), the
  componentwise maximum of O_ε(x_M). My derivations, checked on 20,000 random finite families:
  - Every policy of Q_ε with a Pareto-minimal s lies in P_{ε,δ}: if x′ beats x, then s(x′) ≤ s(x) and s(x′) ≠ s(x).
    So the search aims at a true part of the front.
  - The converse fails for k ≥ 2, also without δ. With O_ε(x) = {(3, 0), (0, 3)} and O_ε(x′) = {(2, 2)}, s(x′) is below
    s(x), but x′ does not beat x. Such policies x are the ones that `spec.tex` says are found only by chance.
  - The missed part can be large: in Example 5.1 it holds all 7 minimal strategies of the grid (*My checks*). It is
    empty for δ = 0 if every O_ε(x_M) is one point. So report the spread of O_ε(x_M).
  - Theorem 3.11 needs no convexity: for x ∈ P_ε and x′ ∈ Q_ε, no a ∈ O_ε(x) has a ≥ s(x′) and a ≠ s(x′).

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: the names of the near-optimal robust models (p. 9). Correct as recorded.
- W2, checked in the PDF: Result 6 (pp. 6–7). Correct as recorded.
- W3, checked in the PDF: the credit to Loridan and Morgan (p. 15), Proposition 3.1 with its two cases (p. 22),
  Proposition 3.2 (p. 23). Correct as recorded.
- W4, checked in the PDF: Definition 2.4 (p. 7) and the remark on the componentwise maximum (p. 20). Correct as recorded.

## Answer for the main agent

**(a) Problems regularised with ε (W3).**
- *Names.* Weak Stackelberg or pessimistic problem: min_x sup_{y∈M(x)} L(x, y) (Definition 1.2, p. 4). Strong
  Stackelberg or optimistic problem: inf in place of sup (Definition 1.3, pp. 4–5). Intermediate Stackelberg problem: a
  weighted mean over the best responses (Definition 1.4, p. 7).
- *Is the pessimistic value lower semicontinuous? No, not in general.* In Example 2.1 (pp. 14–15; p. 19) all data are
  continuous and compact, the worst value is not lower semicontinuous in x, and no solution exists.
- *How ε repairs it.* With the STRICT set of ε-best responses a solution exists for all ε > 0, without convexity of the
  payoffs (Proposition 3.1 (a), p. 22). With the NON-STRICT set, our BR_ε, W3 also needs H1: a strictly quasiconcave
  profit on a convex set of responses (Proposition 3.1 (b), p. 22). The study cannot assume H1.
- *ε → 0.* The values converge to the exact pessimistic value, for both sets (Proposition 3.2, p. 23). The limits of
  the solutions are *viscosity solutions*. They need not solve the exact problem (p. 26; Example 3.2, pp. 26–27).
- *Inner regularisation* (Definition 3.2, p. 24): a family of answer sets that shrinks to the exact best responses,
  with every map lower semicontinuous. The strict ε-sets are such a family (Proposition 3.4, p. 25).
- *Choice of ε.* W3 has no numerical rule, only a remark on one example (p. 29). My rule for the study: ε ≥ 2η, with η
  the largest error of the estimated profit.

**(b) A small tolerance in the lower level (W2).**
- The follower may violate its nonlinear constraints by ε (Definition 1, p. 5). Then the solution and the value of the
  leader are wrong by amounts that do not depend on ε (Result 6, pp. 6–7). For ε = 1e−8, a follower with 8 variables and
  16 constraints is enough (p. 7). The authors ask for checks after the solution (p. 12).
- For the study (my reading): their ε is not ours, but the cause is common. A follower that is almost indifferent about
  a variable can change the leader's result much. The same example also fails with ε-best responses.
- So a small error of the profit model does not bound the error in F and G. The worst case over all ε-best responses
  covers this risk if ε is clearly larger than 2η. One best point of the operator does not cover it.

**(c) Kinds of uncertainty (W1).**
- Data uncertainty (p. 3): the follower decides before the unknown data are known (here-and-now, (7), p. 3) or after
  (wait-and-see, (8)–(9), p. 4). Decision uncertainty (p. 2; §5, p. 9): a near-optimal follower, an unknown degree of
  cooperation, limited observability, or limited resources of the follower.
- Our rule is the near-optimal follower with the pessimistic rule. W1 names near-optimal robust bilevel models (p. 9)
  and gives no formula. The name *near-optimality robustness* is in record C2 (S2), the formula in record B3 (work 1).
- The rule also has a data reading (my derivation): BR_ε(x_M) holds exactly the possible answers of an operator whose
  profit the city knows only up to ε/2.

**(d) Sets of payoff vectors (W4).**
- A minimal strategy has a minimal set of possible losses in the upper set order, our ⊑ (Definition 2.4, p. 7). It
  is the worst-case concept: with one component it is the minimax strategy (Remark 2.5, p. 7).
- W4 has no order of play: the players choose independently (p. 4).
- The concept equals our P_ε in a special case (my derivation): every response is ε-best, the set of responses does not
  depend on the policy, and there is no G and no δ.

**Consequences for the study (my judgement).**
1. *Keep δ.* None of the four works has a tolerance on the leader's comparison. They do not contain the claim of record
   L1. With the non-strict BR_ε, W3 shows no existence that we can use, and δ gives it.
2. *The published alternative is the strict set {Π > max Π − ε}.* It answers the open question of records C2 and B3.
   It gives existence for k = 1 (W3; with the constraints G, record L2, W1), and for every k by my derivation (W3 and
   W4, *Use for the study*; record L2 has the same result). It needs continuity in x_M, which we cannot check for a
   simulator. I would not change `scoping.tex`.
3. *A front belongs to its ε.* With each front, report ε, the range of F and G over each policy's estimated BR_ε, and
   how the front changes with a larger ε.
4. *The search aims at a part of the front.* It chooses policies by the componentwise maximum of O_ε, the criterion that
   W4 calls POSS. Every policy that is best by this criterion lies in P_{ε,δ}. For k ≥ 2, it finds other members of
   P_{ε,δ} only by chance. In W4's Example 5.1 these are all 7 minimal strategies of the grid (W4, *My checks*). The two
   criteria agree, up to δ, when each O_ε(x_M) is one point. So look at the spread of O_ε(x_M) in the first results.
5. *Which δ-order.* `scoping.tex` (30 Dec 2026) defines ⊏_δ by 𝒜 ⊑ ℬ and a gain of δ_i in the largest F_i, for one i. It
   contains the relation of record L1, 𝒜 + δ_i e_i ⊑ ℬ. Nothing in this record depends on the difference.

## Statements that the study may cite

| Statement | Work, number, page |
|---|---|
| Pessimistic (weak Stackelberg) and optimistic (strong Stackelberg) problems | W3, Definitions 1.2 and 1.3, pp. 4–5 |
| The pessimistic problem can have no solution although all data are continuous and compact | W3, Example 2.1, pp. 14–15; the cause, p. 19 |
| A very small change of the follower's payoff can change the pessimistic value by a fixed amount | W3, Example 2.2, pp. 15–16 |
| ε-best responses, non-strict and strict, and the approximate solutions W^ε and W̃^ε, after Loridan and Morgan | W3, §3.1.1, pp. 20–22; the credit, p. 15 |
| Existence of approximate solutions: strict set without convexity of the payoffs, non-strict set with H1 | W3, Proposition 3.1, p. 22, with Lemmas 3.1, 3.3 and 3.4, pp. 20–22 |
| The approximate pessimistic values converge to the exact one for ε → 0 | W3, Proposition 3.2, p. 23 (from Lignola, Morgan 2017, Corollary 2.2) |
| Inner regularisation; viscosity solutions and their existence, with the correction below | W3, Definition 3.2, p. 24; Definition 3.3 and Theorem 3.1, p. 26 |
| A vanishing penalty that makes the follower's answer unique leads, in general, to neither pessimistic nor optimistic solutions | W3, Remark 4.3 and Example 4.3, p. 36 |
| A tolerance ε in the follower's nonlinear constraints can cause errors of the leader that do not depend on ε | W2, Result 6, pp. 6–7; size of the example, p. 7 |
| With a linear follower's problem, the error is at most proportional to ε | W2, Theorem 2, p. 11 |
| Data uncertainty and decision uncertainty; the near-optimal follower | W1, §1, pp. 1–2; §5, p. 9 |
| Robust bilevel problems with a here-and-now or a wait-and-see follower | W1, §2.1, Eqs. (7)–(9), pp. 3–4 |
| Minimal strategies: worst-case comparison of sets of loss vectors by the upper set order | W4, Definition 2.4, p. 7; the relation, p. 28 |
| Existence and domination property for a fixed set of responses | W4, Theorem 2.8 and Lemma 2.9, p. 9 |
| A player who loses must use the upper type; both types together can make every strategy optimal | W4, §3.3 with Example 3.6, p. 17 |
| For compact sets, comparing the maximal points is enough | W4, appendix, p. 29 |
| The componentwise maximum (POSS) differs from the set order and is often too conservative | W4, Definition 3.7, p. 18; Theorem 3.11, p. 19; p. 20 |
| A weighted sum of the objectives can miss minimal strategies | W4, Example 3.5, pp. 15–16 |

Do not cite as printed: W3, Proposition 3.3 (H1 is missing); W3, Theorem 3.1 with Definition 3.3 (read "for some
ε_n ↓ 0", not "for every"; added 30 Dec 2026); W4, the relation on p. 6 (its sides are exchanged); W4, the matrix of
Example 5.1 (one entry is probably a misprint).

## Leads not read

In order of value for the study. Titles and DOIs come from the reference lists of W3 and W4. Read since then, on
30 Dec 2026, in record L4 (W2): Lignola, Morgan 2017, the original of Proposition 3.2 and of the viscosity solutions.

| Lead | Where seen | Why it matters |
|---|---|---|
| Loridan, Morgan 1992, *On strict ε-solution for a two level optimization problem*, Proceedings of the International Conference on Operation Research, Springer, 165–172, doi:10.1007/978-3-642-77254-2_19 | W3, [76], p. 15 | the original existence result for the strict set, without convexity |
| Loridan, Morgan 1989, *New results on approximate solution in two-level optimization*, Optimization 20, 819–836, doi:10.1080/02331938908843503 | W3, [75], p. 15 | the original ε-rule with the non-strict set, our BR_ε, as W3 credits it. Records C2 and L2 name another paper of the same authors and year (Lecture Notes in Math. 1405, W3's [73]) |
| Heyde, Löhne 2011, *Solution concepts in vector optimization: a fresh look at an old story*, Optimization 60(10–12), 1421–1440 | W4, [22], p. 9 | Proposition 5.15: existence and domination for level-closed maps on a compact space; needed to cite the existence for every k with the strict set |
| Lignola, Morgan 1995, *Topological existence and stability for Stackelberg problems*, J. Optim. Theory Appl. 84, 145–169, doi:10.1007/BF02191740 | W3, [61], pp. 21–24 | Theorems 4.3, 5.4 and 7.6; whether Theorem 7.6 has the hypothesis H1 |
| Ghose, Prasad 1989, *Solution concepts in two-person multicriteria games*, J. Optim. Theory Appl. 63(2), 167–189 | W4, [18], pp. 4 and 19 | the original of POSS, the criterion of the search's acquisition |
| Lampariello, Sagratella, Stein 2019, *The standard pessimistic bilevel problem*, SIAM J. Optim. 29, 1634–1656, doi:10.1137/18M119759X | W3, [45], p. 24 | W3 says that it uses the ε-approximate solutions |
| Molodtsov, Fedorov 1973, *Approximation of two-person games with information exchange*, 123–142, doi:10.1016/0041-5553(73)90010-4 | W3, [89], p. 16 | the oldest use of approximate solutions for the stability of the pessimistic problem |
| Mallozzi, Morgan 1996, *Hierarchical systems with weighted reaction set*, 271–282, doi:10.1007/978-1-4899-0289-4_19 | W1, §5, p. 9; W3, [82], p. 7 | a rule between optimistic and pessimistic, with weights on the responses |
