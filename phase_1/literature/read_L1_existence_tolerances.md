# Reading record L1: existence of solutions under tolerances (δ-dominance) for the target P_ε

Status (22 Dec 2026): done. Seven works read in part, from HTML full texts only; each entry lists the parts read: W1
(Crespi et al. 2018), W2 (Qiu 2016), W3 (Gutiérrez et al. 2022), W4 (Khushboo, Lalitha 2019), W5 (Köbis et al. 2020),
W6 (Qiu 2013, §2 with Theorem 2.1), W7 (Hamel et al. 2014). No PDF downloaded; 17 rows (18 documents) listed in
*Needs a download*. The main session checked W6, Theorem 2.1, and its use for the claim in the source; it did not
check W3 and W5: section *Checks by the main session (22 Dec 2026)*. Updated 29 Dec 2026 (Jira ZRT-81, review of
pull request #6): *The claim* states assumption (A) and where the scoping states it; *My checks*, item 8, states the
limit of the numerical check. Updated 30 Dec 2026 (Jira ZRT-35): *The claim* states how the relation of the scoping
differs from <_δ since that day.

- Task: is the proposition below already published, and where (paper, statement number, page)?
- Rules of this record: every fact has its location; each work has its evidence basis and its URL; "my reading"
  marks my own judgement.

## The claim, in the notation of `phase_1/scoping.tex`

- Setting: as in `scoping.tex`, section *Target*: BR_ε, W_ε, O_ε, Q_ε, P_ε, the order ⊑ (u-type, Kuroiwa). The text
  read was lines 47–87 at commit f92454928 (21 Dec 2026). These definitions are the same on this branch and on
  `cmdp_codesign` (checked 29 Dec 2026). Record C2, *The study's problem*, writes them out.
- Assumption (A): ∀x_M ∈ X_M, X_O(x_M) is non-empty and compact, and Π(x_M, ·) and F(x_M, ·) are continuous. The
  scoping states (A) in section *Target*, lines 53–54, since commit f92454928. On 29 Dec 2026, (A) is on the branches
  `ZRT-69-polish` and `ZRT-66-test-game` and on the branches built on them, not on `cmdp_codesign` or on this branch.
  This record states (A) itself, so that it holds whatever the order of the merges.
- Let δ ∈ ℝ^k, δ > 0, e_i the i-th unit vector. For 𝒜, ℬ ⊆ ℝ^k:
  𝒜 <_δ ℬ ⟺ ∃i ∈ {1,…,k} : 𝒜 + δ_i e_i ⊑ ℬ ⟺ ∃i ∀a ∈ 𝒜 ∃b ∈ ℬ : a + δ_i e_i ≤ b.
- P_{ε,δ} = {x_M ∈ Q_ε : ∄x′_M ∈ Q_ε, O_ε(x′_M) <_δ O_ε(x_M)}. From commit f592b0d98 (22 Dec 2026) to 30 Dec 2026, the
  scoping defined the same set, with ⊏_δ for <_δ.
- Since 30 Dec 2026, the scoping (*Target*) uses a wider relation:
  𝒜 ⊏_δ ℬ ⟺ 𝒜 ⊑ ℬ ∧ ∃i ∃b ∈ ℬ ∀a ∈ 𝒜 : a_i + δ_i ≤ b_i.
  - Let 𝒜 ≠ ∅ be compact. Then 𝒜 <_δ ℬ ⟹ 𝒜 ⊏_δ ℬ: take a ∈ 𝒜 with the largest a_i. The converse fails: for
    𝒜 = {(0, 1)}, ℬ = {(0, 1), (1, 0)} and δ = (½, ½), 𝒜 ⊏_δ ℬ, but not 𝒜 <_δ ℬ.
  - The claim below holds for ⊏_δ too, by the same potential (*My checks*, items 1 to 4), because 𝒜 ⊏_δ ℬ gives
    max_𝒜 F_j ≤ max_ℬ F_j ∀j and max_𝒜 F_i + δ_i ≤ max_ℬ F_i. The proof for ⊏_δ is checked in Lean
    (`phase_1/lean-audit/target-existence/`).
- Claim: (A) ∧ Q_ε ≠ ∅ ∧ inf F_j > −∞ ∀j ⟹ (i) P_{ε,δ} ≠ ∅; (ii) ∀x_M ∈ Q_ε ∖ P_{ε,δ} ∃x′_M ∈ P_{ε,δ} :
  O_ε(x′_M) <_δ O_ε(x_M); (iii) P_ε ⊆ P_{ε,δ}.
- Without (A) the claim fails (my check, 29 Dec 2026). Let BR_ε(x_M) = ∅ for some x_M ∈ X_M, for example with
  X_O(x_M) = ∅. Then O_ε(x_M) = ∅ and x_M ∈ Q_ε. Since ∅ + δ_ie_i = ∅ ⊑ ℬ for every ℬ, x_M δ-dominates every policy
  of Q_ε, itself included. So P_{ε,δ} = ∅, while Q_ε ≠ ∅ and x_M ∈ P_ε: (i), (ii) and (iii) fail.

## Search log

22 Dec 2026. Web searches (general search engine, Crossref metadata API) on: existence of ε-efficient points under
boundedness below and the domination property (Loridan, White, Kutateladze, Németh, Tanaka, Gutiérrez–Jiménez–Novo);
approximate minimal solutions in set optimization with the upper (u-type) and lower (l-type) set less relations;
improvement sets; pessimistic multiobjective bilevel problems with tolerances; dominance with per-objective thresholds.

- Read (entries W1–W7): only HTML full texts, fetched from the workstation (publisher pages under the ETH licence,
  arXiv HTML, ar5iv) and converted to text locally. The text copies are not kept; the check script of *My checks*,
  item 8, is `checks/check_delta_claim.py`.
- Screened by keyword only, not read, not cited: Gutiérrez, Huerga, Jiménez, Novo 2018 (J. Glob. Optim. 70, 875–901,
  improvement sets; no existence statement found by keyword); arXiv 2412.08454, 2503.10193, 2607.10727 (scalarisation
  and separation for approximate efficiency); arXiv 1708.05126 and 2503.06681 (Ekeland-type principles); Khushboo,
  Lalitha 2018 (J. Glob. Optim. 70, 903–916; fetched under a wrong DOI, not relevant).
- Springer pages with no HTML full text (PDF only): Gutiérrez, Jiménez, Novo 2006 (Math. Methods Oper. Res.) and 2011
  (J. Glob. Optim.), Gao, Hou, Yang 2012, Chicco et al. 2011, Engau, Wiecek 2007, Dentcheva, Helbig 1996, Lemaire 1992.
  They are in *Needs a download*.
- Browser pane: one tab created for Gutiérrez, Jiménez, Novo, Thibault 2010 (ScienceDirect). The site answered with a
  CAPTCHA ("Are you a robot?"); nothing was read, the tab was closed.
- No search found a work on pessimistic bilevel problems with several leader objectives and tolerances on the leader's
  comparison (the two searches returned single-objective or semivectorial works only).

## Entries

### W1. Crespi, Hamel, Rocca, Schrage 2018: approximate solutions in set optimization via families of scalar functions

**Bibliographic data.** Crespi, G. P., Hamel, A. H., Rocca, M., Schrage, C. *Set relations and approximate solutions in
set optimization*. arXiv:1812.03300v1, 8 Dec 2018 (only version). Journal version, from the EconPapers/IDEAS listing
only (metadata, not read): *Set relations via families of scalar functions and approximate solutions in set
optimization*, Math. Oper. Res. 46(1), 361–381, 2021.

**Evidence basis.** Read in part: ar5iv rendering of v1 (`https://ar5iv.labs.arxiv.org/html/1812.03300`), 22 Dec 2026:
abstract; §1, first paragraphs; §2 up to Example 2.9 and Definition 2.17; §3, Definitions 3.1, 3.2, 3.7, Remarks
3.3–3.8, Proposition 3.9 with proof; §4, opening paragraph, Proposition 4.1, Theorems 4.2–4.3 (statements). Not read:
Examples 2.10–2.16 and 3.10–3.18, the rest of §4.

**Facts.**
- Set relation (§2): for a family Ψ of monotone ψ : Z → ℝ̄ and ψ^Δ(D) = inf_{z∈D} ψ(z),
  D₁ ≼_Ψ D₂ ⟺ ∀ψ ∈ Ψ : ψ^Δ(D₁) ≤ ψ^Δ(D₂). This is a lower-type (l-type) relation. Remark 2.5: the sup-extension
  ψ^∇(D) = sup_{z∈D} ψ(z) gives the symmetric theory, "adequate if maximization is the ultimate goal".
- Definition 3.2: x_ε is an (ε, Ψ)-minimizer of f : X → 𝒫(Z, Ψ) if ∃ψ ∈ Ψ : ψ^Δ(f(x_ε)) ≤ ψ^Δ(inf f[X]) + ε
  (finite case). Definition 3.1: M ≠ ∅ is an (ε, Ψ)-infimizer if ∀ψ ∈ Ψ : ψ^Δ(inf f[M]) ≤ ψ^Δ(inf f[X]) + ε.
  Definition 3.7: an (ε, Ψ)-solution is an (ε, Ψ)-infimizer whose elements are (ε, Ψ)-minimizers.
- Proposition 3.9: ε > 0 ⟹ (P) has an (ε, Ψ)-solution, for every f : X → 𝒫(Z, Ψ). The text before it: "As in the
  scalar case, an (ε,Ψ)-solution always exists for ε>0", with no compactness. The proof picks, ∀ψ, a point
  ε-optimal for ψ^Δ ∘ f.
- Remark 3.6: the Kutateladze-type εh-minimizer of a set-valued F (ref. [32], Kutateladze 1979):
  (z_ε − εh − C∖{0}) ∩ ⋃_x F(x) = ∅, a vector criterion. It cites [1] = Alonso-Durán, Rodríguez-Marín 2012 (J. Comput.
  Appl. Math. 236(17), 4421–4427), Definition 17, for a set-valued version of a relaxed Kutateladze notion, and
  [1, Corollaries 25–27] for existence under compactness.
- §4, opening paragraph: the exact (0, Ψ)-solutions exist under compactness and lower semicontinuity (Theorem 4.2).

**For us (my reading).**
- The approximate notion is "ε-close to the infimum for some ψ", not "not δ-dominated by another policy". Existence
  (Proposition 3.9) is the scalar fact that inf ψ^Δ ∘ f is ε-attained. It needs no bound below, but it says nothing
  about domination between policies.
- Not equivalent to the claim, and it does not imply (i)–(iii). It is evidence that existence of approximate
  solutions without compactness is standard in set optimization, by a scalar argument.

### W2. Qiu 2016: ε-efficient solutions in the sense of Németh, partial order principle

**Bibliographic data.** Qiu, J.-H. *A partial order principle and vector variational principle for ε-efficient
solutions in the sense of Németh*. arXiv:1611.03301v1, 10 Nov 2016 (only version; no journal reference on the arXiv
page).

**Evidence basis.** Read in part: arXiv HTML v1 (`https://arxiv.org/html/1611.03301v1`), 22 Dec 2026: abstract, §1
(whole), §2 (Theorem 2.1 with proof), §3 opening (Propositions 3.1–3.4, statements), §4 (Theorem 4.1 with the first part
of its proof, Theorems 4.2–4.3 with proofs, Remark 4.4), §5 (Theorem 5.1 and the first part of its proof), references
[18]–[47]. Not read: the rest of §3, §5 after the proof's start.

**Facts.**
- Definition 1.2 (from GJN, ref. [22], SIAM J. Optim. 17, 2006): C ⊆ D∖{0} coradiant (⋃_{β≥1} βC = C), ε > 0;
  x₀ ∈ S is (C, ε)-efficient if (f(S) − f(x₀)) ∩ (−εC) = ∅.
- Definition 1.3 (from refs. [22], [23], [33] = Németh 1986, [40]): H ⊆ D∖{0}, ε > 0; x₀ ∈ S is ε-efficient in the
  sense of Németh with respect to H if (f(S) − f(x₀)) ∩ (−εH − D) = ∅. It is the case C = H + D of Definition 1.2.
- §1, after Definition 1.3, and ref. [23, Definition 3.3]: M ≠ ∅ is D-bounded (by scalarization) if
  inf ξ(M) > −∞ ∀ξ ∈ D⁺.
- Theorem 2.1 (partial order principle, from ref. [42, Theorem 2.1]): (X, ⪯) a partial order, x₀ ∈ X, η monotone,
  S(x) = {x′ : x′ ⪯ x}; if (A) −∞ < inf η(S(x₀)) < +∞, (B) η strictly decreases along ≺ in S(x₀), and (C) every
  sequence x_n ∈ S(x_{n−1})∖{x_{n−1}} with η(x_n) − inf η(S(x_{n−1})) → 0 has a lower bound u ∈ ⋂_n S(x_n), then
  ∃x̂ ∈ S(x₀) : S(x̂) = {x̂}.
- Theorems 4.1–4.3 and 5.1: Ekeland-type principles. From an x₀ that is already ε-efficient (Németh), they give x̂
  with f(x₀) ∈ f(x̂) + γ d(x₀, x̂)H + D, d(x₀, x̂) < ε/γ, and f(x̂) ∉ f(x) + γ d(x̂, x)H + D ∀x ≠ x̂. The paper's point
  (abstract; §1, text after Theorem 1.5): the D-boundedness assumption of earlier versions ([23, Theorem 5.11],
  [40, Theorem 6.3]) is removed.
- No theorem in the parts read states that the set of ε-efficient solutions (Németh) is non-empty.

**For us (my reading).**
- With D = ℝ^k_+, H = {δ₁e₁, …, δ_ke_k} and ε = 1, Definition 1.3 is exactly the claim's relation for single-valued
  outcomes: x₀ is 1-efficient ⟺ ∄x ∈ S, i : f(x) + δ_ie_i ≤ f(x₀). So P_{ε,δ} with singleton O_ε(x_M) is the set of
  Németh 1-efficient policies for this H. This identifies the vector case of the claim with an established notion.
- Theorem 2.1 contains the claim's mechanism in abstract form: a monotone, bounded-below potential that strictly
  decreases along the order. In the claim each step lowers the potential by at least 1, so (C) holds vacuously and
  Theorem 2.1 gives (i)–(ii) for the relation "x′ = x or O_ε(x′) <_δ O_ε(x)", which is a partial order on Q_ε
  (see *My checks*). The paper does not state this application.
- The theorems of §4–§5 are Ekeland-type (perturbation γ d(x, x′)H in the decision space), not the claim.

### W3. Gutiérrez, López, Martínez 2022: generalized ε-quasi solutions of set optimization problems (l-type)

**Bibliographic data.** Gutiérrez, C., López, R., Martínez, J. *Generalized ε-quasi solutions of set optimization
problems*. J. Glob. Optim. 82(3), 559–576, 2022, doi:10.1007/s10898-021-01098-9 (published online 16 Oct 2021).

**Evidence basis.** Read in part: publisher's HTML (`https://link.springer.com/article/10.1007/s10898-021-01098-9`, ETH
licence), 22 Dec 2026: abstract, §1, §2 (notation, Eqs. (3)–(6), boundedness notions, Definition 2.9, Theorem 2.10),
§3 (Definition 3.1, Remark 3.2, Lemma 3.3, Remark 3.4), §4 (Propositions 4.1–4.2 with proofs, Corollary 4.3,
Proposition 4.4, Theorem 4.5 with proof, Remark 4.6), reference list. Not read: Propositions 3.5–3.8, Theorem 3.10,
the rest of §4 (asymptotic cone), §5 (optimality conditions).

