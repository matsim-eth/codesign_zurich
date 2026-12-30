# Reading record L2: the pessimistic rule with ε-best responses: existence, approximation, stability

Status: done (30 Dec 2026). W1 read in full, all 29 pages. W2 read in full, all 20 pages. W3: the preprint read in full,
all 27 pages; the published version was not read.

Works:

- W1. Wiesemann, Tsoukalas, Kleniati, Rustem 2013, *Pessimistic bilevel optimization*. Read in full, all 29 pages.
- W2. Antoniou, Sinha, Papa 2024, *δ-perturbation of bilevel optimization problems: an error bound analysis*. Read in
  full, all 20 pages.
- W3. Zemkoho 2016, *Solving ill-posed bilevel programs*. The preprint of 31 December 2014 read in full, all 27 pages.

Rules of this record: every fact has its location; "my reading" and *My checks* mark my own judgement and derivations.

Notation of the study: `phase_1/scoping.tex`, section *Target*.
- (A) is the assumption of that section: ∀x_M, X_O(x_M) is non-empty and compact, Π(x_M, ·) and F(x_M, ·) are
  continuous.
- The follower of the works minimises h; for the study, h = −Π.
- B̃R_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) > max Π(x_M, ·) − ε} is the strict ε-set. The study's BR_ε has ≥.

## W1. Wiesemann, Tsoukalas, Kleniati, Rustem 2013: pessimistic bilevel optimisation

**Bibliographic data.** Wiesemann, W., Tsoukalas, A., Kleniati, P.-M., Rustem, B. *Pessimistic bilevel optimization*.
SIAM Journal on Optimization 23(1), 353–380, 2013, doi:10.1137/120864015.

**Evidence basis.** Read in full, all 29 pages, 30 Dec 2026: one cover page and pp. 353–380 of the final published
version, from MIT Open Access Articles. File `wiesemann2013_pessimistic_bilevel_optimization.pdf`, kept outside git.
The text layer loses the symbol ε: pp. 365–369, 371, 373 and 375 were read as page images. Page numbers are the printed
ones.

**Setting.**

| W1 | In the study |
|---|---|
| leader's decision x ∈ X ⊆ ℝⁿ | policy x_M ∈ X_M |
| follower's decision y ∈ Y(x) ⊆ Y ⊆ ℝ^m | strategy x_O ∈ X_O(x_M) |
| h(x, y), minimised by the follower | −Π |
| 𝒴(x) = argmin{h(x, z) : z ∈ Y(x)} | BR_0(x_M) |
| one constraint g(x, y) ≤ 0; several by their maximum (p. 353) | G ≤ 0, one or several constraints |
| one objective f(x), without y | none directly; see the next item |

- (PB), p. 353: min f(x) s.t. x ∈ X, g(x, y) ≤ 0 ∀y ∈ 𝒴(x). If Y(x) = ∅, the constraint counts as satisfied (p. 353).
- The usual form min_{x∈X} sup_{y∈𝒴(x)} f₁(x, y) is the case min τ s.t. τ ≥ f₁(x, y) ∀y ∈ 𝒴(x) (Eq. (1.1), pp. 353–354).
- Independent problem: Y(x) = Y ∀x ∈ X. Dependent problem: otherwise (p. 357).
- (A1): X and Y(x), x ∈ X, are compact. (A2): f, g and h are continuous (p. 357). No convexity is assumed; some or all
  decisions may be integer (p. 357). The functions are known; no noise.

**Statements.**

1. **Existence, Theorem 2.1** (p. 359). Let (A1) and (A2) hold and let the problem be feasible.
   - Independent and pessimistic: a solution exists if h is additively separable, h(x, y) = h₁(x) + h₂(y). Without
     separability, there is no solution in general (the example is in Dempe 2002, §3.3, not in W1).
   - Dependent: no solution in general, optimistic or pessimistic, even with h separable. Example (p. 360): max x s.t.
     x ≤ y ∀y ∈ argmin{z : xz ≤ 0, z ∈ [−1, 1]}, x ∈ [−1, 1]. The feasible region is [−1, 0).
   - Independent and optimistic: a solution exists.
   - The cause of the failures: the feasible region is not closed (p. 358).
2. **Known existence condition for the dependent problem** in the usual form (pp. 358–359, from Dempe 2002, Theorem 5.3,
   and Lucchetti, Mignanego, Pieri 1987): feasible region non-empty and compact, and x ↦ 𝒴(x) lower semicontinuous at
   every x. W1 calls such assumptions very strong: even linear independent problems violate them (p. 359, from Klatte).
3. **The ε-approximation, IPB(ε)** (p. 365), for the independent problem and ε > 0: min f(x) s.t. x ∈ X, g(x, y) ≤ 0
   ∀y ∈ 𝒴_ε(x), with 𝒴_ε(x) = {z ∈ Y : h(x, z) < h(x, z′) + ε ∀z′ ∈ Y}. **The inequality is strict.**
4. **Closedness, Proposition 3.1** (p. 365, proof pp. 365–366): Y ≠ ∅, (A1), (A2), ε > 0 ⟹ the feasible region of IPB(ε)
   is closed. So IPB(ε) has a solution whenever it is feasible (p. 369, summary).
   - The proof takes x̂ with g(x̂, ŷ) > 0 and h(x̂, ŷ) < h*(x̂) + ε, h* = min_{y∈Y} h(·, y). The same ŷ serves for all x
     near x̂. This step needs the strict inequality and Y(x) = Y.
   - Dependent problems: "the feasible region of the resulting approximate problems would not be closed in general"
     (p. 366). The paper gives no example there. My check: the example of p. 360 has the region [−1, 0) for every ε > 0.
5. **Limit ε → 0 at a fixed x.** Under the hypotheses of item 4, for every x ∈ X:
   - Lemma 3.2 (p. 366): ∀κ > 0 ∃ε̄ > 0 ∀ε ∈ (0, ε̄] ∀y ∈ 𝒴_ε(x) ∃y′ ∈ 𝒴(x) : ‖y − y′‖ ≤ κ.
   - Lemma 3.3 (p. 367): ∀κ > 0 ∃ε̄ > 0 ∀ε ∈ (0, ε̄] : sup g(x, 𝒴_ε(x)) ≤ sup g(x, 𝒴(x)) + κ.
   - ε̄ depends on x. The paper gives no uniform version, and no rate.
