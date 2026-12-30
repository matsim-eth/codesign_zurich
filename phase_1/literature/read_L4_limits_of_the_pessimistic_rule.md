# Reading record L4: limits of the pessimistic rule: ε → 0, Molodtsov's method, viscosity solutions

Status: done (30 Dec 2026). W1: read in full, all 25 pages. W2: read in full, all 20 pages. The works that W1 and W2
cite were not read.

Works:

- W1. Loridan, Morgan 1996, *Weak via strong Stackelberg problem: new results*.
- W2. Lignola, Morgan 2017, *Inner regularizations and viscosity solutions for pessimistic bilevel optimization
  problems*.

Rules of this record: every fact has its location, and the page numbers are the printed ones. "My reading" and *My
checks* mark my own judgement and derivations.

## Notation

- The study: `phase_1/scoping.tex`, section *Target* (read 30 Dec 2026). (A) is its assumption: ∀x_M, X_O(x_M) is
  non-empty and compact, and Π(x_M, ·) and F(x_M, ·) are continuous.
- x = x_M ∈ X is the leader's decision, y = x_O ∈ Y the follower's answer. The followers of the works minimise a
  function; for the study it is −Π.
- Both works have ONE leader objective, φ(x, y), minimised. In the study, φ is one F_j, or a function of F.
- BR_ε(x) = {y : Π(x, y) ≥ sup Π(x, ·) − ε} is the study's set (non-strict). B̃R_ε(x) is the strict one, with ">".
- For ε ≥ 0: w_ε(x) = sup φ(x, BR_ε(x)) is the worst value of the policy x, and v_ε = inf_{x∈X} w_ε(x). The exact
  pessimistic rule is ε = 0. Both numbers can only grow with ε. For ε > 0, w̃_ε(x) and ṽ_ε are the same numbers for the
  strict set B̃R_ε.
- A function e is lower semicontinuous (lsc) if e(x) ≤ lim inf e(x_n) ∀x_n → x. It is upper semicontinuous (usc) if −e
  is lsc. The *lower envelope* of w_0 is w̄_0(x) = lim inf_{z→x} w_0(z), the largest lsc function below w_0.

## Entries

### W1. Loridan, Morgan 1996: the exact pessimistic value as a limit of ε-problems and of optimistic problems

**Bibliographic data.** Loridan, P., Morgan, J. *Weak via strong Stackelberg problem: new results*. Journal of Global
Optimization 8, 263–287, 1996, doi:10.1007/BF00121269. File read: `loridan_morgan1996_weak_via_strong_stackelberg.pdf`,
the published version, 25 pages, a scan. The PDF is kept outside git.

**Evidence basis.** Read in full, all 25 pages, proofs and the 41 references included, 30 Dec 2026. All pages were read
as images, because the text layer is poor; the doubtful formulas were enlarged. A number in square brackets, such as
[28], is a reference of the paper. I did not read these references.

**Setting** (§1, pp. 263–264).

| W1 | In this record |
|---|---|
| X, Y: non-empty subsets of two Hausdorff topological spaces | X_M; X_O, with X_O(x_M) = X_O ∀x_M |
| f_1(x, y) ∈ ℝ, minimised by the leader | φ |
| f_2(x, y) ∈ ℝ ∪ {+∞}, minimised by the follower | −Π |
| M_2(x), M_2(x, ε): solutions and ε-solutions of min f_2(x, ·) | BR_0(x), BR_ε(x) |
| w_1(x, ε), v_1(ε), Eq. (2.3), p. 266 | w_ε(x), v_ε |

- S is the problem min_X w_0, the *weak Stackelberg* (pessimistic) problem (p. 263). S(ε) is min_X w_ε for ε > 0, the
  *regularised* problem (p. 264).
- The ε-set is the non-strict one. Page 264 does not print its definition, but the proofs use "≤" (p. 268), and the
  strict set has its own symbol (p. 271).
- The only constraint of the leader is x ∈ X. Y does not depend on x, except in §6.A.
- S can have no solution even for well-behaved data. S(ε) is older than this paper: the authors name [15] (Fedorov,
  Molodtsov 1973) and [26]–[28] (their own works, 1989–1992) (p. 264).

**Molodtsov's method** (§2, pp. 265–267, from Molodtsov 1976 [33]). Take a weight β > 0 and a tolerance γ ≥ 0. The
follower gets a new objective, and the leader may choose among its γ-best answers. This is an optimistic problem,
Q^{β,γ}:

    M(x) = {y ∈ Y : Π(x, y) + βφ(x, y) ≥ sup [Π(x, ·) + βφ(x, ·)] − γ},   m(x) = inf φ(x, M(x)),   t = inf_X m.

The new follower likes, a little, what harms the leader. So even its best answer for the leader is nearly a worst answer
of the old follower. The method "could be a first step towards the numerical resolution of the problem S" (p. 264).

**Statements: bounds, for every ε ≥ 0, β > 0, γ ≥ 0.** Hypotheses: (2.1) sup Π(x, ·) is finite ∀x ∈ X; (2.2) ∃c > 0 :
|φ| ≤ c on X × Y. No topology is used.
- Proposition 1 (p. 265): ∅ ≠ M(x) ⊆ BR_{γ+2βc}(x).
- Proposition 2, Eq. (2.5) (p. 266): ∀y ∈ M(x) : w_ε(x) − (ε + γ)/β ≤ φ(x, y) − [sup Π(x, ·) − Π(x, y)]/β ≤ φ(x, y).
- Proposition 3, Eqs. (2.7) and (2.8) (p. 267):

      w_ε(x) − (ε + γ)/β ≤ m(x) ≤ sup φ(x, M(x)) ≤ w_{γ+2βc}(x),      v_ε − (ε + γ)/β ≤ t ≤ v_{γ+2βc}.

**Statements: limits and existence.** The hypotheses, written for Π and φ (semicontinuity along sequences):
- (X), (Y): X, Y is sequentially compact, that is, every sequence has a convergent subsequence.
- (3.1): Π is usc on X × Y. (3.2): ∀(x, y) ∀x_n → x ∃y_n ∈ Y : lim inf Π(x_n, y_n) ≥ Π(x, y). (3.2e): the same, with
  y_n → y.
