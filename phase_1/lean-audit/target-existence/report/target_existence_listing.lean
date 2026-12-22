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

/-! ## Part 1: D1, A1, D2 as stated -/

/-- D1 (scoping.tex, section Target, lines 49-66), the data:
"Let $X_M$ be the set of policies of the municipality, $X_O$ the set of strategies of the robotaxi operator and,
for $x_M \in X_M$, $X_O(x_M) \subseteq X_O$ the strategies that $x_M$ allows. [...] Let $\Pi : \mathcal{D} \to
\mathbb{R}$ be the operator's profit, $F : \mathcal{D} \to \mathbb{R}^k$ the municipality's objectives, each to be
minimised, and $G : \mathcal{D} \to \mathbb{R}^h$ its constraints."

Translation: `XM` is the type $X_M$, `XO` the type $X_O$ with a topology (nothing more is stated about it: no
Hausdorff or other separation axiom). `XOf x` is $X_O(x)$. The maps `profit` ($\Pi$), `F` and `G` are total
functions on `XM (*@\leanincomment{→}@*) XO`, used only on `D` (the paper defines them on $\mathcal{D}$ only; their values off `D` never
enter a definition). `(*@\leanincomment{ℝ}@*)^k` is `Fin k (*@\leanincomment{→}@*) (*@\leanincomment{ℝ}@*)` with the product topology. -/
structure Data (XM XO : Type*) [TopologicalSpace XO] (k h : (*@ℕ@*)) where
  /-- $X_O(x_M) \subseteq X_O$, the strategies that $x_M$ allows. -/
  XOf : XM (*@→@*) Set XO
  /-- $\Pi$, the operator's profit. -/
  profit : XM (*@→@*) XO (*@→@*) (*@ℝ@*)
  /-- $F$, the municipality's objectives, each to be minimised. -/
  F : XM (*@→@*) XO (*@→@*) (Fin k (*@→@*) (*@ℝ@*))
  /-- $G$, the municipality's constraints. -/
  G : XM (*@→@*) XO (*@→@*) (Fin h (*@→@*) (*@ℝ@*))

section Defs

variable {XM XO : Type*} [TopologicalSpace XO] {k h : (*@ℕ@*)}

/-- D1, the set $\mathcal{D}$: "Let $\mathcal{D} = \{(x_M, x_O) : x_M \in X_M,\ x_O \in X_O(x_M)\}$." -/
def Data.D (T : Data XM XO k h) : Set (XM × XO) := {p | p.2 (*@∈@*) T.XOf p.1}

/-- D1, the strict order on $\mathbb{R}^k$: "Let $\le$ be the componentwise order on $\mathbb{R}^n$, for every $n$.
For $a, b \in \mathbb{R}^k$, let $a \prec b$ if $a \le b$ and $a \ne b$."
(`(*@\leanincomment{≤}@*)` on `Fin k (*@\leanincomment{→}@*) (*@\leanincomment{ℝ}@*)` is Mathlib's componentwise order.) -/
def Prec (a b : Fin k (*@→@*) (*@ℝ@*)) : Prop := a (*@≤@*) b (*@∧@*) a (*@≠@*) b

/-- D1, the set order $\sqsubseteq$: "For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let
$\mathcal{A} \sqsubseteq \mathcal{B}$ if $\forall a \in \mathcal{A}\ \exists b \in \mathcal{B} : a \le b$". -/
def SetLe (A B : Set (Fin k (*@→@*) (*@ℝ@*))) : Prop := (*@∀@*) a (*@∈@*) A, (*@∃@*) b (*@∈@*) B, a (*@≤@*) b

/-- D1, the set order $\sqsubset$: "$\mathcal{A} \sqsubset \mathcal{B}$ if $\mathcal{A} \sqsubseteq \mathcal{B}$ and
$\mathcal{B} \not\sqsubseteq \mathcal{A}$." -/
def SetLt (A B : Set (Fin k (*@→@*) (*@ℝ@*))) : Prop := SetLe A B (*@∧@*) ¬ SetLe B A

/-- D1, the maximal profit, the "$\max_{x'_O \in X_O(x_M)} \Pi(x_M, x'_O)$" of $\mathrm{BR}_\varepsilon$.
Translation: `sSup` of the image. By Assumption 1 the set is non-empty, compact and the image is compact, so the
supremum is a maximum (lemma `Assumption1.isGreatest_maxProfit`); no junk value of `sSup` is used. -/
noncomputable def Data.maxProfit (T : Data XM XO k h) (x : XM) : (*@ℝ@*) := sSup (T.profit x '' T.XOf x)

/-- D1: "$\mathrm{BR}_\varepsilon(x_M) = \{x_O \in X_O(x_M) : \Pi(x_M, x_O) \ge \max_{x'_O \in X_O(x_M)}
\Pi(x_M, x'_O) - \varepsilon\}$". -/
noncomputable def Data.BR (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) : Set XO :=
  {y | y (*@∈@*) T.XOf x (*@∧@*) T.maxProfit x - (*@ε@*) (*@≤@*) T.profit x y}

/-- D1: "$W_\varepsilon(x_M) = \{x_O \in \mathrm{BR}_\varepsilon(x_M) : \nexists\, x'_O \in
\mathrm{BR}_\varepsilon(x_M),\ F(x_M, x_O) \prec F(x_M, x'_O)\}$". -/
noncomputable def Data.W (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) : Set XO :=
  {y | y (*@∈@*) T.BR (*@ε@*) x (*@∧@*) ¬ (*@∃@*) y' (*@∈@*) T.BR (*@ε@*) x, Prec (T.F x y) (T.F x y')}

/-- D1: "$O_\varepsilon(x_M) = F(x_M, W_\varepsilon(x_M))$". -/
noncomputable def Data.O (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) : Set (Fin k (*@→@*) (*@ℝ@*)) :=
  T.F x '' T.W (*@ε@*) x

/-- D1: "$Q_\varepsilon = \{x_M \in X_M : G(x_M, x_O) \le 0\ \forall x_O \in \mathrm{BR}_\varepsilon(x_M)\}$". -/
noncomputable def Data.Q (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) : Set XM :=
  {x | (*@∀@*) y (*@∈@*) T.BR (*@ε@*) x, T.G x y (*@≤@*) 0}

/-- D1: "$P_\varepsilon = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\ O_\varepsilon(x'_M)
\sqsubset O_\varepsilon(x_M)\}$". -/
noncomputable def Data.P (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) : Set XM :=
  {x | x (*@∈@*) T.Q (*@ε@*) (*@∧@*) ¬ (*@∃@*) x' (*@∈@*) T.Q (*@ε@*), SetLt (T.O (*@ε@*) x') (T.O (*@ε@*) x)}

