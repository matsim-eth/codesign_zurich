/-
  Formal audit of: "The front of policies with a tolerance: definitions, proposition and proof"
  (source: phase_1/lean-audit/target-existence/paper.md, 22 Dec 2026).
  Items D1, A1, D2, P1 (a), (b), (c) and the proof of P1, steps 1-7.
  Checked with Lean 4.36.0-rc2 and Mathlib v4.36.0-rc2. No `sorry`; no axioms beyond
  propext, Classical.choice and Quot.sound.
-/
import Mathlib

set_option autoImplicit false
set_option linter.style.longLine false

namespace TargetExistence

open Set

/-- D1 (scoping.tex, section Target, lines 49-66), the data:
"Let $X_M$ be the set of policies of the municipality, $X_O$ the set of strategies of the robotaxi operator and,
for $x_M \in X_M$, $X_O(x_M) \subseteq X_O$ the strategies that $x_M$ allows. [...] Let $\Pi : \mathcal{D} \to
\mathbb{R}$ be the operator's profit, $F : \mathcal{D} \to \mathbb{R}^k$ the municipality's objectives, each to be
minimised, and $G : \mathcal{D} \to \mathbb{R}^h$ its constraints."

Translation: `XM` is the type $X_M$, `XO` the type $X_O$ with a topology (nothing more is stated about it: no
Hausdorff or other separation axiom). `XOf x` is $X_O(x)$. The maps `profit` ($\Pi$), `F` and `G` are total
functions on `XM → XO`, used only on `D` (the paper defines them on $\mathcal{D}$ only; their values off `D` never
enter a definition). `ℝ^k` is `Fin k → ℝ` with the product topology. -/
structure Data (XM XO : Type*) [TopologicalSpace XO] (k h : ℕ) where
  /-- $X_O(x_M) \subseteq X_O$, the strategies that $x_M$ allows. -/
  XOf : XM → Set XO
  /-- $\Pi$, the operator's profit. -/
  profit : XM → XO → ℝ
  /-- $F$, the municipality's objectives, each to be minimised. -/
  F : XM → XO → (Fin k → ℝ)
  /-- $G$, the municipality's constraints. -/
  G : XM → XO → (Fin h → ℝ)

section Defs

variable {XM XO : Type*} [TopologicalSpace XO] {k h : ℕ}

/-- D1, the set $\mathcal{D}$: "Let $\mathcal{D} = \{(x_M, x_O) : x_M \in X_M,\ x_O \in X_O(x_M)\}$." -/
def Data.D (T : Data XM XO k h) : Set (XM × XO) := {p | p.2 ∈ T.XOf p.1}

