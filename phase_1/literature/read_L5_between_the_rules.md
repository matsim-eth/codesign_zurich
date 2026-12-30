# Reading record L5: a relative tolerance of the follower, and partial cooperation between the two rules

Status: done (30 Dec 2026). W1 read in full, all 23 pages. W2 read in full, all 8 pages.

Works, in the order of reading:

| Work | Evidence basis |
|---|---|
| W1. Zare, Özaltın, Prokopyev 2018 (J. Global Optim. 71, 91–113) | read in full, all 23 pages |
| W2. Cao, Leung 2002 (Eur. J. Oper. Res. 140(1), 134–141) | read in full, all 8 pages |

**Notation.** The symbols of the study (X_M, X_O, Π, F, G, BR_ε, O_ε, Q_ε, ⊑) are those of `phase_1/scoping.tex`,
section *Target*, and (A) is its assumption. In a bilevel problem, the leader (here the municipality) chooses x first,
and the follower (here the operator) answers with a best response y. *Optimistic rule*: among the best responses, the
one best for the leader counts. *Pessimistic rule*: the worst one counts. A fact with a page is in the paper. The words
"my reading", "my derivation" and "My checks" mark what is mine.

## Entries

### W1. Zare, Özaltın, Prokopyev 2018: the α-pessimistic bilevel problem

**Bibliographic data.** Zare, M. H., Özaltın, O. Y., Prokopyev, O. A. (2018). *On a class of bilevel linear
mixed-integer programs in adversarial settings*. J. Global Optim. 71, 91–113, doi:10.1007/s10898-017-0549-2 (online
21 August 2017). File read: `zare2018_bilevel_mixed_integer_adversarial_settings.pdf`, the journal version, 23 pages,
printed pp. 91–113. The PDF is kept outside git. The work is not Zare, Prokopyev, Sauré 2020 (record B, work 6).

**Evidence basis.** Read in full, all 23 pages, references included (30 Dec 2026). Every page was read as an image,
because the text layer loses the Greek letters.

**Setting** (§1, pp. 92–93). One leader and one follower, each with one linear objective, both MAXIMISED:

    max_{x ∈ X} cᵀx + d₁ᵀy   subject to   y ∈ argmax{d₂ᵀy : Ax + By ≤ h, y ∈ ℝ^{n₂}_+}.

- A1 (p. 92): X ≠ ∅ and X = X̂ ∩ (ℤ^{n₁−k}_+ × ℝ^k_+), with X̂ a polytope. A2 (p. 92): ∀x ∈ X, the follower's feasible
  set E(x) = {y ≥ 0 : By ≤ h − Ax} is non-empty and bounded. (The name E(x) is mine.)
- x enters only the right-hand side of the follower's constraints. The follower has no integer variable (p. 93). The
  leader has no constraint that depends on y.
- H(x), Eq. (2), is the set of exact best responses. Pessimistic problem (1): max_x {cᵀx + min_{y∈H(x)} d₁ᵀy}.
  Optimistic problem (3): the same with the best y ∈ H(x) (p. 93).
- In the study's terms: x = x_M, y = x_O, d₂ᵀy = Π, E(x) = X_O(x_M), cᵀx + d₁ᵀy = −F, with k = 1 and no G.

**The α-pessimistic set** (§3, pp. 97–98; Eq. (6) checked on an enlarged image).

    H_α(x) = {y′ ∈ ℝ^{n₂}_+ : d₂ᵀy′ ≥ αd₂ᵀy + (1 − α)L, y ∈ H(x), Ax + By′ ≤ h},   α ∈ [0, 1]       (6), p. 97
    max_{x ∈ X} {cᵀx + min_{y ∈ H_α(x)} d₁ᵀy}                                                        (7), p. 98

- L is one constant: a lower bound of the follower's objective for every decision of the leader (p. 98).
- α = 1 gives the exact pessimistic problem. α = 0 gives the max–min problem (8): the follower ignores his own
  objective (p. 98). If α₁ ≥ α₂, then H_{α₁}(x) ⊆ H_{α₂}(x) (p. 98).
- L = 0 fits a non-negative objective. The follower then uses an α-approximation algorithm, which reaches at least the
  share α of the best value (p. 98). Both examples of the paper take L = 0 (p. 101; p. 110).