**Facts.**
- Setting (§2): F : ℝⁿ ⇉ ℝ^m, C ⊆ dom F, D a solid pointed closed convex cone. Set order of lower type, Eq. (3):
  A ≤^ℓ_D B ⟺ B ⊆ A + D. Eq. (6): A ≨^ℓ_D B ⟺ B + D ⊊ A + D. "ℓ-bounded from below": ∃b ∀x : F(x) ⊆ b + D (§2,
  before Proposition 2.2).
- Definition 3.1: ε ≥ 0, G ⊆ ℝ^m non-empty, φ : ℝⁿ → [0, +∞) continuous, φ(x) > 0 for x ≠ 0, 𝒜 = (G, φ). x̄ ∈ C is
  a generalized ε-quasi ℓ-solution if ∄x ∈ C, e ∈ G : F(x) + εφ(x − x̄)e ≨^ℓ_D F(x̄); a strict one if
  ∄x ∈ C, e ∈ G : F(x) + εφ(x − x̄)e ≤^ℓ_D F(x̄). Remark 3.2(1): φ ≡ 1 and φ = ‖·‖ are "two important instances".
- Proposition 4.1(a): F ℓ-bounded from below ⟹ inf F_ξ > −∞ ∀ξ ∈ D⁺∖{0}, with F_ξ(x) = inf_{y∈F(x)} ⟨ξ, y⟩.
- Proposition 4.2: F D-bounded-valued from below, ε > 0 ⟹ every (δτ_G(ξ), φ)-quasi minimiser of F_ξ on C, with
  ξ ∈ D⁺∖{0}, τ_G(ξ) = inf_{e∈G} ⟨ξ, e⟩ > 0 and δ ∈ [0, ε), is a generalized ε-quasi ℓ-solution. Here
  (η, φ)-argmin_C F_ξ = {x̄ ∈ C : F_ξ(x̄) ≤ F_ξ(x) + ηφ(x − x̄) ∀x ∈ C}. Proof: a dominating x gives
  F_ξ(x̄) ≥ F_ξ(x) + εφ(x − x̄)⟨ξ, e⟩.