6. **Limit ε → 0 of the optimal value, Theorem 3.5** (p. 368). Let cl(IPB) be the exact problem with its feasible
   region replaced by the closure. IPB(ε) and cl(IPB) also denote the optimal values, +∞ if infeasible (p. 367). Let
   Y ≠ ∅, (A1) and (A2) hold, and let IPB be feasible. Let cl(IPB) have an optimal solution x* that is not a local
   minimiser of x ↦ sup g(x, 𝒴(x)) over X with value zero. Then lim_{ε↘0} IPB(ε) = cl(IPB).
   - Remark 3.6 (p. 368) states the last hypothesis in another form: x* is the limit of Slater points, that is, of
     points x with sup g(x, 𝒴(x)) < 0.
   - Corollary 3.7 (p. 368): under the same hypotheses, IPB(ε) is feasible for every ε small enough.
   - The value of IPB(ε) is never below the value of cl(IPB) (p. 368, first lines of the proof).
   - Example 3.8 (p. 369): without the last hypothesis, the solutions stay at x = 2 for every ε > 0, and the exact
     solution is x = −2.
   - **Gap in the proof** (*My checks*, item 1): the theorem is false as printed, and true with the form of Remark 3.6.
   - The idea of an ε-approximation is older: W1 names Molodtsov 1976 and Loridan and Morgan 1989. It presents the
     condition for convergence as its own contribution (pp. 356 and 369). Loridan and Morgan 1996 (p. 264) name a still
     older work, Fedorov and Molodtsov 1973 (record L4, W1; added 30 Dec 2026).
   - W1 also describes the perturbed follower of W2 as known, from four older works. It says that none of the four gives
     numerical results (p. 356).
7. **Two readings of ε** (p. 365): the leader does not know all the parameters of the follower's problem and wants a
   safety margin; or the follower does not solve its problem to global optimality.
8. **Method** (§4). Proposition 4.1 (p. 369) writes IPB(ε) as one problem with infinitely many constraints and
   functions λ : Y → [0, 1]. Algorithm 1 (p. 371) repeats two steps:
   - master problem: choose x_k with the constraints for finitely many follower decisions y;
   - subproblem: h_k = min h(x_k, Y), then max_{y∈Y} τ s.t. τ ≤ h_k − h(x_k, y) + ε, τ ≤ g(x_k, y). If the maximum
     τ_k ≤ 0, x_k solves IPB(ε). Otherwise, the maximiser y_k enters the master problem.
   - Theorem 4.2 (p. 370): under (A1) and (A2), a final x_k is optimal. Without termination, every accumulation point of
     (x_k) is optimal. The iterates are infeasible until the end (Remark 4.3, p. 372).
   - Both steps need global optimisation of known functions (p. 357; p. 374: GAMS with BARON).
9. **Complexity.** Linear independent problems: polynomial time; linear dependent ones: strongly NP-hard unless the
   number of follower variables is fixed (Theorem 2.2, p. 361). Independent with f, g affine, X, Y polyhedral and h
   strictly convex quadratic: strongly NP-hard (Theorem 2.4, p. 362).
10. **Numbers.** 18 of the 36 test problems of Mitsos and Barton, with at most 2 leader and 3 follower variables.
    12 others are left out because the follower's set depends on x (p. 374). ε = 0.001, and also 0.0001 for two
    problems: 1 to 10 iterations, at most 4.44 s (Table 5.1, p. 375).
    - Three of them (mb_1_1_07, _11, _13) have an exact pessimistic solution only up to an arbitrarily small α > 0, that
      is, the exact minimum is not attained.
    - mb_1_1_05: exact value 0; value 0.0327 at ε = 0.001 and 0.0201 at ε = 0.0001. The error is far larger than ε, and
      a ten times smaller ε makes it only 1.6 times smaller.
    - Production game with n = 1 to 5 products per company: median time up to 2,325 s; with 5 and 5, more than half of
      the instances passed the limit of 1,000 s per iteration (Table 5.2, p. 376).

**What it does not cover.** No rate and no error bound in ε. No statement on an error in h: item 7 is a motivation, not
a theorem. No theorem on convergence of the solutions x, only of the optimal value (the outline on p. 356 announces
solutions). Dependent problems are left to later work (p. 376). No noise, and no functions known only through a
simulation. No leader with several objectives.

**Use for the study (my reading).**
- (PB) is the study's Q_ε: the constraint must hold at every best response, and IPB(ε) takes every ε-best response.
- For k = 1, the study's rule is IPB(ε) with x = (x_M, τ), f = τ and g = max{F − τ, max_j G_j}, up to the strict
  inequality.
- **The study's BR_ε has ≥, so Proposition 3.1 does not cover it.** With ≥, Q_ε need not be closed (*My checks*,
  item 2).
- Independence: the study has X_O(x_M) = X_O unless the service area restricts it. The set of zones is finite, so X_M
  splits into finitely many parts, one per service area, with X_O(x_M) constant on each. W1 applies to each part.
- Π is not separable: the tax rates of x_M multiply quantities that x_O decides. So Theorem 2.1 gives no existence at
  ε = 0.
- Item 8, subproblem: one number, τ(x_M) = max_{x_O} min{Π(x_M, x_O) − max Π(x_M, ·) + ε, G(x_M, x_O)}, decides
  feasibility: τ(x_M) ≤ 0 ⟺ x_M is feasible for the strict ε-set. Its maximiser is the most critical response
  (*My checks*, item 3).
- Algorithm 1 as a whole does not apply to MATSim. It could run on the Gaussian processes, which are cheap functions.

## W2. Antoniou, Sinha, Papa 2024: δ-perturbation of bilevel problems

**Bibliographic data.** Antoniou, M., Sinha, A., Papa, G. *δ-perturbation of bilevel optimization problems: an error
bound analysis*. Operations Research Perspectives 13, 100315, 2024, doi:10.1016/j.orp.2024.100315. Open access,
CC BY 4.0.