**What the tolerance is relative to** (my rewriting). Let v(x) = max_{y∈E(x)} d₂ᵀy. Then

    H_α(x) = {y ∈ E(x) : d₂ᵀy ≥ v(x) − ε_α(x)},   ε_α(x) = (1 − α)(v(x) − L).

- So the tolerance is the share 1 − α of the distance from the best value at x to ONE bound L, the same for all x.
- With L = 0 it is a share of the best value. It is a share of the range of the objective at x only if L is the worst
  value at x. The paper does not speak of a range.
- It grows with v(x): the follower may give up more where his best value is higher.

**Shift and scale** (my derivation). Let a > 0, b ∈ ℝ. Let a·d₂ᵀy + b replace d₂ᵀy, and L̃ replace L. Then

    a·d₂ᵀy + b ≥ α(av(x) + b) + (1 − α)L̃   ⟺   d₂ᵀy ≥ αv(x) + (1 − α)(L̃ − b)/a.

So the new set is the old one with (L̃ − b)/a in place of L. It is the same set if L̃ = aL + b. If L̃ = L and a = 1, the
tolerance becomes (1 − α)(v(x) + b − L). If L̃ = L = 0 and b = 0, nothing changes. For the study's set:
aΠ + b ≥ max(aΠ + b) − ε ⟺ Π ≥ max Π − ε/a, also when b depends on x_M. In the table, "changes" means: in general.

| Tolerance | Constant shift b | Shift b(x_M) | Factor a > 0 |
|---|---|---|---|
| ε in CHF: the study | same set | same set | acts as ε/a |
| share of the best value: (6) with L = 0 | changes | changes | same set |
| (6) with one L that moves with the objective | same set | changes | same set |
| share of the range at x_M: L(x_M) = min Π(x_M, ·) | same set | same set | same set |

**Results on α** (§3, pp. 99–101). All hold ∀α ∈ [0, 1]. Notation of the paper:
- f^p_α(x) = cᵀx + min{d₁ᵀy : y ∈ H_α(x)}, and f^p = f^p_1; f*_α = max_{x∈X} f^p_α(x), attained at x̄^α; f*_p = f*_1.
- f(x) is the value of x under the optimistic rule; f* = max_{x∈X} f(x), attained at x*.
- Δ_α = f*_α − f^p_α(x*) (9): the loss of a leader who trusts the optimistic rule (p. 100).
- δ_{α₁,α₂} = f*_{α₂} − f^p_{α₂}(x̄^{α₁}) (11), α₁ < α₂: the loss of a leader who is too cautious. She plans for α₁, but
  the follower is at α₂ (p. 101).

| Statement | Location | What its proof uses |
|---|---|---|
| f* ≥ f*_p ≥ f^p(x̄^α) ≥ f*_α | Proposition 5, p. 99 | H(x) ⊆ H_α(x) |
| f^p_α(x) and f*_α are non-decreasing in α | Proposition 6, p. 99 | the sets H_α(x) are nested |
| f^p_α(x) and f*_α are convex in α | Proposition 7, p. 99; Corollary 1, p. 100 | E(x) convex; linear objectives |
| f*_α ≤ αf*_p + (1 − α)f*_0 | Corollary 2, p. 100 | convexity |
| Δ_α ≤ Δ_0 + α(f*_p − f*_0) | Proposition 8, p. 100; Corollary 3, p. 101 | both |
| 0 ≤ δ_{α₁,α₂} ≤ f*_{α₂} − f*_{α₁} | (12), Proposition 9, p. 101 | the sets are nested |
| f*_{α₂} − f*_{α₁} ≤ (f*_p − f*_{α₁})(α₂ − α₁)/(1 − α₁) | (12), Proposition 9, p. 101 | convexity |

- Proposition 8, (10), p. 100, says more: for α₁ ≤ α ≤ α₂, it bounds Δ_α from both sides by the values at α₁ and α₂.
- Δ_α is not monotone in general (p. 101).
- The paper bounds the loss of too much caution. For too little caution it treats only the optimistic decision x*. It
  has no statement on a leader who plans for α₂ while the follower is at α₁ < α₂.
- The paper states no continuity in α and no existence of a solution. In this class both hold (my derivation): f^p_α(x)
  is the value of a linear programme whose right-hand side is continuous in (α, x), and X is compact. So the maxima are
  attained, and f*_α → f*_p for α → 1.