- Corollary 4.3(b): the same for G compact, G ⊆ D∖{0}, ξ ∈ int D⁺.
- Theorem 4.5 (existence): φ = ψ(‖·‖) with ψ subadditive, non-decreasing, continuous, ψ(0) = 0, ψ > 0 on (0, ∞); G
  closed with G ⊆ D∖{0} (or G convex, 0 ∉ cl G, D ⊆ cone G); F locally bounded, ℓ-osc, ℓ-bounded from below ⟹
  generalized ε-quasi ℓ-solutions exist ∀ε > 0. The proof uses an Ekeland principle (Proposition 4.4, from Qiu).
- Theorem 2.10 (from ref. [23], Kuroiwa 2001): C compact and closed ℓ-level sets ⟹ ℓ-efficient solutions exist.
- §1: Gutiérrez, Jiménez, Novo, Thibault 2010 (ref. [17]) "defined strict approximate solutions of SOPs under the set
  criterion"; they "proved a general existence result" (not read; see *Needs a download*).

**For us (my reading).**
- With D = ℝ^k_+, G = {δ₁e₁, …, δ_ke_k}, φ ≡ 1 and ε = 1, the strict generalized ε-quasi ℓ-solutions are the
  ℓ-type twin of P_{ε,δ}: ∄x, i : F(x̄) ⊆ F(x) + δ_ie_i + ℝ^k_+ (∀b ∈ F(x̄) ∃a ∈ F(x) : a + δ_ie_i ≤ b). The claim
  uses the u-type order (∀a ∃b), so the two are not the same notion.