**Evidence basis.** Read in full, all 20 pages, 30 Dec 2026: one cover page of the repository EconStor and pp. 1–19 of
the published version. File `antoniou2024_delta_perturbation_bilevel.pdf`, kept outside git. The text layer loses the
mathematical letters: pp. 3–18 were read as page images. Page numbers are the printed ones.

**Setting.**

| W2 | In the study |
|---|---|
| leader's x, follower's y | x_M, x_O |
| F(x, y), one objective, minimised | F with k = 1 |
| f(x, y), minimised by the follower | −Π |
| g(x, y) ≤ 0, the follower's constraints | x_O ∈ X_O(x_M) |
| φ(x) = min{f(x, y) : g(x, y) ≤ 0}, Ψ(x) its set of minimisers | −max Π(x_M, ·), BR_0(x_M) |
| k(x) = max{F(x, y) : g(x, y) ≤ 0, f(x, y) ≤ φ(x)} (p. 4) | worst F over BR_0(x_M) |

- Pessimistic problem, Eqs. (12)–(14), p. 4: min F(x, y) s.t. y ∈ argmax{F(x, y) : y ∈ Ψ(x)}, G(x, y) ≤ 0.
- **Perturbed pessimistic problem** (p. 4): the same leader's problem, with y ∈ argmin{f(x, y) − δF(x, y) : g(x, y) ≤ 0}
  and δ > 0. The follower likes, a little, what harms the leader. Optimistic: f + δF. The paper credits the idea to
  Molodtsov 1976 (p. 2).
- δ here weighs F in the follower's objective. It is not the tolerance δ of the study's P_{ε,δ}.
- Assumptions: all functions are continuous; Φ = {(x, y) : G(x, y) ≤ 0, g(x, y) ≤ 0} is closed and bounded; the
  follower's problem has a solution at every x (p. 5); the perturbed follower's problem has one solution only at every
  x (p. 4).
- Two slips in the definition of k(x): Table 1 (p. 4) prints f(x, y) ≥ φ(x), and p. 5 prints G(x, y) ≤ 0 in place of
  g(x, y) ≤ 0.

**Statements.** Let y^p ∈ argmin{f(x, y) − δF(x, y) : g(x, y) ≤ 0}, M = max_Φ F and m = min_Φ F (§3.1, pp. 5–6). No
statement has a number as a theorem.

1. **Follower's level**, Eqs. (25), (27), (28), p. 5: φ(x) ≤ f(x, y^p) ≤ φ(x) + δ[F(x, y^p) − k(x)] ≤ φ(x) + δ[M − m].
2. **Leader's level, order**, Eq. (26), p. 5, and p. 6: k(x) ≤ F(x, y^p) ≤ l(x), where
   l(x) = max{F(x, y) : g(x, y) ≤ 0, f(x, y) ≤ φ(x) + δ(M − m)}.
3. **The perturbed answer is a worst near-optimal answer** (p. 6, first display):
   F(x, y^p) = max{F(x, y) : g(x, y) ≤ 0, f(x, y) ≤ f(x, y^p)}.
4. **Leader's level, size**, Eq. (29), p. 6: F(x, y^p) − k(x) ≤ δλ[M − m], with λ the multiplier of the constraint
   f(x, y) ≤ φ(x). The bound comes from the first-order expansion l(x) − k(x) = δ(M − m)λ. The paper says of the
   boundedness of F, k and l: "it implies that λ will always be finite" (p. 6).
   **This is false in general** (*My checks*, item 4). The paper's own Table 7 contradicts a bound linear in δ.
5. Optimistic case (§3.2, p. 6, Eqs. (30)–(43)): the same bounds, by the same argument.
6. **Choice of δ** (p. 8): a few orders of magnitude smaller than the wanted accuracy, or than the values of F and f.
7. **Method** (§5.1, p. 7): nested differential evolution, a population-based search, on the perturbed problem.
   Populations of 50 at both levels, 30 generations above and 50 below (Table 3, p. 7).
8. **Numbers**, 6 test problems with 1 to 2 variables per level, 20 runs each, δ from 0.001 to 10, and also 0.0001 in
   one case (pp. 9–18).
   - Problem 5, the test problem mb_1_1_17 of record B2: pessimistic error of F 2.57 × 10⁻⁴ at δ = 0.001, 2.38 × 10⁻² at
     δ = 0.1 and 0.293 from δ = 5 on (Table 10, p. 18).
   - Problem 2, optimistic: median error of F 0.100 at δ = 0.001, 0.215 at δ = 0.01, 0.464 at δ = 0.1 (Table 7, p. 16).
   - Principal–agent problem, pessimistic: median error of F 2.09 × 10⁻² at δ = 0.001, 8.78 × 10⁻¹⁰ at δ = 0.5 and 7.57
     at δ = 1.5 (Table 4, p. 14). A δ that is too small also gives a worse result.
   - The text compares only the follower's level with its bound (p. 7, right column; p. 8, left column).

**What it does not cover.** No problem with a set of ε-best responses: such a set appears only in l(x). No other error
in f than −δF or +δF. No statement on existence, except that the pessimistic problem needs stronger assumptions than
the optimistic one (p. 4). No bound on the leader's decision x, and no uniformity in x. No noise and no costly
simulation. No constraint that holds at every best response: G(x, y) ≤ 0 is imposed at the selected answer only
(Eqs. (14) and (19), p. 4). Several leader objectives: future work (p. 8); the same authors treat them in the work that
record C reads as source 1.

**Use for the study (my reading).**
- Statement 3 links the two rules. With k = 1, the perturbed answer x_O^p ∈ argmax{Π(x_M, ·) + δF(x_M, ·)} is a worst
  ε′-best response for ε′ = max Π(x_M, ·) − Π(x_M, x_O^p), and ε′ ≤ δ(max F(x_M, ·) − min F(x_M, ·)) by statement 1.
- So the perturbed rule is a cheap form of the ε-rule: one maximisation per policy. The price: ε′ depends on x_M and is
  not chosen; one weight per objective is needed for k > 1; and G is not protected at the other ε-best responses.