**The weight γ between the two rules** (§4, pp. 103–108). For α, γ ∈ [0, 1], with γ the cooperation coefficient:

    max_{x ∈ X} {cᵀx + (1 − γ) min_{y ∈ H_α(x)} d₁ᵀy + γ max_{y ∈ H(x)} d₁ᵀy}                         (14), p. 104

- The worst answer is taken over H_α(x), but the best one over the exact set H(x). The paper traces the weights to
  Aboussoror and Loridan 1995: the leader sets them, and they can be read as probabilities (pp. 103–104).
- The optimal value is non-decreasing in γ (Proposition 10, p. 104), convex in γ (Proposition 11, p. 105) and convex in
  α (Proposition 12, p. 105).
- Let x̄ solve (14), w(x) be the best answer in H(x), and y^α(x) the worst one in H_α(x). If the follower cooperates,
  the loss of x̄ is at most (1 − γ)d₁ᵀ(w(x*) − y^α(x*)) (Proposition 13, p. 106). If he does not, it is at most
  γd₁ᵀ(w(x̄) − y^α(x̄)) (Proposition 14, p. 106).
- If c ≥ 0 and d₁ ≥ 0: x̄ reaches at least γf* with a cooperative follower (Corollary 5, p. 106). A formula for γ then
  guarantees a chosen share of f*_α too, from bounds 0 < L*_α ≤ f*_α and f* ≤ U* (Corollary 7, p. 107).

**Complexity and method.** The class is NP-hard (no method with a polynomial running time is known), already without
integers (p. 94).
- A known optimistic solution does not make a pessimistic one easier to find, and conversely: both tasks stay NP-hard
  (Propositions 1 and 4, pp. 96–97). The loss of the wrong rule can be arbitrarily large, in both directions (Remarks 1
  and 2, pp. 96–97).
- (14) becomes one mixed-integer programme, through the optimality conditions of the two linear programmes and large
  constants that switch constraints off (Eq. (17), pp. 108–109). The paper gives no rule for these constants.

**On the choice of α.**
- Two readings (p. 98): the follower sets α and the leader knows it; or the leader sets α, in order to be cautious.
- Three reasons for a follower below his optimum (p. 99): he gives up some value to damage the leader; the leader is not
  sure of his objective; his rationality is bounded.
- The authors grant that "the actual value of α may be unknown to the leader" (p. 99). Their advice is a sensitivity
  analysis in α (p. 99), with the bounds on Δ_α and δ_{α₁,α₂}.
- They recommend no value, use no data on real followers, and give no way to estimate α. For the choice of L they
  mention only L = 0.
- They name the link to problems with an absolute tolerance ε, and cite Mallozzi and Morgan 1993 for them (p. 103).

**My checks.**
1. Lemmas 1–2, Propositions 1–14 and Corollaries 1–7, followed by hand: correct. The end of *Remark 3* (p. 105) is half
   wrong. After the case f* = f*_p, it says that neither x* nor x̄¹ need be optimal under the other rule. In that case
   this holds for x* only: f* = f^p(x̄¹) ≤ f(x̄¹) ≤ f*, so x̄¹ is optimal under both rules.
2. *L is no real hypothesis.* A1 and A2 give a lower bound, because {(x, y) : x ∈ X̂, y ≥ 0, Ax + By ≤ h} is a
   polytope. But L is a free parameter: a smaller L is also a bound, and it gives a larger tolerance. So α alone does
   not fix the tolerance.
3. *That L is a lower bound is useless for Propositions 5–14.* They need only L ≤ v(x), and L may depend on x. The
   bound matters only for α = 0, so that H_0(x) = E(x). Tested on 60 random instances: no violation.
4. *Uniqueness* of x* (p. 100) and of x̄^{α₁} (p. 101) is assumed for the notation only. The proof of Proposition 8
   does not use that x* is optimal: the bounds hold for f*_α − f^p_α(x) at every x ∈ X. In the example of §5.2, x* is
   not unique: 36 decisions are optimal under the optimistic rule. Δ_0 is 0 for 8 of them and 15 for the others.