- The paper states existence (Theorem 4.5) only for φ = ψ(‖·‖) with ψ(0) = 0, the "quasi" case, under continuity.
  For φ ≡ 1, Proposition 4.2 with Proposition 4.1(a) gives existence at once (a δτ_G(ξ)-minimiser of a bounded-below
  F_ξ exists), with no continuity. In the parts read, the paper does not state this case, and it gives no
  domination property.
- The mechanism of Proposition 4.2 is the claim's mechanism, written for the l-type order and a linear scalarisation:
  each domination step lowers F_ξ by at least ετ_G(ξ).

### W4. Khushboo, Lalitha 2019: a unified minimal solution in set optimization

**Bibliographic data.** Khushboo, Lalitha, C. S. *A unified minimal solution in set optimization*. J. Glob. Optim.
74(1), 195–211, 2019, doi:10.1007/s10898-019-00740-x.

**Evidence basis.** Read in part: publisher's HTML (`https://link.springer.com/article/10.1007/s10898-019-00740-x`, ETH
licence), 22 Dec 2026: abstract, §1, §3 up to Lemma 3.1, §5 opening, Definition 5.1, Example 5.1, Remark 5.1,
Theorems 5.1–5.2 (statements; proof of 5.1). Not read: §2, §4, the rest of §5, §6–§8.

**Facts.**
- §3: A ≼^l_S B ⟺ B ⊆ A − S, for a non-empty proper S ⊆ Y. Remark 3.1: S = −K gives Kuroiwa's lower set less
  relation; S = −E (E an improvement set) gives Dhingra and Lalitha's relation (ref. [3]).
- Definition 5.1: x̄ is S-l-minimal if F(x) ≼^l_S F(x̄) ⟹ F(x̄) ≼^l_S F(x). Remark 5.1(iii): with S = −E these
  solutions unify four types of approximate solutions (from ref. [3], Dhingra and Lalitha, Fig. 3.1).
- Theorem 5.1 (the existence result): 0 ∈ S, S + S ⊆ S, X compact in a Hausdorff topological vector space, and
  {u : F(u) ≼^l_S F(x)} closed ∀x ⟹ S-l-Min ≠ ∅. The proof cites Flores-Bazán, Hernández, Novo (ref. [7], Theorem 5.1).

**For us (my reading).** Lower-type order only; the existence result needs 0 ∈ S, which excludes the approximate
case S = −E (an improvement set has 0 ∉ E), and it needs compactness. Not the claim.

### W5. Köbis, Köbis, Qin 2020: approximate minimal elements of families of sets, for any set relation

**Bibliographic data.** Köbis, E., Köbis, M. A., Qin, X. *An inequality approach to approximate solutions of set
optimization problems in real linear spaces*. Mathematics 8(1), 143, 2020, doi:10.3390/math8010143, open access
(title, authors and DOI as on the publisher's page).

**Evidence basis.** Read in part: publisher's HTML (`https://www.mdpi.com/2227-7390/8/1/143`), 22 Dec 2026: abstract,
§1 (part), §2 (Definitions 1–4, Proposition 1, Corollary 1, Theorems 1–3, Corollaries 2–7), §3 (Definitions 5–6,
the setting of problem (2), Proposition 2), §4 (Algorithms 1–2, Remarks 2–3, Theorem 6, Lemma 1, Theorem 7,
Assumptions 3–4, Example 1, Lemma 2, Theorem 8, start of Example 2), conclusions, reference list. Not read: §3 after
Proposition 2 (Theorems 4–5, Assumptions 1–2, Corollaries 8–10: headings only).

**Facts.**
- Definition 2 (upper set less relation, from ref. [32]): A ⪯^u_C B ⟺ A ⊆ B − C, for any C ⊆ Y.
- Definition 6: 𝒜 ⊆ 𝒫(Y), H ∈ 𝒫(Y), H ≠ Y, ⪯ any binary relation on 𝒜. Ā ∈ 𝒜 is
  (a) H¹-approximate minimal if A ⪯ Ā, A ∈ 𝒜 ⟹ Ā ⪯ A + H;
  (b) H²-approximate minimal if A + H ⪯ Ā, A ∈ 𝒜 ⟹ Ā ⪯ A + H;
  (c) H³-approximate minimal if A + H ⋠ Ā ∀A ∈ 𝒜∖{Ā}, "an approximate version of the well-known nondomination
  concept" (text after Definition 6). The three notions extend those of ref. [38] (Gutiérrez, Huerga, Köbis, Tammer
  2017, Appl. Anal. Optim.), given there for the lower set less relation.
- §3, text before Definition 6: existence of minimal elements "can only be guaranteed under additional assumptions";
  for existence in set optimization it points to ref. [37] (Jahn, Ha 2011, J. Optim. Theory Appl. 148).
- Theorem 7: for a finite family, Algorithm 2 (Graef–Younes with backward iteration) returns exactly the
  H³-approximate minimal elements. No existence theorem for infinite families appears in the parts read.