- Do not cite Eq. (29) as an error bound. *My checks*, item 5, gives a bound with a growth condition on Π.
- W2 gives no rule for ε. Its advice on δ (statement 6) concerns a known function without noise.

## W3. Zemkoho 2016: ill-posed bilevel programs

**Bibliographic data.** Zemkoho, A. B. *Solving ill-posed bilevel programs*. Set-Valued and Variational Analysis 24(3),
423–448, 2016, doi:10.1007/s11228-016-0371-x (web search of 30 Dec 2026, metadata only).

**Evidence basis.** **The preprint was read**, in full, all 27 pages, 30 Dec 2026: Optimization Online, dated
31 December 2014. File `zemkoho2016_ill_posed_bilevel_preprint.pdf`, kept outside git. Pages 4–7, 12, 15, 17, 18, 21, 23
and 24 were also read as images. The published version was not read: its page numbers and its text can differ. Page
numbers below are those of the preprint.

**Setting.** A bilevel problem is *ill-posed* if the follower has several best responses for some x (p. 1).

| W3 | In the study |
|---|---|
| x ∈ X, y ∈ K(x) | x_M ∈ X_M, x_O ∈ X_O(x_M) |
| F(x, y), minimised by the leader; f(x, y), minimised by the follower | F; −Π |
| S(x) = argmin{f(x, y) : y ∈ K(x)}, Eq. (1.4), p. 2 | BR_0(x_M) |
| φ_o(x) = min{F(x, y) : y ∈ S(x)}, Eq. (1.7), p. 3 | k = 1: the best outcome over BR_0(x_M) |
| φ_p(x) = max{F(x, y) : y ∈ S(x)}, Eq. (1.9), p. 3 | k = 1: the worst outcome over BR_0(x_M) |
| 𝓕(x) = F(x, S(x)), Eq. (1.10), p. 4 | F(x_M, BR_0(x_M)) |

- Four problems: (P_o) min_X φ_o, optimistic; (P) min F(x, y) s.t. x ∈ X, y ∈ S(x), the usual optimistic form; (P_p)
  min_X φ_p, pessimistic; (P_s) min_X 𝓕, with sets as values.
- §2 assumes F, f continuously differentiable, X and K(x) closed, and φ_o, φ_p finite on X (p. 7).
- The leader's only constraint is x ∈ X.

**Statements.**

1. **The exact pessimistic problem can have no solution** (pp. 4–5; the example is from Lucchetti, Mignanego, Pieri
   1987). F(x, y) = x² + y², X = [−1, 1], S(x) = argmin{−xy : y ∈ [0, 1]}, Eq. (1.11). Then φ_p(x) = x² for x < 0, and
   φ_p(x) = x² + 1 for x ≥ 0. "Note that (P_p) has no optimal solution" (p. 5). (P_o) has the solution x = 0.
2. **The reason** (p. 5, from Dempe, Mordukhovich, Zemkoho 2012): even for smooth F, where S has several values, φ_o is
   in general only lower semicontinuous, and φ_p only upper semicontinuous.
3. **The pessimistic value as a limit of optimistic values** (p. 6, Eq. (1.13), from Molodtsov 1976). Let K(x) = K, let
   X and K be compact metric spaces, and let F, f be continuous on X × K. For θ, ε ≥ 0 let

       S^{θ,ε}(x) = {y ∈ K : f(x, y) − θF(x, y) ≤ min_{z∈K} (f(x, z) − θF(x, z)) + ε}.

   Then min_X min{F(x, y) : y ∈ S^{θ,ε}(x)} tends to the value of (P_p) for θ → 0⁺, ε → 0⁺ and a condition on the ratio.
   - The preprint prints θ/ε → 0⁺. **The condition must be ε/θ → 0** (*My checks*, item 7).
   - The paper cites Loridan and Morgan 1996 for the result under weaker hypotheses (p. 6). That paper confirms both
     points: tolerance over weight → 0, Proposition 8, p. 272 (record L4, W1; added 30 Dec 2026).
4. **Perturbed followers can mislead** (p. 3). For the follower's objective f + απ, with π = F or π = ‖y‖², the paper
   reports from Morgan and Patrone 2006 that the solutions are often far from the true one.
5. **Theorem 2.1** (pp. 7–8). (a) φ_o(x), φ_p(x) ∈ 𝓕(x) ∀x ∈ X. (b) If F(x, y) = a(x)ᵀy + b(x), and S(x) is convex
   wherever it has several elements, then 𝓕(x) = [φ_o(x), φ_p(x)].
6. **Theorem 2.2** (p. 8). x̄ is a local (global) solution of (P_o) ⟺ ∃z̄ ∈ 𝓕(x̄) : (x̄, z̄) is a local (global)
   solution of (P_s), that is, no z ∈ 𝓕(X ∩ U) has z < z̄ (Eq. (1.12), p. 5; U a neighbourhood of x̄, or everything).
7. **Theorem 2.3** (p. 10): a necessary condition for a local solution of (P_s), so of (P_o). It uses the coderivative
   of S, a generalised derivative of a set-valued map. S must be closed and locally bounded, with a qualification
   condition, Eq. (2.7).
8. **Several objectives** (§3, pp. 12–19). F has l₁ values and f has l₂ ≥ 2 values. S_wef(x) is the set of weakly
   efficient points of the follower: z̄ ∈ K(x) with f(x, z̄) − f(x, z) ∉ int ℝ^{l₂}₊ ∀z ∈ K(x).
   - The formula printed on p. 12 lacks the negation: it has ∈ in place of ∉.
   - A local solution is (x̄, z°) with z° ∈ 𝓕(x̄) = F(x̄, S_wef(x̄)) and (𝓕(X ∩ U) − z°) ∩ (−ℝ^{l₁}₊ ∖ {0}) = ∅ (p. 12).
     One good element of 𝓕(x̄) is enough: this is the optimistic side.
   - Theorem 3.1 (p. 13): l₁ = 1, l₂ ≥ 2: the equivalence of Theorem 2.2 holds, without a printed proof. For l₁, l₂ ≥ 2
     the link with the optimistic problem is left to later work, because it needs optimal value functions with sets as
     values (pp. 12–13).
   - Theorem 3.3 (p. 15) and Corollary 3.4 (p. 17): necessary conditions for l₁, l₂ ≥ 2. The corollary needs a follower
     problem that is convex in y, with inequality constraints and regularity conditions.
   - l₁ ≥ 2, l₂ = 1 is the study's case. The paper refers to Ye 2011 for it, in the form (P), optimistic (p. 18).
   - **No statement on several objectives concerns the pessimistic problem.**