5. *The form of the tolerance changes the best decision.* Take the paper's example (13), p. 101: decisions x² = (1, 0)
   and x³ = (0, 1), best values v = 10 and 12, worst values 3 and 6, f*_p = 25 for both.

   | Tolerance | x² is better | x³ is better | Tie |
   |---|---|---|---|
   | (6) with L = 0 (the paper, p. 102) | 0.4 < α < 1 | α < 0.4 | α = 0.4 and α = 1 |
   | (6) with L = 0 kept, and 10 added to the follower's objective | 0.7 < α < 1 | α < 0.7 | α = 0.7 and α = 1 |
   | share of the range at x | never | α < 1 | α = 1 |
   | one ε for both decisions | never | ε > 6 | ε ≤ 6 |

   With one ε, both worst values are 25 − ε up to ε = 6. With one α < 1, x³ gets the larger tolerance, 12(1 − α) against
   10(1 − α), only because the follower's best value is higher there.
6. *Do not cite the numbers of §5.2* (pp. 110–111; there the leader minimises). I enumerated the 44 decisions of the
   printed instance, with exact linear programmes. The optimal values f*_α at α = 0.5, 0.8 and 0.9 are 40.2, 31.57 and
   26.29. The markers of Fig. 4d, measured on the picture, give 40.0, 31.0 and 26.0, so values that no decision reaches.
   At α = 0.7 both give 34.6, but Fig. 5 starts at 35. The text says that Δ_α decreases (p. 110); in Fig. 4a it rises
   from α = 0.8 on. The propositions do not depend on these figures.

**What it does not cover.** Several leader objectives; leader constraints that depend on y; integer or non-linear
followers (named as future work, p. 112); noise; a simulator; a surrogate model or a Bayesian search; run times.

**Use for the study (my reading).**
- *Overlap with the claim to test.* The work has a follower who answers within a tolerance of his best value, and the
  worst case over those answers. It has one leader objective, no constraint on the answer, exact linear data and no
  sampling. It compares numbers, not sets of worst outcomes. So the claim of `search_method_options.md` stands.
- *What transfers without linearity.* Let 0 ≤ ε₂ ≤ ε₁, and let (A) hold (record L1, *The claim*). Then

      BR_{ε₂}(x_M) ⊆ BR_{ε₁}(x_M),   O_{ε₂}(x_M) ⊑ O_{ε₁}(x_M),   Q_{ε₁} ⊆ Q_{ε₂}.

  This is Proposition 6 for the study. For k = 1, let w*(ε) = min_{x_M ∈ Q_ε} max F(x_M, BR_ε(x_M)), and let x̄ be
  optimal for ε₁. If the operator's true tolerance is ε₂, x̄ loses at most w*(ε₁) − w*(ε₂) ≤ w*(ε₁) − w*(0). The
  reason: x̄ ∈ Q_{ε₁} ⊆ Q_{ε₂}, and its worst value under ε₂ is at most w*(ε₁). This is the first part of (12), now
  with G.
- *What does not transfer.* Convexity needs a convex X_O(x_M), a concave Π(x_M, ·) and, for a city that minimises, a
  concave F(x_M, ·). The study has an integer fleet and a simulated profit. Where convexity holds, the worst value
  changes fastest at small ε, so a sensitivity analysis needs its finest steps there.
- *ε against α.* A fixed ε is the share 1 − α = ε/(max Π(x_M, ·) − L), which differs from policy to policy. The two
  rules can order the policies differently (check 5). The answer for the study is in *Answer for the main agent*.

### W2. Cao, Leung 2002: a cooperation index between the optimistic and the pessimistic rule

**Bibliographic data.** Cao, D., Leung, L. C. (2002). *A partial cooperation model for non-unique linear two-level
decision problems*. Eur. J. Oper. Res. 140(1), 134–141, doi:10.1016/S0377-2217(01)00225-9. File read:
`cao_leung2002_partial_cooperation_two_level.pdf`, the journal version, 8 pages, printed pp. 134–141. The PDF is kept
outside git.

**Evidence basis.** Read in full, all 8 pages, Appendix A and the references included (30 Dec 2026). Every page was read
as an image.

**Setting** (§1, pp. 134–135). One leader and one follower, each with one linear objective, both MAXIMISED:

    max f₁ = c₁x + c₂y(x)   subject to   x ∈ ℵ = {x ∈ ℝ^{m₁} : A₁x ≤ b₁, x ≥ 0}                       (1), p. 134
    y(x) solves   max f₂ = c₃y   subject to   A₃y ≤ b₂ − A₂x, y ≥ 0                                   p. 135