- (3.3): ∀x ∃x_n → x ∀y ∀y_n → y : lim sup φ(x_n, y_n) ≤ φ(x, y). (3.4): Π(x, ·) is usc ∀x. (3.5): φ(x, ·) is usc ∀x.
- (3.6): Y is convex and −Π(x, ·) is strictly quasiconvex ∀x, in the sense of Mangasarian 1969 [32], which W1 does not
  print. The proof uses it so: Π(x, y_0) > Π(x, y) ⟹ Π(x, ·) > Π(x, y) inside the segment from y_0 to y (p. 271).
- (3.7): φ is lsc on X × Y. (R): β_n ↓ 0, γ_n ↓ 0 and γ_n/β_n → 0.

In the table, a hypothesis in braces { } is used in the proof, but the statement does not list it.

| Statement | Hypotheses, in full | Conclusion |
|---|---|---|
| Proposition 4, pp. 267–268 (from [28]) | (Y), (3.1), (3.2), (3.3) | v_ε → v_0 for ε → 0 |
| **Proposition 5**, pp. 269–270 | (Y), (3.4), (3.5) | for ε ↓ 0: (i) w_ε(x) → w_0(x) ∀x; (ii) v_ε → v_0 |
| Proposition 6, pp. 270–271 | {(Y)}, (3.4), (3.5) | x_n solves S(ε_n), ε_n ↓ 0, x_n → x̄ along a subsequence ⟹ x̄ minimises w̄_0, not always w_0 |
| Remark, p. 272 | those of Proposition 5; w_0 lsc on X | then x̄ solves S |
| **Proposition 7**, pp. 271–272 (from [28]) | (X), (Y), (3.1), (3.2e), (3.6), (3.7) | **for every fixed ε > 0**, S(ε) has a solution |
| **Proposition 8**, p. 272 | {(Y)}, (2.1), (2.2); (3.1)–(3.3), or (3.4)–(3.5) | t(β_n, γ_n) → v_0 under (R) |
| Proposition 9, p. 273 | (X), (Y), (3.1), (3.2e); φ continuous on X × Y | for every fixed β, γ ≥ 0, Q^{β,γ} has a solution |
| **Proposition 10**, pp. 273–274 | (Y), (2.1), (2.2), (3.4), (3.5) | m(x) → w_0(x) ∀x, under (R) |
| Proposition 11, Corollary 1, p. 274 | those of Proposition 10 | limit points of α_n-solutions of Q^{β_n,γ_n}, α_n ↓ 0, minimise w̄_0 |
| Proposition 12, pp. 274–275 | (Y), (2.1), (2.2), (3.1)–(3.3), {(3.7)}; (R); ε_n/β_n → 0 | x_n an α_n-solution of Q^{β_n,γ_n}, y_n ∈ BR_{ε_n}(x_n), (x_n, y_n) → (x*, y*) ⟹ φ(x*, y*) ≤ v_0 and y* ∈ BR_0(x*) |
| Proposition 13, p. 275 | {(Y)}, (2.1), (2.2), (3.1), (3.2); φ continuous; M(x) = {y(x, β)} for γ = 0 | the same with y_n = y(x_n, β_n) ⟹ φ(x*, y*) = v_0 and y* ∈ BR_0(x*) |

- The remark on p. 270 compares the two routes: (3.1) with (3.2) is stronger than (3.4), and (3.3) is weaker than (3.5).
- The limit in Proposition 12 is a *lower Stackelberg equilibrium*, from [25]. With "=" it is *exact*, from [1]
  (p. 275). My reading: only the pair is good for the leader, because w_0(x*) can be larger than v_0.
- In this table, only Propositions 7 and 9 use compactness of X, and only Proposition 7 uses convexity.

**Statements: changed data** (§§5–6, pp. 276–285). Known functions Π_n, φ_n tend to Π, φ. The hypotheses (5.1)–(5.6)
(pp. 276–277): X and {Y} are sequentially compact; v_0 and all best profits are finite; |φ_n| ≤ c ∀n;
(x_n, y_n) → (x, y) ⟹ lim sup Π_n(x_n, y_n) ≤ Π(x, y) and lim inf φ_n(x_n, y_n) ≥ φ(x, y); ∀(x, y) ∀x_n → x
∃y_n {→ y} : lim inf Π_n(x_n, y_n) ≥ Π(x, y); and (3.3) with φ_n in place of φ.
- *At a fixed ε* (inside the proof of Proposition 14, p. 278): ε_n → 0 ⟹ lim sup_n v_n(ε + ε_n) ≤ v_ε. My reading: in
  the limit, the value from approximate data is not above the true one, but it can stay below it (*My checks*, item 4).
- Proposition 14 (pp. 276–278), γ_n ↓ 0: v_0 − ε/β ≤ lim sup t_n(β, γ_n) ≤ v_{2βc} ∀ε, β > 0, and
  lim sup t_n(β_n, γ_n) ≤ v_0.
- Propositions 15–17 and Corollary 2 (pp. 278–279), with (3.4) and (3.5): first n → ∞, then β → 0, gives v_0. With Y
  convex and (3.6), also v_ε − ε/β ≤ lim inf t_n(β, γ_n) ∀ε, β > 0 (Eq. (5.12)), and t_n(β_{k(n)}, γ_n) → v_0 for some
  k(n) → ∞. The paper gives no rule for k(n).
- §6.A (pp. 280–284): the follower's set depends on x, {y : g_i(x, y) ≤ 0 ∀i}. X and Y are compact in Euclidean spaces,
  and every x has a y with g_i(x, y) < 0 ∀i.
  - Lemma 2 (p. 281, from [24]): let Π, g_i be continuous, −Π(x, ·) and g_i(x, ·) strictly quasiconvex. Then, for every
    fixed ε > 0, the non-strict map x ↦ BR_ε(x) is lower semicontinuous: each y ∈ BR_ε(x) is a limit of points
    y_n ∈ BR_ε(x_n), ∀x_n → x. This is the key step of Proposition 7, for a set of answers that changes with x.
  - Proposition 20 (pp. 283–284): the data relax the constraints to g_i ≤ α_n. Let Π, g_i be continuous, −Π(x, ·) and
    g_i(x, ·) convex, φ(x, ·) continuous, and α_n = β_n² with (R). Then m_n(x) → w_0(x) ∀x.
- §6.B: for other changes of the data, the limit at a fixed x fails in general (p. 284; no example given). One-sided
  limits remain (Propositions 21 and 22, p. 284), and limits of the pairs (x_n, y_n) are lower Stackelberg equilibria
  (Proposition 23, p. 285).