**For us (my reading).**
- With ⪯ = ⪯^u_{ℝ^k_+} (the study's ⊑) and H = {δ_ie_i}, Definition 6(c) reads: ∄x′ : O_ε(x′) + δ_ie_i ⊑ O_ε(x̄)
  (with O_ε(x′) ≠ O_ε(x̄)). So P_{ε,δ} = ⋂_{i=1}^k {x̄ : O_ε(x̄) is {δ_ie_i}³-approximate minimal}. The single choice
  H = {δ₁e₁, …, δ_ke_k} gives a different set: A + H ⊑ Ā needs all i at once, so its H³-minimal set contains P_{ε,δ}.
- The notion of the claim is thus an intersection of established approximate-nondomination notions. The paper gives
  no existence result and no domination property for it.

### W6. Qiu 2013/2014: a pre-order principle (abstract existence and domination)

**Bibliographic data.** Qiu, J.-H. *A pre-order principle and set-valued Ekeland variational principle*.
arXiv:1311.4951v1, 20 Nov 2013 (only version, 47 pp.). Journal version, from the reference list of W2 (ref. [42]):
J. Math. Anal. Appl. 419 (2014), 904–937 (not read).

**Evidence basis.** Read in part: ar5iv rendering of v1 (`https://ar5iv.labs.arxiv.org/html/1311.4951`), 22 Dec 2026:
title, abstract, §2 (Theorem 2.1 with proof, Remark 2.1). The rest was only searched by keyword.

**Facts.**
- Theorem 2.1 (§2): ⪯ a transitive relation on X ≠ ∅, x₀ ∈ X with S(x₀) = {x : x ⪯ x₀} ≠ ∅, η : X → ℝ ∪ {±∞}
  monotone (x₁ ⪯ x₂ ⟹ η(x₁) ≤ η(x₂)). If
  (A) −∞ < inf η(S(x₀)) < +∞;
  (B) ∀x ∈ S(x₀) with η(x) finite, ∀x′ ∈ S(x)∖{x} : η(x) > η(x′);
  (C) every sequence x_n ∈ S(x_{n−1}) with η(x_n) − inf η(S(x_{n−1})) → 0 has some u ∈ ⋂_n S(x_n);
  then ∃x̂ : x̂ ∈ S(x₀) and S(x̂) ⊆ {x̂}.
- Remark 2.1: "there exists a strong minimal point dominated by any given point"; the principle "is specially made
  for deriving EVPs" (Ekeland variational principles).

**For us (my reading).**
- Take X = Q_ε, x′ ⪯ x ⟺ x′ = x ∨ O_ε(x′) <_δ O_ε(x), and η = Σ_j s_j/δ_j. Then (B) holds with a drop of at
  least 1, (A) holds because every F_j is bounded below, and (C) holds because a sequence as in (C) has at most
  finitely many strict steps, so it is eventually constant. Theorem 2.1 gives, ∀x₀ ∈ Q_ε, an x̂ ∈ P_{ε,δ} with
  x̂ = x₀ or O_ε(x̂) <_δ O_ε(x₀): this is (i) and (ii) of the claim.
- So (i)–(ii) are a direct corollary of a published abstract principle (of Brezis–Browder type). The paper does not
  state the corollary, nor anything about set orders between outcome sets of a follower.

### W7. Hamel, Heyde, Löhne, Rudloff, Schrage 2014/2015: set optimization survey (complete-lattice approach)

**Bibliographic data.** Hamel, A. H., Heyde, F., Löhne, A., Rudloff, B., Schrage, C. *Set optimization – a rather short
introduction*. arXiv:1404.5928 (version dated 2 May 2014 in the rendering). Book version, from W1's reference [21]:
in Hamel et al. (eds), *Set Optimization and Applications – The State of the Art*, Springer 2015, pp. 65–141 (not
read).

**Evidence basis.** Read in part: ar5iv rendering (`https://ar5iv.labs.arxiv.org/html/1404.5928`), 22 Dec 2026:
abstract, §3.1 from the definition of minimal elements to Proposition 3.5, Propositions 4.9–4.10 and Theorem 4.11
(statements), §7.3 (Definition 7.5 and the text after it). The rest was only searched by keyword.

**Facts.**
- §3.1: for 𝒜 ⊆ 𝓕(Z, C) (closed sets with A = cl(A + C)), ordered by ⊇, Ā is minimal if A ⊇ Ā ⟹ A = Ā.
  Definition 3.4: 𝒜 has the domination property if ∀A ∈ 𝒜 ∃Ā ∈ Min 𝒜 : Ā ⊇ A. Proposition 3.5: with the domination
  property, the set of minimizers is a full solution.
- Proposition 4.10: f level-closed and dom f compact ⟹ f[X] has the domination property (a Weierstrass-type route).
- §7.3, Definition 7.5: approximate "(D, ε)-solutions": M ⊆ dom f with inf f[M] ⊕ D(ε) ⊇ inf f[X] and each x ∈ M a
  minimizer; e.g. D(ε) = C − εc (text after Definition 7.5).

**For us (my reading).** Lower-type (⊇ on upper sets) complete-lattice approach. Its approximation is "close to the
infimum", and its domination property is proved by compactness. Not the claim. It confirms that "domination
property" is the standard name for (ii) in set optimization (Definition 3.4).

## Checks by the main session (22 Dec 2026)

- W6 (Qiu, arXiv:1311.4951v1), Theorem 2.1, seen in the source: a pre-order (X, ⪯), x0 with S(x0) ≠ ∅, η monotone,
  conditions (A) finite infimum of η on S(x0), (B) strict decrease of η off the diagonal, (C) the sequence condition;
  conclusion: some x̂ ∈ S(x0) with S(x̂) ⊂ {x̂}. With η = Σ_j s_j/δ_j each δ-improvement lowers η by at least 1, so
  (A)–(C) hold and items (i) and (ii) of the proposition follow. Holds.
- W5, Definition 6(c): not checked by the main session (its formulas render as images in the HTML). W3: not checked.

## My checks

My own derivations, not from a source. Notation of *The claim*. Under assumption (A) of *The claim*, A_ε(x_M) =
F(x_M, BR_ε(x_M)) is non-empty and compact, O_ε(x_M) = Max A_ε(x_M), and s_j(x_M) := max_{x_O ∈ BR_ε(x_M)} F_j(x_M, x_O)
= max_{a ∈ O_ε(x_M)} a_j (every point of a compact set lies below a maximal point; record C2, *My checks*, item 1).

1. **Order facts.** <_δ is transitive: a + δ_ie_i ≤ b and b + δ_le_l ≤ c ⟹ a + δ_ie_i ≤ c. It is irreflexive on
   non-empty compact sets: for a ∈ argmax_{a∈A} a_i, a + δ_ie_i ≤ a′ ∈ A gives a′_i ≥ a_i + δ_i. And
   O_ε(x′) <_δ O_ε(x) ⟹ O_ε(x′) ⊏ O_ε(x): ⊑ holds since a ≤ a + δ_ie_i ≤ b; O_ε(x) ⊑ O_ε(x′) would give
   O_ε(x′) + δ_ie_i ⊑ O_ε(x′), against irreflexivity. Hence (iii) P_ε ⊆ P_{ε,δ}, and x′ ⪯ x :⟺ x′ = x ∨
   O_ε(x′) <_δ O_ε(x) is a partial order on Q_ε.
2. **Potential.** O_ε(x′) <_δ O_ε(x) via i ⟹ s_j(x′) ≤ s_j(x) ∀j and s_i(x′) ≤ s_i(x) − δ_i (take a′ attaining
   s_j(x′), then a′ + δ_ie_i ≤ b ∈ O_ε(x)). So η := Σ_j s_j/δ_j drops by at least 1 per step. The potential
   m(x) := max_{a∈O_ε(x)} Σ_j a_j/δ_j also drops by at least 1 per step, and m ≤ η.
3. **Hypotheses.** The proof uses only inf_{Q_ε} η > −∞, which "every F_j bounded below" implies; for instance it
   suffices that every s_j is bounded below on Q_ε (a bound on worst outcomes only). No coordinate can be dropped:
   with k = 2, δ = (1, 1) and O_ε(x_n) = {(0, −n)}, n ∈ ℕ, each x_{n+1} δ-dominates x_n and P_{ε,δ} = ∅. Q_ε ≠ ∅ is
   needed for (i) only. No continuity or compactness in x_M is used beyond (A) (which makes s_j finite and gives
   item 1).
4. **(i) and (ii) without chains.** Fix x ∈ Q_ε and D(x) := {x} ∪ {x′ ∈ Q_ε : O_ε(x′) <_δ O_ε(x)}. Pick x̂ ∈ D(x)
   with η(x̂) < inf_{D(x)} η + 1. A policy that δ-dominates x̂ lies in D(x) (item 1, transitivity) and has
   η ≤ η(x̂) − 1 < inf_{D(x)} η, impossible. So x̂ ∈ P_{ε,δ}, and x̂ = x or O_ε(x̂) <_δ O_ε(x). With x ∉ P_{ε,δ}, x̂ ≠ x
   (x̂ ∈ P_{ε,δ}): this is (ii); with any x ∈ Q_ε it gives (i). The same follows from W6, Theorem 2.1.
5. **Identifications.** Single-valued outcomes (O_ε(x) = {f(x)}): P_{ε,δ} is the set of 1-efficient policies in the
   sense of Németh with H = {δ₁e₁, …, δ_ke_k} (W2, Definition 1.3). Equivalently, with ‖d‖_δ := max_j |d_j|/δ_j:
   ∄x′ : f(x′) ≤ f(x), ‖f(x) − f(x′)‖_δ ≥ 1 (a norm-ball, "Tanaka-type" form; the source definition is not read, see
   *Leads not read*). Set-valued outcomes: P_{ε,δ} = ⋂_i {x̄ : O_ε(x̄) is {δ_ie_i}³-approximate minimal w.r.t. ⪯^u_{ℝ^k_+}}
   (W5, Definition 6(c)). Lower-type twin: W3, Definition 3.1, strict version, with φ ≡ 1, G = {δ_ie_i}, ε = 1.
6. **u-type version of W3, Proposition 4.2.** For ξ ∈ ℝ^k with ξ > 0, let F^ξ(x) := sup_{a∈O_ε(x)} ⟨ξ, a⟩ and
   τ := min_i ξ_iδ_i > 0. O_ε(x′) <_δ O_ε(x) via i ⟹ F^ξ(x′) + ξ_iδ_i ≤ F^ξ(x). So every x̄ with F^ξ(x̄) < inf F^ξ + τ
   lies in P_{ε,δ}. With ξ_j = 1/δ_j this is the potential m of item 2. Under the claim's hypothesis (every F_j bounded
   below), inf F^ξ > −∞, so this gives (i) by one sup-scalarisation. (With only the s_j bounded below, m can be
   unbounded below, e.g. O_ε(x_n) = {(0, −n), (−n, 0)}; then use η, item 4.)