- E_x = {y ≥ 0 : A₃y ≤ b₂ − A₂x} is the follower's feasible set (p. 137), and Y(x) ⊆ E_x the set of his exact best
  responses (p. 136). x enters only the right-hand side. No constraint of the leader contains y.
- In the study's terms: x = x_M, y = x_O, f₂ = Π, E_x = X_O(x_M), Y(x) = BR_0(x_M), f₁ = −F, with k = 1 and no G.

**The model** (§2, pp. 136–137). For β ∈ [0, 1]:

    f₁^L(x) = c₁x + min_{y∈Y(x)} c₂y,   f₁^U(x) = c₁x + max_{y∈Y(x)} c₂y                              (2)–(3), p. 136
    max_x (1 − β)f₁^L(x) + βf₁^U(x)   subject to   x ∈ ℵ, Y(x) ≠ ∅                                    (4), p. 137

- The leader's value varies in the interval [f₁^L(x), f₁^U(x)] (p. 136).
- β is the follower's degree of cooperation. β = 1 gives the optimistic rule, β = 0 the pessimistic one (pp. 135, 137).
- β can also be read as the probability of full cooperation, and 1 − β as that of none. Then (4) is an expected value
  (p. 135).
- There is no tolerance on the follower's objective: Y(x) holds exact best responses only. The small ε on pp. 136 and
  138 is a perturbation for the computation.
- *Shift and scale* (my remark). The model uses f₂ only through Y(x). So no shift b(x) and no factor a > 0 changes it.

**Who chooses β.**
- In (4), β is a given parameter (p. 139), so the leader must know it.
- In the discussion, the follower chooses the β that gives him the best return, given the leader's reaction (pp. 138,
  139). The paper does not say when he fixes it. Once x is chosen, all y ∈ Y(x) give him the same return. So the
  argument needs a follower who commits to β before the leader moves (my reading).
- The paper gives no way to estimate β. A β(x) that depends on the leader's decision is future work (p. 139).

**How the value moves with β.** Let r(x) = f₁^U(x) − f₁^L(x) ≥ 0 be the range at x, and V(β) the optimal value of (4).

| Object | Dependence on β | Where |
|---|---|---|
| value of a fixed x | affine, with slope r(x) ≥ 0 | (4), p. 137 |
| V(β) | piecewise linear | stated without proof, p. 139; proof in check 1 |
| V(β) | non-decreasing and convex | not in the paper; check 1; W1, Propositions 10 and 11 |
| V(β) against (1 − β)V(0) + βV(1) | not equal in general | p. 136, on the first example |
| best decision | can be neither the optimistic nor the pessimistic one | second example, p. 138 |

The paper's words on V: "it can be deduced that the optimal value function is piecewise linear" (p. 139).

**Results** (§3, pp. 137–138; proof in Appendix A, pp. 139–140). Assumptions, p. 137:
- (a) problem (4) has a solution; (b) ℵ is non-empty and bounded; (c) ∀x ∈ ℵ, E_x is bounded or empty.

Let S(x) = max{c₃y : y ∈ E_x} (5), and let (6) be (4) with y ∈ Y(x) written as y ∈ E_x, c₃y = S(x). For K₁, K₂ > 0:

    max_{x ∈ ℵ, y ∈ E_x} c₁x + βc₂y + K₁[c₃y − S(x)] + (1 − β) min_{y′ ∈ E_x} {c₂y′ + K₂[S(x) − c₃y′]}   (7)–(8), p. 137

- **Theorem 1** (p. 137). ∃K* > 0 such that ∀K₁ > K₂ > K*: the objective of (7) is continuous and convex in (x, y), and
  (7) has the same solutions as (6).
- **Theorem 2** (p. 137). The model has an optimal solution at a vertex of {(x, y) : x ∈ ℵ, y ∈ E_x}.
- *Formulation (B)*, (9), p. 138: for a small ε > 0, (4) becomes an ordinary optimistic bilevel problem with two copies
  of the follower's variables. The paper says that this can be proved, and gives no proof.

**Second example** (§4, pp. 138–139; recomputed, exact switches mine). x₁ + x₂ ≤ 10, x ≥ 0, and four follower variables.