**What it does not cover.** No rate and no error bound for ε → 0. No statement on how to choose ε, β or γ, except the
ratios γ_n/β_n → 0 and ε_n/β_n → 0. No leader with several objectives. No leader constraint that depends on the answer.
No example with numbers, no computation, no noise. No strict ε-problem: the strict set is only a tool in the proof of
Proposition 7.

**Do not cite as printed.** I enlarged each of these places.

| Location | Printed | Correction, with the reason |
|---|---|---|
| Proposition 1, p. 265 | M(x) ≠ ∅ for γ ≥ 0 | γ > 0, or a maximum that is attained. Y = (0, 1], Π = −y, φ = 0, γ = 0 gives M(x) = ∅ |
| (3.5), p. 269 | semicontinuous, with no side named | upper semicontinuous, as p. 278 prints it |
| (3.2e), p. 271 | y_n converging to x | to y |
| Propositions 6, 8, 13, 14 | Y compact is not listed | the proofs use it. Proposition 8 fails on Y = [0, ∞) with Π = −y e^{−y}, φ = y/(1 + y): v_0 = 0, t → 1 |
| Remark, p. 272 | a unique solution x̄ of S gives Limsup = {x̄} | also needs (X) and a solution of S(ε_n) for infinitely many n |
| (4.1), p. 273 | y ↦ f_2(x, y) usc | x ↦ f_2(x, y) usc ∀y; the printed form does not give (3.2) |
| Proposition 11, p. 274 | the limit is w_1 (here w_0) | the limit is the envelope w̄_0, as in the proof |
| Proposition 12, pp. 274–275 | no lower semicontinuity of φ | the proof uses (3.7). Without it: X = [0, 1], Y one point, Π = 0, φ = 1 at x = 0 and 0 elsewhere, x_n = 1/n |
| (4.7), p. 275 | M(x, β, 0) is one point ∀β ≥ 0 | ∀β > 0. With β = 0 the best response is unique and the rules coincide |
| Proof of Proposition 13, p. 275 | the bound φ(x*, y*) ≤ v_0 comes from Proposition 12 | its ratio fails (ε_n = 2β_n c). Direct: φ(x_n, y_n) = m(x_n) ≤ t + α_n → v_0 |
| (5.4), p. 277 | y_n ∈ Y | y_n → y. Else (5.7) and Proposition 22 fail: X one point, Y = {a, b}, Π = 0, Π_n = (0, −1), φ_n = φ = (0, 1) give v_0 = 1, t_n = 0 |
| (5.13), p. 279 | lim_k lim_n t_1(β_n, γ_k) | lim_k lim_n t_{1,n}(β_k, γ_n). The printed limit is 0 for Π = 0, φ = y on [0, 1], where v_0 = 1 |
| (6.7), p. 281 | x ↦ g_i(x, y) strictly quasiconvex | useless: no proof uses it, and (6.8) gives what Lemma 1 needs |

**My checks** (random tests or grids of items 2, 3 and 5–8, no violation; scripts in the scratch folder, not kept).
1. *What (3.6) does.* The proof of Proposition 7 uses it only for BR_ε(x) ⊆ cl B̃R_ε(x) (Eq. (3.9), p. 271). On a metric
   space this inclusion fails ⟺ Π(x, ·) has a local maximiser y with Π(x, y) = max Π(x, ·) − ε. So Proposition 7 holds
   without convexity if no local maximum of the profit is exactly ε below the best profit, for every x.
2. *(2.2) is not needed in Proposition 10*, nor in Proposition 8 under (3.4) and (3.5). For y ∈ M(x), (2.5) with ε = 0
   gives sup Π(x, ·) − Π(x, y) ≤ γ + β[max φ(x, ·) − w_0(x)]. This number replaces γ + 2βc. It is finite by (Y) and
   (3.5).
3. *One optimistic answer bounds the worst value at a fixed ε.* Let γ = 0, y ∈ M(x) and ℓ = sup Π(x, ·) − Π(x, y). Then
   ∀ε ≥ ℓ : φ(x, y) ≤ w_ε(x) ≤ φ(x, y) + (ε − ℓ)/β. The right part is (2.5); the left part holds because y ∈ BR_ε(x). At
   ε = ℓ both are equal (record L2, W2, statement 3). Not every ε is some ℓ: three answers with Π = 0, −1, −2 and
   φ = 0, 0.1, 1 have w_1(x) = 0.1, but no β selects the second one, and the best upper bound is 0.5.
4. *Proposition 5 at every ε_0 ≥ 0.* The sets BR_ε(x) are compact and decrease to BR_{ε_0}(x) for ε ↓ ε_0. So
   w_ε(x) → w_{ε_0}(x) ∀x, and v_ε → v_{ε_0}, because inf over x and inf over ε commute. From below it can fail: two
   answers with Π = 0, −1 and φ = 0, 1 give w_ε = 0 for ε < 1 and w_1 = 1.
5. *No rate can follow from these hypotheses.* Y = [0, 1], Π = −exp(−1/y), φ = y satisfy all of them, and
   w_ε − w_0 = 1/ln(1/ε) for small ε. This is larger than every power ε^a. A rate needs a growth condition on Π (record
   L2, *My checks*, item 5).
6. *Several objectives, one policy at a time.* For b ∈ ℝ^k let φ_b = min_j (F_j − b_j), and w^b_ε its worst value. Then

       O_ε(x′_M) ⊑ O_ε(x_M) ⟺ ∀b ∈ ℝ^k : w^b_ε(x′_M) ≤ w^b_ε(x_M).

   (⟹) φ_b is increasing in F. (⟸) Let a ∈ O_ε(x′_M) and b = a. Then 0 ≤ w^a_ε(x′_M) ≤ w^a_ε(x_M), so some outcome of
   BR_ε(x_M) is ≥ a. So Proposition 10, applied to each φ_b, gives the exact rule (ε = 0) for k objectives. It needs one
   sequence of followers Π + β_n min_j (F_j − b_j) for each b, not one in all. Adding one number to every b_j changes no
   follower, so b has k − 1 free parameters: a curve of followers for k = 2.
   - A linear weight, Π + βλ·F with λ ≥ 0, is not enough. If the outcomes of BR_0 are (0, 2), (2, 0) and (0.9, 0.9),
     the third one is in O_0, but no λ finds it. A policy with the one outcome (0.95, 0.95) would then seem to beat this
     one, and by ⊑ it does not.