9. **Method.** The paper gives no algorithm (p. 6). §4 solves the necessary condition of Theorem 2.3 by hand on three
   small examples (pp. 19–24). In Example 4.3, (P_o) has the solution x = 0 and (P_p) the solution x = 1, the two ends
   of the interval (p. 24).

**What it does not cover.** No existence theorem. No ε-best response in its own results: ε appears only in statement 3.
No error in f. No constraint G(x, y) ≤ 0 on both decisions. No noise and no simulation. For the pessimistic problem,
only the examples, statements 2, 3 and 5, and a reference to Dempe, Mordukhovich, Zemkoho 2014 for necessary conditions
(p. 5).

**Use for the study (my reading).**
- Statement 1 is the short citation for this fact: the exact pessimistic rule can have no solution, with smooth
  functions and compact sets. With ε-best responses the same example has a solution (*My checks*, item 6).
- Statements 6 and 8 separate two ways to minimise a map with sets as values. W3 compares single elements of the sets,
  and gets the optimistic problem. The study compares whole sets by ⊑, that is, by their worst elements. This is the
  pessimistic side, which W3 does not treat.
- Statement 3 gives a two-parameter form of the pessimistic rule. The study's BR_ε is simpler: it needs no weight on F.

## My checks

My own derivations, not from a source.

1. **W1, Theorem 3.5, needs the form of Remark 3.6.** The proof excludes sup g(x*, 𝒴(x*)) > 0 because x* is feasible
   (p. 368, last case). But x* is feasible for cl(IPB) only, that is, it is a limit of feasible points. Let
   X = Y = [0, 1], f(x) = x, g(x, y) = y, h(x, y) = xy. Then:

       𝒴(0) = [0, 1],   𝒴(x) = {0} ∀x ∈ (0, 1],   feasible region of IPB = (0, 1],   x* = 0,   cl(IPB) = 0,
       sup g(0, 𝒴(0)) = 1 ≠ 0,   𝒴_ε(x) = {y ∈ [0, 1] : xy < ε} ⊋ {0} ⟹ sup g(x, 𝒴_ε(x)) > 0 ∀x ∈ X ∀ε > 0.

   So every hypothesis holds as printed, IPB(ε) is infeasible ∀ε > 0, and lim IPB(ε) = +∞ ≠ 0. Corollary 3.7 fails too.
   If x* is a limit of Slater points, the paper's proof is complete. A web search of 30 Dec 2026 found no erratum.

2. **With ≥, Q_ε need not be closed.** Let X_M = X_O = [0, 1], ε = 1, G(x, y) = y − 1/2, Π(x, y) = −2y for y ≤ 1/2 and
   Π(x, y) = −1 − x(y − 1/2) for y ≥ 1/2 (the Π of record C2, *My checks*, item 2). Then:

       BR_1(0) = [0, 1],   BR_1(x) = [0, 1/2] ∀x ∈ (0, 1]   ⟹   Q_1 = (0, 1],
       B̃R_1(x) = [0, 1/2) ∀x ∈ [0, 1]   ⟹   the strict feasible set is [0, 1].

   With F(x, y) = x, P_1 = ∅ although Q_1 ≠ ∅ and Π, F, G are jointly continuous.

3. **The number τ of W1, Algorithm 1.** Let X_O(x_M) = X_O be compact, Π and G jointly continuous, ε > 0. Then

       G(x_M, x_O) ≤ 0 ∀x_O ∈ B̃R_ε(x_M)
         ⟺ min{Π(x_M, x_O) − max Π(x_M, ·) + ε, G(x_M, x_O)} ≤ 0 ∀x_O ∈ X_O
         ⟺ τ(x_M) ≤ 0,

   and τ is continuous, as a maximum over a compact set of a jointly continuous function. So {τ ≤ 0} is closed, which
   is W1, Proposition 3.1.

4. **W2, Eq. (29): λ can be infinite.** No y satisfies f(x, y) < φ(x), so the constraint f(x, ·) ≤ φ(x) never has a
   Slater point, and a finite multiplier need not exist.
   - At a fixed x: let f(x, y) = y⁴ and F(x, y) = y on [−1, 1]. Then φ = 0, k = 0, M − m = 2, y^p = (δ/4)^{1/3}, and

         F(x, y^p) − k(x) = (δ/4)^{1/3},   (δ/4)^{1/3} ≤ 2δλ ⟺ λ ≥ (δ/4)^{1/3}/(2δ) → ∞ as δ → 0.

   - For the value of the whole problem: W2's Problem 2 (Table 5, p. 15), F = x − y, f = xy²/2 − yx³ on [−1, 1]²,
     optimistic. For x ∈ [−δ^{1/3}, 0), y = −1 minimises f(x, ·) and y = 1 minimises f(x, ·) + δF(x, ·). So the
     perturbed value is −1 − δ^{1/3} for δ ≤ 1, and the exact value is −1. The medians of Table 7 (p. 16) are δ^{1/3}:
     0.0464, 0.100, 0.171, 0.215, 0.368, 0.464, 0.794 and 1.00 for δ = 0.0001, 0.001, 0.005, 0.01, 0.05, 0.1, 0.5 and 1.
   - M and m must be taken over {g ≤ 0}, not over Φ, because y^p need not satisfy G ≤ 0. Example: y ∈ [0, 1], f = cy,
     F = y, G = y − 1/10, δ = 2c, c > 0. Then y^p = 1 and f(y^p) − φ = c > δ(M − m) = c/5, against Eq. (28).