/-- D1, the strict order on $\mathbb{R}^k$: "Let $\le$ be the componentwise order on $\mathbb{R}^n$, for every $n$.
For $a, b \in \mathbb{R}^k$, let $a \prec b$ if $a \le b$ and $a \ne b$."
(`≤` on `Fin k → ℝ` is Mathlib's componentwise order.) -/
def Prec (a b : Fin k → ℝ) : Prop := a ≤ b ∧ a ≠ b

/-- D1, the set order $\sqsubseteq$: "For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let
$\mathcal{A} \sqsubseteq \mathcal{B}$ if $\forall a \in \mathcal{A}\ \exists b \in \mathcal{B} : a \le b$". -/
def SetLe (A B : Set (Fin k → ℝ)) : Prop := ∀ a ∈ A, ∃ b ∈ B, a ≤ b

/-- D1, the set order $\sqsubset$: "$\mathcal{A} \sqsubset \mathcal{B}$ if $\mathcal{A} \sqsubseteq \mathcal{B}$ and
$\mathcal{B} \not\sqsubseteq \mathcal{A}$." -/
def SetLt (A B : Set (Fin k → ℝ)) : Prop := SetLe A B ∧ ¬ SetLe B A

/-- D1, the maximal profit, the "$\max_{x'_O \in X_O(x_M)} \Pi(x_M, x'_O)$" of $\mathrm{BR}_\varepsilon$.
Translation: `sSup` of the image. By Assumption 1 the set is non-empty, compact and the image is compact, so the
supremum is a maximum (lemma `Assumption1.isGreatest_maxProfit`); no junk value of `sSup` is used. -/
noncomputable def Data.maxProfit (T : Data XM XO k h) (x : XM) : ℝ := sSup (T.profit x '' T.XOf x)

/-- D1: "$\mathrm{BR}_\varepsilon(x_M) = \{x_O \in X_O(x_M) : \Pi(x_M, x_O) \ge \max_{x'_O \in X_O(x_M)}
\Pi(x_M, x'_O) - \varepsilon\}$". -/
noncomputable def Data.BR (T : Data XM XO k h) (ε : ℝ) (x : XM) : Set XO :=
  {y | y ∈ T.XOf x ∧ T.maxProfit x - ε ≤ T.profit x y}

/-- D1: "$W_\varepsilon(x_M) = \{x_O \in \mathrm{BR}_\varepsilon(x_M) : \nexists\, x'_O \in
\mathrm{BR}_\varepsilon(x_M),\ F(x_M, x_O) \prec F(x_M, x'_O)\}$". -/
noncomputable def Data.W (T : Data XM XO k h) (ε : ℝ) (x : XM) : Set XO :=
  {y | y ∈ T.BR ε x ∧ ¬ ∃ y' ∈ T.BR ε x, Prec (T.F x y) (T.F x y')}

/-- D1: "$O_\varepsilon(x_M) = F(x_M, W_\varepsilon(x_M))$". -/
noncomputable def Data.O (T : Data XM XO k h) (ε : ℝ) (x : XM) : Set (Fin k → ℝ) :=
  T.F x '' T.W ε x

/-- D1: "$Q_\varepsilon = \{x_M \in X_M : G(x_M, x_O) \le 0\ \forall x_O \in \mathrm{BR}_\varepsilon(x_M)\}$". -/
noncomputable def Data.Q (T : Data XM XO k h) (ε : ℝ) : Set XM :=
  {x | ∀ y ∈ T.BR ε x, T.G x y ≤ 0}

/-- D1: "$P_\varepsilon = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\ O_\varepsilon(x'_M)
\sqsubset O_\varepsilon(x_M)\}$". -/
noncomputable def Data.P (T : Data XM XO k h) (ε : ℝ) : Set XM :=
  {x | x ∈ T.Q ε ∧ ¬ ∃ x' ∈ T.Q ε, SetLt (T.O ε x') (T.O ε x)}

/-- A1 (scoping.tex, section Target, lines 53-54): "For every $x_M \in X_M$, $X_O(x_M)$ is non-empty and compact,
and $\Pi(x_M, \cdot)$ and $F(x_M, \cdot)$ are continuous."
Translation: `IsCompact` in the topology of `XO` (no separation axiom). "Continuous" is read as continuous on
$X_O(x_M)$, the domain of the functions: `ContinuousOn`, which is the subspace topology and the weakest reading. -/
structure Assumption1 (T : Data XM XO k h) : Prop where
  /-- "$X_O(x_M)$ is non-empty" -/
  nonempty : ∀ x, (T.XOf x).Nonempty
  /-- "$X_O(x_M)$ is [...] compact" -/
  compact : ∀ x, IsCompact (T.XOf x)
  /-- "$\Pi(x_M, \cdot)$ [is] continuous" -/
  cont_profit : ∀ x, ContinuousOn (T.profit x) (T.XOf x)
  /-- "$F(x_M, \cdot)$ [is] continuous" -/
  cont_F : ∀ x, ContinuousOn (T.F x) (T.XOf x)

/-- D2 (proposal of 22 Dec 2026): "Let $e_i$ be the $i$-th unit vector of $\mathbb{R}^k$. For
$\mathcal{A} \subseteq \mathbb{R}^k$ and $v \in \mathbb{R}^k$, let $\mathcal{A} + v = \{a + v : a \in \mathcal{A}\}$." -/
def shift (A : Set (Fin k → ℝ)) (v : Fin k → ℝ) : Set (Fin k → ℝ) := (fun a => a + v) '' A

