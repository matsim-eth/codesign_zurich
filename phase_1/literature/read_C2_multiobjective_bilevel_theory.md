# Reading record C2: multi-objective bilevel theory: set orders, coupled constraints and tie rules

Status (22 Dec 2026): done. Access checked for all eight works of the prompt; none has an open HTML full text (see
*Works chosen*). Read in full: work 3 (Deb et al. 2023, from the downloaded preprint, a PDF; entry under *Entries from
the downloaded PDFs*). Not read: works 1, 2 and 5–8 (*Needs a download*). Read instead, as open substitutes: S1 (Som
et al. 2025, in full), S2 (Besançon et al. 2024, in part: abstract, §1, §2, §6, §7), S3 (Liu et al. 2018, in full).
No browser page entered this record: the one tab opened was refused and closed. The main session checked items 2 and
3 of *My checks* and load-bearing claims of S1, S2 and S3 in the sources: section *Checks by the main session (22 Dec
2026)*. Updated 29 Dec 2026 (Jira ZRT-81, review of pull request #6): *The study's problem* names the assumption (A)
and says where the scoping states it. Updated 30 Dec 2026 (Jira ZRT-35): work 4, Wiesemann et al. 2013 and Zemkoho
2016 are read in record L2, Caruso et al. 2020 and Hamel, Löhne 2018 in record L3. The points of this record that they
settle are corrected at their place, with this date.

- Topic: the theory behind the study's best-response rule (decision 1 of 11 Dec 2026): the pessimistic ε-rule
  with several leader objectives, set orders between sets of outcomes, existence of solutions, a leader
  constraint that must hold for every follower answer, and rules between the optimistic and the pessimistic one.
- Rules of this record: every fact has its location; each work has its evidence basis; "my reading" marks my own
  judgement.

## The study's problem, in the terms of this record

From `phase_1/scoping.tex`, section *Target* (read 22 Dec 2026). The text cited here is that of commit f92454928
(21 Dec 2026), lines 47–87.

- Leader: the municipality, x_M ∈ X_M. Follower: the robotaxi operator, x_O ∈ X_O(x_M) ⊆ X_O. Profit
  Π : 𝒟 → ℝ, objectives F : 𝒟 → ℝ^k (minimised), constraints G : 𝒟 → ℝ^h, with 𝒟 = {(x_M, x_O) : x_O ∈ X_O(x_M)}.
- Assumption (A): ∀x_M ∈ X_M, X_O(x_M) is non-empty and compact, and Π(x_M, ·) and F(x_M, ·) are continuous. The
  scoping states (A) in section *Target*, lines 53–54, since commit f92454928. On 29 Dec 2026, (A) is on the branches
  `ZRT-69-polish` and `ZRT-66-test-game` and on the branches built on them, not on `cmdp_codesign` or on the branch of
  this record. This record states (A) itself, so that it holds whatever the order of the merges.
- Orders: ≤ componentwise; a ≺ b ⟺ a ≤ b ∧ a ≠ b; for 𝒜, ℬ ⊆ ℝ^k, 𝒜 ⊑ ℬ ⟺ ∀a ∈ 𝒜 ∃b ∈ ℬ : a ≤ b, and
  𝒜 ⊏ ℬ ⟺ 𝒜 ⊑ ℬ ∧ ℬ ⋢ 𝒜.
- BR_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) ≥ max Π(x_M, ·) − ε}, with ε ≥ 0.
- W_ε(x_M) = {x_O ∈ BR_ε(x_M) : ∄x′_O ∈ BR_ε(x_M), F(x_M, x_O) ≺ F(x_M, x′_O)}; O_ε(x_M) = F(x_M, W_ε(x_M)).
- Q_ε = {x_M ∈ X_M : G(x_M, x_O) ≤ 0 ∀x_O ∈ BR_ε(x_M)}.
- P_ε = {x_M ∈ Q_ε : ∄x′_M ∈ Q_ε, O_ε(x′_M) ⊏ O_ε(x_M)}: the target.
- Π, F and G are expected values over the seed; one MATSim run gives one noisy sample of them.
- Terms used below. OA: open access. DOAJ: Directory of Open Access Journals. DNB: Deutsche Nationalbibliothek,
  the German national library. HEAD request: an HTTP request for the headers of a file, with its size, but not
  the file.

## Works chosen

The eight works of the prompt, with the access found on 22 Dec 2026. None has an open HTML full text. Three open
HTML works were read in their place, as substitutes, because they answer the same questions (S1–S3).

| Work | Access found | Status |
|---|---|---|
| 1. Pilecka 2016, dissertation, TU Bergakademie Freiberg | print only: ix + 123 pp.; Deutsche Nationalbibliothek (DNB) record with a table of contents only; no repository copy found | not read; substitute S1 |
| 2. Mejía-de-Dios et al. 2023, IEEE TSMC 53(9) | IEEE Xplore 10121701 only; the browser pane refused the site ("not approved for tool access") | not read |
| 3. Deb et al. 2023, IEEE TEVC 27(3) | IEEE Xplore 9766417; open preprint PDF on the second author's page | read in full from the downloaded preprint (PDF round) |
| 4. Antoniou, Sinha, Papa 2024, Oper. Res. Perspect. 13 | ScienceDirect, OA; HTTP 403 to scripts; open copy in the repository EconStor | read in full on 30 Dec 2026: record L2, W2 |
| 5. Mersha and Dempe 2006, Appl. Math. Comput. 180(1) | ScienceDirect (ETH licence); not tried beyond the DOI | not read; substitute S2 for the coupled constraint |
| 6. Cao and Leung 2002, EJOR 140(1) | ScienceDirect (ETH licence) | read in full on 30 Dec 2026: record L5, W2 |
| 7. Eichfelder 2008, Springer, Chapter 7 | Springer chapter PDF, served under the ETH licence | not read |
| 8. Gebhardt and Jahn 2009, Pac. J. Optim. 5(3) | publisher's site with an invalid security certificate; no open copy found | not read |
| S1. Som, Thirumulanathan, Dutta 2025, Ann. Oper. Res. | arXiv HTML 2510.20631v1 | read in full |
| S2. Besançon, Anjos, Brotcorne 2024, J. Glob. Optim. 90(4) | arXiv HTML 1908.04040v11 | read in part |
| S3. Liu, Fan, Chen, Zheng 2018, Int. J. Comput. Intell. Syst. 11(1) | publisher's HTML, OA | read in full |

## Entries

### S1. Som, Thirumulanathan, Dutta 2025: bilevel programmes seen through set-valued optimisation (substitute for Pilecka 2016)

**Bibliographic data.** Som, K., Thirumulanathan D, Dutta, J. (2025). *Bilevel programming problems: a view
through set-valued optimization*. Annals of Operations Research, doi:10.1007/s10479-025-06589-6. Preprint
arXiv:2510.20631v1, 23 Oct 2025, licence CC BY 4.0. Read as a substitute for Pilecka 2016: it cites the
thesis as its reference [4] (dated 2015 there) and states the thesis's standing assumptions.