7. *The front does not tend to the exact front.* Two policies, X_O = [0, 1], Π = −y, F(1, y) = (0, y), F(2, y) = (1, 0),
   δ = (½, ½), no G. Policy 1 beats policy 2 at ε = 0, and at no ε > 0, because (0, ε) ≤ (1, 0) fails. So
   P_{0,δ} = {1} and P_{ε,δ} = {1, 2} ∀ε > 0, although O_ε(x_M) → O_0(x_M) for both.
   - For finitely many policies the other side holds: P_{0,δ} ∩ Q_ε ⊆ P_{ε,δ} for every small ε. If one policy beats
     another one for ε_n ↓ 0, both conditions of ⊏_δ pass to the limit by compactness, and Q_{ε_n} ⊆ Q_0.
8. *A model of the profit.* If |Π̂ − Π| ≤ η, a maximiser of Π̂(x, ·) + βφ(x, ·) lies in M(x) for γ = 2η. So (2.7) covers
   the error, and (R) reads: the weight must be large against the error of the profit, 2η/β → 0.

**Use for the study.**
- *What W1 gives.*
  - S(ε) is the study's rule for k = 1 and no G, with the same non-strict set. So the claim "known since 1989" (record
    C2) can go back to 1973, on the word of W1 (p. 264).
  - ε → 0, k = 1, no G: Proposition 5 is the published form of the derivations in the records L2 (*My checks*, item 9)
    and L3 (W3, *The limit ε → 0*). It needs no continuity in x_M and no compactness of X_M.
  - Existence at a fixed ε, non-strict set: Proposition 7. The study cannot use it: X_O is not convex (N is an integer),
    and joint continuity and (3.6) are not known.
  - Molodtsov's method reaches the EXACT rule, ε = 0. For the study's fixed ε it gives only bounds, (2.5) and (2.7).
- *My reading.*
  - Proposition 5 holds for sets X_O(x_M) that change with x_M, because its proof works at one x. So (A) is enough for
    k = 1 without G.
  - Do not replace the pessimistic rule by optimistic problems. The method does not save simulations: Π and F still come
    from the simulator. With the profit itself, it loses the control of ε, because the loss ℓ depends on β and on x_M.
    With the capped profit of W2, *My checks*, item 1, it keeps ε, but it needs the best profit first. For k > 1 it
    needs a follower for each b (item 6).
  - It has one use: item 3 checks a computed worst value. On the model, one maximiser of Π̂ + βF_j with a loss ℓ ≤ ε
    gives a lower and an upper bound of the largest F_j over the model's ε-set, without a search over the set.
  - Item 1 says when a small move of the policy can make its worst outcomes jump: when a second peak of the profit, for
    example another fleet size, comes exactly ε below the best one.
  - A front belongs to its ε (item 7). Do not present P_{ε,δ} with a small ε as an approximation of the exact front.
- *The claim to test* (`search_method_options.md`, *Is the problem already solved?*) stands. W1 shares three points with
  the study: a follower within ε of its best value, the non-strict set, the worst case over it. It has one objective, no
  leader constraint on the answer, no noise, no search and no comparison of sets.

### W2. Lignola, Morgan 2017: what the limits of the best policies mean (viscosity solutions)

**Bibliographic data.** Lignola, M. B., Morgan, J. *Inner Regularizations and Viscosity Solutions for Pessimistic
Bilevel Optimization Problems*. Journal of Optimization Theory and Applications 173, 183–202, 2017,
doi:10.1007/s10957-017-1085-4. File read: `lignola_morgan2017_viscosity_solutions_pessimistic_bilevel.pdf`, the
published version, 20 pages. The PDF is kept outside git. One web search of 30 Dec 2026 found no correction of it.

**Evidence basis.** Read in full, all 20 pages, proofs and the 37 references included, 30 Dec 2026. All pages were read
as images, because the text layer loses the symbols; four places were enlarged. A number in square brackets is a
reference of the paper. I did not read these references, except [8], which is W1.

**Setting** (§2.1, p. 185).

| W2 | In this record |
|---|---|
| t ∈ T, a subset of a Hausdorff topological space | x ∈ X |
| y ∈ Y, a non-empty subset of a Banach space | y ∈ Y |
| F(t, y) ∈ ℝ, minimised by the follower over K(t) ⊆ Y, K(t) ≠ ∅ | −Π(x, y), over X_O(x) |
| L(t, y) ∈ ℝ, minimised by the leader | φ(x, y) |
| M(t); M^ε(t) with ≤; M̃^ε(t) with < (p. 186) | BR_0(x); BR_ε(x); B̃R_ε(x) |
| ω; ω_ε and ω̃_ε (p. 193); ψ_ε and ψ̃_ε (p. 199); ψ (p. 200) | v_0; v_ε and ṽ_ε; w_ε and w̃_ε; w_0 |

- One leader objective. The only leader constraint is x ∈ X. The follower's set X_O(x) may change with x.
- Standing hypothesis: BR_0(x) ≠ ∅ ∀x ∈ X (p. 185).
- W2 uses strong and weak convergence in the Banach space. In a Euclidean space, the case of the study, they agree.

**Hypotheses and definitions.** Semicontinuity is along sequences. For lower semicontinuous, closed and subcontinuous
maps, and for coercive functions, W2 refers to [20]. I write these notions as its proofs use them.
- (K1) X_O(·) is lower semicontinuous: ∀x_n → x ∀y ∈ X_O(x) ∃y_n ∈ X_O(x_n) (n large) : y_n → y strongly.
- (K2) X_O(·) is closed: x_n → x, y_n ∈ X_O(x_n), y_n → y weakly ⟹ y ∈ X_O(x).
- (K3) X_O(·) is subcontinuous: x_n → x, y_n ∈ X_O(x_n) ⟹ a subsequence of (y_n) converges weakly.
- (Π) On X × Y, Π is usc for weak convergence in Y, and lsc for strong convergence in Y.
- (C) ∀x: X_O(x) is convex, and −Π(x, ·) is strictly quasiconvex on it, in the sense of [28], which W2 does not print.
- (φ1) −φ is coercive: φ(x_n, y_n) bounded below ⟹ a subsequence of (y_n) converges weakly in Y.
- (φ2) ∀x ∃x_n → x ∀y ∀y_n → y weakly : lim sup φ(x_n, y_n) ≤ φ(x, y). This is (3.3) of W1.
- (φ3) φ is lsc on X × Y for weak convergence in Y. (X), compactness of X, is as in W1.
- If Y is a compact subset of a Euclidean space, (K3) and (φ1) always hold.
- *Inner regularization* (Definition 2.1, p. 185): a family {T^ε : ε > 0} of maps from X to the subsets of Y with
  - (R1) BR_0(x) ⊆ T^ε(x) ⊆ T^η(x) ∀x ∀ε < η. So, despite the name, the sets contain BR_0(x);
  - (R2) x_n → x, ε_n ↓ 0, y_n ∈ T^{ε_n}(x_n) ⟹ every weak limit point of (y_n) lies in BR_0(x);
  - (R3) every T^ε is lower semicontinuous, as in (K1).