| Decision x | Leader, worst to best | Follower | Best for (exact) | Best for (printed) |
|---|---|---|---|---|
| (10, 0) | 80, one answer only | 0 | β ≤ 10/27 ≈ 0.370 | β ≤ 0.38 |
| (0, 0) | −20 to 250 | 100 | 10/27 ≤ β ≤ 16/21 ≈ 0.762 | 0.38 < β < 0.78 |
| (0, 2) | −26.4 to 252 | 80 | β ≥ 16/21 | β ≥ 0.78 |

So the follower's own return is not monotone in β. He does best when the leader expects partial cooperation.

**My checks.**
1. *The form of V.* V(β) = max_x [f₁^L(x) + βr(x)] is a maximum of affine functions with slopes ≥ 0. So it is convex and
   non-decreasing, for ANY problem whose extremes are attained. In the linear case, Theorem 2 leaves finitely many
   decisions, the same for all β. So V is piecewise linear.
2. *More trust, larger range.* Let x₁ and x₂ be optimal for β₁ < β₂. Adding the two optimality inequalities gives
   (β₂ − β₁)(r(x₂) − r(x₁)) ≥ 0. So r(x₁) ≤ r(x₂), and then f₁^L(x₁) ≥ f₁^L(x₂) and f₁^U(x₁) ≤ f₁^U(x₂). No linearity is
   needed.
3. *The proof of Theorem 1 has a gap* (part (ii), p. 140). It finds a sufficient K₂*(x) for each x. It then concludes
   that one K₂* serves all x, because the leader's set is bounded. That is not enough. Take ℵ = [0, 1],
   E_x = [0, x] × [0, 1], c₃y = y₁ + y₂, c₂y = y₂. The formula of the proof gives K₂*(x) = 1/x, which is unbounded.
4. *Theorem 1 is still true.* By duality, min{c₂y : y ∈ Y(x)} is the maximum of v(A₂x − b₂) + wS(x) over the polyhedron
   {(v, w) ≥ 0 : −vA₃ + wc₃ ≤ c₂}. It does not depend on x and has finitely many vertices. Let W be their largest w. The
   penalty in (8) adds only w ≤ K₂. So every K₂ > W serves all x. The same W proves (9), for ε < 1/W. Tested on 1,450
   random decisions: no violation. Part (iii) needs no repair: it uses vertices that do not depend on x.
5. *Loose hypotheses.* (a) is useless: it follows from (b), (c) and one x ∈ ℵ with E_x ≠ ∅, because the feasible pairs
   form a polytope and the value is continuous in x. (b) and (c) are real restrictions, although the paper presents them
   as no loss of generality. For the convexity in Theorem 1, K₁ ≥ (1 − β)K₂ is enough.
6. *The printed switches are not exact.* At β = 0.38, (0, 0) gives 82.6 and (10, 0) only 80. Between the exact switches
   the leader gets 80 to 185.7, not 82.6 to 190.75 (p. 139). The paper solved (7) for a list of values of β (p. 138), so
   the printed ones are probably points of that list. The switch 2/3 of the first example (p. 136) is exact.

**What it does not cover.** A tolerance of the follower; several leader objectives; leader constraints that depend on y;
non-linear problems (future work, p. 139); integer variables; noise; data or a method to estimate β.

**Use for the study (my reading).**
- *Overlap with the claim to test.* None of its parts, except the worst case over the follower's answers, at β = 0 and
  for exact best responses. One linear objective, no noise, no search. The claim stands.
- *β cannot replace ε.* β weighs answers of equal profit. If the best response is unique, β has no effect, as for
  (10, 0) above. In the study, answers with exactly the same profit and different outcomes are an exception. So the
  range appears only with ε > 0. ε says which answers count; β would say how to weigh them.
- *The range of F and G: yes.* Take (2)–(3) over BR_ε(x_M) in place of Y(x). For each objective i and constraint j:

      [min F_i, max F_i]   and   [inf G_j, sup G_j]   over BR_ε(x_M).

  (inf and sup, because the target does not assume that G(x_M, ·) is continuous.)
  - The upper ends are known already. max F_i over BR_ε(x_M) is the largest F_i in O_ε(x_M), and sup G_j decides whether
    x_M ∈ Q_ε. The new information is the lower ends: what the city gets from an operator who helps it and gives up at
    most ε.
  - The statistical models of the search (Gaussian processes of Π, F and G over (x_M, x_O)) give the lower ends without
    new runs. But the last runs of the budget repeat only the worst ε-best responses (`spec.tex`, *Search driver*). So
    the lower ends are less certain.