**Evidence basis.** Read in full: arXiv HTML v1 (`https://arxiv.org/html/2510.20631v1`), 22 Dec 2026: abstract,
§1–§4, declarations, references. Figures 1–3 (game trees) are images: captions only. The journal version was
not read.

**Problem (§2, Eqs. (1)–(2)).** One leader objective F : 𝒳 × 𝒴 → ℝ on normed spaces. The follower's global
solution set ψ(x) = argmin{f(x, y) : y ∈ K(x)} is assumed non-empty for every x ∈ X (§2). No leader constraint on
y, no ε, no noise, no simulator.

**Definitions (§2).**
- F_o(x) = inf_{y∈ψ(x)} F(x, y) (Eq. (4)) and F_p(x) = sup_{y∈ψ(x)} F(x, y) (Eq. (5)). The values need not be
  attained (§2, after Eq. (5)).
- x* is a global real pessimistic solution if F_p(x) ≥ F_p(x*) ∀x ∈ X (Definition 5). Real optimistic:
  the same with F_o (Definition 1). (x*, y*) is a global standard optimistic solution if y* ∈ ψ(x*) and
  F(x, y) ≥ F(x*, y*) ∀(x, y) ∈ Graph ψ (Definition 3).
- Set-valued formulation (Eq. (20)): minimise F(x, ψ(x)) := {F(x, y) : y ∈ ψ(x)} over x ∈ X. The authors credit
  it to Dutta and Dempe 2006 (their ref. [11]) and Dutta 2017 (ref. [2]).
- Set orders, for a non-empty closed convex pointed cone C (§2, after Definition 7):
  A ≤^l_C B ⟺ A + C ⊇ B, and A ≤^u_C B ⟺ B − C ⊇ A. Both are preorders, not partial orders.
- Definition 8 (from Kuroiwa 1998, ref. [32]): x⁰ ∈ S is a global u-minimal solution of min_{x∈S} G(x) if
  ∀x ∈ S : G(x) ≤^u_C G(x⁰) ⟹ G(x⁰) ≤^u_C G(x). l-minimal: the same with ≤^l_C. Definition 9: the local
  versions, on S ∩ B(x⁰, ε).

**Results (§3).** All with C = ℝ_+, that is, one leader objective.
- Proposition 11: every global (local) u-minimal solution of (20) is a global (local) real pessimistic solution.
  The converse holds when F(x, ψ(x)) is closed ∀x ∈ X. The same holds for l-minimal and real optimistic.
- Example 8: without closedness the converse fails (0 and 1 are global real optimistic, only 1 is l-minimal).
- Theorem 15: let Q̂ ≠ ∅ be the set of global real pessimistic solutions and
  T̂ = {x ∈ Q̂ : ∃y ∈ ψ(x), F_p(x) = F(x, y)}. If Q̂ ∖ T̂ = ∅, every x ∈ Q̂ is global u-minimal. If Q̂ ∖ T̂ ≠ ∅,
  every x ∈ Q̂ ∖ T̂ is global u-minimal and no x ∈ T̂ is. Theorem 16: a local version, stated without proof.
- Propositions 9 and 12, Theorems 13 and 14: the optimistic counterparts. A global standard optimistic solution
  gives a global l-minimal solution and a global vector solution (Proposition 9).
- Theorem 8: f jointly continuous, K continuous with non-empty compact values, F lower semicontinuous ⟹ the
  standard and the real optimistic formulations have corresponding solutions, locally and globally. The proof
  uses Berge's maximum theorem (Theorem 7).
- No existence theorem for the pessimistic problem: Theorem 15 assumes Q̂ ≠ ∅ (my check of §3).
- The authors' conclusion: l-minimal and u-minimal solutions are tied to the real optimistic and the real
  pessimistic solutions; the set-valued formulation "may not hold any bigger advantage" (abstract; §4).

**What it carries about Pilecka 2016** (secondary, §2, paragraph after Eq. (20)). The thesis studies the
set-valued formulation (20) with F and f continuous and ψ(x) compact. The paper states none of the thesis's
results. It does not say whether the thesis has several leader objectives; record C (source 7, Eichfelder 2019,
p. 11) says it has a vector-valued upper level.

**Budget and results.** None: a theory paper.

**For us (my reading).**
- The study's ⊑ is the u-type order of the paper with C = ℝ^k_+: 𝒜 ⊑ ℬ ⟺ 𝒜 ⊆ ℬ − ℝ^k_+. The condition of P_ε,
  ∄x′_M ∈ Q_ε with O_ε(x′_M) ⊏ O_ε(x_M), is Definition 8(ii) with S = Q_ε and G = O_ε. So P_ε is the set of
  global u-minimal solutions in Kuroiwa's set-relation approach. Decision 1 uses an established set order.
- O_ε(x_M) = Max F(x_M, BR_ε(x_M)), the maximal points in the componentwise order. Under (A),
  BR_ε(x_M) is non-empty and compact, so A := F(x_M, BR_ε(x_M)) is compact. Every point of a compact A ⊂ ℝ^k is
  ≤ some maximal point of A. So O_ε(x_M) ⊑ A and A ⊑ O_ε(x_M). Hence P_ε does not change if O_ε(x_M) is replaced
  by A. For the search, this means: an estimate of W_ε(x_M) only needs to ⊑-cover the outcomes of BR_ε(x_M).
- With k = 1 and ψ = BR_ε, A is compact, hence closed, so Proposition 11 applies: P_ε is the set of pessimistic
  solutions of the ε-best-response problem over Q_ε. The paper takes S = X; its proof uses no property of X, so
  S = Q_ε works the same.
- Limits: one leader objective; no constraint G; no ε; no noise; no existence result. It does not solve the study's
  problem. It confirms the formal shape of decision 1 for k = 1.

### S2. Besançon, Anjos, Brotcorne 2024: near-optimal robust bilevel optimisation (substitute for the coupled constraint)