/-- D2: "$\mathcal{A} \sqsubset_\delta \mathcal{B} \iff \exists\, i \in \{1, \dots, k\} :
\mathcal{A} + \delta_i e_i \sqsubseteq \mathcal{B}$", with $e_i$ `Pi.single i 1`, so $\delta_i e_i$ is
`Pi.single i (δ i)`. The positivity "$\delta_i > 0$ for every $i$" is a hypothesis `hδ` of the results. -/
def SetLtDelta (δ : Fin k → ℝ) (A B : Set (Fin k → ℝ)) : Prop :=
  ∃ i : Fin k, SetLe (shift A (Pi.single i (δ i))) B

/-- D2: "$P_{\varepsilon,\delta} = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\
O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)\}$". -/
noncomputable def Data.PDelta (T : Data XM XO k h) (ε : ℝ) (δ : Fin k → ℝ) : Set XM :=
  {x | x ∈ T.Q ε ∧ ¬ ∃ x' ∈ T.Q ε, SetLtDelta δ (T.O ε x') (T.O ε x)}

end Defs

section Main

variable {XM XO : Type*} [TopologicalSpace XO] {k h : ℕ} {T : Data XM XO k h}

/-- Sanity: `Prec` is Mathlib's strict order `<` on `Fin k → ℝ` (componentwise `≤` and not equal). -/
lemma prec_iff_lt (a b : Fin k → ℝ) : Prec a b ↔ a < b := …

/-- Sanity (the maximum of D1): under Assumption 1 the supremum `maxProfit` is attained. -/
lemma Assumption1.isGreatest_maxProfit (hA : Assumption1 T) (x : XM) :
    IsGreatest (T.profit x '' T.XOf x) (T.maxProfit x) := …

/-- Sanity: the equivalent form of `BR` without a maximum: no strategy of $X_O(x_M)$ earns more than
$\varepsilon$ above `y`. -/
lemma Assumption1.mem_BR_iff (hA : Assumption1 T) {ε : ℝ} {x : XM} {y : XO} :
    y ∈ T.BR ε x ↔ y ∈ T.XOf x ∧ ∀ y' ∈ T.XOf x, T.profit x y' ≤ T.profit x y + ε := …

lemma Data.BR_subset (T : Data XM XO k h) (ε : ℝ) (x : XM) : T.BR ε x ⊆ T.XOf x := …

lemma Data.W_subset (T : Data XM XO k h) (ε : ℝ) (x : XM) : T.W ε x ⊆ T.BR ε x := …

/-- Step 1, first half: `BR` is closed in the compact $X_O(x_M)$, hence compact (no separation axiom used). -/
lemma Assumption1.isCompact_BR (hA : Assumption1 T) (ε : ℝ) (x : XM) : IsCompact (T.BR ε x) := …

/-- `BR` is non-empty when $\varepsilon \ge 0$ (D1 states "Let $\varepsilon \ge 0$"). -/
lemma Assumption1.BR_nonempty (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) (x : XM) : (T.BR ε x).Nonempty := …

/-- The paper's $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)} F_j(x_M, x_O)$ (proof of P1, step 1),
written with `sSup`; step 1 shows that it is a maximum. -/
noncomputable def Data.s (T : Data XM XO k h) (ε : ℝ) (x : XM) (j : Fin k) : ℝ :=
  sSup ((fun y => T.F x y j) '' T.BR ε x)

lemma Assumption1.continuousOn_F_coord (hA : Assumption1 T) (x : XM) (j : Fin k) :
    ContinuousOn (fun y => T.F x y j) (T.XOf x) := …

/-- Proof of P1, step 1: "Let $x_M \in X_M$ and $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)}
F_j(x_M, x_O)$ for every $j$. The maximum is attained: $\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact
$X_O(x_M)$, and $F(x_M, \cdot)$ is continuous (A1)." -/
lemma step1_isGreatest (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) (x : XM) (j : Fin k) :
    IsGreatest ((fun y => T.F x y j) '' T.BR ε x) (T.s ε x j) := …

