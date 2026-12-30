/-
  Formal audit of: "The front of policies with a tolerance: definitions, propositions and proofs"
  (source: phase_1/lean-audit/target-existence/paper.md, 30 Dec 2026).
  Items D1, A1, D2, P1 (a) to (c), P2 (a) to (c), the proofs of P1 (steps 1 to 3) and of P2 (steps 1 to 7),
  R1 and R2.
  Checked with Lean 4.36.0-rc2 and Mathlib v4.36.0-rc2. No `sorry`; no axioms beyond
  propext, Classical.choice and Quot.sound.
-/
import Mathlib

set_option autoImplicit false
set_option linter.style.longLine false

namespace TargetExistence

open Set

/-! ## Part 1: D1, A1, D2 as stated -/

/-- D1 (scoping.tex, section Target), the data:
"Let $X_M$ be the set of policies of the municipality, $X_O$, a topological space, the set of strategies of the
robotaxi operator and, for $x_M \in X_M$, $X_O(x_M) \subseteq X_O$ the strategies that $x_M$ allows. [...] Let $\Pi : \mathcal{D} \to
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

/-- A1 (scoping.tex, section Target): "For every $x_M \in X_M$, $X_O(x_M)$ is non-empty and compact,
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

/-- D2: "For $\mathcal{A}, \mathcal{B} \subseteq \mathbb{R}^k$, let $\mathcal{A} \sqsubset_\delta \mathcal{B}$ if
$\mathcal{A} \sqsubseteq \mathcal{B}$ and $\exists\, i\ \exists b \in \mathcal{B}\ \forall a \in \mathcal{A} :
a_i + \delta_i \le b_i$." The positivity "$\delta_i > 0$ for every $i$" is a hypothesis `h(*@\leanincomment{δ}@*)` of the results. -/
def SetLtDelta ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (A B : Set (Fin k (*@→@*) (*@ℝ@*))) : Prop :=
  SetLe A B (*@∧@*) (*@∃@*) i : Fin k, (*@∃@*) b (*@∈@*) B, (*@∀@*) a (*@∈@*) A, a i + (*@δ@*) i (*@≤@*) b i