- *What the width says, for k = 1.* Let the city plan with a weight β, and let the operator then give the worst ε-best
  answer. Against the pessimistic policy, the city loses at most β times the width at its chosen policy. (Proof as for
  W1, Proposition 14, with BR_ε in both places.)
- *Do not weigh the ends for k > 1.* The ends of two objectives belong in general to two different answers. So the box
  of the ranges is not a set of outcomes, and W1 and W2 define no mean of a best and a worst front. A constraint that
  must hold at every answer has no weighted form.
- *Between the ends.* Here Y(x) is convex and f₁ is linear, so some answer attains each value of the interval. With an
  integer fleet this can fail.

## Citations of the two works in the older records

B, B3 and C2 are the records `read_B_bilevel_expensive.md`, `read_B3_multilevel_uncertainty.md` and
`read_C2_multiobjective_bilevel_theory.md`. The line numbers are those before the changes of 30 Dec 2026, which brought
these files up to date.

**Right.**
- B3, 308–312: the set S_α, its ends α = 1 and α = 0, affine functions, integer leader variables. This is W1, (6)–(8),
  pp. 97–98, in minimisation form, with U = −L. Two facts are missing there: U is one constant for all x, and the
  follower's variables are continuous.
- B3, 311–312, a reading of that record: the tolerance is ε(x) = (1 − α)(U − φ(x)).
- B3, 370–373: W1 is a work on near-optimal followers, with one leader objective.
- B3, 534–536: the pessimistic ε-rule is also used in the α-pessimistic problem. But the tolerance of W1 is not one
  number: it depends on x.
- C2, 294–298: W2 is linear, with one leader objective (W2, pp. 134–135).
- B, 670; C2, 548; `search_method_options.md`, 250: W2 is a rule between the optimistic and the pessimistic one (W2,
  (4), p. 137).
- B, 528–529, on Zare and others 2020: the strong–weak problem is a convex combination of the two values. This is W2,
  (4), p. 137. The page given there belongs to the work of 2020.
- B3, 322–327, without the name of W2: rules between the two extremes exist only without leader constraints on the
  answer. W2 fits: no constraint of its leader contains y (p. 134).

**Imprecise.**
- B3, 564, and `search_method_options.md`, 249: W1 has a tolerance relative to the follower's range. It is relative to
  the distance from the best value at x to one fixed bound L. With L = 0, as in both examples, it is a share of the best
  value.

**Wrong.** None. The same records list both works as not read; this record replaces that status.

*W1 on W2* (p. 104): right, for the penalty form and for the example where the follower does best with partial
cooperation. For a value that is piecewise linear and monotone in the weight, W1 names Zheng and others 2015. W2 states
the first property already, without proof (p. 139).

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: Eq. (6) and the constant L (pp. 97–98); Eqs. (7) and (8) and the two readings of α (p. 98);
  Propositions 5 to 7 and the advice on α (p. 99); Eqs. (11) to (13) and Proposition 9 (p. 101). Correct as recorded.
- W2, checked in the PDF: the interval (2)–(3), its model and its first example (p. 136); the remark on the optimal
  value function and the future work (p. 139). Correct as recorded.
- *My checks* of W1, item 5, was recalculated by hand. With L = 0, the worst values are 15 + max{10α, 3} for x² and
  13 + max{12α, 6} for x³. So the switch is at α = 0.4, with a tie at α = 1. With one ε they are 25 − min{ε, 7} and
  25 − min{ε, 6}. Correct.
- *Answer*, (b): "no service" gives Π = 0, and 0 ≥ max Π(x_M, ·) − ε ⟺ max Π(x_M, ·) ≤ ε. Correct.

## Answer for the main agent

A page number marks what a paper says. The rest is my derivation or my reading.

**(a) The size of a tolerance in the two works.**
- W1 scales it: ε_α(x) = (1 − α)(v(x) − L), with v(x) the follower's best value at x and L one fixed bound (Eq. (6),
  p. 97). With L = 0, as in its two examples, it is a share of the best value. It is not a share of the range at x.
- W1 gives no value and no rule for α, only the advice of a sensitivity analysis (p. 99). W2 has no tolerance.

**(b) Recommendation: keep ε in CHF, one number for all policies.** Below, 0 is in the domain of N (no service gives
Π = 0), 0 < ρ < 1, max and min are over X_O(x_M), and η is the error of the profit model.

