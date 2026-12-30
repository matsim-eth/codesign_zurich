Status: done
Evidence basis: `phase_1/lean-audit/target-existence/paper.md` read in full. `phase_1/lean-audit/target-existence/fidelity/statements.lean` read in full (all declarations, without proofs). Lean was not run. No proof was read.

## Problems

None.

## Missing items

None.

## Checked, no difference found

1. Objects: the types, the componentwise order, $\prec$, $\sqsubseteq$, $\sqsubset$, BR, W, O, Q, P, A1 and D2 agree with the paper. `ContinuousOn` is correct, since the maps are defined on $\mathcal{D}$ only. No finiteness or separation assumption is added. `Assumption1.isClosed_BR` says that BR is closed in the subspace $X_O(x_M)$, as in step 2 of the proof of P2.
2. Quantifiers and results:
   - `SetLtDelta` is $\sqsubseteq$ and `∃ i, ∃ b ∈ B, ∀ a ∈ A`, as in D2. With $\mathcal{A}=\emptyset$, $\mathcal{B}\ne\emptyset$, $k\ge1$ it holds. With $\mathcal{B}=\emptyset$ it fails. The paper's formula gives the same.
   - `partialOrderDelta`: its `lt` field is `SetLtDelta δ`, so it does say "strict partial order". This sits in the body of the definition, not in its type. The `le` ("equal or beats") is an added, harmless device.
   - `prop_1c` denies that "neither beats the other" is transitive, for $k\ge1$. This is P1 (c). `p1_step3_sets` states the claims of step 3 for $\{0\}$, $\{0.6\,\delta\}$ and $\{1.2\,\delta\}$.
   - `step4_ineq` gives inequality (1) for the same index `i` as in the hypothesis `hi`, which is the second condition of D2.
   - `step6_chain` states $\varphi(x^n)\le\varphi(x^0)-n$ for $n\le N$ and $N\le\varphi(x^0)-\varphi_{\min}$, for every chain of length $N$. It does not ask that the policies lie in $Q_\varepsilon$, so it is stronger. The point of $P_{\varepsilon,\delta}$ at the end of step 6 is given by `step6_7_exists`.
   - `prop_2b`, `prop_2c`: the hypotheses and conclusions are those of P2.
   - `prop_2a`, `prop_1b`, `remark_1`, `step4_ineq` use fewer hypotheses than the paper's context (for example no $\delta>0$ in `remark_1`). They are stronger and imply the printed claims.
   - `remark_1` says R1: the same equivalence, the same index `i` on both sides, and the two maxima written as `sSup`. `step3_isGreatest` states that they are attained.
   - `emptyFrontData` is the instance of R2. `emptyFront_O` and `remark_2` say its claims for every $\varepsilon\ge0$, including A1, $Q_\varepsilon\ne\emptyset$, the lower bound, $O_\varepsilon(n+1)\sqsubset O_\varepsilon(n)$ and $P_\varepsilon=\emptyset$. Lean's `ℕ` starts at 0, which fits $1/(n+1)$.
3. Outside hypotheses: none. `hk`, `hε`, `hδ`, `hA`, `hinf`, `hi` and `hx` all come from the paper.
4. Lean conventions: no result depends on a junk value. `maxProfit`, `s` and the maxima in `remark_1` are used as maxima under A1 (and $\varepsilon\ge0$ where needed). `infF` is used only where $\mathcal{D}$ is non-empty and bounded below. `prop_2a` also covers data where `sSup` is junk, but under A1 it is the paper's claim. In `step6_chain`, `n` and `N` are cast to real numbers before the subtraction. The division `1 / ((n : ℝ) + 1)` has a positive denominator.
5. Vacuity: the hypotheses are consistent (`witnessData`, `emptyFrontData`).
6. Coverage: D1, A1, D2, P1 (a) to (c) with proof steps 1 to 3, the sentence on the strict partial order, P2 (a) to (c) with proof steps 1 to 7, R1 and R2 have counterparts.

Docstring names: every declaration that a docstring names is declared in the file (`Assumption1.isGreatest_maxProfit`, `step3_isGreatest`, `bddBelow_iff`, `prop_2a`, `prop_2b`, `prop_2c`, `witnessData`).