7. **Limit δ → 0 (beyond the claim, one line).** ⋂_{δ>0} P_{ε,δ} can be larger than P_ε: with O_ε(x) = {(1,0), (0,1)},
   O_ε(x′) = {(1,0)} and Q_ε = {x, x′}, O_ε(x′) ⊏ O_ε(x) but no δ > 0 gives O_ε(x′) <_δ O_ε(x); so P_ε = {x′} while
   P_{ε,δ} = {x, x′} ∀δ. For single-valued outcomes, ⋂_δ P_{ε,δ} is the Pareto set.
8. **Numerical check.** `checks/check_delta_claim.py` draws 3000 random finite instances (2–9 policies, k = 1–3,
   finite outcome sets reduced to maximal points) and checks items 1, 2 and the claim (i)–(iii); all checks pass. It also
   checks the chain of item 3: each x_{n+1} δ-dominates x_n, and in each truncation x_0, …, x_t only x_t is not
   δ-dominated (asserted since 29 Dec 2026; run of 29 Dec 2026: all checks pass).
   Limit: on a finite set, (i) and (ii) follow from irreflexivity and transitivity alone (item 1). So the 3000
   instances do not test the role of the bound below, which is what the claim is about. They test items 1 and 2;
   item 2, the drop of the potentials by at least 1 per step, is what the proof combines with the bound. Only the
   chain of item 3 bears on the bound, and it is one example.

## Answer for the main agent

- **Is the claim published as stated? Not found.** No work read states (i)–(iii) for the upper-type set order ⊑
  with per-objective thresholds "∃i : 𝒜 + δ_ie_i ⊑ ℬ", nor any existence result for pessimistic bilevel problems with
  several leader objectives and a tolerance on the leader's comparison. Evidence basis: seven works read in part
  (W1–W7); the likeliest sources are not readable without a download (below).