| | ε in CHF | share ρ of the best profit | share ρ of the range of Π at x_M |
|---|---|---|---|
| "No service" counts as an answer | iff max Π ≤ ε | iff max Π = 0 | iff max Π ≤ ρ(max Π − min Π) |
| ε ≥ 2η (record L2, item 8) | one choice for all policies | fails if max Π < 2η/ρ | fails if the range is < 2η/ρ |
| Needs the operator's worst strategy | no | no | yes: it changes with the knob domains |

- So ε has a plain meaning: if the operator's best daily profit is at most ε, the city must also expect "no service".
- Example with invented numbers: best profits of 100,000 and 10,000 CHF per day, ρ = 5 %, η = 1,000 CHF. The share gives
  tolerances of 5,000 and 500 CHF. Only the first reaches 2η = 2,000 CHF.
- With a share, a policy that takes profit from the operator gets a smaller tolerance, so its worst case looks better.
  The form of the tolerance can reverse the order of two decisions (W1, check 5).
- A share is right only if the operator's indifference grows with his profit. Neither work gives evidence for this.
- To keep the idea of a share: ε = max{2η, ρΠ_ref}, with Π_ref the best profit at ONE policy, fixed before the search.
  Lou, Yin and Lawphongpanich 2010 fix their tolerance in this form: a share of the travel time without toll, the same
  for every toll (p. 20: record A7).

**(c) What to report.**
- The front for two or more values of ε, from 2η upwards. Next to each policy, the share ε/max Π(x_M, ·), if max Π > 0.
- The range of every F_i and G_j over BR_ε(x_M): yes. It is the interval of W2, (2)–(3), p. 136, over BR_ε. Only its
  lower ends are new. Do not weigh the two ends with an index β.

**(d) A test for the code.** With the same models, candidates and draws, ε₂ ≤ ε₁ must give BR_{ε₂} ⊆ BR_{ε₁},
O_{ε₂} ⊑ O_{ε₁} and Q_{ε₁} ⊆ Q_{ε₂}.

**(e) The claim stands.** W1 has the worst case over near-best answers, for one linear objective and exact data. W2 has
weights over exact best answers. Neither has several leader objectives, leader constraints on the answer, noise, costly
runs, a Bayesian search or a comparison of sets. For k = 1 without G, cite W1, Proposition 6 (p. 99) and (12) (p. 101).

**(f) Do not cite** the numbers of W1, §5.2, or the switches 0.38 and 0.78 of W2 (check 6 of each work).

## Leads not read

In order of value for the study. A web search on 30 Dec 2026 confirmed the bibliographic data of items 1, 4 and 5.

1. **Aboussoror, Loridan 1995**, *Strong-weak Stackelberg problems in finite dimensional spaces*, Serdica Math. J.
   21(2), 151–170. Open copy, not opened: https://core.ac.uk/download/62658477.pdf.
   - Seen in W1, [1], p. 103, and in record L3 (W3).
   - W1 names it as the source of the weights. By its abstract in the search result, it regularises the weighted
     problem with ε-approximate answers of the follower: a weight and an absolute ε together.
2. **Mallozzi, Morgan 1993**, *ε-mixed strategies for static continuous-kernel Stackelberg games* (title as in W1),
   J. Optim. Theory Appl. 78(2), 303–316.
   - Seen in W1, [25], p. 103, as the example of a follower within an absolute ε.
3. **Mallozzi, Morgan 1996**, *Hierarchical systems with weighted reaction set*, Plenum Press, 271–282.
   - Seen in W2, p. 136, as the first study of solutions between the two rules. Already a lead of record L3.
4. **Zheng, Wan, Jia, Wang 2015**, *A new method for strong-weak linear bilevel programming problem*, J. Ind. Manag.
   Optim. 11(2), 529–547, doi:10.3934/jimo.2015.11.529.
   - Seen in W1, [39], pp. 104–105, as the source for a value that is monotone and convex in the weight.
5. **Zeng 2020**, *A practical scheme to compute the pessimistic bilevel optimization problem*, INFORMS J. Comput.
   32(4), 1128–1142, doi:10.1287/ijoc.2019.0927.
   - Seen in W1, [38], p. 109, as a preprint of 2015: single-level forms of the weighted problem.