**Bibliographic data.** Besançon, M., Anjos, M. F., Brotcorne, L. (2024). *Robust bilevel optimization for
near-optimal lower-level solutions*. Journal of Global Optimization 90(4), 813–842,
doi:10.1007/s10898-024-01422-z (journal data from the publisher's record, not read). Preprint arXiv:1908.04040v11,
12 Jul 2024 (v1: 12 Aug 2019), arXiv non-exclusive licence. Read as a substitute for Mersha and Dempe 2006: it
treats leader constraints that must hold for every near-optimal follower answer, as the study's Q_ε.

**Evidence basis.** Read in part: arXiv HTML v11 (`https://arxiv.org/html/1908.04040v11`), 22 Dec 2026:
abstract, §1, §2 (whole), §6 (all subsections), §7, references. Not read: §3–§5 (single-level reformulations by
duality for a convex or linear lower level, the extended formulation, the algorithms, Proposition 5). Figures are
images: captions only.

**Problem (§2, Eqs. (1)–(3)).** One leader objective F(x, v); leader constraints G_k(x, v) ≤ 0, k ∈ ⟦m_u⟧; the
follower solves min_y {f(x, y) : g(x, y) ≤ 0} with optimal value φ(x) (Eq. (2)). The lower level is assumed
feasible and bounded for every feasible x (§2). Known functions; no noise; no simulator.

**Definitions (§2).**
- Near-optimal set: 𝒵(x; δ) = {y : g(x, y) ≤ 0, f(x, y) ≤ φ(x) + δ}.
- NRB, the near-optimal robust bilevel problem (Eq. (3)): min_{x,v} F(x, v) s.t. G_k(x, v) ≤ 0, f(x, v) ≤ φ(x),
  g(x, v) ≤ 0, x ∈ 𝒳, and G_k(x, z) ≤ 0 ∀z ∈ 𝒵(x; δ) ∀k (constraint (3e)). The objective is taken at the
  optimistic answer v; only the constraints are protected.
- C-NRB (Eq. (4)): min τ s.t. F(x, z) ≤ τ and G_k(x, z) ≤ 0 ∀z ∈ 𝒵(x; δ) ∀k: objective and constraints are both
  protected. Then opt(B) ≤ opt(NRB) ≤ opt(C-NRB), with (B) the optimistic problem (§2, after Eq. (4)).
- O-NRB (§2): min_{x∈X} sup_{z∈𝒵(x;δ)} F(x, z), with X = {x ∈ 𝒳 : G_k(x) ≤ 0 ∀k}. The pessimistic problem of
  Loridan and Morgan 1996 (ref. [25]) is the case δ = 0, and a relaxation of O-NRB for δ > 0 (§2).
- Special cases of NRB (§2): δ = 0 gives the "constraint-based pessimistic bilevel problem" of Wiesemann et al.
  2013 (ref. [17]); δ < 0 gives 𝒵 = ∅, the optimistic problem; δ = ∞ gives the optimistic problem with classical
  robust constraints over the whole follower feasible set.
- Constraint (3e) is a generalised semi-infinite constraint, with decision-dependent uncertainty (§2). Each k can
  be checked by the adversarial problem (5): max_y G_k(x, y) s.t. f(x, y) ≤ φ(x) + δ, g(x, y) ≤ 0.

**Results (§2).**
- Proposition 1: 𝒵(x; δ) is bounded if the follower's feasible set is bounded, or if f(x, ·) is radially unbounded,
  or if lim_{r→∞} f(x, rs) > f(x, v) + δ for every unit vector s.
- Definition 1: the radius of near-optimal feasibility δ̂ = argmax{δ : opt_δ(NRB) < ∞} (Eq. (7)): the largest
  follower tolerance with a feasible robust problem.
- Proposition 2: (B) is a relaxation of NRB for every δ. Proposition 3: (B) feasible ⟹ problem (5) feasible.
- Proposition 4: if (x̂, ŷ) is bilevel feasible, G_k(x̂, ŷ) < 0 and G_k(x̂, ·) is K_k-Lipschitz, then G_k(x̂, y) ≤ 0
  ∀y with ‖y − ŷ‖ ≤ |G_k(x̂, ŷ)|/K_k. Corollary 1: 𝒵(x; δ) inside the intersection of these balls suffices.
  Corollary 2 prints the condition |G_k(x̂, ŷ)| ≤ K_k R, with R the radius of the follower's feasible set; from
  Proposition 4 the sufficient condition is K_k R ≤ |G_k(x̂, ŷ)| (my check: the printed direction looks reversed).
- No existence theorem for NRB under continuity or compactness (my check of §2). The "necessary conditions for
  the existence of solutions" of the abstract are Propositions 2–3: NRB feasible ⟹ (B) feasible.

**Budget and results (§6).**
- Linear–linear instances: 1000 small, 200 medium, 100 large random ones, and 100 built from 50 MIPS/Random
  instances of the Bilevel Problem library without integrality (§6.1). Solver: SCIP 7.0 in Julia/JuMP (§6.2).
- Optimistic solutions are often not robust (§6.4). With δ = max(0.05, δ_r · opt(L)), δ_r ∈ {0.01, 0.05, 0.1,
  0.5, 3.0}: 57 of 100 optimistic solutions violate a leader constraint already at δ_r = 0.01; 12 more lose
  robustness at δ_r = 3.0; of the 57, 40 violate exactly one constraint and 17 more than one.
- As δ grows, fewer instances are solved to optimality, because the feasible set shrinks; the leader's optimal
  value rises "only slightly" (§6.5, text after Table 2). One MIPS instance is bilevel feasible but has no
  near-optimal robust solution (§6.5).

**For us (my reading).**
- Q_ε is NRB's constraint (3e) with f = −Π: BR_ε(x_M) = 𝒵(x_M; ε). So the study's rule for G is an established
  notion, "near-optimality robustness". With ε = 0 it is the constraint-based pessimistic rule of Wiesemann et al.
  2013. The paper's motivation fits the study: a follower with a profit objective, whose choice the leader moves
  only through incentives, with bounded rationality (§2, list after the applications).
- With k = 1, P_ε is C-NRB with δ = ε: the worst objective and the constraints are both taken over BR_ε. The study
  extends C-NRB to k objectives through O_ε and ⊑. I found no such extension in the parts read.
- NRB (optimistic objective, protected constraints) is a rule between the optimistic and the pessimistic one. It
  is a possible variant for the study: optimistic F with the same Q_ε.
- Q_ε shrinks as ε grows: ε ≤ ε′ ⟹ BR_ε ⊆ BR_ε′ ⟹ Q_ε′ ⊆ Q_ε. The radius δ̂ (Definition 1) is the largest ε with
  Q_ε ≠ ∅. It is a useful number to report from the pilot runs.
- The methods of §3–§5 need a convex or linear follower with known functions (§3, first paragraph): not usable
  with MATSim. It does not solve the study's problem.

### S3. Liu, Fan, Chen, Zheng 2018: pessimistic bilevel optimisation, a survey (substitute for existence results)

**Bibliographic data.** Liu, J., Fan, Y., Chen, Z., Zheng, Y. (2018). *Pessimistic bilevel optimization: a
survey*. International Journal of Computational Intelligence Systems 11(1), 725–736, doi:10.2991/ijcis.11.1.56.
Open access, CC BY-NC 4.0 (article page). Read for the existence results and the ε-rules of the pessimistic problem.

**Evidence basis.** Read in full: the publisher's HTML (`https://www.atlantis-press.com/journals/ijcis/25892524/view`),
22 Dec 2026: abstract, §1–§6, Table 1, references. Version of record. The Springer page of the same article shows
only the abstract.

**Problem.** One leader objective; leader constraints G(x) ≤ 0 on x only; follower min_y f(x, y) s.t. g(x, y) ≤ 0
with solution set Ψ(x) (§1, Eqs. (1)–(2)). Pessimistic problem: min_{x∈X} max_{y∈Ψ(x)} F(x, y) (§1, Eq. (4)).
"Independent" when g does not depend on x; also called the weak Stackelberg problem (§2.1, after Definition 2.2).

**Facts (with locations).**
- Definitions 2.3–2.6 (§2.1), from Loridan and Morgan: with φ(x) = sup_{y∈Ψ(x)} F(x, y) and v1 = inf_{x∈X} φ(x),
  x* is a Stackelberg solution if φ(x*) = v1, and an ε-Stackelberg solution if φ(x*) ≤ v1 + ε. Here ε relaxes the
  leader's optimality, not the follower's.
- Existence (§3.1): "a difficult task". Lucchetti, Mignanego and Pieri 1987 gave examples without a solution. Most
  existence results concern the independent case, through regularisation or approximation schemes (Aboussoror and
  Loridan 2001; Aboussoror 2002; Loridan and Morgan 1989, 1996). The pessimistic problem may have no solution "even
  under strong assumptions"; Lignola and Morgan 2017 propose viscosity solutions for that case. Loridan and Morgan 1996
  and Lignola and Morgan 2017 are read in full in record L4 (30 Dec 2026).
- Complexity (§3.3), from Wiesemann et al. 2013: the independent linear pessimistic problem is solvable in
  polynomial time; the dependent linear problem is strongly NP-hard unless the number of follower variables is fixed.
- Loridan and Morgan's regularised problem (§4.3, Eq. (10)): min_{x∈X} sup_{y∈Ψ(x,ε)} F(x, y), with Ψ(x, ε) the
  ε-solutions of the follower's problem, ε > 0.
- Wiesemann et al.'s ε-approximation (§4.3): min_{x∈X} f(x) s.t. g(x, y) ≤ 0 ∀y ∈ Y_ε(x), for a follower who
  maximises h over a fixed set Y. The survey prints Y_ε(x) = {z ∈ Y : h(x, z) < h(x, z′) + ε ∀z′ ∈ Y}. This set is as
  in the source, where the follower minimises h, and the inequality is strict (Wiesemann et al. 2013, p. 365; record
  L2, W1, item 3; corrected 30 Dec 2026).
- Applications (§5): risk-averse second-best toll pricing with user-equilibrium flows (Ban et al.) is an
  independent pessimistic problem; principal–agent problems; interdiction games.
- No leader with several objectives: only pessimistic semivectorial problems (several follower objectives) are
  mentioned (§2.1, last paragraph; §3.2).

**For us (my reading).**
- The study's rule with k = 1, no G and X_O(x_M) = X_O is Loridan and Morgan's ε-regularised pessimistic problem
  (Eq. (10)). The study's Q_ε is Wiesemann et al.'s ε-approximation with two differences: their ε-set is strict, and
  their follower's set does not depend on x (p. 365; record L2; corrected 30 Dec 2026). The first rule is older than
  1989: Loridan and Morgan 1996 (p. 264) name a work of 1973 for it (record L4, W1; corrected 30 Dec 2026). The second
  one is of 2013. Decision 1 is a multi-objective version of them.
- Existence of P_ε is not guaranteed by (A) alone (§3.1, for k = 1, ε = 0). Checked in the sources on 30 Dec 2026:
  - the strict ε-set {Π > max Π − ε} gives existence for k = 1 without convexity (Wiesemann et al. 2013, Proposition
    3.1, p. 365: record L2; Caruso et al. 2020, Proposition 3.1 (a), p. 22: record L3);
  - for the non-strict set, the study's, Caruso et al. also need a strictly quasiconcave profit on a convex set of
    responses (Proposition 3.1 (b), p. 22).
  - A published example shows the non-strict set without a best policy, for every ε ∈ (0, ¼), with continuous data on
    [0, 1]² and k = 1 (Lignola and Morgan 2017, Example 4.1, p. 199: record L4, W2).
  - The scoping keeps the non-strict set; there, the tolerance δ gives existence (record L1).
- It does not solve the study's problem: one leader objective, no noise, no simulator.

### Works 1–8 of the prompt: not read on 22 Dec 2026

Each entry gives what is known without the full text, from metadata and from the records, and why the work is
still needed. No claim below rests on an abstract. Works 3, 4 and 6 are read since then: the entry says where.

**1. Pilecka, M. (2016).** *Set-valued optimization and its application to bilevel optimization*. Doctoral thesis,
TU Bergakademie Freiberg, ix + 123 pp., in English (DNB catalogue record). Som et al. date it 2015 (S1, ref. [4]).
- Evidence basis: not read. The DNB record links only a table of contents (PDF, 117,147 B). Web searches found no
  repository copy (22 Dec 2026).
- Known at second hand: a vector-valued leader and a single-objective follower, treated through set optimisation
  (record C, source 7, p. 5 and p. 11; Example 5.2, citing the thesis's p. 60 and Ex. 4.14); F and f continuous and
  ψ(x) compact (S1, §2).
- Why still needed: it is the only work found that treats the setting of P_ε, a vector leader with non-unique
  follower answers compared as sets. It may hold the existence result for k > 1 (see *My checks*, item 4).

**2. Mejía-de-Dios, J.-A., Rodríguez-Molina, A., Mezura-Montes, E. (2023).** *Multiobjective bilevel optimization:
a survey of the state-of-the-art*. IEEE Trans. Syst. Man Cybern. Syst. 53(9), 5478–5490,
doi:10.1109/TSMC.2023.3271125 (IEEE Xplore 10121701).
- Evidence basis: not read. The browser pane refused the site ("not approved for tool access"). A script request
  got HTTP 202 with no content. No open copy found.
- Why still needed: a check that no work combines several leader objectives, an expensive noisy follower and
  constraints (record C, source 4, §5). Lower value for decision 1 than works 1 and 3.

**3. Deb, K., Lu, Z., Kropp, I., Hernandez-Suarez, J. S., Hussein, R., Miller, S., Nejadhashemi, A. P. (2023).**
*Minimizing expected deviation in upper level outcomes due to lower level decision making in hierarchical
multiobjective problems*. IEEE Trans. Evol. Comput. 27(3), 505–519, doi:10.1109/TEVC.2022.3172302 (title and pages
from dblp; IEEE Xplore 9766417).
- Evidence basis: not read. An open preprint PDF is on the second author's page (6,185,120 B).
- Known at second hand: leader decisions that minimise the expected deviation caused by the follower,
  "pseudopessimistic" solutions (record C, source 1, §1).
- Why still needed: the only lead with a rule between the optimistic and the pessimistic one for a leader with
  several objectives. It bears on decision 1.
- (PDF round) Read in full from the downloaded preprint: see *Entries from the downloaded PDFs*, work 3.

**4. Antoniou, M., Sinha, A., Papa, G. (2024).** *δ-perturbation of bilevel optimization problems: an error bound
analysis*. Oper. Res. Perspect. 13, 100315, doi:10.1016/j.orp.2024.100315; open access (DOAJ record).
- Evidence basis: read in full on 30 Dec 2026 from the open copy in the repository EconStor; its entry is in record
  L2, W2.
- What it gives, for one leader objective: at a fixed x, the answer of the perturbed follower is a worst one for the
  leader among near-optimal answers (p. 6). The printed error bound, Eq. (29) (p. 6), is false in general (record L2,
  *My checks*, item 4). It bears on decision 1 only if the study replaces BR_ε by a perturbed follower.

**5. Mersha, A. G., Dempe, S. (2006).** *Linear bilevel programming with upper level constraints depending on the
lower level solution*. Appl. Math. Comput. 180(1), 247–254, doi:10.1016/j.amc.2005.11.134.
- Evidence basis: not read (ScienceDirect, ETH licence).
- Known at second hand: Zare et al. 2020 cite it for existence only (record B, work 6, p. 6).
- Why still needed: lower now. S2 covers leader constraints that must hold for every near-optimal follower answer.

**6. Cao, D., Leung, L. C. (2002).** *A partial cooperation model for non-unique linear two-level decision
problems*. Eur. J. Oper. Res. 140(1), 134–141, doi:10.1016/S0377-2217(01)00225-9.
- Evidence basis: read in full on 30 Dec 2026, in record L5 (W2).
- Content in short: a linear problem with one leader objective. An index β weighs the best and the worst of the
  follower's exact best answers (Eq. (4), p. 137). It has no tolerance ε.

**7. Eichfelder, G. (2008).** *Adaptive Scalarization Methods in Multiobjective Optimization*. Springer, Vector
Optimization series, doi:10.1007/978-3-540-79159-1, Chapter 7.
- Evidence basis: not read. The chapter PDF is served under the ETH licence (957,953 B; HTTP 200 to a HEAD request
  from the workstation).
- Known at second hand: an upper-level constraint that depends on the follower "cannot just be moved to the lower
  level" (Example 7.4); the induced set with coupled constraints lies in a larger efficient set (Theorem 7.5).
  The constraint is checked at the chosen follower answer only, that is, in the optimistic approach (record C,
  source 7, pp. 15–17).
- Why still needed: low for Q_ε, which needs the constraint at every follower answer.

**8. Gebhardt, E., Jahn, J. (2009).** *Global solver for nonlinear bilevel vector optimization problems*. Pac. J.
Optim. 5(3), 387–401.
- Evidence basis: not read. The publisher's site answered with an invalid security certificate; no open copy found.
- Known at second hand: properly efficient follower solutions give upper bounds and feasible solutions; a
  subdivision method for few variables (record C, source 7, pp. 15, 20).
- Why still needed: low. It concerns a follower with several objectives; the study's operator has one.

## Entries from the downloaded PDFs (22 Dec 2026)

The PDF was approved by the user and downloaded on 22 Dec 2026 (`data/literature/deb2023/`). Read from its text layer
(`pdftotext -layout`); pages were rendered where the text layer garbles a formula. Page numbers are those of the PDF
file.

### Work 3 (PDF round). Deb et al. 2023: minimising the expected deviation in leader outcomes caused by the follower

**Bibliographic data.** As in the entry *3.* above. The file read is the authors' preprint from the second author's
page (6,185,120 B, 15 pages), in the journal's template without volume, issue or pages (p. 1). Its relation to the
version of record (IEEE TEVC 27(3), 505–519) is not known.

**Evidence basis.** Read in full, 22 Dec 2026: pp. 1–15 (abstract, §I–§VII, Tables I–III, references, biographies).
Pages 4–6 rendered to read Eqs. (4)–(10), and the top of p. 11 to read Table I. Figures 1–14 seen only as rendered
on those pages or as captions; the formulas of the test problems DS1 and DS3 (Eqs. (12)–(14)) are garbled in the text
layer and were not rendered.

**Problem (§II-A, Eqs. (1)–(3), p. 3).** M leader objectives F = (F_1, …, F_M) and m follower objectives
f = (f_1, …, f_m), all minimised. Leader constraints G_k(x, y) ≤ 0, k = 1, …, C; follower constraints g_j(x, y) ≤ 0.
Ψ(x) = argmin_{y∈Y} {f(x, y) : g_j(x, y) ≤ 0 ∀j}: the follower's Pareto set (Eq. (2)). The bilevel problem (3):
min_{x∈X, y∈Y} F(x, y) s.t. y ∈ Ψ(x), G_k(x, y) ≤ 0 ∀k. Its solutions are the "optimistic" solutions (§II-C, p. 4).
Deterministic; no ε; no noise (my search of the text).

**How a non-unique follower answer is treated (§III, pp. 4–7).** The follower may pick any point of Ψ(x) (p. 2;
p. 4). Notation: {x*_p}, p = 1, …, P, the leader parts of the optimistic solutions; Ψ_i(x*_p), i = 1, …, M_p, the
follower answers recorded for x*_p; I(x*_p) the indices i for which (x*_p, Ψ_i(x*_p)) is optimistic.
- Deviation (Eqs. (4)–(5), p. 4): δ(x*_p, y*_p) = max_{i=1,…,M_p} ‖F̂(x*_p, Ψ_i(x*_p)) − F̂(x*_p, y*_p)‖, the
  Euclidean norm of normalised objectives F̂_j = (F_j − F_j^min)/(F_j^max − F_j^min), with F_j^min and F_j^max the
  minimum and maximum of F_j over the optimistic solutions.
- ∆(x*_p) = min_{y*_p ∈ {Ψ_i(x*_p) : i ∈ I(x*_p)}} δ(x*_p, y*_p) (Eq. (6), p. 5), and the preferred policy
  x^pref = argmin_{p=1,…,P} ∆(x*_p) (Eq. (7), p. 5): the minimum expected deviation (MED) solution.
- "Expected" is not an average: footnote 1 (p. 2). An expected δ under a probability model of the follower is named
  as future work (§VII, p. 14).
- Pessimistic problem (Eq. (8), p. 5), a tri-level min–max–min problem: min_{x∈X, y∈Ψ^P(x)} F(x, y) with
  Ψ^P(x) = argmax_{y∈Ψ(x)} {F(x, y) : G_k(x, y) ≤ 0 ∀k}, the Pareto-maximal follower answers that meet the leader's
  constraints. P-MED: the optimistic solution nearest, in Euclidean distance, to the pessimistic front (p. 5).
- Pseudo-pessimistic problem (Eq. (9), p. 6): max_{x∈{x*_p}, y∈Y} F(x, y) s.t. y ∈ Ψ(x), G_k(x, y) ≤ 0: the worst
  outcomes of the optimistic policies only. PP-MED: the optimistic solution nearest to that set (p. 6).
- Direct MED (Eq. (10), p. 6): min_{x∈{x*_p}, y∈Y} δ(x, y) s.t. y ∈ Ψ(x), G_k(x, y) ≤ 0. The authors use only
  D-MED after §IV-A (p. 8).
- Variants (§III-E, pp. 6–7): Ψ(x*_p) restricted to answers the follower prefers; Eq. (7) restricted to policies the
  leader prefers; δ weighted by an achievement scalarising function (Eq. (11), p. 7).
- Against the pessimistic solutions (p. 6): a tri-level problem is harder, and it "may produce UL solutions" that
  differ from those of the optimistic problem (1).
- Leader constraints: in no variant must G hold for every follower answer. G restricts the chosen answer (Eq. (10))
  or filters the worst answers (Eqs. (8)–(9)) (my reading of the equations).

**Existence and tolerances.** None: no existence result and no ε at either level (my search of the text).

**Method and budget.** BLEMO, a nested NSGA-II at both levels (§II-B, p. 4). DS1: P = 100 optimistic solutions and
M_p = 20 follower answers each (p. 7). Telecommunication case: leader population 100 for 2,000 generations,
follower population 100 for 1,000 generations, M_p = 100 (p. 13). Watershed case: complete enumeration of 462 leader
announcements × 15,625 follower scenarios (p. 10). No count of evaluations and no computing time is reported (my
search of the text).

**Results (§IV–§VI).** Two leader and two follower objectives in every case.
- DS1, 5 + 5 variables: the MED deviation is 0.2305, against 0.3320 for a random optimistic choice (31 % less) and
  0.4243 for the worst (46 % less) (p. 8). With pessimistic or pseudo-pessimistic fronts the preferred solution
  differs and is "inferior" (p. 8).
- DS3, 5 + 5 variables, x_1 on 15 discrete values: 0.0656 against 0.1862 (65 % less) and 0.2476 (74 % less) (p. 9).
- Watershed (§V, pp. 9–11): the government announces five of 11 options, 10 best management practices (BMPs) and
  "No BMP"; objectives: subsidy cost and sediment load, the latter computed by the hydrologic simulator SWAT (p. 10). Six
  farmer groups each adopt one announced BMP or none; objectives: revenue per BMP and a categorical yield change.
  Seven optimistic announcements; ∆ from 0.02 (the MED policy) to 1.23 (Table I, p. 11).
- Telecommunication (§VI, pp. 12–14): the leader sets the number B ∈ [5, 10] of base stations and their places;
  objectives: investment (written Π there) and radiation R. The follower sets each station's strength and
  orientation; objectives: traffic spread σ and coverage inefficiency ρ; two coverage constraints (Eq. (17)). The
  MED policy has B = 9 and δ = 0.0190, against a mean 0.0822 (76.9 % less) and a worst 0.1267 at B = 6 (85 % less)
  (p. 13; Table III, p. 14).

**My checks against the tables.**
- p. 13 calls the deviations "θ* = 0.0190 rad", "θavg" and "θmax"; Table III (p. 14) gives the same numbers as δ.
  A slip of notation: they are deviations, not angles. θavg = 0.0822 is the mean of all six δ of Table III, the MED
  policy included (my arithmetic).
- p. 14 says a random other choice "would cause 94.5% more deviation". From Table III, the other five policies have
  a mean δ of 0.0948, which is about 5 times 0.0190 (my arithmetic). I cannot derive 94.5 %.
- p. 13 says a 2 M$ investment limit leaves B = 5 and 6; Table III gives B = 6 an investment of 2.531e+6 $. p. 14
  says 3 M$, which matches Table III. Table III prints B = 5 as 2.059e+3, likely 2.059e+6 (Fig. 12's axis runs from
  2,000 to 4,000 k$).
- The abstract claims 85 % to 95 % less deviation in the two applications. The text gives 76.9 % (telecommunication,
  against a random choice) and 85 % (against the worst); Table I gives about 98 % for the watershed either way
  (0.02 against a mean 1.00 and a worst 1.23; my arithmetic).

**For us (my reading).**
- Decision 1: a rule between optimistic and pessimistic for several leader objectives. Sinha et al. 2016 have another
  one: each policy is ranked by the answer under the follower's mean preferences (record C4, W1; added 30 Dec 2026). But
  MED is a selection rule, not a solution concept. It keeps the leader on the optimistic front and picks the one
  policy whose follower-induced outcomes stay closest to its optimistic outcome (Eqs. (6), (7), (10)). It returns one
  policy, not a front (§VII, p. 14). It has no ε, no noise, no existence result, and G need not hold for every
  follower answer. It does not replace P_ε.
- Decision 1: the pessimistic problem (8) takes the Pareto-maximal follower answers, as the study's W_ε does. It then
  forms a front over pairs (x, y), not over sets by ⊑, and lets G filter the worst answers. P_ε differs in both
  points: ⊑ over O_ε(x_M), and G ≤ 0 over all of BR_ε(x_M). The authors' arguments against pessimistic solutions
  (p. 6) are a preference for optimistic fronts, not a defect of the rule; the "inferior" result of DS1 (p. 8) is
  measured by their own deviation.
- Decision 1, a reporting idea (my inference, not from the source): δ of Eq. (4), with Ψ(x) replaced by BR_ε(x_M),
  measures how far the outcomes of the ε-best responses spread. It could be reported for each policy of P_ε, next
  to O_ε(x_M). With ε = 0 and a unique best response, it is zero.
- Decision 2: nested NSGA-II or complete enumeration (pp. 4, 10, 13): out of reach for 300 to 600 MATSim runs. One
  parallel: the leader's sediment objective comes from a simulator (SWAT, p. 10), without noise and without a count
  of runs.
- Decisions 3 and 4: nothing.
- It does not solve the study's problem.

## Checks by the main session (22 Dec 2026)

- Item 2 below (P_ε empty) checked by hand: Π is jointly continuous (both pieces give −1 at y = 1/2), max Π(x, ·) = 0
  at y = 0, BR_1(0) = [0, 1] and BR_1(x) = [0, 1/2] for x > 0, so the worst value is 1 at x = 0 and x + 1/2 for x > 0;
  its infimum 1/2 is not attained. Correct.
- Item 3 below (strict set, k = 1) checked by hand: v is continuous (Berge), B̃_ε is lower semicontinuous, the
  suprema of F and G_j over B̃_ε are lower semicontinuous, the feasible set is closed in the compact X_M, so the
  minimum is attained when the feasible set is non-empty. Correct. It needs more than assumption (A) (X_M
  compact, joint continuity, X_O(·) continuous) and uses the supremum, not W_ε.
- Known in the literature: pessimistic problems without a solution, Lucchetti, Mignanego, Pieri 1987 (S3, §3.1, seen
  in the source). Regularisation by ε-solutions: Loridan and Morgan (S3, §4.3, Eq. (10)). Caruso et al. 2020 (p. 15;
  record L3, W3) credit two papers of theirs. For the non-strict set: *New results on approximate solution in two-level
  optimization*, Optimization 20, 819–836, 1989. For the strict set, without convexity: *On strict ε-solution for a two
  level optimization problem*, 1992. S2 cites a third one, *ε-regularized two-level optimization problems:
  approximation and existence results*, 1989 (ref. [18]). None of the three is read (corrected 30 Dec 2026).
- S1, seen in the source: §2 defines A ≤^u_C B ⟺ B − C ⊇ A, which is the study's ⊑ for C = ℝ^k_+; Definition 8(ii)
  (global u-minimal); Proposition 11 (k = 1, converse for closed-valued F(x, ψ(x))). Correct as recorded.
- S2, seen in the source: Z(x; δ) with the non-strict f(x, y) ≤ φ(x) + δ; NRB constraint (3e); C-NRB (4a)–(4g);
  opt(B) ≤ opt(NRB) ≤ opt(C-NRB); Definition 1; §6: 57 of 100 instances not robust at 0.01·opt(L), with
  δ = max(0.05, δ_r·opt(L)). Correct as recorded.

## My checks

My own derivations, not from a source. Notation as in *The study's problem*. Let A_ε(x_M) := F(x_M, BR_ε(x_M)).

1. **O_ε can be replaced by A_ε.** Let x_M ∈ X_M. By (A), A_ε(x_M) is non-empty and compact, and
   O_ε(x_M) = Max A_ε(x_M). For a ∈ A_ε(x_M), any a* ∈ argmax{Σ_i a′_i : a′ ∈ A_ε(x_M), a ≤ a′} is maximal and
   a ≤ a*. So A_ε(x_M) ⊑ O_ε(x_M) ⊑ A_ε(x_M). By transitivity of ⊑, P_ε does not change if O_ε is replaced by
   A_ε. Also ε ≤ ε′ ⟹ A_ε(x_M) ⊑ A_ε′(x_M) and Q_ε′ ⊆ Q_ε.
2. **P_ε can be empty under (A)** (k = 1, h = 0). Let X_M = X_O(x_M) = [0, 1], ε = 1,
   Π(x, y) = −2y for y ≤ 1/2, Π(x, y) = −1 − x(y − 1/2) for y ≥ 1/2, and F(x, y) = x + y. Π and F are jointly
   continuous and max Π(x, ·) = 0. Then:

       BR_1(0) = [0, 1],   BR_1(x) = [0, 1/2] ∀x ∈ (0, 1],
       max F(0, BR_1(0)) = 1,   max F(x, BR_1(x)) = x + 1/2 ∀x ∈ (0, 1].

   The infimum 1/2 is not attained, so ∀x ∃x′ : O_1(x′) ⊏ O_1(x), and P_1 = ∅. A numerical check on a grid of
   200,001 values of y confirms the values above and the continuity of Π at y = 1/2
   (`checks/check_counterexample.py`).
3. **The strict ε-set restores existence for k = 1.** Let ε > 0, X_M compact, Π, F and G jointly continuous, and
   x_M ↦ X_O(x_M) continuous with non-empty compact values. Let B̃_ε(x_M) = {x_O ∈ X_O(x_M) : Π(x_M, x_O) >
   v(x_M) − ε}, with v(x_M) = max Π(x_M, ·). Then v is continuous (Berge), and B̃_ε is lower semicontinuous: for
   x_O ∈ B̃_ε(x_M) and x_M^n → x_M, there are x_O^n ∈ X_O(x_M^n) with x_O^n → x_O, and Π(x_M^n, x_O^n) − v(x_M^n) →
   Π(x_M, x_O) − v(x_M) > −ε. So x_M ↦ sup F(x_M, B̃_ε(x_M)) and x_M ↦ sup G_j(x_M, B̃_ε(x_M)) are lower
   semicontinuous. The feasible set is closed and the minimum is attained when the feasible set is non-empty. In
   item 2, B̃_1(x) = [0, 1/2) ∀x, the value is x + 1/2, and x = 0 is optimal. Regularised ε-problems are the usual
   route to existence for pessimistic problems (S3, §3.1 and §4.3). Wiesemann et al. 2013 use the strict inequality
   (p. 365; record L2, W1, items 3 and 4; checked 30 Dec 2026).
4. **k > 1.** With the strict set, u-minimal policies exist: derived on 30 Dec 2026 in record L2, *My checks*, item 10,
   for a compact metric X_M and a compact X_O that does not depend on x_M, and separately in record L3 (W3, *Use for the
   study*), for X_O(·) continuous. No published theorem for it is read; candidates are Kuroiwa 2003 (S1, ref. [14]) and
   Pilecka 2016.
5. **The computed front is never empty.** ⊏ is irreflexive and transitive: A ⊏ B ⊏ C ⟹ A ⊑ C, and C ⊑ A would give
   C ⊑ B. So every finite non-empty set of evaluated policies has ⊏-minimal elements. Item 2 matters for the meaning
   of the target and for convergence of the estimates, not for the computed front.

## Answer for the main agent

- **No work solves the study's problem.** None of the eight leads was readable without a download. Work 3 (Deb et
  al. 2023) is read in full from the downloaded preprint (*Entries from the downloaded PDFs (22 Dec 2026)*); six need
  a download (for work 8 no access route was found), and one is a print thesis. Three open substitutes were read (S1
  and S3 in full, S2 in part). None of the substitutes has several leader objectives together with an expensive or
  noisy follower; work 3 has several leader objectives, but no ε and no noise (its entry, *Problem*, p. 3).
- **Decision 1 uses established notions.** ⊑ is Kuroiwa's upper-type set order ≤^u with cone ℝ^k_+, and P_ε is the
  set of global u-minimal policies (S1, §2, Definition 8). With k = 1, u-minimal equals pessimistic when the outcome
  sets are closed (S1, Proposition 11), which (A) gives.
- **Q_ε is "near-optimality robustness"** (S2, constraint (3e)). With ε = 0 it is the constraint-based pessimistic
  problem of Wiesemann et al. 2013 (S2, §2). With k = 1, the study's rule is C-NRB, which protects the objective and
  the constraints (S2, Eq. (4)). Without G and with a follower feasible set independent of the leader, it is
  Loridan and Morgan's ε-regularised pessimistic problem (S3, Eq. (10)).
- **The extension to k objectives appears new** in what I read: no source compares fronts of worst outcomes of
  ε-best responses by a set order. Pilecka 2016 is the likeliest exception (record C, source 7, p. 11).
- **A rule between optimistic and pessimistic:** NRB takes the objective at the optimistic answer and protects only
  the constraints; opt(B) ≤ opt(NRB) ≤ opt(C-NRB) (S2, §2). A possible variant of decision 1, if P_ε proves too
  conservative.
- **Protecting G matters in practice:** 57 of 100 optimistic solutions of linear test problems violated a leader
  constraint for a near-optimal follower, already at δ = max(0.05, 0.01 · opt(L)) (S2, §6.4).
- **Existence.** Under (A), P_ε can be empty, even with k = 1, h = 0 and
  jointly continuous Π and F (*My checks*, item 2). The strict set {Π > max Π − ε} gives existence for k = 1 when
  ε > 0, X_M is compact, Π, F and G are jointly continuous and X_O(·) is continuous with non-empty compact values
  (*My checks*, item 3), and also for k > 1 (item 4). The scoping keeps "≥", states that P_ε can be empty, and claims
  existence only for the front with the tolerance δ (`scoping.tex`, *Target*, read 30 Dec 2026; record L1).
- **Methods:** O_ε(x_M) can be replaced by all outcomes of BR_ε(x_M) (*My checks*, item 1). An estimate of W_ε only
  needs to ⊑-cover these outcomes. The front of evaluated policies is never empty (*My checks*, item 5).
- **For the pilots:** Q_ε shrinks as ε grows. The largest ε with Q_ε ≠ ∅, the "radius of near-optimal feasibility"
  (S2, Definition 1), is a useful number to report.
- **Existence for pessimistic problems is hard in general:** examples without solutions since Lucchetti et al.
  1987; most results only for a follower whose feasible set does not depend on the leader (S3, §3.1).
- **Decisions 2–4 are not changed** by these works: their methods need known convex or linear followers (S2, §3),
  and none reports simulation budgets.
- **Next reads, by value:** Dogan, Prestwich, O'Sullivan 2025 (a risk-averse leader with several objectives, by the
  authors of record B's work 4, who use BoTorch; no open copy found on 30 Dec 2026); Pilecka 2016.
- **(PDF round) Deb et al. 2023 does not change decision 1.** Its minimum expected deviation (MED) rule keeps the
  leader on the optimistic front and picks the one policy whose follower-induced outcomes stay closest to its
  optimistic outcome (Eqs. (4)–(7), (10), pp. 4–6). It returns one policy, not a front; it has no ε, no noise and no
  existence result; G need not hold for every follower answer. Its pessimistic problem (Eq. (8), p. 5) takes the
  Pareto-maximal follower answers, as W_ε does, but builds a front over pairs (x, y) and lets G filter the worst
  answers. It does not compare outcome sets by a set order either, so the bullet "The extension to k objectives
  appears new" still holds. "Expected" there is not an average (footnote 1, p. 2).
- **(PDF round) From record B3 (Beck et al. 2023, read in part):** its Problem (9) (p. 9) is the study's rule for
  k = 1 with the non-strict set f ≤ φ + ε, tied to Wiesemann et al. 2013. The survey states no existence theorem for
  it; the records L1, L2 and L3 hold the results on existence. It knows no rule between optimistic and pessimistic with coupling
  constraints (§3.5, p. 27; §5 (vii), p. 42): a variant of decision 1 of that kind would be new.
- **(PDF round) A number to report (my inference):** Deb et al.'s deviation δ (Eq. (4)), with the follower's Pareto
  set replaced by BR_ε(x_M), measures the spread of a policy's outcomes over its ε-best responses. It could be
  reported for each policy of P_ε, next to O_ε(x_M).

## Leads not read

Read since then, on 30 Dec 2026: Wiesemann et al. 2013 and Zemkoho 2016 (its preprint) in record L2; Caruso, Lignola,
Morgan 2020 (its working paper) and Hamel, Löhne 2018 (its preprint) in record L3; Loridan, Morgan 1996 and Lignola,
Morgan 2017 in record L4.

| Lead | Where seen | Why it bears on a decision | Access |
|---|---|---|---|
| Dogan, V., Prestwich, S. D., O'Sullivan, B. (2025), *A risk-averse approach for the leader in multi-objective bilevel optimization*, LOD 2025, LNCS 16468, 235–249 | "Similar content" on the Springer page of S3, 22 Dec 2026; researchr record (bibliographic data); doi:10.1007/978-3-032-21480-5_16 | a risk-averse leader with several objectives, by the authors of record B's work 4: decisions 1 and 2 | Springer (ETH licence?); a file of the University College Cork repository came up in a search for the title; its identity was not checked |
| Loridan, Morgan (1989), *ε-regularized two-level optimization problems*, LNM 1405, 99–113 | S2, ref. [18]; S3, §2.1, §3.1, §4.3 | the ε-regularised pessimistic problem and its existence results: decision 1 | Springer; not tried. Record L3, *Leads not read*, names the two papers that introduce the ε-sets |
| Lignola, Morgan (1995), JOTA 84(1), 145–169 | S3, §3.1 | existence and stability of pessimistic problems: decision 1 | Springer; not tried |
| Kuroiwa, D. (2003), *Existence theorems of set optimization with set-valued maps*, J. Inf. Optim. Sci. 24(1), 73–84 | S1, ref. [14] | existence of u-minimal solutions, needed for P_ε with k > 1 | Taylor & Francis; not tried |

## Needs a download

In order of value for decision 1. Sizes from HTTP HEAD requests, 22 Dec 2026. Read since then, on 30 Dec 2026:
Wiesemann et al. 2013 and Antoniou, Sinha, Papa 2024 from open copies (record L2), and Cao, Leung 2002 from a licensed
copy (record L5).

| Work | URL | Size | Access | Why it is needed |
|---|---|---|---|---|
| Pilecka 2016 (work 1) | print thesis; table of contents at `https://d-nb.info/1108810349/04` | contents: 117,147 B; thesis: ix + 123 pp. in print | a loan through the ETH library (DNB and TU Freiberg hold it) | set approach with a vector leader: existence for k > 1 |
| Dogan, Prestwich, O'Sullivan 2025 (lead) | `https://doi.org/10.1007/978-3-032-21480-5_16` (LNCS 16468, pp. 235–249, Springer) | unknown | ETH licence, probably | a risk-averse leader with several objectives |
| Eichfelder 2008, Ch. 7 (work 7) | `https://link.springer.com/content/pdf/10.1007/978-3-540-79159-1_7.pdf` | 957,953 B | ETH licence | coupled constraints, optimistic approach |
| Mejía-de-Dios et al. 2023 (work 2) | `https://ieeexplore.ieee.org/document/10121701` | unknown (HTTP 202 to scripts) | ETH licence | survey check |
| Mersha and Dempe 2006 (work 5) | `https://doi.org/10.1016/j.amc.2005.11.134` | unknown | ETH licence | coupled constraints; mostly covered by S2 |
| Gebhardt and Jahn 2009 (work 8) | Pac. J. Optim. 5(3) (publisher's site: invalid certificate) | unknown | unknown | low: a follower with several objectives |