/-- The set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$ of step 2 is compact. -/
lemma Assumption1.isCompact_F_BR (hA : Assumption1 T) (ε : ℝ) (x : XM) : IsCompact (T.F x '' T.BR ε x) := …

/-- Proof of P1, step 2, first sentence: "Every point of the compact set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$
lies below a maximal point of that set". -/
lemma exists_maximal_above {K : Set (Fin k → ℝ)} (hK : IsCompact K) {a : Fin k → ℝ} (ha : a ∈ K) :
    ∃ m ∈ K, a ≤ m ∧ ∀ m' ∈ K, ¬ Prec m m' := …

/-- Every point of `BR` lies below a point of `W` (so `W` is non-empty and `O` carries the maxima). -/
lemma Assumption1.exists_W_above (hA : Assumption1 T) (ε : ℝ) {x : XM} {y : XO} (hy : y ∈ T.BR ε x) :
    ∃ y' ∈ T.W ε x, T.F x y ≤ T.F x y' := …

lemma Assumption1.O_nonempty (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) (x : XM) : (T.O ε x).Nonempty := …

lemma Assumption1.O_le_s {ε : ℝ} {x : XM} {a : Fin k → ℝ} (hA : Assumption1 T) (hε : 0 ≤ ε)
    (ha : a ∈ T.O ε x) (j : Fin k) : a j ≤ T.s ε x j := …

/-- Proof of P1, step 2: "$\sup_{a \in O_\varepsilon(x_M)} a_j = s_j(x_M)\ \forall j$". Stronger form: the
supremum is a maximum. -/
lemma step2_isGreatest (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) (x : XM) (j : Fin k) :
    IsGreatest ((fun a : Fin k → ℝ => a j) '' T.O ε x) (T.s ε x j) := …

lemma step2_sSup (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) (x : XM) (j : Fin k) :
    sSup ((fun a : Fin k → ℝ => a j) '' T.O ε x) = T.s ε x j := …

/-- The shift vector $\delta_i e_i$ is non-negative when $\delta_i > 0$. -/
lemma single_nonneg {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i) (i : Fin k) :
    0 ≤ (Pi.single i (δ i) : Fin k → ℝ) := …

