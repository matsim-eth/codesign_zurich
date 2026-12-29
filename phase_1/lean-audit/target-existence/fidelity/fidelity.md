Status: in progress

# Fidelity check: paper.md (D1, A1, D2, P1 a-c, proof steps 1-7) against A/statements.lean

Evidence basis: paper.md and statements.lean read in full. Statements only; proofs are not in the file ("...").

## Problems

| Lean name | Paper location | Q | What differs | Effect |
|---|---|---|---|---|
| `Data` (fields `profit`, `F`, `G`) | D1: "$\Pi : \mathcal{D} \to \mathbb{R}$, $F : \mathcal{D} \to \mathbb{R}^k$, $G : \mathcal{D} \to \mathbb{R}^h$" | 1 | Lean: total functions `XM -> XO -> ...`. Values off `D` exist but are never used: `maxProfit`, `BR`, `W`, `O`, `Q`, `infF` read only `XOf x` or `D`. | cosmetic |
| `step5_6_exists` | Proof step 5: "the chain stops at some $N \le \varphi(x^0) - \varphi_{\min}$" | 6 | Lean proves existence of `x'` in `PDelta` with `x' = x` or `SetLtDelta`, by induction on `n` with `phi x < phi_min + n`. The chain $x^0, x^1, \dots$, the inequality $\varphi(x^n) \le \varphi(x^0) - n$ and the bound on $N$ are not stated. The bound follows from `step4_decrease` and `step4_lower`. Lemma (a) and (b) do not need it. | cosmetic |

## Missing items

- Proof step 5, the bound "$N \le \varphi(x^0) - \varphi_{\min}$" and the inequality "$\varphi(x^n) \le \varphi(x^0) - n$": no Lean counterpart (see row 2). No other definition, assumption, result, equation or prose claim of D1, A1, D2, P1 or steps 1-7 lacks a counterpart.

## Checked, no difference found

- Q1 (objects): `Fin k -> R` with the Pi order is the componentwise order on $\mathbb{R}^k$; `Prec` is $a \le b \wedge a \ne b$; `SetLe`, `SetLt`, `shift`, `SetLtDelta` (with `Pi.single i (delta i)` = $\delta_i e_i$) match D1 and D2. Index set `Fin k` is 0-based, the paper's is 1-based: cosmetic and not reported. `IsCompact` and `ContinuousOn` on `XOf x` are the subspace notions the paper means by "compact" and "continuous" on $X_O(x_M)$. No separation axiom is added.
- Q2 (quantifiers): `prop_1a`, `prop_1b`, `prop_1c` have the paper's conclusions. In (b), `Q \ PDelta` and the inner `exists x'` match. `Q`, `P`, `PDelta` use `exists x' in Q`, as in the paper. `_hQ`, `_hinf`, `hinf` are unused in some proofs but are hypotheses of P1.
- Q3 (outside hypotheses): the only hypotheses beyond the lines of P1 are `hA` (A1) and `hε : 0 <= ε` (D1: "Let $\varepsilon \ge 0$"). Both are in the paper. `hδ` is the P1/D2 hypothesis.
- Q4 (conventions): `maxProfit` and `s` use `sSup`; the file proves they are maxima under A1 and `0 <= ε` (`isGreatest_maxProfit`, `step1_isGreatest`), and `BR` is non-empty (`BR_nonempty`). `phi` divides by `delta j`, positive under `hδ`. `infF` uses `sInf`; `step4_lower` takes `x : XM`, so `D` is non-empty and `BddBelow` makes `sInf` the true infimum. No natural-number subtraction, no `sqrt`, no `log`. `k = 0` is covered by lemmas and agrees with the paper.
- Q5 (vacuity): `witness_prop_1` and `witness_assumption1` give a model (X_O(x) = [0,1], Π(y) = y, F(y) = (y, -y), ε = 1/2, δ = (1,1)) where A1, `Q` non-empty and `BddBelow` hold; my hand check agrees (BR = [1/2,1], W = BR, G = 0 gives Q = X_M). The hypotheses are consistent.
- Docstring names: every declaration named in a docstring is declared in the file (`Assumption1.isGreatest_maxProfit`, `bddBelow_iff`, `prop_1a`, `prop_1b`, `prop_1c`, parameters `hε`, `hA`, `hδ`).

Status: done