- *Viscosity solution* (Definition 2.2, p. 186). Let i_ε(x) = sup φ(x, T^ε(x)). A point x̄ ∈ X is one if ∀ε_n ↓ 0 there
  are minimum points x_n of i_{ε_n} with i_{ε_n}(x_n) → v_0 and with a subsequence that tends to x̄.
- *Epiconvergence* of f_n to f (p. 199): ∀x : f(x) ≤ lim inf f_n(x_n) ∀x_n → x, and lim sup f_n(x_n) ≤ f(x) for some
  x_n → x.

**Statements.**

| Statement | Hypotheses, in full | Conclusion | ε; set |
|---|---|---|---|
| Proposition 2.1, p. 187 | for weak convergence: Π(x, ·) usc and X_O(x) compact, or Π(x, ·) usc, −Π(x, ·) coercive and X_O(x) closed | ∀ε ∃η : every y ∈ BR_η(x) has d(y, BR_0(x)) < ε | one x; non-strict |
| Proposition 2.2, pp. 187–188 | (K1), (K2), (Π) | {BR_ε} and {B̃R_ε} satisfy (R2) | ε → 0; both |
| **Proposition 2.4**, pp. 188–189 (from [3]) | (K1)–(K3), (Π) | B̃R_ε(·) is lower semicontinuous | every fixed ε > 0; strict |
| **Proposition 2.5**, p. 189 (from [3]) | (K1)–(K3), (Π), (C) | BR_ε(·) is lower semicontinuous | every fixed ε > 0; non-strict |
| Corollary 2.1, p. 190 | those of 2.4 for {B̃R_ε}; those of 2.5 for {BR_ε} | the family is an inner regularization | strict; non-strict |
| **Proposition 2.7**, pp. 192–193 | (R1), (R2), (φ1), (φ2) | inf_X i_ε → v_0 | ε → 0; any family |
| **Corollary 2.2**, p. 193 | (K1), (K2), (Π), (φ1), (φ2) | v_ε → v_0 and ṽ_ε → v_0 | ε → 0; both |
| **Proposition 4.1**, p. 198, first step of the proof | (X), (R3), (φ3) | i_ε is lsc and has a minimum point | **every fixed ε > 0**; any family |
| **Proposition 4.1**, p. 198 | (X), (R1)–(R3), (φ1)–(φ3) | a viscosity solution exists | ε → 0; any family |
| **Theorem 4.1 (1)**, p. 199 | (X), (K1)–(K3), (Π), (φ1)–(φ3) | a viscosity solution for {B̃R_ε} exists | ε → 0; strict |
| Theorem 4.1 (4), p. 199 | these; X_O(x) convex and −Π(x, ·) convex on it | a viscosity solution for {BR_ε} exists | ε → 0; non-strict |
| **Proposition 4.2**, p. 200 | (R1), (R2), and (R3), which the proof does not use; ∀x: −φ(x, ·) coercive for weak convergence, φ(x, ·) usc for strong convergence | i_{ε_n} epiconverges to w̄_0; so every viscosity solution minimises w̄_0 | ε → 0; any family |

- W2 stresses that {B̃R_ε} is the only one of its families that needs no more than (K1)–(K3) and (Π) (p. 197).
- Its other families are not near-best answers in the sense of the study: the points of X_O(x) near BR_0(x)
  (Propositions 2.3 and 2.6), and sets from the proximal method and from Ekeland's principle (§3, pp. 193–198).
- W2 calls viscosity solutions "a possible and satisfactory surrogate to the lack of exact solutions" (p. 200).
- Remark 4.1 (p. 200): the minimum points of w̄_0 are already in W1, Proposition 6. [17] calls them weak pessimistic
  solutions.

**Examples.** The first two have X = X_O(x) = [0, 1].

| Example | Data | What it shows |
|---|---|---|
| **2.3 with 4.1**, pp. 190–191, 199 | Π = (1 − y)(x − y), φ = x + y, 0 < ε < ¼ | y = 1 is in BR_ε(x) ⟺ x ≤ ε, and in B̃R_ε(x) ⟺ x < ε. The strict problem has one solution, x = ε, with value 2ε. **The non-strict problem has the same infimum 2ε and no solution, for every such ε.** For ε = 0 the infimum 0 is not attained. The viscosity solution for {B̃R_ε} is x̄ = 0; for {BR_ε} there is none |
| 3.2, p. 198 | Π = −x(x − ½)y, φ = x + y | no exact solution. The viscosity solution is x̄ = ½. The optimistic solution is another policy, x = 0 |
| 2.4, p. 191 | X_O(x) = {y : x ≤ ‖y‖ ≤ 1}, Π = −x‖y‖, φ = x + ‖y‖, X = [0, 1] | in finite dimension {BR_ε} is an inner regularization although X_O(x) is not convex. So (C) is sufficient, not necessary. No exact solution; x̄ = 0 |

**What it does not cover.** No rate, no error bound, no number and no advice for ε. No leader with several objectives.
No leader constraint that depends on the answer. No sequence of optimistic problems: the optimistic problem appears only
in Remark 3.3 and Example 3.2 (p. 198). No noise and no computation. No theorem states the existence at a fixed ε: it is
a step of the proof of Proposition 4.1.

**Do not cite as printed.**