/-- A1 (scoping.tex, section Target, lines 53-54): "For every $x_M \in X_M$, $X_O(x_M)$ is non-empty and compact,
and $\Pi(x_M, \cdot)$ and $F(x_M, \cdot)$ are continuous."
Translation: `IsCompact` in the topology of `XO` (no separation axiom). "Continuous" is read as continuous on
$X_O(x_M)$, the domain of the functions: `ContinuousOn`, which is the subspace topology and the weakest reading. -/
structure Assumption1 (T : Data XM XO k h) : Prop where
  /-- "$X_O(x_M)$ is non-empty" -/
  nonempty : (*@∀@*) x, (T.XOf x).Nonempty
  /-- "$X_O(x_M)$ is [...] compact" -/
  compact : (*@∀@*) x, IsCompact (T.XOf x)
  /-- "$\Pi(x_M, \cdot)$ [is] continuous" -/
  cont_profit : (*@∀@*) x, ContinuousOn (T.profit x) (T.XOf x)
  /-- "$F(x_M, \cdot)$ [is] continuous" -/
  cont_F : (*@∀@*) x, ContinuousOn (T.F x) (T.XOf x)

/-- D2 (proposal of 22 Dec 2026): "Let $e_i$ be the $i$-th unit vector of $\mathbb{R}^k$. For
$\mathcal{A} \subseteq \mathbb{R}^k$ and $v \in \mathbb{R}^k$, let $\mathcal{A} + v = \{a + v : a \in \mathcal{A}\}$." -/
def shift (A : Set (Fin k (*@→@*) (*@ℝ@*))) (v : Fin k (*@→@*) (*@ℝ@*)) : Set (Fin k (*@→@*) (*@ℝ@*)) := (fun a => a + v) '' A

/-- D2: "$\mathcal{A} \sqsubset_\delta \mathcal{B} \iff \exists\, i \in \{1, \dots, k\} :
\mathcal{A} + \delta_i e_i \sqsubseteq \mathcal{B}$", with $e_i$ `Pi.single i 1`, so $\delta_i e_i$ is
`Pi.single i ((*@\leanincomment{δ}@*) i)`. The positivity "$\delta_i > 0$ for every $i$" is a hypothesis `h(*@\leanincomment{δ}@*)` of the results. -/
def SetLtDelta ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (A B : Set (Fin k (*@→@*) (*@ℝ@*))) : Prop :=
  (*@∃@*) i : Fin k, SetLe (shift A (Pi.single i ((*@δ@*) i))) B