- **The notion is established.**
  - Single-valued outcomes: P_{ε,δ} is Németh's ε-efficiency with H = {δ₁e₁, …, δ_ke_k}, ε = 1 (Qiu 2016,
    arXiv:1611.03301, Definition 1.3, which credits Németh 1986 and Gutiérrez–Jiménez–Novo 2006).
  - Set-valued outcomes: P_{ε,δ} = ⋂_i of the "H³-approximate minimal" solutions with H = {δ_ie_i} for the upper set
    less relation (Köbis, Köbis, Qin 2020, Mathematics 8, 143, Definition 6(c) with Definition 2). The paper gives
    no existence result for infinite families.
  - Lower-type twin: Gutiérrez, López, Martínez 2022 (J. Glob. Optim. 82, 559–576), Definition 3.1 with φ ≡ 1 and
    G = {δ_ie_i}.
- **Each part has a known source of the argument; none is equivalent to the claim.**
  - (i), lower-type order: Gutiérrez–López–Martínez 2022, Proposition 4.2 with Proposition 4.1(a). An approximate
    minimiser of a linear scalarisation is an approximate solution. With φ ≡ 1 this gives existence under
    boundedness below alone; in the parts read, the paper states existence only for φ = ψ(‖·‖) and under
    continuity (Theorem 4.5).
    For single-valued outcomes the two orders coincide, so this covers the vector case of (i). The upper-type
    version needs a sup-scalarisation (*My checks*, item 6); I found it in no source.
  - (i) and (ii) together: a direct corollary of Qiu's pre-order principle (arXiv:1311.4951, Theorem 2.1; J. Math.
    Anal. Appl. 419, 2014), with η = Σ_j s_j/δ_j (*My checks*, items 2 and 4). This is a Brezis–Browder-type
    principle. The paper does not state the corollary.
  - (iii) is immediate: <_δ ⊆ ⊏ (*My checks*, item 1). It is the analogue of "efficient ⟹ ε-efficient".
- **Weaker and different results found:**
  - Crespi–Hamel–Rocca–Schrage (arXiv:1812.03300, Proposition 3.9): approximate solutions always exist for ε > 0. Their
    notion is "close to the infimum via some scalar function", not non-domination.
  - Khushboo–Lalitha 2019 (Theorem 5.1) and Hamel et al. survey (Proposition 4.10): exact solutions and the domination
    property, under compactness.
- **What is new (my reading):** the combination. The claim works on the upper-type order between fronts of worst
  ε-best-response outcomes, with per-objective thresholds and the domination property (ii). Beyond (A), it needs no
  continuity or compactness in x_M, and only a lower bound on worst outcomes. It is a short corollary of known
  principles. Following the user's rules, it should be stated as a fact with citations, not as a new theorem. Cite
  Qiu 2014, Theorem 2.1 (or Brezis–Browder 1976, not read) for (i)–(ii), and Köbis et al. 2020, Definition 6(c), for
  the notion.
- **Hypotheses:** "every F_j bounded below" can be weakened to "every s_j bounded below on Q_ε" (worst outcomes only).
  No coordinate can be dropped (counterexample in *My checks*, item 3). (A) cannot be dropped either: without it,
  BR_ε(x_M) can be empty and (i)–(iii) fail (*The claim*).
- **Caveat for using P_{ε,δ} as a target:** P_{ε,δ} does not shrink to P_ε as δ → 0 when outcome sets are not
  singletons (*My checks*, item 7).
- **Reads that could change this answer, by value:** Gutiérrez–Jiménez–Novo–Thibault 2010 (existence of strict
  approximate set-type solutions; ScienceDirect, CAPTCHA); Tanaka 1995 (existence and domination property for
  norm-ball approximate efficiency, vector case; per a search snippet only); Gutiérrez–López–Novo 2010 (existence of
  generalized ε-quasi-solutions, vector case); Ogata–Tanaka (Tanaka-type approximate minimality in set optimization).

## Leads not read

| Lead | Where seen | Why it matters | Access |
|---|---|---|---|
| Németh, A. B. (1986), *A nonconvex vector minimization problem*, Nonlinear Anal. 10, 669–678 | W2, ref. [33] | origin of Németh's ε-efficiency (the vector case of P_{ε,δ}) | ScienceDirect; not tried (the site showed a CAPTCHA for another article) |
| Németh, A. B. (1989), *Between Pareto efficiency and Pareto ε-efficiency*, Optimization 20(5), 615–637 | search, 22 Dec 2026 (publisher metadata) | existence results for efficient points, per its abstract (not read) | Taylor & Francis; a page of the Romanian ICTP site may hold a copy (not checked) |
| Isac, G. (1996), *The Ekeland's principle and the Pareto ε-efficiency*, LNEMS 432, 148–163 | W2, ref. [28] | Pareto ε-efficiency and existence | Springer chapter, PDF |
| Hamel, A. H., Löhne, A. (2006), *Minimal element theorems and Ekeland's principle with set relations*, J. Nonlinear Convex Anal. 7(1), 19–37 | W1, ref. [23] | existence with u- and l-type set relations under boundedness | Yokohama Publishers; not tried |
| Brezis, H., Browder, F. E. (1976), *A general principle on ordered sets in nonlinear functional analysis*, Adv. Math. 21, 355–364 | my memory, not checked | the classical ordering principle behind W6 | not tried |
| Gutiérrez, Jiménez, Novo (2006), SIAM J. Optim. 17, 688–710; (2008), SIAM J. Control Optim. 47, 883–903 | W2, refs. [22], [23] | (C, ε)-efficiency; D-boundedness and Ekeland principles | SIAM (CAPTCHA per the workstation notes) |
| Flores-Bazán, Hernández, Novo (2008), J. Glob. Optim. 41, 43–60 | W4, ref. [7] (title not confirmed) | existence under quasi-orders, used for set optimization | Springer; not tried |
| Jahn, J., Ha, T. X. D. (2011), *New order relations in set optimization*, J. Optim. Theory Appl. 148, 209–236 | W5, ref. [37] | existence of minimal elements in set optimization | Springer; not tried |
| Dhingra, M., Lalitha, C. S. (2017), approximate solutions with improvement sets (Optimization; Yugoslav J. Oper. Res.) | W4, ref. [3]; searches | E-l-minimal solutions, four approximate notions unified | not found (one guessed URL was a different paper) |