| Location | Printed | Correction, with the reason |
|---|---|---|
| Definition 2.2, p. 186, with Proposition 4.1 and Theorem 4.1, pp. 198–199 | x̄ must serve every sequence ε_n ↓ 0 | the proof gives an x̄ for one sequence, and existence fails as printed. X = X_O(x) = [0, 1], φ = y, b(e) = e(1 + ½ sin ln e), b(0) = 0, which increases on [0, 1], and Π = −(1 − x)y − x b⁻¹(y): the strict problem has the one solution x = 0 if sin ln ε > 0, and x = 1 if sin ln ε < 0. The definition must ask for one sequence ε_n ↓ 0 only; then the proof is complete |
| Proposition 3.3, p. 196; so also, for the non-strict proximal sets, Corollary 3.1 (2), p. 198, and Theorem 4.1 (4), p. 199 | the proximal map P^ε is lower semicontinuous | false for −Π = xy on [0, 1]², the function of Remark 3.2: P^ε(x) = [0, 1] for x ≤ 2√ε, and it lies in [0, √ε) for x > 2√ε. The proof keeps y in a bound that changes with y_n. With φ = x + max{0, 2y − 1} the infimum 2√ε is not attained, ∀ε < ¼ |
| Proposition 2.1, p. 187; Proposition 4.2 (ii), p. 200 | valid in every Banach space | right in finite dimension. False in ℓ² with X one point, X_O the unit ball, −Π = Σ y_i²/i, φ = ‖y‖: BR_η contains the unit vector e_n ∀n ≥ 1/η, at distance 1 from the only best answer 0. So i_ε = 1 ∀ε, and w_0 = 0. In (ii), φ(x, ·) must be usc for weak convergence |
| Example 2.4, p. 191 | Y is the unit sphere, in any Banach space | Y is the closed unit ball. (R2) fails in an infinite-dimensional Hilbert space, because {‖y‖ = x} is not weakly closed |
| Proposition 2.6 (i), p. 189 | X_O(x) is convex | useless. The proof works with α_n = 0: d(y_n, BR_0(x_n)) < β + (θ − β) < ε for n large |
| Proposition 3.2 (i), p. 195, in Corollary 3.1 (1) and Theorem 4.1 (3) | a bound ε on difference quotients of Π(x_n, ·) | there it must hold ∀ε > 0. Then Π(x, ·) has derivative 0 along X_O(x), and it is constant if X_O(x) is convex. So these two results are almost empty |
| After Example 2.3, p. 191; Example 4.1, p. 199 | y² + (t + 1)y + ε = 0; ω̃_ε = ψ_ε(ε) | y² − (t + 1)y + ε = 0; ω̃_ε = ψ̃_ε(ε), since ψ_ε(ε) = 1 + ε |

**My checks** (grids or random tests of the examples, of the counterexamples above and of items 1, 2, 4 and 5, no
violation; script in the scratch folder, not kept). Items 1–4 are for one objective and no G.
1. **The study's rule at a fixed ε is an exact pessimistic problem for a capped profit.** Let

       Π^ε(x, y) = min{Π(x, y), sup Π(x, ·) − ε}.

   Its best answers are BR_ε(x). Its η-best answers are BR_{ε+η}(x) (non-strict) and B̃R_{ε+η}(x) (strict), ∀η > 0.
   - The function x ↦ sup Π(x, ·) is usc under (3.1) and (Y), lsc under (3.2), and continuous under (K1)–(K3) and (Π)
     (W2, pp. 188–189). So (2.1), (3.1), (3.2), (3.2e), (3.4) and (3.6) of W1, and (Π) and (C) of W2, pass from Π to
     Π^ε.
   - So a theorem of W1 or W2 on ε → 0 with these hypotheses is also a theorem on η ↓ 0 at the study's fixed ε. For
     example, Corollary 2.2 gives v_{ε+η} → v_ε and ṽ_{ε+η} → v_ε.
   - W1, Eq. (2.7), for Π^ε and γ = 0: every maximiser y of Π^ε(x, ·) + βφ(x, ·) has w_ε(x) ≤ φ(x, y) ≤ w_{ε+2βc}(x). So
     Molodtsov's method also works at a fixed ε > 0. It needs sup Π(x, ·) first.
2. **Strict or non-strict: the same value at all but countably many ε.** ∀η ∈ (0, ε) : v_η ≤ ṽ_ε ≤ v_ε, because
   BR_η(x) ⊆ B̃R_ε(x) ⊆ BR_ε(x). The function ε ↦ v_ε is monotone, so it has at most countably many jumps, and ṽ_ε = v_ε
   at every other ε. No topology is used. Record L3 has this for one policy.
   - The choice of the set decides whether a best policy exists, and almost never the value. In Example 4.1 both values
     are 2ε, for every ε ∈ (0, ¼).
   - The non-strict rule fails there for the reason of W1, *My checks*, item 1. At x = ε, y = 1 is a local maximum of
     the profit, exactly ε below the best profit. Every ε ∈ (0, ¼) has such an x, so a small change of ε does not help.
3. *A near-best policy with a guarantee.* Let x_η solve the strict problem for ε + η, which has a solution under (X),
   (K1)–(K3), (Π) and (φ3). Then v_ε ≤ w_ε(x_η) ≤ ṽ_{ε+η} ≤ v_{ε+η}, and v_{ε+η} → v_ε for η ↓ 0 (item 1). So x_η is
   near-best for the study's rule, also when no policy is best.
4. **The limit policy can be the worst one.** In Example 3.2, w_0(½) = 3/2 is the maximum of w_0. In Example 4.1,
   w_0(0) = 1 is the maximum of w_0. A good exact solution does not prevent it. Add to Example 4.1 the policy x = 2 with
   Π(2, y) = −y/3, φ(2, y) = y. It is an exact solution, w_0(2) = 0. The strict problem has the value 3ε at x = 2 and
   2ε at x = ε, so the viscosity solution is still x̄ = 0, with w_0(0) = 1.
5. *Leader constraints on the answer.* Here v_ε is the infimum of w_ε over the policies with G(x, ·) ≤ 0 on BR_ε(x).
   - Existence at a fixed ε extends: if G is lsc, (R3) makes {x : G(x, ·) ≤ 0 on T^ε(x)} closed, and a best policy
     exists if this set is not empty (records L2, item 10, and L3).
   - The limit of the values does not extend, neither at ε = 0 (record L3, W3) nor at a fixed ε. Take ε_0 ∈ [0, 1), two
     policies, X_O = [0, 1], Π = −y, φ(1, y) = 0, φ(2, y) = 1, G(1, y) = y − ε_0 and G(2, y) = −1. Then v_{ε_0} = 0,
     and v_{ε_0+η} = 1 ∀η > 0.
   - With G(x, ·) usc ∀x, the limit holds if v_ε is also the infimum over the policies with max G(x, BR_ε(x)) < 0
     (record L2, item 9, with item 1). `scoping.tex` does not assume that G is continuous.