5. **A bound that holds, under a growth condition.** Let Ψ(x) be compact, F(x, ·) L-Lipschitz, c > 0, q ≥ 1, and

       f(x, y) − φ(x) ≥ c · dist(y, Ψ(x))^q   ∀y with g(x, y) ≤ 0.

   Let y′ be a point of Ψ(x) nearest to y. Then, with k(x) = max F(x, Ψ(x)):

       f(x, y) ≤ φ(x) + ε ⟹ ‖y − y′‖ ≤ (ε/c)^{1/q} ⟹ F(x, y) ≤ k(x) + L(ε/c)^{1/q},
       c‖y^p − y′‖^q ≤ δ[F(x, y^p) − F(x, y′)] ≤ δL‖y^p − y′‖ ⟹ F(x, y^p) ≤ k(x) + L(δL/c)^{1/(q−1)} if q > 1.

   - With k objectives of constants L_j: F(x_M, BR_ε(x_M)) ⊑ F(x_M, BR_0(x_M)) + (ε/c)^{1/q}(L_1, …, L_k).
   - Item 4 has q = 4 and c = L = 1. The worst outcome over the ε-set is then exactly ε^{1/4}.
   - So the error is of order ε^{1/q}. A flat profit (large q or small c) gives a large error. Record L3 (W2, *Use for
     the study*) has the case q = 1.

6. **The two examples of W3 without a solution, with ε-best responses.** Computed by hand and on grids.

   | Example of W3 | ε = 0 | ε-best responses |
   |---|---|---|
   | (1.11), pp. 4–5 | infimum 0, not attained; φ_p(0) = 1 | solution x = −√ε, value 2ε, ∀ε ∈ (0, 1/2) |
   | 4.2, pp. 20–22 | infimum 2, not attained; φ_p(2) = 8 | solution x = 2 + √ε, value 2 + 2√ε, ∀ε ∈ (0, 4] |

   - Existence comes back for ε > 0, and the values converge to the infima. The rate depends on the problem: ε or √ε.
   - The solutions converge to x = 0 and x = 2. Under the exact rule these are bad policies: their values are 1 and 8,
     and the infima are 0 and 2.

7. **The ratio in W3, Eq. (1.13).** Let K(x) = K, y ∈ S^{θ,ε}(x), y′ ∈ S(x), θ > 0. Then

       f(x, y) − θF(x, y) ≤ f(x, y′) − θF(x, y′) + ε,   f(x, y′) ≤ f(x, y)   ⟹   F(x, y) ≥ F(x, y′) − ε/θ.

   With M, m the maximum and minimum of F on X × K, and W2, statement 2, for δ = θ:

       φ_p(x) − ε/θ ≤ min F(x, S^{θ,ε}(x)) ≤ max{F(x, y) : y ∈ K, f(x, y) ≤ min f(x, K) + θ(M − m)}.

   By item 9, both bounds tend to the pessimistic value for θ → 0 and ε/θ → 0. With the printed ratio the limit is
   wrong: f = 0 and F(x, y) = y on K = [0, 1] give φ_p = 1, but min F(x, S^{θ,ε}(x)) = max{0, 1 − ε/θ} = 0 ∀ε ≥ θ.

8. **An error in the profit.** Let Π̂(x_M, ·) be continuous with |Π̂(x_M, x_O) − Π(x_M, x_O)| ≤ η ∀x_O ∈ X_O(x_M). Let
   B̂R, Ô, Q̂ be BR, O, Q with Π̂ in place of Π, and with F and G exact. Then ∀ε ≥ 0:

       BR_ε(x_M) ⊆ B̂R_{ε+2η}(x_M),   B̂R_ε(x_M) ⊆ BR_{ε+2η}(x_M),
       O_ε(x_M) ⊑ Ô_{ε+2η}(x_M) ⊑ O_{ε+4η}(x_M),
       Q_{ε+4η} ⊆ Q̂_{ε+2η} ⊆ Q_ε   if the bound holds ∀x_M ∈ X_M.

   - The first inclusion uses the bound only on BR_ε(x_M) and at one maximiser of Π̂(x_M, ·).
   - W2, Eq. (28), is the second inclusion for ε = 0 and Π̂ = Π + δF. A constant shift of Π̂ changes no best response,
     so 2η = δ(M − m).
   - BR_0(x_M) ⊆ B̂R_ε(x_M) ∀ε ≥ 2η. Record D3 (R8) has the first inclusion, and record L3 (W2) has both.

9. **The limit ε → 0 for the study's problem.** Let (A) hold, let G(x_M, ·) be continuous, and 𝟙 = (1, …, 1). At a
   fixed x_M the sets BR_ε(x_M) are compact and decrease to ⋂_{ε>0} BR_ε(x_M) = BR_0(x_M). So ∀κ > 0 ∃ε̄ > 0
   ∀ε ∈ (0, ε̄]:

       O_0(x_M) ⊑ O_ε(x_M) ⊑ O_0(x_M) + κ𝟙,
       max G_j(x_M, BR_0(x_M)) < 0 ∀j ⟹ x_M ∈ Q_ε.

   - This is W1, Lemma 3.3, for k objectives and for X_O(x_M) that depends on x_M.
   - For k = 1 let v_ε = inf{max F(x_M, BR_ε(x_M)) : x_M ∈ Q_ε}. Since Q_ε ⊆ Q_0, v_0 ≤ v_ε. So v_ε → v_0 if v_0 is the
     infimum over the policies with max G_j(x_M, BR_0(x_M)) < 0 ∀j. This is W1, Theorem 3.5 in the form of Remark 3.6,
     without compactness of X_M, continuity in x_M or independence.
   - Without a strict margin the limit can fail (W1, Example 3.8, p. 369). No rate follows (item 6).
   - For k = 1 without G, the limit is published: Loridan and Morgan 1996, Proposition 5, pp. 269–270 (record L4, W1;
     added 30 Dec 2026).