## Needs a download

In order of value for the question. Sizes from HTTP HEAD requests from the workstation, 22 Dec 2026 (Springer PDFs:
HTTP 200 under the ETH licence). Nothing was downloaded.

| Work | URL | Size | Why it is needed |
|---|---|---|---|
| Gutiérrez, Jiménez, Novo, Thibault (2010), *Strict approximate solutions in set-valued optimization with applications to the approximate Ekeland variational principle*, Nonlinear Anal. 73, 3842–3855, doi:10.1016/j.na.2010.08.012 | `https://www.sciencedirect.com/science/article/pii/S0362546X10005596` | unknown (ScienceDirect: CAPTCHA, HTTP 403) | strict approximate solutions with the set criterion and "a general existence result" (W3, §1): the closest lead for (i)–(ii) |
| Tanaka, T. (1995), *Approximately efficient solutions for vector optimization problems*, RIMS Kôkyûroku 899, 159–166 | `https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/0899-21.pdf` | 939,352 B | existence and a domination property for norm-ball approximate efficiency (per a search snippet only); vector case of (i)–(ii) |
| Gutiérrez, López, Novo (2010), *Generalized ε-quasi-solutions in multiobjective optimization problems: existence results and optimality conditions*, Nonlinear Anal. 72, 4331–4346, doi:10.1016/j.na.2010.02.012 | via the DOI (ScienceDirect) | unknown (ScienceDirect) | vector version of W3; may state existence for φ ≡ 1 |
| Ogata, Y., Tanaka, T., RIMS Kôkyûroku 2112, p. 184 and 2114, p. 235 (titles in Japanese) | `https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/2112-26.pdf`; `.../2114-33.pdf` | 3,709,856 B; 524,289 B | Tanaka-type approximate minimality in set optimization (topic from search snippets) |
| Gutiérrez, Jiménez, Novo (2011), *A generic approach to approximate efficiency and applications to vector optimization with set-valued maps*, J. Glob. Optim. 49, 313–342, doi:10.1007/s10898-010-9546-4 | `https://link.springer.com/content/pdf/10.1007/s10898-010-9546-4.pdf` | 371,531 B | G(ε)-efficiency with existence results (per metadata) |
| Gutiérrez, Huerga, Köbis, Tammer (2017), *Approximate solutions of set-valued optimization problems using set-criteria*, Appl. Anal. Optim. (1, 477–500 per W5; 3, 501–519 per W3) | no URL found; also a chapter of E. Köbis's habilitation, `https://opendata.uni-halle.de/bitstream/1981185920/35889/1/Habil_Druckfassung_Bibliothek.pdf` | unknown (HEAD returns an HTML page) | origin of the three approximate notions of W5 (l-type) |
| Alonso-Durán, Rodríguez-Marín (2012), *On approximate solutions in set-valued optimization problems*, J. Comput. Appl. Math. 236(17), 4421–4427, doi:10.1016/j.cam.2012.04.012 (DOI from a listing, not confirmed) | via the DOI (ScienceDirect) | unknown | Definition 17 and Corollaries 25–27 (existence under compactness), per W1 |
| Kuroiwa, D. (1997), *The natural criteria in set-valued optimization*, RIMS Kôkyûroku 1031, 85–90 | `https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1031-8.pdf` | 487,921 B | origin of the u-type and l-type criteria |
| Lemaire, B. (1992), *Approximation in multiobjective optimization*, J. Glob. Optim. 2, 117–132, doi:10.1007/BF00122049 | `https://link.springer.com/content/pdf/10.1007/BF00122049.pdf` | 693,716 B | the linear-scalarisation approach that W3, §4 extends |
| Gutiérrez, Jiménez, Novo (2006), *On approximate efficiency in multiobjective programming*, Math. Methods Oper. Res. 64, 165–185, doi:10.1007/s00186-006-0078-0 | `https://link.springer.com/content/pdf/10.1007/s00186-006-0078-0.pdf` | 202,212 B | (C, ε)-efficiency, the unifying notion |
| Gao, Hou, Yang (2012), *Existence and optimality conditions for approximate solutions to vector optimization problems*, J. Optim. Theory Appl. 152, 97–120, doi:10.1007/s10957-011-9891-6 | `https://link.springer.com/content/pdf/10.1007/s10957-011-9891-6.pdf` | 701,433 B | existence of approximate solutions (per metadata) |
| Tanaka, T. (1996), *Approximately efficient solutions in vector optimization*, J. Multi-Criteria Decis. Anal. 5, 271–278, doi:10.1002/(SICI)1099-1360(199612)5:4<271::AID-MCDA114>3.0.CO;2-W | via the DOI (Wiley) | unknown (HTTP 403 to scripts) | journal version of the 1995 note |
| Chicco, Mignanego, Pusillo, Tijs (2011), *Vector optimization problems via improvement sets*, J. Optim. Theory Appl. 150, 516–529, doi:10.1007/s10957-011-9851-1 | `https://link.springer.com/content/pdf/10.1007/s10957-011-9851-1.pdf` | 567,209 B | E-optimality; a possible existence result |
| Dentcheva, Helbig (1996), J. Optim. Theory Appl. 89, 325–349, doi:10.1007/BF02192533 | `https://link.springer.com/content/pdf/10.1007/BF02192533.pdf` | 943,767 B | ε-solutions and level sets in vector optimization |
| Loridan (1984), J. Optim. Theory Appl. 43, 265–276, doi:10.1007/BF00936165 | `https://link.springer.com/content/pdf/10.1007/BF00936165.pdf` | 448,565 B | first ε-solutions in vector minimisation |
| White (1986), J. Optim. Theory Appl. 49, 319–337, doi:10.1007/BF00940762 | `https://link.springer.com/content/pdf/10.1007/BF00940762.pdf` | 1,006,194 B | six ε-efficiency notions |
| Engau, Wiecek (2007), OR Spectrum 29, 335–350, doi:10.1007/s00291-006-0044-5 | `https://link.springer.com/content/pdf/10.1007/s00291-006-0044-5.pdf` | 458,143 B | generation of ε-efficient solutions |