6. *Several objectives.* The existence at a fixed ε extends for the strict set (records L2, item 10, and L3). The last
   part of Proposition 4.2 does not: a limit of unbeaten policies can be beaten (policy 2 in W1, *My checks*, item 7).
7. *A rate needs a growth condition.* If BR_η(x) lies in the θ(η)-neighbourhood of BR_0(x) ∀x, and φ(x, ·) is
   Λ-Lipschitz ∀x, then 0 ≤ w_η − w_0 ≤ Λθ(η), so 0 ≤ v_η − v_0 ≤ Λθ(η). W2 has the first condition, locally in x
   (Proposition 2.6 (ii), p. 189), but it states no rate.

**Use for the study.**
- *What W2 gives.*
  - A published example in which the study's rule has no best policy: Example 4.1, with k = 1, no G and continuous data
    on [0, 1]², for every ε ∈ (0, ¼). `scoping.tex`, *Target*, says that P_ε can be empty. The example of record C2 (*My
    checks*, item 2) has one ε.
  - Existence at a fixed ε: strict set, no convexity; non-strict set, (C). This confirms records L2 and L3.
  - ε → 0: the values converge for both sets. For the study, W1, Proposition 5, is the better reference: it needs less.
  - Limits of best policies minimise w̄_0, not w_0.
- *My reading.*
  - Do not recommend a limit policy: under the exact rule it can be the worst of all (item 4). Recommend the policies
    that are computed with the ε in use.
  - Keep BR_ε non-strict, and keep δ > 0. For one objective, the strict set changes the value at most at countably many
    ε (item 2). Its existence results need joint continuity, which nobody can check for a simulator. With δ > 0,
    P_{ε,δ} ≠ ∅ under (A), if Q_ε ≠ ∅ and every F_j is bounded below (`scoping.tex`, *Target*). So the study does not
    need viscosity solutions.
  - A best policy can lie at a jump of the worst outcome. In Example 4.1 with ε = 0.1, the strict problem chooses
    x = 0.1 with value 0.2, and every x < 0.1 has a value of at least 1. So look at the worst outcomes of each final
    policy also for a larger ε, as record L3 (*Answer*, consequence 3) asks, and at a slightly different policy.
- *The claim to test* stands. W2 shares with the study the near-best answers of the follower and the worst case over
  them, but as a means for ε → 0. It has one objective, no leader constraint on the answer, no noise and no search. It
  compares numbers, not sets.

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: S(ε) and the works that it credits (p. 264; reference [15] is Fedorov and Molodtsov 1973,
  p. 286); Eqs. (2.3) and (2.5) (p. 266); Eqs. (2.7) and (2.8), and the ratio of Molodtsov 1976 (p. 267); Proposition 5
  with its hypotheses and its proof (pp. 269–270); Propositions 6 and 7 (pp. 270–271); Proposition 8 (p. 272). Correct
  as recorded.
- W2, checked in the PDF: Definitions 2.1 and 2.2, with "for every" sequence (pp. 185–186); Example 2.3 (pp. 190–191);
  Corollary 2.2 (p. 193); Proposition 4.1 with its proof and Example 3.2 (p. 198); Theorem 4.1 and Example 4.1 (p. 199);
  Proposition 4.2 (p. 200). Correct as recorded.
- Repeated with a separate script:
  - Example 4.1 for ε = 0.02, 0.1, 0.2 and 0.24: the non-strict problem has the infimum 2ε and jumps to 1 + ε at x = ε;
    the strict one attains 2ε there.
  - The counterexample to "for every" sequence: the best policy is x = 0 for three ε with sin ln ε = 1, and x = 1 for
    three ε with sin ln ε = −1.
  - Examples 3.2 and 4.1: the limit policy has the largest exact worst value of all policies.
  - W1, Eqs. (2.5) and (2.7), and *My checks*, item 3, on 20,000 random finite games; item 6 on 20,000 random pairs of
    outcome sets with 3 objectives: no violation. Item 7 at ε = 0, 10⁻⁶, 10⁻³ and 0.1: as recorded.
- W2, *My checks*, items 1 and 2, followed by hand: correct.

## Answer for the main agent

"Item n" is *My checks*, item n, of the work named: my derivation, not a source.

| Question | W1 (1996) | W2 (2017) |
|---|---|---|
| Set of near-best answers | non-strict, as in the study | both; the strict one is its main tool |
| Existence at a fixed ε > 0 | non-strict set: Proposition 7, p. 271, with compact X and Y, joint semicontinuity and convexity | with compact X and joint continuity: strict set without convexity, non-strict set with it (Propositions 2.4, 2.5, 4.1). Example 4.1, p. 199: without convexity, the non-strict set has no best policy, ∀ε ∈ (0, ¼) |
| Values for ε → 0 | Proposition 5, p. 269: for k = 1 and no G, (A) is enough | Corollary 2.2, p. 193: both sets, more hypotheses |
| Best policies for ε → 0 | they minimise the lower envelope of the worst value (Proposition 6, p. 270) | the same (Proposition 4.2, p. 200), with the name viscosity solutions |
| Rate; size of ε | nothing | nothing |
| Optimistic problems | Molodtsov's method: bounds (2.7), p. 267; limit, Proposition 8, p. 272 | nothing |
| Several objectives; G on the answer; noise | nothing | nothing |

1. **No change of `scoping.tex`.** Keep the non-strict BR_ε, a fixed ε and δ > 0. The statement that P_ε can be empty
   has a published example: W2, Example 4.1, p. 199.
2. **At its fixed ε, the study's rule is an exact pessimistic problem** for the profit capped at max Π − ε (W2, item 1).
   So the limit theorems of both works also hold at the study's ε, for tolerances ε + η with η ↓ 0, k = 1 and no G.
3. **Strict or non-strict** decides whether a best policy exists. It changes the value at most at countably many ε (W2,
   item 2, for k = 1).
4. **The limit ε → 0 does not help to choose ε.** A rate needs a growth condition on the profit (W1, item 5; W2,
   item 7). For k ≥ 2 the front need not tend to the exact front (W1, item 7). With G, even the value for k = 1 need not
   tend to the exact value (W2, item 5). So report each front with its ε.
5. **Do not recommend a limit of best policies.** In W2's Examples 3.2 and 4.1 it is the worst policy of all under the
   exact rule (W2, item 4).