10. **Existence for k objectives with the strict set.** Let X_M and X_O be compact metric spaces, X_O(x_M) = X_O ∀x_M,
    Π, F, G continuous on X_M × X_O, and ε > 0. Let

        Q̃_ε = {x_M : G(x_M, x_O) ≤ 0 ∀x_O ∈ B̃R_ε(x_M)} ≠ ∅,   Ã(x_M) = cl F(x_M, B̃R_ε(x_M)),
        x ≼ x′ ⟺ Ã(x) ⊑ Ã(x′).

    Then ∀x̄ ∈ Q̃_ε ∃x ≼ x̄ : x is ≼-minimal in Q̃_ε.
    - Let x_n → x and y ∈ B̃R_ε(x). x ↦ max Π(x, ·) is continuous, so y ∈ B̃R_ε(x_n) for n large (the step of W1,
      Proposition 3.1).
    - G(x_n, y) ≤ 0 for n large ⟹ G(x, y) ≤ 0. So Q̃_ε is closed, and compact.
    - Ã(x_n) ⊑ Ã(x̄) ∀n ⟹ F(x_n, y) ∈ Ã(x̄) − ℝ^k_+ for n large ⟹ F(x, y) ∈ Ã(x̄) − ℝ^k_+, which is closed. So
      {x : x ≼ x̄} is closed ∀x̄.
    - A chain in Q̃_ε has a lower bound, by compactness. Zorn's lemma gives the claim.
    - Record L3 (W3, *Use for the study*) has the same claim, derived separately, for X_O(·) continuous. This closes the
      open item 4 of record C2, *My checks*.
    - ≥ against >: ∀ε′ > ε : Q̃_{ε′} ⊆ Q_ε ⊆ Q̃_ε. Also BR_ε = ⋂_{ε′>ε} BR_ε′ and B̃R_ε = ⋃_{ε′<ε} BR_ε′. So ≥ fits an
      error of the profit that tends to 0 (item 8, η → 0), and > fits limits in x_M.

## Checks by the main session (30 Dec 2026)

- W1, checked in the PDF: the ε-approximation with the strict set and Proposition 3.1 (p. 365); Theorem 3.5, Remark 3.6
  and Corollary 3.7 (p. 368). Correct as recorded.
- W2, checked in the PDF: Eq. (29) and its use (p. 6); Table 7 (p. 16). Correct as recorded.
- W3, checked in the preprint: Eq. (1.13) and the ratio after it (p. 6). Correct as recorded.
- *My checks*, items 8 and 10, repeated by hand. Item 8: each inclusion follows from |Π̂ − Π| ≤ η, used once for the
  maximum and once for the point. Item 10: the sets {x : x ≼ x̄} are closed in the compact Q̃_ε, so a chain has a lower
  bound, and Zorn's lemma applies. Both are correct.

## Answer for the main agent

"Item n" means *My checks*, item n: my derivation, not a source. H stands for: X and Y are compact, Y(x) = Y ≠ ∅ ∀x,
f, g and h are continuous, and one policy is feasible.

**(a) Existence.**

| Rule | A solution exists under | Where |
|---|---|---|
| ε = 0 | H and h(x, y) = h₁(x) + h₂(y) | W1, Theorem 2.1, p. 359 |
| ε > 0, strict ε-set, k = 1 | H | W1, Proposition 3.1, p. 365 |
| ε > 0, strict ε-set, k ≥ 1 | H, for Π, F and G | item 10; record L3 |
| ε > 0, ε-set with ≥ | no theorem: Q_ε need not be closed, P_ε can be empty | item 2 |
| P_{ε,δ}, ε-set with ≥ | (A), Q_ε ≠ ∅, every F_j bounded below | `scoping.tex`, *Target*; record L1 |

- No row needs convexity. For ε = 0, smooth functions and compact sets are not enough (W3, example (1.11), pp. 4–5),
  and the study's profit is not of the form h₁ + h₂.
- If Y depends on x, the feasible region for the ε-set is not closed in general (W1, p. 366).
- W1 to W3 do not contain the claim on P_{ε,δ}: none has a tolerance on the leader's objectives. The claim asks nothing
  of X_M, and no continuity in x_M. **Recommendation: keep ≥ and δ.**

**(b) The limit ε → 0.**
- *One policy.* The ε-best responses approach the best responses, and the worst constraint value converges (W1, Lemmas
  3.2 and 3.3, pp. 366–367). Item 9 gives this for k objectives, and for X_O(x_M) that depends on x_M.
- *Optimal value, k = 1.* It tends to the value of the exact problem with a closed feasible region, if an optimal x* is
  a limit of policies with g < 0 at all their best responses (W1, Theorem 3.5 with Remark 3.6, p. 368; item 1).
- *Solutions.* They can tend to a policy that is bad under the exact rule (item 6).
- *Error bound.* None that can choose ε. W1 gives no rate, and its test mb_1_1_05 has an error of 0.0327 at ε = 0.001
  (Table 5.1, p. 375). W2, Eq. (29) (p. 6), is false in general (item 4). A valid bound needs a growth condition on the
  profit, with constants that the study does not know (item 5).
- *So ε is a modelling choice.* W1 (p. 365) gives two meanings: the leader knows the follower's problem only in part, or
  the follower does not optimise exactly. I recommend reporting the front for two values of ε.

**(c) An error in the follower's objective.**
- W2 treats one error only, −δF, which the analyst chooses. At a fixed x, the follower then loses at most δ(M − m), with
  M and m the extreme values of F over the follower's set (Eq. (28), p. 5; item 4). The leader's outcome lies between
  the worst ones over BR_0 and over BR_{δ(M−m)} (p. 6). W2 gives no valid bound on the difference (item 4).
- For an unknown error of at most η in the profit (item 8), the set B̂R_{ε+2η} of the model contains every true ε-best
  response, and B̂R_ε contains every true best response if ε ≥ 2η. **So take ε at least twice the error of the profit
  model near its maximum.** F and G can still change much more than η (items 4 and 5).
- W1 to W3 have no theorem on the stability of the leader's policy. Record L3 (W3, Proposition 3.3) has one at a fixed
  ε; it needs a convex set Y and a follower's objective that is strictly quasiconvex in y, among other hypotheses.