/-- D2: "$P_{\varepsilon,\delta} = \{x_M \in Q_\varepsilon : \nexists\, x'_M \in Q_\varepsilon,\
O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)\}$". -/
noncomputable def Data.PDelta (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) : Set XM :=
  {x | x (*@∈@*) T.Q (*@ε@*) (*@∧@*) ¬ (*@∃@*) x' (*@∈@*) T.Q (*@ε@*), SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x)}

end Defs


section Main

variable {XM XO : Type*} [TopologicalSpace XO] {k h : (*@ℕ@*)} {T : Data XM XO k h}

/-! ### P1: the relation -/

/-- $\sqsubseteq$ is transitive (used in the proof of P1, step 2). -/
lemma SetLe.trans {A B C : Set (Fin k (*@→@*) (*@ℝ@*))} (h1 : SetLe A B) (h2 : SetLe B C) : SetLe A C := by
  intro a ha
  obtain (*@⟨@*)b, hb, hab(*@⟩@*) := h1 a ha
  obtain (*@⟨@*)c, hc, hbc(*@⟩@*) := h2 b hb
  exact (*@⟨@*)c, hc, hab.trans hbc(*@⟩@*)

/-- P1 (a), as printed: "$\mathcal{A} \not\sqsubset_\delta \mathcal{A}$" (proof of P1, step 1). -/
theorem prop_1a {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (A : Set (Fin k (*@→@*) (*@ℝ@*))) : ¬ SetLtDelta (*@δ@*) A A := by
  rintro (*@⟨@*)-, i, b, hb, h(*@⟩@*)
  have := h b hb
  linarith [h(*@δ@*) i]

/-- The proof of P1, step 2, with its first hypothesis only: "By $\mathcal{B} \sqsubseteq \mathcal{C}$,
$\exists c \in \mathcal{C} : b \le c$. Then $a_i + \delta_i \le b_i \le c_i$ $\forall a \in \mathcal{A}$". -/
lemma SetLtDelta.trans_setLe {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} {A B C : Set (Fin k (*@→@*) (*@ℝ@*))} (h1 : SetLtDelta (*@δ@*) A B) (h2 : SetLe B C) :
    SetLtDelta (*@δ@*) A C := by
  obtain (*@⟨@*)hle, i, b, hb, h(*@⟩@*) := h1
  obtain (*@⟨@*)c, hc, hbc(*@⟩@*) := h2 b hb
  exact (*@⟨@*)hle.trans h2, i, c, hc, fun a ha => (h a ha).trans (hbc i)(*@⟩@*)

/-- P1 (b), as printed: "$\mathcal{A} \sqsubset_\delta \mathcal{B}$ and $\mathcal{B} \sqsubset_\delta \mathcal{C}$
imply $\mathcal{A} \sqsubset_\delta \mathcal{C}$" (proof of P1, step 2). It holds for every $\delta$. -/
theorem prop_1b {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (_h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) {A B C : Set (Fin k (*@→@*) (*@ℝ@*))} (h1 : SetLtDelta (*@δ@*) A B)
    (h2 : SetLtDelta (*@δ@*) B C) : SetLtDelta (*@δ@*) A C := h1.trans_setLe h2.1

/-- P1, the sentence after (b): "So $\sqsubset_\delta$ is a strict partial order on the subsets of $\mathbb{R}^k$."
"Equal or beats" is a partial order in the sense of Mathlib, and $\sqsubset_\delta$ is its strict part. -/
@[instance_reducible]
def partialOrderDelta ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) : PartialOrder (Set (Fin k (*@→@*) (*@ℝ@*))) where
  le A B := A = B (*@∨@*) SetLtDelta (*@δ@*) A B
  lt A B := SetLtDelta (*@δ@*) A B
  le_refl A := Or.inl rfl
  le_trans A B C := by
    rintro (rfl | h1) (rfl | h2)
    · exact Or.inl rfl
    · exact Or.inr h2
    · exact Or.inr h1
    · exact Or.inr (prop_1b h(*@δ@*) h1 h2)
  le_antisymm A B := by
    rintro (h | h1) (h' | h2)
    · exact h
    · exact h
    · exact h'.symm
    · exact absurd (prop_1b h(*@δ@*) h1 h2) (prop_1a h(*@δ@*) A)
  lt_iff_le_not_ge A B := by
    constructor
    · intro h
      refine (*@⟨@*)Or.inr h, ?_(*@⟩@*)
      rintro (h' | h')
      · subst h'
        exact prop_1a h(*@δ@*) _ h
      · exact prop_1a h(*@δ@*) A (prop_1b h(*@δ@*) h h')
    · rintro (*@⟨@*)h | h, hn(*@⟩@*)
      · exact absurd (Or.inl h.symm) hn
      · exact h

/-- Proof of P1, step 3: "Let $\mathcal{A} = \{0\}$, $\mathcal{B} = \{0.6\,\delta\}$ and $\mathcal{C} =
\{1.2\,\delta\}$. Then $\mathcal{A} \sqsubset_\delta \mathcal{C}$, but neither of $\mathcal{A}, \mathcal{B}$ beats
the other, and neither of $\mathcal{B}, \mathcal{C}$ does." -/
lemma p1_step3_sets (hk : 0 < k) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) :
    (¬ SetLtDelta (*@δ@*) {fun _ => (0 : (*@ℝ@*))} {fun i => 0.6 * (*@δ@*) i} (*@∧@*)
      ¬ SetLtDelta (*@δ@*) {fun i => 0.6 * (*@δ@*) i} {fun _ => (0 : (*@ℝ@*))}) (*@∧@*)
    (¬ SetLtDelta (*@δ@*) {fun i => 0.6 * (*@δ@*) i} {fun i => 1.2 * (*@δ@*) i} (*@∧@*)
      ¬ SetLtDelta (*@δ@*) {fun i => 1.2 * (*@δ@*) i} {fun i => 0.6 * (*@δ@*) i}) (*@∧@*)
    SetLtDelta (*@δ@*) {fun _ => (0 : (*@ℝ@*))} {fun i => 1.2 * (*@δ@*) i} := by
  refine (*@⟨⟨@*)?_, ?_(*@⟩@*), (*@⟨@*)?_, ?_(*@⟩@*), ?_, (*@⟨@*)0, hk(*@⟩@*), _, rfl, ?_(*@⟩@*)
  · rintro (*@⟨@*)-, i, b, rfl, h(*@⟩@*)
    have h1 := h _ rfl
    have h2 := h(*@δ@*) i
    norm_num at h1
    linarith
  · rintro (*@⟨@*)-, i, b, rfl, h(*@⟩@*)
    have h1 := h _ rfl
    have h2 := h(*@δ@*) i
    norm_num at h1
    linarith
  · rintro (*@⟨@*)-, i, b, rfl, h(*@⟩@*)
    have h1 := h _ rfl
    have h2 := h(*@δ@*) i
    norm_num at h1
    linarith
  · rintro (*@⟨@*)-, i, b, rfl, h(*@⟩@*)
    have h1 := h _ rfl
    have h2 := h(*@δ@*) i
    norm_num at h1
    linarith
  · rintro a rfl
    refine (*@⟨@*)_, rfl, fun i => ?_(*@⟩@*)
    have h2 := h(*@δ@*) i
    show (0 : (*@ℝ@*)) (*@≤@*) 1.2 * (*@δ@*) i
    positivity
  · rintro a rfl
    have h2 := h(*@δ@*) (*@⟨@*)0, hk(*@⟩@*)
    show (0 : (*@ℝ@*)) + (*@δ@*) (*@⟨@*)0, hk(*@⟩@*) (*@≤@*) 1.2 * (*@δ@*) (*@⟨@*)0, hk(*@⟩@*)
    linarith

/-- P1 (c), as printed: "For $k \ge 1$, the relation '$\mathcal{A} \not\sqsubset_\delta \mathcal{B}$ and
$\mathcal{B} \not\sqsubset_\delta \mathcal{A}$' is not transitive". -/
theorem prop_1c (hk : 0 < k) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) :
    ¬ (*@∀@*) A B C : Set (Fin k (*@→@*) (*@ℝ@*)), (¬ SetLtDelta (*@δ@*) A B (*@∧@*) ¬ SetLtDelta (*@δ@*) B A) (*@→@*)
      (¬ SetLtDelta (*@δ@*) B C (*@∧@*) ¬ SetLtDelta (*@δ@*) C B) (*@→@*) (¬ SetLtDelta (*@δ@*) A C (*@∧@*) ¬ SetLtDelta (*@δ@*) C A) := by
  obtain (*@⟨@*)h1, h2, h3(*@⟩@*) := p1_step3_sets hk h(*@δ@*)
  exact fun h => (h _ _ _ h1 h2).1 h3

/-! ### P2 (a): the front without tolerance lies in the front with the tolerance -/

/-- Proof of P2, step 1: "$\mathcal{A} \sqsubset_\delta \mathcal{B}$ implies $\mathcal{A} \sqsubset \mathcal{B}$". -/
lemma step1_strict {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) {A B : Set (Fin k (*@→@*) (*@ℝ@*))} (hlt : SetLtDelta (*@δ@*) A B) :
    SetLt A B := (*@⟨@*)hlt.1, fun hBA => prop_1a h(*@δ@*) A (hlt.trans_setLe hBA)(*@⟩@*)

/-- P2 (a), as printed: "$P_\varepsilon \subseteq P_{\varepsilon,\delta}$". It needs $\delta_i > 0$ only: neither
Assumption 1 nor $\varepsilon \ge 0$ is used. -/
theorem prop_2a (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) : T.P (*@ε@*) (*@⊆@*) T.PDelta (*@ε@*) (*@δ@*) :=
  fun _ (*@⟨@*)hQ, hP(*@⟩@*) => (*@⟨@*)hQ, fun (*@⟨@*)x', hx', hlt(*@⟩@*) => hP (*@⟨@*)x', hx', step1_strict h(*@δ@*) hlt(*@⟩⟩@*)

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

/-- Proof of P2, step 2: "$\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact $X_O(x_M)$, because
$\Pi(x_M, \cdot)$ is continuous". Closed in the subspace $X_O(x_M)$; no separation axiom is used. -/
lemma Assumption1.isClosed_BR (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (x : XM) :
    IsClosed {z : T.XOf x | (z : XO) (*@∈@*) T.BR (*@ε@*) x} := by
  have hcl : IsClosed {z : T.XOf x | T.maxProfit x - (*@ε@*) (*@≤@*) T.profit x z} :=
    isClosed_le continuous_const (hA.cont_profit x).domRestrict
  convert hcl using 1
  ext z
  constructor
  · intro hz
    have hz' : (z : XO) (*@∈@*) T.BR (*@ε@*) x := hz
    exact hz'.2
  · intro hz
    have hz' : (z : XO) (*@∈@*) T.BR (*@ε@*) x := (*@⟨@*)z.2, hz(*@⟩@*)
    exact hz'

/-- Proof of P2, step 2: `BR` is closed in the compact $X_O(x_M)$, hence compact (no separation axiom used). -/
lemma Assumption1.isCompact_BR (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (x : XM) : IsCompact (T.BR (*@ε@*) x) := by
  have : CompactSpace (T.XOf x) := isCompact_iff_compactSpace.mp (hA.compact x)
  have h2 := Subtype.isCompact_iff.mp (hA.isClosed_BR (*@ε@*) x).isCompact
  convert h2 using 1
  ext y
  constructor
  · intro hy
    exact (*@⟨⟨@*)y, hy.1(*@⟩@*), hy, rfl(*@⟩@*)
  · rintro (*@⟨⟨@*)z, hz(*@⟩@*), hzc, rfl(*@⟩@*)
    exact hzc

/-- `BR` is non-empty when $\varepsilon \ge 0$ (D1 states "Let $\varepsilon \ge 0$"). -/
lemma Assumption1.BR_nonempty (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) : (T.BR (*@ε@*) x).Nonempty := by
  obtain (*@⟨@*)y0, hy0, e(*@⟩@*) := (hA.isGreatest_maxProfit x).1
  exact (*@⟨@*)y0, hy0, by linarith(*@⟩@*)

/-- The paper's $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)} F_j(x_M, x_O)$ (proof of P2, step 2),
written with `sSup`; step 2 shows that it is a maximum. -/
noncomputable def Data.s (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) (x : XM) (j : Fin k) : (*@ℝ@*) :=
  sSup ((fun y => T.F x y j) '' T.BR (*@ε@*) x)

lemma Assumption1.continuousOn_F_coord (hA : Assumption1 T) (x : XM) (j : Fin k) :
    ContinuousOn (fun y => T.F x y j) (T.XOf x) :=
  (continuous_apply j).comp_continuousOn (hA.cont_F x)

/-- Proof of P2, step 2: "Let $x_M \in X_M$ and $s_j(x_M) = \max_{x_O \in \mathrm{BR}_\varepsilon(x_M)}
F_j(x_M, x_O)$ for every $j$. The maximum is attained: $\mathrm{BR}_\varepsilon(x_M)$ is closed in the compact
$X_O(x_M)$, because $\Pi(x_M, \cdot)$ is continuous, and $F(x_M, \cdot)$ is continuous (A1)." -/
lemma step2_isGreatest_BR (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    IsGreatest ((fun y => T.F x y j) '' T.BR (*@ε@*) x) (T.s (*@ε@*) x j) := by
  have hc : IsCompact ((fun y => T.F x y j) '' T.BR (*@ε@*) x) :=
    (hA.isCompact_BR (*@ε@*) x).image_of_continuousOn
      ((hA.continuousOn_F_coord x j).mono (T.BR_subset (*@ε@*) x))
  exact (*@⟨@*)hc.sSup_mem ((hA.BR_nonempty h(*@ε@*) x).image _), fun _ ha => le_csSup hc.bddAbove ha(*@⟩@*)

/-- The set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$ of step 3 is compact. -/
lemma Assumption1.isCompact_F_BR (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (x : XM) : IsCompact (T.F x '' T.BR (*@ε@*) x) :=
  (hA.isCompact_BR (*@ε@*) x).image_of_continuousOn ((hA.cont_F x).mono (T.BR_subset (*@ε@*) x))

/-- Proof of P2, step 3, first sentence: "Every point of the compact set $F(x_M, \mathrm{BR}_\varepsilon(x_M))$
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
  exact (step2_isGreatest_BR hA h(*@ε@*) x j).2 (mem_image_of_mem _ (T.W_subset (*@ε@*) x hy))

/-- Proof of P2, step 3: "$\max_{a \in O_\varepsilon(x_M)} a_j = s_j(x_M)\ \forall j$". -/
lemma step3_isGreatest (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    IsGreatest ((fun a : Fin k (*@→@*) (*@ℝ@*) => a j) '' T.O (*@ε@*) x) (T.s (*@ε@*) x j) := by
  obtain (*@⟨⟨@*)y0, hy0, e0(*@⟩@*), -(*@⟩@*) := step2_isGreatest_BR hA h(*@ε@*) x j
  obtain (*@⟨@*)y', hy', hle(*@⟩@*) := hA.exists_W_above (*@ε@*) hy0
  refine (*@⟨⟨@*)T.F x y', mem_image_of_mem _ hy', le_antisymm ?_ (e0 (*@▸@*) hle j)(*@⟩@*), ?_(*@⟩@*)
  · exact hA.O_le_s h(*@ε@*) (mem_image_of_mem _ hy') j
  · rintro _ (*@⟨@*)a, ha, rfl(*@⟩@*)
    exact hA.O_le_s h(*@ε@*) ha j

lemma step3_sSup (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (x : XM) (j : Fin k) :
    sSup ((fun a : Fin k (*@→@*) (*@ℝ@*) => a j) '' T.O (*@ε@*) x) = T.s (*@ε@*) x j :=
  (step3_isGreatest hA h(*@ε@*) x j).csSup_eq

/-! ### Steps 4 and 5 -/

/-- Proof of P2, step 4, first claim: "$O_\varepsilon(x'_M) \sqsubseteq O_\varepsilon(x_M)$ gives
$s(x'_M) \le s(x_M)$". -/
lemma step4_mono (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {x x' : XM} (hle : SetLe (T.O (*@ε@*) x') (T.O (*@ε@*) x)) (j : Fin k) :
    T.s (*@ε@*) x' j (*@≤@*) T.s (*@ε@*) x j := by
  obtain (*@⟨⟨@*)a, ha, e(*@⟩@*), -(*@⟩@*) := step3_isGreatest hA h(*@ε@*) x' j
  have e' : a j = T.s (*@ε@*) x' j := e
  obtain (*@⟨@*)b, hb, hab(*@⟩@*) := hle a ha
  linarith [hab j, hA.O_le_s h(*@ε@*) hb j]

/-- R1, as printed: between two policies, "$O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M) \iff
O_\varepsilon(x'_M) \sqsubseteq O_\varepsilon(x_M)$ and $\exists\, i : \max_{a \in O_\varepsilon(x'_M)} a_i + \delta_i
\le \max_{b \in O_\varepsilon(x_M)} b_i$". Each maximum is written with `sSup`; `step3_isGreatest` shows that it is
attained. -/
theorem remark_1 (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} {x x' : XM} :
    SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) (*@↔@*) SetLe (T.O (*@ε@*) x') (T.O (*@ε@*) x) (*@∧@*)
      (*@∃@*) i, sSup ((fun a : Fin k (*@→@*) (*@ℝ@*) => a i) '' T.O (*@ε@*) x') + (*@δ@*) i (*@≤@*) sSup ((fun b : Fin k (*@→@*) (*@ℝ@*) => b i) '' T.O (*@ε@*) x) := by
  simp only [step3_sSup hA h(*@ε@*)]
  constructor
  · rintro (*@⟨@*)hle, i, b, hb, h(*@⟩@*)
    obtain (*@⟨⟨@*)a, ha, e(*@⟩@*), -(*@⟩@*) := step3_isGreatest hA h(*@ε@*) x' i
    have e' : a i = T.s (*@ε@*) x' i := e
    exact (*@⟨@*)hle, i, by linarith [h a ha, hA.O_le_s h(*@ε@*) hb i](*@⟩@*)
  · rintro (*@⟨@*)hle, i, hi(*@⟩@*)
    obtain (*@⟨⟨@*)b, hb, e(*@⟩@*), -(*@⟩@*) := step3_isGreatest hA h(*@ε@*) x i
    have e' : b i = T.s (*@ε@*) x i := e
    exact (*@⟨@*)hle, i, b, hb, fun a ha => by linarith [hA.O_le_s h(*@ε@*) ha i](*@⟩@*)

/-- Proof of P2, step 4, second claim: "$s_i(x'_M) + \delta_i \le s_i(x_M)$. (1)", for the index $i$ of
$O_\varepsilon(x'_M) \sqsubset_\delta O_\varepsilon(x_M)$: the hypothesis `hi` is the second condition of D2 for $i$. -/
lemma step4_ineq (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} {x x' : XM} {i : Fin k}
    (hi : (*@∃@*) b (*@∈@*) T.O (*@ε@*) x, (*@∀@*) a (*@∈@*) T.O (*@ε@*) x', a i + (*@δ@*) i (*@≤@*) b i) : T.s (*@ε@*) x' i + (*@δ@*) i (*@≤@*) T.s (*@ε@*) x i := by
  obtain (*@⟨@*)b, hb, h(*@⟩@*) := hi
  obtain (*@⟨⟨@*)a, ha, e(*@⟩@*), -(*@⟩@*) := step3_isGreatest hA h(*@ε@*) x' i
  have e' : a i = T.s (*@ε@*) x' i := e
  linarith [h a ha, hA.O_le_s h(*@ε@*) hb i]

/-- The paper's $\varphi = \sum_j s_j / \delta_j$ (proof of P2, step 5). -/
noncomputable def Data.phi (T : Data XM XO k h) ((*@ε@*) : (*@ℝ@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) (x : XM) : (*@ℝ@*) :=
  (*@∑@*) j, T.s (*@ε@*) x j / (*@δ@*) j

/-- The paper's $\inf_{\mathcal{D}} F_j$ (in the statement of P2 and in step 5): the infimum of the image of
$\mathcal{D}$ under $F_j$. It is the true infimum when the image is bounded below, which P2 assumes. -/
noncomputable def Data.infF (T : Data XM XO k h) (j : Fin k) : (*@ℝ@*) :=
  sInf ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)

/-- Proof of P2, step 5, first claim: "$\varphi(x'_M) \le \varphi(x_M) - 1$". -/
lemma step5_decrease (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    {x x' : XM} (hlt : SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x)) : T.phi (*@ε@*) (*@δ@*) x' (*@≤@*) T.phi (*@ε@*) (*@δ@*) x - 1 := by
  obtain (*@⟨@*)i, hb(*@⟩@*) := hlt.2
  have hi := step4_ineq hA h(*@ε@*) hb
  have key : (*@∀@*) j, T.s (*@ε@*) x' j / (*@δ@*) j (*@≤@*) T.s (*@ε@*) x j / (*@δ@*) j - (if j = i then 1 else 0) := by
    intro j
    rcases eq_or_ne j i with rfl | hj
    · have h2 : T.s (*@ε@*) x' j / (*@δ@*) j + 1 (*@≤@*) T.s (*@ε@*) x j / (*@δ@*) j := by
        rw [(*@←@*) div_self (h(*@δ@*) j).ne', (*@←@*) add_div]
        exact div_le_div_of_nonneg_right hi (h(*@δ@*) j).le
      simp only [ite_true]
      linarith
    · simp only [hj, ite_false, sub_zero]
      exact div_le_div_of_nonneg_right (step4_mono hA h(*@ε@*) hlt.1 j) (h(*@δ@*) j).le
  unfold Data.phi
  calc (*@∑@*) j, T.s (*@ε@*) x' j / (*@δ@*) j
      (*@≤@*) (*@∑@*) j, (T.s (*@ε@*) x j / (*@δ@*) j - (if j = i then 1 else 0)) := Finset.sum_le_sum fun j _ => key j
    _ = (*@∑@*) j, T.s (*@ε@*) x j / (*@δ@*) j - 1 := by
      rw [Finset.sum_sub_distrib]; simp

/-- Proof of P2, step 5, second claim: "$\varphi \ge \sum_j \inf_{\mathcal{D}} F_j / \delta_j =: \varphi_{\min}$",
under the hypothesis of P2 that every $\inf_{\mathcal{D}} F_j$ is finite (bounded below). -/
lemma step5_lower (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) (x : XM) :
    (*@∑@*) j, T.infF j / (*@δ@*) j (*@≤@*) T.phi (*@ε@*) (*@δ@*) x := by
  obtain (*@⟨@*)y, hy(*@⟩@*) := hA.BR_nonempty h(*@ε@*) x
  refine Finset.sum_le_sum fun j _ => div_le_div_of_nonneg_right ?_ (h(*@δ@*) j).le
  calc T.infF j (*@≤@*) T.F x y j := csInf_le (hinf j) (*@⟨@*)(x, y), hy.1, rfl(*@⟩@*)
    _ (*@≤@*) T.s (*@ε@*) x j := (step2_isGreatest_BR hA h(*@ε@*) x j).2 (mem_image_of_mem _ hy)

/-! ### Steps 6 and 7, P2 (b) and (c) -/

/-- Proof of P2, step 6, the chain: "Then $\varphi(x^n) \le \varphi(x^0) - n$, so the chain stops at some
$N \le \varphi(x^0) - \varphi_{\min}$". The hypothesis `hx` says that each of the first $N$ policies of the chain is
beaten by the next one. -/
lemma step6_chain (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) (x : (*@ℕ@*) (*@→@*) XM) (N : (*@ℕ@*))
    (hx : (*@∀@*) n, n < N (*@→@*) SetLtDelta (*@δ@*) (T.O (*@ε@*) (x (n + 1))) (T.O (*@ε@*) (x n))) :
    ((*@∀@*) n, n (*@≤@*) N (*@→@*) T.phi (*@ε@*) (*@δ@*) (x n) (*@≤@*) T.phi (*@ε@*) (*@δ@*) (x 0) - n) (*@∧@*)
      (N : (*@ℝ@*)) (*@≤@*) T.phi (*@ε@*) (*@δ@*) (x 0) - (*@∑@*) j, T.infF j / (*@δ@*) j := by
  have h1 : (*@∀@*) n, n (*@≤@*) N (*@→@*) T.phi (*@ε@*) (*@δ@*) (x n) (*@≤@*) T.phi (*@ε@*) (*@δ@*) (x 0) - n := by
    intro n
    induction n with
    | zero => intro _; simp
    | succ n ih =>
      intro hn
      have h2 := step5_decrease hA h(*@ε@*) h(*@δ@*) (hx n (Nat.lt_of_succ_le hn))
      have h3 := ih (Nat.le_of_succ_le hn)
      push_cast
      linarith
  refine (*@⟨@*)h1, ?_(*@⟩@*)
  linarith [h1 N le_rfl, step5_lower hA h(*@ε@*) h(*@δ@*) hinf (x N)]

/-- Proof of P2, steps 6 and 7, by induction on the integer part of $\varphi - \varphi_{\min}$ instead of the
explicit sequence $x^0, x^1, \dots$: every $x \in Q_\varepsilon$ with $\varphi(x) < \varphi_{\min} + n$ has
a point $x^* \in P_{\varepsilon,\delta}$ with $x^* = x$ or $O_\varepsilon(x^*) \sqsubset_\delta O_\varepsilon(x)$. -/
lemma step6_7_exists (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) {(*@δ@*) : Fin k (*@→@*) (*@ℝ@*)} (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (*@∀@*) n : (*@ℕ@*), (*@∀@*) x (*@∈@*) T.Q (*@ε@*), T.phi (*@ε@*) (*@δ@*) x < (*@∑@*) j, T.infF j / (*@δ@*) j + n (*@→@*)
      (*@∃@*) x' (*@∈@*) T.PDelta (*@ε@*) (*@δ@*), x' = x (*@∨@*) SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
  intro n
  induction n with
  | zero =>
    intro x hx hlt
    have := step5_lower hA h(*@ε@*) h(*@δ@*) hinf x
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
      have hphi := step5_decrease hA h(*@ε@*) h(*@δ@*) hlt'
      obtain (*@⟨@*)x'', hx'', h(*@⟩@*) := ih x' hx' (by push_cast at hlt; linarith)
      refine (*@⟨@*)x'', hx'', Or.inr ?_(*@⟩@*)
      rcases h with rfl | h
      · exact hlt'
      · exact prop_1b h(*@δ@*) h hlt'

/-- P2 (b), as printed: "Assume $Q_\varepsilon \ne \emptyset$ and $\inf_{\mathcal{D}} F_j > -\infty$ for every $j$.
Then: (b) $P_{\varepsilon,\delta} \ne \emptyset$". Also in the hypotheses: D1's "Let $\varepsilon \ge 0$" (`h(*@\leanincomment{ε}@*)`) and
Assumption 1 (`hA`). "$\inf_{\mathcal{D}} F_j > -\infty$" is `BddBelow` of the image of $\mathcal{D}$ under $F_j$
(`bddBelow_iff`). -/
theorem prop_2b (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*))
    (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (hQ : (T.Q (*@ε@*)).Nonempty)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (T.PDelta (*@ε@*) (*@δ@*)).Nonempty := by
  -- step 6: "Take $x^0 \in Q_\varepsilon$. [...] the chain stops at some $N \le \varphi(x^0) - \varphi_{\min}$"
  obtain (*@⟨@*)x0, hx0(*@⟩@*) := hQ
  obtain (*@⟨@*)n, hn(*@⟩@*) := exists_nat_gt (T.phi (*@ε@*) (*@δ@*) x0 - (*@∑@*) j, T.infF j / (*@δ@*) j)
  obtain (*@⟨@*)x', hx', -(*@⟩@*) := step6_7_exists hA h(*@ε@*) h(*@δ@*) hinf n x0 hx0 (by linarith)
  exact (*@⟨@*)x', hx'(*@⟩@*)

/-- P2 (c), as printed (same hypotheses as `prop_2b`): "$\forall x_M \in Q_\varepsilon \setminus
P_{\varepsilon,\delta}\ \exists\, x^*_M \in P_{\varepsilon,\delta} : O_\varepsilon(x^*_M) \sqsubset_\delta
O_\varepsilon(x_M)$". -/
theorem prop_2c (T : Data XM XO k h) (hA : Assumption1 T) ((*@ε@*) : (*@ℝ@*)) (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*))
    (h(*@δ@*) : (*@∀@*) i, 0 < (*@δ@*) i) (_hQ : (T.Q (*@ε@*)).Nonempty)
    (hinf : (*@∀@*) j, BddBelow ((fun p : XM × XO => T.F p.1 p.2 j) '' T.D)) :
    (*@∀@*) x (*@∈@*) T.Q (*@ε@*) \ T.PDelta (*@ε@*) (*@δ@*), (*@∃@*) x' (*@∈@*) T.PDelta (*@ε@*) (*@δ@*), SetLtDelta (*@δ@*) (T.O (*@ε@*) x') (T.O (*@ε@*) x) := by
  rintro x (*@⟨@*)hx, hnP(*@⟩@*)
  -- steps 6 and 7: the chain from $x^0 = x$ ends at $x^N$ with $N \ge 1$
  obtain (*@⟨@*)n, hn(*@⟩@*) := exists_nat_gt (T.phi (*@ε@*) (*@δ@*) x - (*@∑@*) j, T.infF j / (*@δ@*) j)
  obtain (*@⟨@*)x', hx', h(*@⟩@*) := step6_7_exists hA h(*@ε@*) h(*@δ@*) hinf n x hx (by linarith)
  rcases h with rfl | h
  · exact absurd hx' hnP
  · exact (*@⟨@*)x', hx', h(*@⟩@*)

/-! ### R2: the front without tolerance can be empty -/

/-- R2, the instance: "$k = h = 1$, $X_M = \mathbb{N}$, $X_O = \{0\}$, $X_O(n) = X_O$, $\Pi = 0$, $F(n, 0) = 1/(n+1)$
and $G = 0$". The one-point space $\{0\}$ is `Unit`. -/
noncomputable def emptyFrontData : Data (*@ℕ@*) Unit 1 1 where
  XOf := fun _ => Set.univ
  profit := fun _ _ => 0
  F := fun n _ => fun _ => 1 / ((n : (*@ℝ@*)) + 1)
  G := fun _ _ => fun _ => 0

/-- R2, the outcomes: "$O_\varepsilon(n) = \{1/(n+1)\}$", for $\varepsilon \ge 0$. -/
lemma emptyFront_O {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) (n : (*@ℕ@*)) :
    emptyFrontData.O (*@ε@*) n = {fun _ => 1 / ((n : (*@ℝ@*)) + 1)} := by
  have hmax : emptyFrontData.maxProfit n = 0 := by
    simp [Data.maxProfit, emptyFrontData]
  have hBR : emptyFrontData.BR (*@ε@*) n = Set.univ := by
    ext y
    simp only [Data.BR, hmax, mem_ofPred_eq, mem_univ, iff_true]
    exact (*@⟨@*)mem_univ _, by simpa [emptyFrontData] using h(*@ε⟩@*)
  have hW : emptyFrontData.W (*@ε@*) n = Set.univ := by
    ext y
    simp only [Data.W, hBR, mem_ofPred_eq, mem_univ, iff_true, true_and]
    rintro (*@⟨@*)y', hp(*@⟩@*)
    exact hp.2 (by cases y; cases y'; rfl)
  rw [Data.O, hW]
  ext a
  constructor
  · rintro (*@⟨@*)y, -, rfl(*@⟩@*)
    rfl
  · rintro rfl
    exact (*@⟨@*)(), mem_univ _, rfl(*@⟩@*)

/-- R2, as printed: "$P_\varepsilon$ can be empty under A1, also with $Q_\varepsilon \ne \emptyset$ and every $F_j$
bounded below on $\mathcal{D}$": "$O_\varepsilon(n+1) \sqsubset O_\varepsilon(n)$ for every $n$". -/
theorem remark_2 {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) :
    Assumption1 emptyFrontData (*@∧@*) (emptyFrontData.Q (*@ε@*)).Nonempty (*@∧@*)
    ((*@∀@*) j, BddBelow ((fun p : (*@ℕ@*) × Unit => emptyFrontData.F p.1 p.2 j) '' emptyFrontData.D)) (*@∧@*)
    ((*@∀@*) n : (*@ℕ@*), SetLt (emptyFrontData.O (*@ε@*) (n + 1)) (emptyFrontData.O (*@ε@*) n)) (*@∧@*) emptyFrontData.P (*@ε@*) = (*@∅@*) := by
  have hQ : (*@∀@*) n : (*@ℕ@*), n (*@∈@*) emptyFrontData.Q (*@ε@*) := fun n y _ => le_refl _
  have hlt : (*@∀@*) n : (*@ℕ@*), SetLt (emptyFrontData.O (*@ε@*) (n + 1)) (emptyFrontData.O (*@ε@*) n) := by
    intro n
    have hn : (0 : (*@ℝ@*)) < (n : (*@ℝ@*)) + 1 := by positivity
    have hstep : 1 / (((n + 1 : (*@ℕ@*)) : (*@ℝ@*)) + 1) < 1 / ((n : (*@ℝ@*)) + 1) := by
      apply one_div_lt_one_div_of_lt hn
      push_cast
      linarith
    rw [emptyFront_O h(*@ε@*), emptyFront_O h(*@ε@*)]
    refine (*@⟨@*)?_, ?_(*@⟩@*)
    · rintro a rfl
      exact (*@⟨@*)_, rfl, fun _ => hstep.le(*@⟩@*)
    · intro hle
      obtain (*@⟨@*)b, rfl, hb(*@⟩@*) := hle _ rfl
      exact absurd (hb 0) (not_le.mpr hstep)
  refine (*@⟨⟨@*)fun _ => (*@⟨@*)(), mem_univ _(*@⟩@*), fun _ => isCompact_univ, fun _ => continuousOn_const, fun _ => ?_(*@⟩@*),
    (*@⟨@*)0, hQ 0(*@⟩@*), fun j => (*@⟨@*)0, ?_(*@⟩@*), hlt, ?_(*@⟩@*)
  · exact continuousOn_const
  · rintro _ (*@⟨⟨@*)n, y(*@⟩@*), -, rfl(*@⟩@*)
    show (0 : (*@ℝ@*)) (*@≤@*) 1 / ((n : (*@ℝ@*)) + 1)
    positivity
  · ext n
    refine (*@⟨@*)fun (*@⟨@*)_, hP(*@⟩@*) => (hP (*@⟨@*)n + 1, hQ _, hlt n(*@⟩@*)).elim, fun h => h.elim(*@⟩@*)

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
  exact (*@⟨@*)fun hx => hx.1, fun hx => (*@⟨@*)hx, fun (*@⟨@*)_, _, _, i, _(*@⟩@*) => i.elim0(*@⟩⟩@*)

/-- Edge case $k = 0$: $\mathbb{R}^0$ is a point, so $\sqsubset$ never holds between non-empty sets, and
$P_\varepsilon = Q_\varepsilon$ (under Assumption 1, `O` is non-empty). Hence P2 holds for $k = 0$,
also by `prop_2a` to `prop_2c`. -/
lemma P_eq_Q_of_k_zero (T : Data XM XO 0 h) (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : 0 (*@≤@*) (*@ε@*)) :
    T.P (*@ε@*) = T.Q (*@ε@*) := by
  ext x
  refine (*@⟨@*)fun hx => hx.1, fun hx => (*@⟨@*)hx, fun (*@⟨@*)x', _, _, hnot(*@⟩@*) => hnot ?_(*@⟩⟩@*)
  intro a _
  obtain (*@⟨@*)b, hb(*@⟩@*) := hA.O_nonempty h(*@ε@*) x'
  exact (*@⟨@*)b, hb, le_of_eq (Subsingleton.elim a b)(*@⟩@*)

/-- The witness of non-vacuity for P2: $X_M$ a point, $X_O = \mathbb{R}$, $X_O(x_M) = [0, 1]$, $\Pi(y) = y$,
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

/-- Non-vacuity of P2: for `witnessData`, $\varepsilon = 1/2$, $\delta = (1, 1)$, Assumption 1 holds,
$Q_\varepsilon \ne \emptyset$, every $F_j$ is bounded below on $\mathcal{D}$, and (by `prop_2b`)
$P_{\varepsilon,\delta} \ne \emptyset$. -/
theorem witness_prop_2 :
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
  exact (*@⟨@*)hA, hQ, hinf, prop_2b witnessData hA (1 / 2) (by norm_num) _ (fun _ => one_pos) hQ hinf(*@⟩@*)


/-- Sanity: what happens without D1's $\varepsilon \ge 0$. With $\varepsilon < 0$ no strategy is an
$\varepsilon$-best response, every $O_\varepsilon(x_M)$ is empty, and $P_{\varepsilon,\delta} = X_M$: the definition
then says nothing. -/
theorem PDelta_eq_univ_of_eps_neg (hA : Assumption1 T) {(*@ε@*) : (*@ℝ@*)} (h(*@ε@*) : (*@ε@*) < 0) ((*@δ@*) : Fin k (*@→@*) (*@ℝ@*)) :
    T.PDelta (*@ε@*) (*@δ@*) = Set.univ := by
  have hBR : (*@∀@*) x, T.BR (*@ε@*) x = (*@∅@*) := by
    intro x
    ext y
    refine (*@⟨@*)fun (*@⟨@*)hy, h(*@⟩@*) => ?_, fun h => h.elim(*@⟩@*)
    have := (hA.isGreatest_maxProfit x).2 (mem_image_of_mem _ hy)
    linarith
  have hO : (*@∀@*) x, T.O (*@ε@*) x = (*@∅@*) := by
    intro x
    ext a
    simp [Data.O, Data.W, hBR]
  ext x
  refine (*@⟨@*)fun _ => mem_univ _, fun _ => (*@⟨@*)fun y hy => ?_, ?_(*@⟩⟩@*)
  · rw [hBR] at hy
    exact hy.elim
  · rintro (*@⟨@*)x', -, -, i, b, hb, -(*@⟩@*)
    rw [hO] at hb
    exact hb.elim


/-! ## Part 2: Findings

None. Every item of the scope holds as printed, from the paper's assumptions (A1, `(*@\leanincomment{ε}@*) (*@\leanincomment{≥}@*) 0` of D1, `(*@\leanincomment{δ}@*)_i > 0`,
and the two hypotheses of P2 (b) and (c)). Notes (not findings): P1 (b) holds for every `(*@\leanincomment{δ}@*)`; P2 (a) uses neither
A1 nor `(*@\leanincomment{ε}@*) (*@\leanincomment{≥}@*) 0`; in P2 (c) the hypothesis `Q_(*@\leanincomment{ε}@*) (*@\leanincomment{≠}@*) (*@\leanincomment{∅}@*)` is implied by `x_M (*@\leanincomment{∈}@*) Q_(*@\leanincomment{ε}@*)`. -/

/-! ## Part 3: Corrected results

None. -/

/-! ## Part 4: Shorter proofs

None. The proofs of the paper have no step that Lean's proofs do without, and no shorter route was found. -/

end Main

end TargetExistence