/-- Proof of P1, step 3: "Let $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$, with index $i$. Then every
$a' \in O_\varepsilon(x'_M)$ has some $b \in O_\varepsilon(x_M)$ with $a' + \delta_i e_i \le b \le s(x_M)$. So
$s(x'_M) + \delta_i e_i \le s(x_M)$. (1)" (coordinatewise form). -/
lemma step3_ineq (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) {δ : Fin k → ℝ} {x x' : XM} {i : Fin k}
    (hlt : SetLe (shift (T.O ε x') (Pi.single i (δ i))) (T.O ε x)) (j : Fin k) :
    T.s ε x' j + (Pi.single i (δ i) : Fin k → ℝ) j ≤ T.s ε x j := …

/-- The paper's $\varphi = \sum_j s_j / \delta_j$ (proof of P1, step 4). -/
noncomputable def Data.phi (T : Data XM XO k h) (ε : ℝ) (δ : Fin k → ℝ) (x : XM) : ℝ :=
  ∑ j, T.s ε x j / δ j

/-- The paper's $\inf_{\mathcal{D}} F_j$ (in the statement of P1 and in step 4): the infimum of the image of
$\mathcal{D}$ under $F_j$. It is the true infimum when the image is bounded below, which P1 assumes. -/
noncomputable def Data.infF (T : Data XM XO k h) (j : Fin k) : ℝ :=
  sInf ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)

/-- Proof of P1, step 4, first claim: "By (1), $\varphi(x'_M) \le \varphi(x_M) - 1$". -/
lemma step4_decrease (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i)
    {x x' : XM} (hlt : SetLtDelta δ (T.O ε x') (T.O ε x)) :
    T.phi ε δ x' ≤ T.phi ε δ x - 1 := …

/-- Proof of P1, step 4, second claim: "$\varphi \ge \sum_j \inf_{\mathcal{D}} F_j / \delta_j =: \varphi_{\min}$",
under the hypothesis of P1 that every $\inf_{\mathcal{D}} F_j$ is finite (bounded below). -/
lemma step4_lower (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i)
    (hinf : ∀ j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) (x : XM) :
    ∑ j, T.infF j / δ j ≤ T.phi ε δ x := …

/-- Proof of P1, step 6, first sentence: "$\sqsubset_\delta$ is transitive: $\mathcal{A} + \delta_i e_i \sqsubseteq
\mathcal{B}$ and $\mathcal{B} + \delta_j e_j \sqsubseteq \mathcal{C}$ give $\mathcal{A} + \delta_i e_i \sqsubseteq
\mathcal{C}$." (Uses $\delta_j > 0$.) -/
lemma step6_trans {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i) {A B C : Set (Fin k → ℝ)} {i j : Fin k}
    (h1 : SetLe (shift A (Pi.single i (δ i))) B) (h2 : SetLe (shift B (Pi.single j (δ j))) C) :
    SetLe (shift A (Pi.single i (δ i))) C := …

lemma SetLtDelta.trans {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i) {A B C : Set (Fin k → ℝ)}
    (h1 : SetLtDelta δ A B) (h2 : SetLtDelta δ B C) : SetLtDelta δ A C := …

/-- Proof of P1, steps 5 and 6, by induction on the integer part of $\varphi - \varphi_{\min}$ instead of the
explicit sequence $x^0, x^1, \dots$: every $x \in Q_\varepsilon$ with $\varphi(x) < \varphi_{\min} + n$ has
a point $x^* \in P_{\varepsilon,\delta}$ with $x^* = x$ or $O_\varepsilon(x^*) \sqsubset_\delta O_\varepsilon(x)$. -/
lemma step5_6_exists (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i)
    (hinf : ∀ j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    ∀ n : ℕ, ∀ x ∈ T.Q ε, T.phi ε δ x < ∑ j, T.infF j / δ j + n →
      ∃ x' ∈ T.PDelta ε δ, x' = x ∨ SetLtDelta δ (T.O ε x') (T.O ε x) := …

/-- P1 (a), as printed: "Let $\delta \in \mathbb{R}^k$ with $\delta_i > 0$ for every $i$. Assume
$Q_\varepsilon \ne \emptyset$ and $\inf_{\mathcal{D}} F_j > -\infty$ for every $j$. Then: (a)
$P_{\varepsilon,\delta} \ne \emptyset$". Also in the hypotheses: D1's "Let $\varepsilon \ge 0$" (`hε`) and
Assumption 1 (`hA`). "$\inf_{\mathcal{D}} F_j > -\infty$" is `BddBelow` of the image of $\mathcal{D}$ under $F_j$
(`bddBelow_iff`). -/
theorem prop_1a (T : Data XM XO k h) (hA : Assumption1 T) (ε : ℝ) (hε : 0 ≤ ε) (δ : Fin k → ℝ)
    (hδ : ∀ i, 0 < δ i) (hQ : (T.Q ε).Nonempty)
    (hinf : ∀ j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (T.PDelta ε δ).Nonempty := …

/-- P1 (b), as printed (same hypotheses as `prop_1a`): "$\forall x_M \in Q_\varepsilon \setminus
P_{\varepsilon,\delta}\ \exists\, x^*_M \in P_{\varepsilon,\delta} : O_\varepsilon(x^*_M) \sqsubset_\delta
O_\varepsilon(x_M)$". -/
theorem prop_1b (T : Data XM XO k h) (hA : Assumption1 T) (ε : ℝ) (hε : 0 ≤ ε) (δ : Fin k → ℝ)
    (hδ : ∀ i, 0 < δ i) (_hQ : (T.Q ε).Nonempty)
    (hinf : ∀ j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    ∀ x ∈ T.Q ε \ T.PDelta ε δ, ∃ x' ∈ T.PDelta ε δ, SetLtDelta δ (T.O ε x') (T.O ε x) := …

/-- Proof of P1, step 7: "By (1), $s_i(x'_M) < s_i(x_M)$, so $O_\varepsilon(x_M) \not\sqsubseteq
O_\varepsilon(x'_M)$. Hence $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$ implies
$O_\varepsilon(x'_M) \sqsubset O_\varepsilon(x_M)$." -/
lemma step7_strict (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) {δ : Fin k → ℝ} (hδ : ∀ i, 0 < δ i)
    {x x' : XM} (h : SetLtDelta δ (T.O ε x') (T.O ε x)) : SetLt (T.O ε x') (T.O ε x) := …

/-- P1 (c), as printed (same hypotheses as `prop_1a`): "$P_\varepsilon \subseteq P_{\varepsilon,\delta}$". -/
theorem prop_1c (T : Data XM XO k h) (hA : Assumption1 T) (ε : ℝ) (hε : 0 ≤ ε) (δ : Fin k → ℝ)
    (hδ : ∀ i, 0 < δ i) (_hQ : (T.Q ε).Nonempty)
    (_hinf : ∀ j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    T.P ε ⊆ T.PDelta ε δ := …

/-- Sanity: "$\inf_{\mathcal{D}} F_j > -\infty$" (`BddBelow` of the image) is a lower bound for $F_j$ on
$\mathcal{D}$. -/
lemma bddBelow_iff (T : Data XM XO k h) (j : Fin k) :
    BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D) ↔
      ∃ m : ℝ, ∀ x, ∀ y ∈ T.XOf x, m ≤ T.F x y j := …

/-- Edge case $k = 0$: with no objective, $\sqsubset_\delta$ never holds (there is no index $i$), so
$P_{\varepsilon,\delta} = Q_\varepsilon$. -/
lemma PDelta_eq_Q_of_k_zero (T : Data XM XO 0 h) (ε : ℝ) (δ : Fin 0 → ℝ) : T.PDelta ε δ = T.Q ε := …

/-- Edge case $k = 0$: $\mathbb{R}^0$ is a point, so $\sqsubset$ never holds between non-empty sets, and
$P_\varepsilon = Q_\varepsilon$ (under Assumption 1, `O` is non-empty). Hence (a) to (c) hold for $k = 0$,
also by `prop_1a` to `prop_1c`. -/
lemma P_eq_Q_of_k_zero (T : Data XM XO 0 h) (hA : Assumption1 T) {ε : ℝ} (hε : 0 ≤ ε) :
    T.P ε = T.Q ε := …

/-- The witness of non-vacuity for P1: $X_M$ a point, $X_O = \mathbb{R}$, $X_O(x_M) = [0, 1]$, $\Pi(y) = y$,
$F(y) = (y, -y)$ (so $k = 2$), $G = 0$ (so $h = 1$). -/
def witnessData : Data Unit ℝ 2 1 where
  XOf := fun _ => Set.Icc 0 1
  profit := fun _ y => y
  F := fun _ y => ![y, -y]
  G := fun _ _ => ![0]

/-- Assumption 1 holds for `witnessData`. -/
lemma witness_assumption1 : Assumption1 witnessData := …

/-- Non-vacuity of P1: for `witnessData`, $\varepsilon = 1/2$, $\delta = (1, 1)$, Assumption 1 holds,
$Q_\varepsilon \ne \emptyset$, every $F_j$ is bounded below on $\mathcal{D}$, and (by `prop_1a`)
$P_{\varepsilon,\delta} \ne \emptyset$. -/
theorem witness_prop_1 :
    Assumption1 witnessData ∧ (witnessData.Q (1 / 2)).Nonempty ∧
    (∀ j, BddBelow ((fun p : Unit × ℝ => witnessData.F p.1 p.2 j) '' witnessData.D)) ∧
    (witnessData.PDelta (1 / 2) (fun _ => 1)).Nonempty := …

/-- Sanity: the hypothesis $\varepsilon \ge 0$ of D1 is needed for (a). On `witnessData` with
$\varepsilon = -1$, `BR` is empty, every `O` is empty, and $P_{\varepsilon,\delta}$ is empty although
$Q_\varepsilon$ is not. -/
theorem eps_nonneg_needed : ¬ (witnessData.PDelta (-1) (fun _ => 1)).Nonempty := …