**(d) Methods.**
- W1: a master problem that receives the most critical response at each step (Algorithm 1, p. 371). W2: nested
  differential evolution (p. 7). W3: necessary conditions, solved by hand (p. 19). All need known functions that are
  cheap to evaluate, so none applies to the simulation as it is.
- Two parts can run on the Gaussian processes. W1's subproblem gives one number per policy, τ(x_M). Its sign decides
  feasibility for the strict ε-set, and it is continuous in x_M (item 3), while the largest G over BR_ε can jump
  (item 2). W2's perturbed follower gives a worst near-best response with one maximisation, for k = 1 (p. 6).

**(e) Constraints at every ε-best response.** W1 treats exactly this: g(x, y) ≤ 0 at every best response (p. 353), and
at every ε-best response (p. 365). Cite W1 for Q_ε. W2 imposes G at the selected answer only (Eqs. (14) and (19), p. 4).
W3 has constraints on x only.

**(f) Several objectives.** W3, §3 (pp. 12–19), treats a follower with several objectives, with the optimistic rule
only: a solution is one element of the set of outcomes (p. 12). For the study's case, several leader objectives and
one profit, it refers to Ye 2011, optimistic too (p. 18). W1 and W2 have one leader objective; W2 names several as
future work (p. 8). None of the three compares sets of worst outcomes: the study's rule for k > 1 is not in them.

## Statements that the study may cite

H is defined in *Answer for the main agent*. "–" means that the statement needs no condition.

| Statement | Location | Conditions to keep |
|---|---|---|
| The leader's constraint holds at every best response | W1, (PB), p. 353 | – |
| The usual worst-case objective is a special case of it | W1, Eq. (1.1), pp. 353–354 | – |
| The ε-approximation, and the two meanings of ε | W1, IPB(ε), p. 365 | strict ε-set |
| ε = 0: a solution need not exist | W1, Theorem 2.1, p. 359; W3, (1.11), pp. 4–5 | – |
| ε > 0: the feasible region is closed | W1, Proposition 3.1, p. 365 | H; strict ε-set |
| So a solution exists if one policy is feasible | W1, p. 369, summary | the same |
| The feasible region can fail to be closed if Y depends on x | W1, p. 366 | – |
| Convergence for ε → 0 at a fixed x | W1, Lemmas 3.2 and 3.3, pp. 366–367 | H; no rate |
| Convergence of the optimal value | W1, Theorem 3.5, Remark 3.6, p. 368 | H; x* a limit of Slater points |
| Without the Slater points it can fail | W1, Example 3.8, p. 369 | – |
| The perturbed follower loses at most δ(M − m) | W2, Eq. (28), p. 5 | fixed x; M, m over {g ≤ 0} |
| Order of the exact, perturbed and ε-worst outcomes | W2, Eq. (26), p. 5; p. 6 | the same |
| A best element of the outcome sets ⟺ optimistic solution | W3, Theorem 2.2, p. 8 | one leader objective |

The pages of W3 are those of the preprint. Take the page of the published version before a citation.

**Do not cite as printed:**
- W1, Theorem 3.5 and Corollary 3.7 (p. 368), without the form of Remark 3.6 (item 1).
- W2, Eq. (29) (p. 6), as an error bound (item 4).
- W3, the ratio after Eq. (1.13) (p. 6) (item 7), and the formula of weak efficiency (p. 12). The published version may
  print them correctly.

## Leads not read

In brackets: where the lead was found. "Item n" means *My checks*, item n. Read since then, on 30 Dec 2026, in record
L4: Loridan, Morgan 1996, *Weak via strong Stackelberg problem: new results*; Lignola, Morgan 2017, *Inner
regularizations and viscosity solutions for pessimistic bilevel optimization problems*.

- **Lignola, Morgan 1995**, *Topological existence and stability for Stackelberg problems*, J. Optim. Theory Appl. 84,
  145–169 (W2, ref. [54]). Question (c): the stability of the solutions. Record L3 (W3) reports results of it from a
  survey.
- **Henke, Lefebvre, Schmidt, Thürauf 2025**, *On coupling constraints in pessimistic linear bilevel optimization*,
  arXiv:2503.01563 (web search of 30 Dec 2026, title only). Question (e): leader's constraints that depend on the
  follower's answer.
- **Červinka, Matonoha, Outrata 2013**, *On the computation of relaxed pessimistic solutions to MPECs*, Optim. Methods
  Softw. 28, 186–206 (W3, ref. [43], p. 5). An MPEC is a mathematical program with equilibrium constraints. Question
  (d): a numerical method for the pessimistic rule.
- **Zemkoho 2016, the published version**, doi:10.1007/s11228-016-0371-x (web search of 30 Dec 2026: open access). The
  ratio after Eq. (1.13), and the page numbers for a citation.
- **Loridan, Morgan 1989**, *ε-regularized two-level optimization problems: approximation and existence results*,
  Lecture Notes in Mathematics 1405, 99–113 (W1, ref. [48], p. 369). An early source of the ε-regularised pessimistic
  problem. Record L3 (W3) reports its hypotheses from a survey.
- **Molodtsov 1976**, *The solution of a class of non-antagonistic games*, USSR Comput. Math. Math. Phys. 16(6), 67–72
  (W1, ref. [66]; W2, ref. [63]; W3, ref. [33], which gives pp. 1451–1456). The origin of W2's perturbed follower.
- **Lucchetti, Mignanego, Pieri 1987**, *Existence theorems of equilibrium points in Stackelberg games with
  constraints*, Optimization 18, 857–866 (W1, ref. [50]; W2, ref. [68]; W3, ref. [30]). Examples without a solution, and
  existence if the best responses are lower semicontinuous.
- **Dempe 2002**, *Foundations of Bilevel Programming*, Kluwer (W1, ref. [24]; W3, ref. [7]). Section 3.3: an
  independent problem without a solution. Theorem 5.3: existence.
- **Ye 2011**, *Necessary optimality conditions for multiobjective bilevel programs*, Math. Oper. Res. 36(1), 165–184
  (W3, ref. [49], p. 18). Question (f): several leader objectives and one follower objective, optimistic rule.