/-- D2: "$P_{\varepsilon,\delta} = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\
O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)\}$". -/
noncomputable def Data.PDelta (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) : Set XM :=
  {x | x (*@∈@*) T.Q (*@ε@*) (*@∧@*) ¬ (*@∃@*) x' (*@∈@*) T.Q (*@ε@*), SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x)}

end Defs


section Main

variable {XM XO : Type*} [TopologicalSpace XO] {k h : (*@ℕ@*)} {T : Data XM XO k h}

/-! ### Sanity lemmas on the translation of D1 -/

/-- Sanity: `Prec` is Mathlib's strict order `<` on `Fin k (*@\leanincomment{→}@*) (*@\leanincomment{ℝ}@*)` (componentwise `(*@\leanincomment{≤}@*)` and not equal). -/
lemma prec_iff_lt (a b : Fin k (*@→@*) (*@ℝ@*)) : Prec a b (*@↔@*) a < b := (lt_iff_le_and_ne).symm

/-- Sanity (the maximum of D1): under Assumption 1 the supremum `maxProfit` is attained. -/
lemma Assumption1.isGreatest_maxProfit (hA : Assumption1 T) (x : XM) :
    IsGreatest (T.profit x '' T.XOf x) (T.maxProfit x) := by
  have hc : IsCompact (T.profit x '' T.XOf x) :=
    (hA.compact x).image_of_continuousOn (hA.cont_profit x)
  exact (*@⟨@*)hc.sSup_mem ((hA.nonempty x).image _), fun _ ha => le_csSup hc.bddAbove ha(*@⟩@*)

/-- Sanity: the equivalent form of `BR` without a maximum: no strategy of $X_O(x_M)$ earns more than
$\varepsilon$ above `y`. -/
lemma Assumption1.mem_BR_iff (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} {x : XM} {y : XO} :
    y (*@∈@*) T.BR (*@ε@*) x (*@↔@*) y (*@∈@*) T.XOf x (*@∧@*) (*@∀@*) y' (*@∈@*) T.XOf x, T.profit x y' (*@≤@*) T.profit x y + (*@ε@*) := by
  constructor
  · rintro (*@⟨@*)hy, hle(*@⟩@*)
    refine (*@⟨@*)hy, fun y' hy' => ?_(*@⟩@*)
    have := (hA.isGreatest_maxProfit x).2 (mem_image_of_mem _ hy')
    linarith
  · rintro (*@⟨@*)hy, hle(*@⟩@*)
    refine (*@⟨@*)hy, ?_(*@⟩@*)
    obtain (*@⟨@*)y0, hy0, e(*@⟩@*) := (hA.isGreatest_maxProfit x).1
    have := hle y0 hy0
    linarith

lemma Data.BR_subset (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) : T.BR (*@ε@*) x (*@⊆@*) T.XOf x := fun _ hy => hy.1

lemma Data.W_subset (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) : T.W (*@ε@*) x (*@⊆@*) T.BR (*@ε@*) x := fun _ hy => hy.1

/-- Step 1, first half: `BR` is closed in the compact $X_O(x_M)$, hence compact (no separation axiom used). -/
lemma Assumption1.isCompact_BR (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (x : XM) : IsCompact (T.BR (*@ε@*) x) := by
  have : CompactSpace (T.XOf x) := isCompact_iff_compactSpace.mp (hA.compact x)
  have hcl : IsClosed {z : T.XOf x | T.maxProfit x - (*@ε@*) (*@≤@*) T.profit x z} :=
    isClosed_le continuous_const (hA.cont_profit x).domRestrict
  have h2 := Subtype.isCompact_iff.mp hcl.isCompact
  convert h2 using 1
  ext y
  constructor
  · intro hy
    exact (*@⟨⟨@*)y, hy.1(*@⟩@*), hy.2, rfl(*@⟩@*)
  · rintro (*@⟨⟨@*)z, hz(*@⟩@*), hzc, rfl(*@⟩@*)
    exact (*@⟨@*)hz, hzc(*@⟩@*)

/-- `BR` is non-empty when $\varepsilon \ge 0$ (D1 states "Let $\varepsilon \ge 0$"). -/
lemma Assumption1.BR_nonempty (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) : (T.BR (*@ε@*) x).Nonempty := by
  obtain (*@⟨@*)y0, hy0, e(*@⟩@*) := (hA.isGreatest_maxProfit x).1
  exact (*@⟨@*)y0, hy0, by linarith(*@⟩@*)

/-- The paper's $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)} F_j(x_M, x_O)$ (proof of P1, step 1),
written with `sSup`; step 1 shows that it is a maximum. -/
noncomputable def Data.s (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) (j : Fin k) : (*@ℝ@*) :=
  sSup ((fun y => T.F x y j) '' T.BR (*@ε@*) x)

lemma Assumption1.continuousOn_F_coord (hA : Assumption1 T) (x : XM) (j : Fin k) :
    ContinuousOn (fun y => T.F x y j) (T.XOf x) :=
  (continuous_apply j).comp_continuousOn (hA.cont_F x)

/-- Proof of P1, step 1: "Let $x_M \in X_M$ and $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)}
F_j(x_M, x_O)$ for every $j$. The maximum is attained: $\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact
$X_O(x_M)$, and $F(x_M, \cdot)$ is continuous (A1)." -/
lemma step1_isGreatest (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    IsGreatest ((fun y => T.F x y j) '' T.BR (*@ε@*) x) (T.s (*@ε@*) x j) := by
  have hc : IsCompact ((fun y => T.F x y j) '' T.BR (*@ε@*) x) :=
    (hA.isCompact_BR (*@ε@*) x).image_of_continuousOn
      ((hA.continuousOn_F_coord x j).mono (T.BR_subset (*@ε@*) x))
  exact (*@⟨@*)hc.sSup_mem ((hA.BR_nonempty h(*@ε@*) x).image _), fun _ ha => le_csSup hc.bddAbove ha(*@⟩@*)

/-- The set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$ of step 2 is compact. -/
lemma Assumption1.isCompact_F_BR (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (x : XM) : IsCompact (T.F x '' T.BR (*@ε@*) x) :=
  (hA.isCompact_BR (*@ε@*) x).image_of_continuousOn ((hA.cont_F x).mono (T.BR_subset (*@ε@*) x))

/-- Proof of P1, step 2, first sentence: "Every point of the compact set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$
lies below a maximal point of that set". -/
lemma exists_maximal_above {K : Set (Fin k (*@→@*) (*@ℝ@*))} (hK : IsCompact K) {a : Fin k (*@→@*) (*@ℝ@*)} (ha : a (*@∈@*) K) :
    (*@∃@*) m (*@∈@*) K, a (*@≤@*) m (*@∧@*) (*@∀@*) m' (*@∈@*) K, ¬ Prec m m' := by
  have hK' : IsCompact (K (*@∩@*) Ici a) := hK.inter_right isClosed_Ici
  have hf : Continuous (fun b : Fin k (*@→@*) (*@ℝ@*) => (*@∑@*) i, b i) :=
    by fun_prop
  obtain (*@⟨@*)m, (*@⟨@*)hmK, hma(*@⟩@*), hmax(*@⟩@*) := hK'.exists_isMaxOn (*@⟨@*)a, ha, le_refl a(*@⟩@*) hf.continuousOn
  refine (*@⟨@*)m, hmK, hma, fun m' hm' hp => ?_(*@⟩@*)
  obtain (*@⟨@*)hle, hne(*@⟩@*) := hp
  have h1 : (*@∑@*) i, m' i (*@≤@*) (*@∑@*) i, m i := hmax (*@⟨@*)hm', (hma.trans hle : a (*@≤@*) m')(*@⟩@*)
  obtain (*@⟨@*)i, hi(*@⟩@*) := Function.ne_iff.mp hne
  have h2 : (*@∑@*) i, m i < (*@∑@*) i, m' i :=
    Finset.sum_lt_sum (fun j _ => hle j) (*@⟨@*)i, Finset.mem_univ i, lt_of_le_of_ne (hle i) hi(*@⟩@*)
  linarith

/-- Every point of `BR` lies below a point of `W` (so `W` is non-empty and `O` carries the maxima). -/
lemma Assumption1.exists_W_above (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) {x : XM} {y : XO} (hy : y (*@∈@*) T.BR (*@ε@*) x) :
    (*@∃@*) y' (*@∈@*) T.W (*@ε@*) x, T.F x y (*@≤@*) T.F x y' := by
  obtain (*@⟨@*)m, (*@⟨@*)y', hy', rfl(*@⟩@*), hle, hmax(*@⟩@*) :=
    exists_maximal_above (hA.isCompact_F_BR (*@ε@*) x) (mem_image_of_mem _ hy)
  exact (*@⟨@*)y', (*@⟨@*)hy', fun (*@⟨@*)y'', hy'', hp(*@⟩@*) => hmax _ (mem_image_of_mem _ hy'') hp(*@⟩@*), hle(*@⟩@*)

lemma Assumption1.O_nonempty (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) : (T.O (*@ε@*) x).Nonempty := by
  obtain (*@⟨@*)y, hy(*@⟩@*) := hA.BR_nonempty h(*@ε@*) x
  obtain (*@⟨@*)y', hy', -(*@⟩@*) := hA.exists_W_above (*@ε@*) hy
  exact (*@⟨@*)_, mem_image_of_mem _ hy'(*@⟩@*)

lemma Assumption1.O_le_s {(*@ε@*) : (*@ℝ@*)} {x : XM} {a : Fin k (*@→@*) (*@ℝ@*)} (hA : Assumption1 T) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*))
    (ha : a (*@∈@*) T.O (*@ε@*) x) (j : Fin k) : a j (*@≤@*) T.s (*@ε@*) x j := by
  obtain (*@⟨@*)y, hy, rfl(*@⟩@*) := ha
  exact (step1_isGreatest hA h(*@ε@*) x j).2 (mem_image_of_mem _ (T.W_subset (*@ε@*) x hy))

/-- Proof of P1, step 2: "$\sup_{a \in O_\varepsilon(x_M)} a_j = s_j(x_M)\ \forall j$". Stronger form: the
supremum is a maximum. -/
lemma step2_isGreatest (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    IsGreatest ((fun a : Fin k (*@→@*) (*@ℝ@*) => a j) '' T.O (*@ε@*) x) (T.s (*@ε@*) x j) := by
  obtain (*@⟨⟨@*)y0, hy0, e0(*@⟩@*), -(*@⟩@*) := step1_isGreatest hA h(*@ε@*) x j
  obtain (*@⟨@*)y', hy', hle(*@⟩@*) := hA.exists_W_above (*@ε@*) hy0
  refine (*@⟨⟨@*)T.F x y', mem_image_of_mem _ hy', le_antisymm ?_ (e0 (*@▸@*) hle j)(*@⟩@*), ?_(*@⟩@*)
  · exact hA.O_le_s h(*@ε@*) (mem_image_of_mem _ hy') j
  · rintro _ (*@⟨@*)a, ha, rfl(*@⟩@*)
    exact hA.O_le_s h(*@ε@*) ha j

lemma step2_sSup (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    sSup ((fun a : Fin k (*@→@*) (*@ℝ@*) => a j) '' T.O (*@ε@*) x) = T.s (*@ε@*) x j :=
  (step2_isGreatest hA h(*@ε@*) x j).csSup_eq

/-! ### Steps 3 and 4 -/

/-- The shift vector $\delta_i e_i$ is non-negative when $\delta_i > 0$. -/
lemma single_nonneg {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (i : Fin k) :
    0 (*@≤@*) (Pi.single i ((*@δ@*) i) : Fin k (*@→@*) (*@ℝ@*)) := by
  intro j
  rcases eq_or_ne j i with rfl | hj
  · simpa using (h(*@δ@*) j).le
  · simp [Pi.single_eq_of_ne hj]

/-- Proof of P1, step 3: "Let $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$, with index $i$. Then every
$a' \in O_\varepsilon(x'_M)$ has some $b \in O_\varepsilon(x_M)$ with $a' + \delta_i e_i \le b \le s(x_M)$. So
$s(x'_M) + \delta_i e_i \le s(x_M)$. (1)" (coordinatewise form). -/
lemma step3_ineq (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} {x x' : XM} {i : Fin k}
    (hlt : SetLe (shift (T.O (*@ε@*) x') (Pi.single i ((*@δ@*) i))) (T.O (*@ε@*) x)) (j : Fin k) :
    T.s (*@ε@*) x' j + (Pi.single i ((*@δ@*) i) : Fin k (*@→@*) (*@ℝ@*)) j (*@≤@*) T.s (*@ε@*) x j := by
  obtain (*@⟨⟨@*)a', ha', e(*@⟩@*), -(*@⟩@*) := step2_isGreatest hA h(*@ε@*) x' j
  obtain (*@⟨@*)b, hb, hle(*@⟩@*) := hlt (a' + Pi.single i ((*@δ@*) i)) (*@⟨@*)a', ha', rfl(*@⟩@*)
  calc T.s (*@ε@*) x' j + (Pi.single i ((*@δ@*) i) : Fin k (*@→@*) (*@ℝ@*)) j
      = ((a' + Pi.single i ((*@δ@*) i) : Fin k (*@→@*) (*@ℝ@*)) j) := by rw [(*@←@*) e]; simp
    _ (*@≤@*) b j := hle j
    _ (*@≤@*) T.s (*@ε@*) x j := hA.O_le_s h(*@ε@*) hb j

/-- The paper's $\varphi = \sum_j s_j / \delta_j$ (proof of P1, step 4). -/
noncomputable def Data.phi (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (x : XM) : (*@ℝ@*) :=
  (*@∑@*) j, T.s (*@ε@*) x j / (*@δ@*) j

/-- The paper's $\inf_{\mathcal{D}} F_j$ (in the statement of P1 and in step 4): the infimum of the image of
$\mathcal{D}$ under $F_j$. It is the true infimum when the image is bounded below, which P1 assumes. -/
noncomputable def Data.infF (T : Data XM XO k h) (j : Fin k) : (*@ℝ@*) :=
  sInf ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)

/-- Proof of P1, step 4, first claim: "By (1), $\varphi(x'_M) \le \varphi(x_M) - 1$". -/
lemma step4_decrease (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    {x x' : XM} (hlt : SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x)) :
    T.phi (*@ε@*) (*@δ@*) x' (*@≤@*) T.phi (*@ε@*) (*@δ@*) x - 1 := by
  obtain (*@⟨@*)i, hi(*@⟩@*) := hlt
  have key : (*@∀@*) j, T.s (*@ε@*) x' j / (*@δ@*) j (*@≤@*) T.s (*@ε@*) x j / (*@δ@*) j - (if j = i then 1 else 0) := by
    intro j
    have h1 := step3_ineq hA h(*@ε@*) hi j
    rcases eq_or_ne j i with rfl | hj
    · have : T.s (*@ε@*) x' j + (*@δ@*) j (*@≤@*) T.s (*@ε@*) x j := by simpa using h1
      have h2 : T.s (*@ε@*) x' j / (*@δ@*) j + 1 (*@≤@*) T.s (*@ε@*) x j / (*@δ@*) j := by
        rw [(*@←@*) div_self (h(*@δ@*) j).ne', (*@←@*) add_div]
        exact div_le_div_of_nonneg_right this (h(*@δ@*) j).le
      simp only [ite_true]
      linarith
    · have : T.s (*@ε@*) x' j (*@≤@*) T.s (*@ε@*) x j := by simpa [Pi.single_eq_of_ne hj] using h1
      simp only [hj, ite_false, sub_zero]
      exact div_le_div_of_nonneg_right this (h(*@δ@*) j).le
  unfold Data.phi
  calc (*@∑@*) j, T.s (*@ε@*) x' j / (*@δ@*) j
      (*@≤@*) (*@∑@*) j, (T.s (*@ε@*) x j / (*@δ@*) j - (if j = i then 1 else 0)) := Finset.sum_le_sum fun j _ => key j
    _ = (*@∑@*) j, T.s (*@ε@*) x j / (*@δ@*) j - 1 := by
      rw [Finset.sum_sub_distrib]; simp

/-- Proof of P1, step 4, second claim: "$\varphi \ge \sum_j \inf_{\mathcal{D}} F_j / \delta_j =: \varphi_{\min}$",
under the hypothesis of P1 that every $\inf_{\mathcal{D}} F_j$ is finite (bounded below). -/
lemma step4_lower (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) (x : XM) :
    (*@∑@*) j, T.infF j / (*@δ@*) j (*@≤@*) T.phi (*@ε@*) (*@δ@*) x := by
  obtain (*@⟨@*)y, hy(*@⟩@*) := hA.BR_nonempty h(*@ε@*) x
  refine Finset.sum_le_sum fun j _ => div_le_div_of_nonneg_right ?_ (h(*@δ@*) j).le
  calc T.infF j (*@≤@*) T.F x y j := csInf_le (hinf j) (*@⟨@*)(x, y), hy.1, rfl(*@⟩@*)
    _ (*@≤@*) T.s (*@ε@*) x j := (step1_isGreatest hA h(*@ε@*) x j).2 (mem_image_of_mem _ hy)

/-! ### Steps 5 to 7 and the proposition -/

/-- Proof of P1, step 6, first sentence: "$\sqsubset_\delta$ is transitive: $\mathcal{A} + \delta_i e_i \sqsubseteq
\mathcal{B}$ and $\mathcal{B} + \delta_j e_j \sqsubseteq \mathcal{C}$ give $\mathcal{A} + \delta_i e_i \sqsubseteq
\mathcal{C}$." (Uses $\delta_j > 0$.) -/
lemma step6_trans {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) {A B C : Set (Fin k (*@→@*) (*@ℝ@*))} {i j : Fin k}
    (h1 : SetLe (shift A (Pi.single i ((*@δ@*) i))) B) (h2 : SetLe (shift B (Pi.single j ((*@δ@*) j))) C) :
    SetLe (shift A (Pi.single i ((*@δ@*) i))) C := by
  intro a ha
  obtain (*@⟨@*)b, hb, hab(*@⟩@*) := h1 a ha
  obtain (*@⟨@*)c, hc, hbc(*@⟩@*) := h2 (b + Pi.single j ((*@δ@*) j)) (*@⟨@*)b, hb, rfl(*@⟩@*)
  exact (*@⟨@*)c, hc, hab.trans ((le_add_of_nonneg_right (single_nonneg h(*@δ@*) j)).trans hbc)(*@⟩@*)

lemma SetLtDelta.trans {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) {A B C : Set (Fin k (*@→@*) (*@ℝ@*))}
    (h1 : SetLtDelta (*@δ@*) A B) (h2 : SetLtDelta (*@δ@*) B C) : SetLtDelta (*@δ@*) A C := by
  obtain (*@⟨@*)i, hi(*@⟩@*) := h1
  obtain (*@⟨@*)j, hj(*@⟩@*) := h2
  exact (*@⟨@*)i, step6_trans h(*@δ@*) hi hj(*@⟩@*)

/-- Proof of P1, steps 5 and 6, by induction on the integer part of $\varphi - \varphi_{\min}$ instead of the
explicit sequence $x^0, x^1, \dots$: every $x \in Q_\varepsilon$ with $\varphi(x) < \varphi_{\min} + n$ has
a point $x^* \in P_{\varepsilon,\delta}$ with $x^* = x$ or $O_\varepsilon(x^*) \sqsubset_\delta O_\varepsilon(x)$. -/
lemma step5_6_exists (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (*@∀@*) n : (*@ℕ@*), (*@∀@*) x (*@∈@*) T.Q (*@ε@*), T.phi (*@ε@*) (*@δ@*) x < (*@∑@*) j, T.infF j / (*@δ@*) j + n (*@→@*)
      (*@∃@*) x' (*@∈@*) T.PDelta (*@ε@*) (*@δ@*), x' = x (*@∨@*) SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
  intro n
  induction n with
  | zero =>
    intro x hx hlt
    have := step4_lower hA h(*@ε@*) h(*@δ@*) hinf x
    simp only [Nat.cast_zero, add_zero] at hlt
    linarith
  | succ n ih =>
    intro x hx hlt
    by_cases hP : x (*@∈@*) T.PDelta (*@ε@*) (*@δ@*)
    · exact (*@⟨@*)x, hP, Or.inl rfl(*@⟩@*)
    · have hex : (*@∃@*) x' (*@∈@*) T.Q (*@ε@*), SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
        by_contra hne
        exact hP (*@⟨@*)hx, hne(*@⟩@*)
      obtain (*@⟨@*)x', hx', hlt'(*@⟩@*) := hex
      have hphi := step4_decrease hA h(*@ε@*) h(*@δ@*) hlt'
      obtain (*@⟨@*)x'', hx'', h(*@⟩@*) := ih x' hx' (by push_cast at hlt; linarith)
      refine (*@⟨@*)x'', hx'', Or.inr ?_(*@⟩@*)
      rcases h with rfl | h
      · exact hlt'
      · exact SetLtDelta.trans h(*@δ@*) h hlt'

/-- P1 (a), as printed: "Let $\delta \in \mathbb{R}^k$ with $\delta_i > 0$ for every $i$. Assume
$Q_\varepsilon \ne \emptyset$ and $\inf_{\mathcal{D}} F_j > -\infty$ for every $j$. Then: (a)
$P_{\varepsilon,\delta} \ne \emptyset$". Also in the hypotheses: D1's "Let $\varepsilon \ge 0$" (`h(*@\leanincomment{ε}@*)`) and
Assumption 1 (`hA`). "$\inf_{\mathcal{D}} F_j > -\infty$" is `BddBelow` of the image of $\mathcal{D}$ under $F_j$
(`bddBelow_iff`). -/
theorem prop_1a (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*))
    (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (hQ : (T.Q (*@ε@*)).Nonempty)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (T.PDelta (*@ε@*) (*@δ@*)).Nonempty := by
  -- step 5: "Take $x^0 \in Q_\varepsilon$. [...] the chain stops at some $N \le \varphi(x^0) - \varphi_{\min}$"
  obtain (*@⟨@*)x0, hx0(*@⟩@*) := hQ
  obtain (*@⟨@*)n, hn(*@⟩@*) := exists_nat_gt (T.phi (*@ε@*) (*@δ@*) x0 - (*@∑@*) j, T.infF j / (*@δ@*) j)
  obtain (*@⟨@*)x', hx', -(*@⟩@*) := step5_6_exists hA h(*@ε@*) h(*@δ@*) hinf n x0 hx0 (by linarith)
  exact (*@⟨@*)x', hx'(*@⟩@*)

/-- P1 (b), as printed (same hypotheses as `prop_1a`): "$\forall x_M \in Q_\varepsilon \setminus
P_{\varepsilon,\delta}\ \exists\, x^*_M \in P_{\varepsilon,\delta} : O_\varepsilon(x^*_M) \sqsubset_\delta
O_\varepsilon(x_M)$". -/
theorem prop_1b (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*))
    (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (_hQ : (T.Q (*@ε@*)).Nonempty)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (*@∀@*) x (*@∈@*) T.Q (*@ε@*) \ T.PDelta (*@ε@*) (*@δ@*), (*@∃@*) x' (*@∈@*) T.PDelta (*@ε@*) (*@δ@*), SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
  rintro x (*@⟨@*)hx, hnP(*@⟩@*)
  -- steps 5 and 6: the chain from $x^0 = x$ ends at $x^N$ with $N \ge 1$
  obtain (*@⟨@*)n, hn(*@⟩@*) := exists_nat_gt (T.phi (*@ε@*) (*@δ@*) x - (*@∑@*) j, T.infF j / (*@δ@*) j)
  obtain (*@⟨@*)x', hx', h(*@⟩@*) := step5_6_exists hA h(*@ε@*) h(*@δ@*) hinf n x hx (by linarith)
  rcases h with rfl | h
  · exact absurd hx' hnP
  · exact (*@⟨@*)x', hx', h(*@⟩@*)

/-- Proof of P1, step 7: "By (1), $s_i(x'_M) < s_i(x_M)$, so $O_\varepsilon(x_M) \not\sqsubseteq
O_\varepsilon(x'_M)$. Hence $O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$ implies
$O_\varepsilon(x'_M) \sqsubset O_\varepsilon(x_M)$." -/
lemma step7_strict (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    {x x' : XM} (h : SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x)) : SetLt (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
  obtain (*@⟨@*)i, hi(*@⟩@*) := h
  refine (*@⟨@*)fun a ha => ?_, fun hle => ?_(*@⟩@*)
  · obtain (*@⟨@*)b, hb, hab(*@⟩@*) := hi (a + Pi.single i ((*@δ@*) i)) (*@⟨@*)a, ha, rfl(*@⟩@*)
    exact (*@⟨@*)b, hb, (le_add_of_nonneg_right (single_nonneg h(*@δ@*) i)).trans hab(*@⟩@*)
  · have h1 : T.s (*@ε@*) x' i + (*@δ@*) i (*@≤@*) T.s (*@ε@*) x i := by simpa using step3_ineq hA h(*@ε@*) hi i
    obtain (*@⟨⟨@*)a, ha, e(*@⟩@*), -(*@⟩@*) := step2_isGreatest hA h(*@ε@*) x i
    obtain (*@⟨@*)a', ha', hle'(*@⟩@*) := hle a ha
    have e' : a i = T.s (*@ε@*) x i := e
    have h2 : a i (*@≤@*) a' i := hle' i
    have h3 := hA.O_le_s h(*@ε@*) ha' i
    linarith [h(*@δ@*) i]

/-- P1 (c), as printed (same hypotheses as `prop_1a`): "$P_\varepsilon \subseteq P_{\varepsilon,\delta}$". -/
theorem prop_1c (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*))
    (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (_hQ : (T.Q (*@ε@*)).Nonempty)
    (_hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    T.P (*@ε@*) (*@⊆@*) T.PDelta (*@ε@*) (*@δ@*) := by
  rintro x (*@⟨@*)hxQ, hxP(*@⟩@*)
  exact (*@⟨@*)hxQ, fun (*@⟨@*)x', hx', h(*@⟩@*) => hxP (*@⟨@*)x', hx', step7_strict hA h(*@ε@*) h(*@δ@*) h(*@⟩⟩@*)

/-! ### Sanity lemmas and the non-vacuity witness -/

/-- Sanity: "$\inf_{\mathcal{D}} F_j > -\infty$" (`BddBelow` of the image) is a lower bound for $F_j$ on
$\mathcal{D}$. -/
lemma bddBelow_iff (T : Data XM XO k h) (j : Fin k) :
    BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D) (*@↔@*)
      (*@∃@*) m : (*@ℝ@*), (*@∀@*) x, (*@∀@*) y (*@∈@*) T.XOf x, m (*@≤@*) T.F x y j := by
  constructor
  · rintro (*@⟨@*)m, hm(*@⟩@*)
    exact (*@⟨@*)m, fun x y hy => hm (*@⟨@*)(x, y), hy, rfl(*@⟩⟩@*)
  · rintro (*@⟨@*)m, hm(*@⟩@*)
    exact (*@⟨@*)m, by rintro _ (*@⟨⟨@*)x, y(*@⟩@*), hy, rfl(*@⟩@*); exact hm x y hy(*@⟩@*)

/-- Edge case $k = 0$: with no objective, $\sqsubset_\delta$ never holds (there is no index $i$), so
$P_{\varepsilon,\delta} = Q_\varepsilon$. -/
lemma PDelta_eq_Q_of_k_zero (T : Data XM XO 0 h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin 0 (*@→@*) (*@ℝ@*)) : T.PDelta (*@ε@*) (*@δ@*) = T.Q (*@ε@*) := by
  ext x
  exact (*@⟨@*)fun hx => hx.1, fun hx => (*@⟨@*)hx, fun (*@⟨@*)_, _, i, _(*@⟩@*) => i.elim0(*@⟩⟩@*)

/-- Edge case $k = 0$: $\mathbb{R}^0$ is a point, so $\sqsubset$ never holds between non-empty sets, and
$P_\varepsilon = Q_\varepsilon$ (under Assumption 1, `O` is non-empty). Hence (a) to (c) hold for $k = 0$,
also by `prop_1a` to `prop_1c`. -/
lemma P_eq_Q_of_k_zero (T : Data XM XO 0 h) (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) :
    T.P (*@ε@*) = T.Q (*@ε@*) := by
  ext x
  refine (*@⟨@*)fun hx => hx.1, fun hx => (*@⟨@*)hx, fun (*@⟨@*)x', _, _, hnot(*@⟩@*) => hnot ?_(*@⟩⟩@*)
  intro a _
  obtain (*@⟨@*)b, hb(*@⟩@*) := hA.O_nonempty h(*@ε@*) x'
  exact (*@⟨@*)b, hb, le_of_eq (Subsingleton.elim a b)(*@⟩@*)

/-- The witness of non-vacuity for P1: $X_M$ a point, $X_O = \mathbb{R}$, $X_O(x_M) = [0, 1]$, $\Pi(y) = y$,
$F(y) = (y, -y)$ (so $k = 2$), $G = 0$ (so $h = 1$). -/
def witnessData : Data Unit (*@ℝ@*) 2 1 where
  XOf := fun _ => Set.Icc 0 1
  profit := fun _ y => y
  F := fun _ y => ![y, -y]
  G := fun _ _ => ![0]

/-- Assumption 1 holds for `witnessData`. -/
lemma witness_assumption1 : Assumption1 witnessData :=
  { nonempty := fun _ => Set.nonempty_Icc.mpr zero_le_one
    compact := fun _ => isCompact_Icc
    cont_profit := fun _ => continuousOn_id
    cont_F := fun _ =>
      continuousOn_pi.mpr fun i => by fin_cases i <;> simp [witnessData] <;> fun_prop }

/-- Non-vacuity of P1: for `witnessData`, $\varepsilon = 1/2$, $\delta = (1, 1)$, Assumption 1 holds,
$Q_\varepsilon \ne \emptyset$, every $F_j$ is bounded below on $\mathcal{D}$, and (by `prop_1a`)
$P_{\varepsilon,\delta} \ne \emptyset$. -/
theorem witness_prop_1 :
    Assumption1 witnessData (*@∧@*) (witnessData.Q (1 / 2)).Nonempty (*@∧@*)
    ((*@∀@*) j, BddBelow ((fun p : Unit × (*@ℝ@*) => witnessData.F p.1 p.2 j) '' witnessData.D)) (*@∧@*)
    (witnessData.PDelta (1 / 2) (fun _ => 1)).Nonempty := by
  have hA := witness_assumption1
  have hQ : (witnessData.Q (1 / 2)).Nonempty :=
    (*@⟨@*)(), fun y _ => by intro i; fin_cases i; simp [witnessData](*@⟩@*)
  have hinf : (*@∀@*) j, BddBelow ((fun p : Unit × (*@ℝ@*) => witnessData.F p.1 p.2 j) '' witnessData.D) := by
    intro j
    refine (bddBelow_iff _ j).mpr (*@⟨@*)-1, fun x y hy => ?_(*@⟩@*)
    obtain (*@⟨@*)h0, h1(*@⟩@*) := (show y (*@∈@*) Set.Icc (0 : (*@ℝ@*)) 1 from hy)
    fin_cases j <;> simp [witnessData] <;> linarith
  exact (*@⟨@*)hA, hQ, hinf, prop_1a witnessData hA (1 / 2) (by norm_num) _ (fun _ => one_pos) hQ hinf(*@⟩@*)

/-- Sanity: the hypothesis $\varepsilon \ge 0$ of D1 is needed for (a). On `witnessData` with
$\varepsilon = -1$, `BR` is empty, every `O` is empty, and $P_{\varepsilon,\delta}$ is empty although
$Q_\varepsilon$ is not. -/
theorem eps_nonneg_needed : ¬ (witnessData.PDelta (-1) (fun _ => 1)).Nonempty := by
  have hmax : witnessData.maxProfit () = 1 := by
    have : IsGreatest (witnessData.profit () '' witnessData.XOf ()) 1 := by
      simpa [witnessData] using isGreatest_Icc (zero_le_one : (0 : (*@ℝ@*)) (*@≤@*) 1)
    exact this.csSup_eq
  have hBR : witnessData.BR (-1) () = (*@∅@*) := by
    ext y
    refine (*@⟨@*)fun (*@⟨@*)hy, h(*@⟩@*) => ?_, fun h => h.elim(*@⟩@*)
    rw [hmax] at h
    have h1 : y (*@≤@*) 1 := (show y (*@∈@*) Set.Icc (0 : (*@ℝ@*)) 1 from hy).2
    have h2 : witnessData.profit () y = y := rfl
    linarith
  have hO : witnessData.O (-1) () = (*@∅@*) := by
    ext a
    simp [Data.O, Data.W, hBR]
  rintro (*@⟨@*)x, hxQ, hnot(*@⟩@*)
  cases x
  refine hnot (*@⟨@*)(), hxQ, (*@⟨@*)0, ?_(*@⟩⟩@*)
  simp [hO, SetLe, shift]


/-! ## Part 2: Findings

None. Every item of the scope holds as printed, from the paper's assumptions (A1, `(*@\leanincomment{ε}@*) (*@\leanincomment{≥}@*) 0` of D1, `(*@\leanincomment{δ}@*)_i > 0`,
and the two hypotheses of P1). Notes (not findings): the proof of P1 uses, in step 1, the continuity of
`(*@\leanincomment{Π}@*)(x_M, ·)` as well as that of `F(x_M, ·)` (both are in A1); in (b) the hypothesis `Q_(*@\leanincomment{ε}@*) (*@\leanincomment{≠}@*) (*@\leanincomment{∅}@*)` is implied by
`x_M (*@\leanincomment{∈}@*) Q_(*@\leanincomment{ε}@*)`; in (c) neither `Q_(*@\leanincomment{ε}@*) (*@\leanincomment{≠}@*) (*@\leanincomment{∅}@*)` nor the bound on `inf F_j` is used. -/

/-! ## Part 3: Corrected results

None. -/

/-! ## Part 4: Shorter proofs

The paper's proof has no step that Lean's proof does without, and no shorter route was found. One statement
is stronger than printed (`prop_1c_short`: (c) without `Q_(*@\leanincomment{ε}@*) (*@\leanincomment{≠}@*) (*@\leanincomment{∅}@*)` and without the bound on `inf F_j`). -/

/-! ### Shorter proof of P1 (c): two hypotheses that the proof does not use -/

/-- Part 4: `prop_1c_short`, a stronger statement of (c). The paper's proof of (c), step 7, uses only (1),
that is Assumption 1 and $\varepsilon \ge 0$: neither $Q_\varepsilon \ne \emptyset$ nor the bound on
$\inf_{\mathcal{D}} F_j$ is used. -/
theorem prop_1c_short (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*))
    ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) : T.P (*@ε@*) (*@⊆@*) T.PDelta (*@ε@*) (*@δ@*) := by
  rintro x (*@⟨@*)hxQ, hxP(*@⟩@*)
  exact (*@⟨@*)hxQ, fun (*@⟨@*)x', hx', h(*@⟩@*) => hxP (*@⟨@*)x', hx', step7_strict hA h(*@ε@*) h(*@δ@*) h(*@⟩⟩@*)

end Main

end TargetExistence