6. **Molodtsov's method** gives the exact pessimistic value by optimistic problems, for one objective, if
   tolerance/weight → 0 (W1, Proposition 8). It saves no simulation. For k objectives it needs a follower for each
   b ∈ ℝ^k, and a linear weight of the objectives is not enough (W1, item 6). Use it at most to check a computed worst
   value (W1, item 3).
7. **The claim to test stands.** Both works have one objective, no noise and no search, and they compare numbers, not
   sets. They share with the study the ε-best answers and the worst case over them. For k = 1 the rule is older than
   1989, the year that record C2 gives: W1 names a work of 1973 (p. 264), which is also a lead of record L3.
8. *Do not cite as printed*: W2, Definition 2.2 with Proposition 4.1 (the definition must ask for one sequence ε_n ↓ 0,
   not for every one), and W2, Proposition 3.3.

## Second-hand citations in older records

Checked in the pages of W1 and W2 on 30 Dec 2026. The older records were corrected after this check, on the same day.

| Record and place | What it says | Verdict | In the original |
|---|---|---|---|
| L2, W1, statement 6 | the idea of an ε-approximation is older: Molodtsov 1976; Loridan, Morgan 1989 | right, incomplete | W1 names Fedorov, Molodtsov 1973 for S(ε) (p. 264) |
| L2, W2, *Setting* | the perturbed follower goes back to Molodtsov 1976 | right | W1, p. 265. Its Eqs. (2.4), (2.5) and (2.7), pp. 266–267, already contain the bounds of L2's W2, statements 1 and 2, with 2βc for δ(M − m) |
| L2, W3, statement 3, and *My checks*, item 7 | the ratio must be ε/θ → 0, not θ/ε → 0; W1 has weaker hypotheses | right, both | W1, Proposition 8, p. 272: γ_n/β_n → 0, with γ the tolerance and β the weight; the remark on p. 267 |
| L2, *My checks*, item 9; L3, W3, *The limit ε → 0* | for k = 1 and no G, the values converge under (A) alone; marked as own derivations | right, and published | W1, Proposition 5, pp. 269–270: cite it |
| L3, W3, *Regularised payoffs* | W1 extends Molodtsov's approximation of the pessimistic problem by optimistic ones | right | W1, pp. 264–267 and 272 |
| L3, W3, *Who did what* | the ε-solutions: papers of 1989, 1990 and 1992, and a first attempt in 1973 | right as far as W1 and W2 show | W1, p. 264, names the four works; its Proposition 7 comes from the paper of 1992. Their hypotheses are not in W1 |
| C2, S2, *Definitions* | the problem of Loridan, Morgan 1996 is the case δ = 0 | right, incomplete | W1 also has the problem with ε > 0, S(ε) (p. 264) |
| C2, S3, Definitions 2.3–2.6 | Stackelberg solutions and ε-Stackelberg solutions, from Loridan and Morgan | the first is right; the second is not in W1 | W1, p. 263. W1 has approximate solutions only for Q^{β,γ} (Eq. (4.6), p. 274). The second comes from another paper |
| C2, S3, *Existence*, on W1 | existence mostly for the independent case | right | W1, Propositions 7 and 9, pp. 271–273 |
| C2, S3, Eq. (10), *For us* and *Answer* | the regularised problem of Loridan and Morgan is the study's rule for k = 1, no G and X_O(x_M) = X_O | right; the set is the non-strict one | W1, p. 264, and the proof on p. 268 |
| C2, S3, *For us* | this rule is known since 1989 | too late | W1 names a work of 1973 for S(ε) (p. 264) |
| L3, W3, Example 3.1 | from W2, Example 2.3 | right | W2, pp. 190–191 |
| L3, W3, Proposition 3.2 | from W2, Corollary 2.2 | right, a special case | W2, p. 193: Banach space, weaker conditions on φ |
| L3, W3, Definition 3.2, Proposition 3.4 | from W2, Definition 2.1 and Corollary 2.1 | right | W2, pp. 185 and 190 |
| L3, W3, Definition 3.3, Theorem 3.1 | viscosity solutions and their existence, from W2, Definition 2.2 and Proposition 4.1 | right as a report, but the original is wrong | W2, pp. 186 and 198. The existence is false when x̄ must serve every ε_n ↓ 0 (W2, *Do not cite as printed*), also with X, Y compact and φ, Π continuous, as in Theorem 3.1. L3 lists it in *Statements that the study may cite*: add the correction there |
| L3, *Answer*, (a) | viscosity solutions need not solve the exact problem | right | W2, Examples 2.4, 3.2 and 4.1 |
| C2, S3, *Existence*, on W2; C2, *Leads not read* | W2 proposes viscosity solutions when there is no solution | right | W2, pp. 183 and 200 |
| L2, *Leads not read*; `search_method_options.md`, *Leads not read* | W1: a limit of optimistic problems. W2: what the limits of the ε-solutions mean | right, both | this record |

## Leads not read

| Lead | Where seen | Why it matters |
|---|---|---|
| Loridan, Morgan 1992, *On strict ε-solutions for a two-level optimization problem*, Operations Research Proceedings (Vienna 1990), Springer, 165–172 | W1, [28]; W2, [25] | its Propositions 2.2 and 2.4 are the sources of W1, Propositions 7 and 4. The original of the strict set; first lead of record L3 |
| Loridan, Morgan 1989, *New results on approximate solutions in two-level optimization*, Optimization 20, 819–836 | W1, [26]; W2, [2] | an early paper with S(ε); W1 uses its Propositions 5.1 to 5.4 |
| Fedorov, Molodtsov 1973, *Approximation of two-person games with information exchange*, USSR Comput. Maths. Math. Phys. 13, 123–142 | W1, [15]; W2, [5], with the authors in the other order, as in record L3 | the oldest work that W1 names for S(ε) |
| Molodtsov 1976, *The solution of a class of non antagonistic games*, USSR Comput. Maths. Math. Phys. 16, 1451–1456 as W1 prints it; record L2 has the pages 67–72 | W1, [33] | the original of the method |
| Lignola, Morgan 1995, *Topological existence and stability for Stackelberg problems*, J. Optim. Theory Appl. 84, 145–169 | W1, [23]; W2, [3] | the original of W2, Propositions 2.4 and 2.5, at a fixed ε |
| Lignola, Morgan 2019, *Further on inner regularizations in bilevel optimization*, J. Optim. Theory Appl. 180, doi:10.1007/s10957-018-1438-7 | web search of 30 Dec 2026, title only; record L3, W3, [56] | whether the authors changed the definition of a viscosity solution |
