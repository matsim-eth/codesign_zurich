# Lean audit notes: target existence

Status: done

## Request

Lean work of a machine-checked audit of `paper.md` (30 Dec 2026): D1, A1, D2, P1 (a) to (c), P2 (a) to (c), the proofs
of P1 (steps 1 to 3) and of P2 (steps 1 to 7), R1, R2. The user asked for the check of the relation of D2:
"check if this relation is actually a partial order" (30 Dec 2026).
Lean 4.36.0-rc2, Mathlib `9d581dfff2e4`. Short name `target_existence`. The result of `check_lean.py` is in
`lean_check.json`; its `file_sha256` is the SHA-256 of `PaperFormalization.lean`.

## Inventory

| Id | Kind | Location | Text | Uses | Lean name | Outcome |
|---|---|---|---|---|---|---|
| D1-data | definition | D1 | X_M, X_O, X_O(x_M), D, Pi, F, G, eps >= 0 | - | `Data`, `Data.D` | translated |
| D1-prec | definition | D1 | a prec b iff a <= b and a != b | - | `Prec`, `prec_iff_lt` | translated |
| D1-sq | definition | D1 | the orders of sets | - | `SetLe`, `SetLt` | translated |
| D1-BR | definition | D1 | BR_eps | - | `Data.BR`, `Data.maxProfit`, `Assumption1.mem_BR_iff` | translated |
| D1-W | definition | D1 | W_eps | BR | `Data.W` | translated |
| D1-O | definition | D1 | O_eps | W | `Data.O` | translated |
| D1-Q | definition | D1 | Q_eps | BR | `Data.Q` | translated |
| D1-P | definition | D1 | P_eps | Q, O | `Data.P` | translated |
| A1 | assumption | A1 | X_O(x_M) non-empty, compact; Pi, F continuous | - | `Assumption1` | translated |
| D2-ord | definition | D2 | A beats B with the tolerance | D1-sq | `SetLtDelta` | translated |
| D2-P | definition | D2 | P_{eps,delta} | Q, O | `Data.PDelta` | translated |
| P1a | result | P1 | no set beats itself | delta_i > 0 | `prop_1a` | proved |
| P1b | result | P1 | "beats" is transitive | - | `prop_1b` (with `SetLe.trans`, `SetLtDelta.trans_setLe`) | proved |
| P1-order | claim | P1, after (b) | a strict partial order | P1a, P1b | `partialOrderDelta` | proved |
| P1c | result | P1 | "neither beats the other" is not transitive, for k >= 1 | delta_i > 0 | `prop_1c` | proved |
| P1-step3 | proof step | proof of P1, 3 | the sets {0}, {0.6 delta}, {1.2 delta} | delta_i > 0 | `p1_step3_sets` | proved |
| P2a | result | P2 | P_eps subset P_{eps,delta} | delta_i > 0 | `prop_2a` | proved |
| P2b | result | P2 | P_{eps,delta} non-empty | A1, steps 2 to 6 | `prop_2b` | proved |
| P2c | result | P2 | every x in Q minus P_{eps,delta} has x* in P_{eps,delta} that beats it | A1, steps 2 to 7 | `prop_2c` | proved |
| S1 | proof step | proof of P2, 1 | "beats" implies strictly below | P1b | `step1_strict` | proved |
| S2 | proof step | 2 | BR closed in X_O(x_M); s_j attained | A1 | `Assumption1.isClosed_BR`, `step2_isGreatest_BR` | proved |
| S3 | proof step | 3 | max over O of the j-th value = s_j | S2 | `exists_maximal_above`, `step3_isGreatest`, `step3_sSup` | proved |
| S4 | proof step | 4 | s(x') <= s(x), and inequality (1) | S3 | `step4_mono`, `step4_ineq` | proved |
| S5 | proof step | 5 | phi decreases by 1, bounded below | S4 | `step5_decrease`, `step5_lower` | proved |
| S6 | proof step | 6 | phi(x^n) <= phi(x^0) - n, the bound on N, (b) | S5 | `step6_chain`, `step6_7_exists`, `prop_2b` | proved |
| S7 | proof step | 7 | (c) | S6, P1b | `step6_7_exists`, `prop_2c` | proved |
| R1 | remark | R1 | the relation between two policies, by the maxima | S3 | `remark_1` | proved |
| R2 | remark | R2 | P_eps can be empty | - | `emptyFrontData`, `emptyFront_O`, `remark_2` | proved |

No finding. No `sorry`. No open item.

## Decisions

1. **Topology.** `XO` has `[TopologicalSpace XO]` and nothing else. No proof uses a Hausdorff axiom: BR is compact because it is
   a closed subset of the subtype `X_O(x_M)`, which is a compact space (`Assumption1.isCompact_BR`). The maximum of a continuous
   function on a compact set needs no separation (`IsCompact.exists_isMaxOn`).
2. **The max in BR_eps.** `Data.maxProfit` is `sSup` of the image; `Assumption1.isGreatest_maxProfit` shows it is attained
   (by A1); `Assumption1.mem_BR_iff` gives the form without a maximum. No junk value of `sSup` enters.
3. **prec on R^k.** `Prec a b := a <= b /\ a != b`, with `prec_iff_lt` (equal to Mathlib's `<` on `Fin k -> R`).
4. **"inf F_j > -infinity".** `BddBelow` of the image of D under F_j (`bddBelow_iff`: a lower bound on D). `Data.infF` is the
   `sInf` of that image, used for phi_min.
5. **F, Pi, G on D.** Total functions `XM -> XO -> ...`, used only at pairs of D: every definition quantifies over
   `y in XOf x`.
6. **Continuity.** `ContinuousOn (profit x) (XOf x)`, `ContinuousOn (F x) (XOf x)`: the weakest reading, since the functions are
   defined on X_O(x_M) only. `R^k` is `Fin k -> R` with the product topology. The proof needs nothing stronger.
7. **"A strict partial order".** Two theorems (`prop_1a`: irreflexive, `prop_1b`: transitive) and `partialOrderDelta`, a
   `PartialOrder` of Mathlib on the subsets of `R^k` whose strict part `<` is the relation of D2. It is a definition, not an
   instance, so that it does not clash with the inclusion order of Mathlib's `Set`.
8. **The empty set.** With D2 as printed, the empty set beats every non-empty set (there is no `a` in it) and nothing beats
   the empty set (there is no `b` in it). Between policies this case does not occur: `Assumption1.O_nonempty`.
9. **eps >= 0.** D1 states "Let eps >= 0": it is a hypothesis `hε` of the results that use the maxima. P1 and P2 (a) do not
   use it. For eps < 0 every O_eps is empty and P_{eps,delta} = X_M (`PDelta_eq_univ_of_eps_neg`).
10. **delta.** `hδ : forall i, 0 < δ i` in each result; the definitions take any `δ`. `prop_1b` does not use it.
11. **k = 0.** `PDelta_eq_Q_of_k_zero` (no index), `P_eq_Q_of_k_zero`; P2 holds, also by the general proofs. P1 (c) needs
    `k >= 1`, as printed. h = 0 needs no special treatment.
12. **Steps 6 and 7.** `step6_chain` states the two inequalities of step 6 for any chain of N steps. For the existence of the
    last point, the sequence x^0, x^1, ... with dependent choice becomes an induction on `n` with `phi x < phi_min + n`
    (`step6_7_exists`). It is the same argument. The conclusion of the induction is the strong form
    `x* = x or O(x*) beats O(x)`, which gives (b) and (c) together.
13. **R2.** The one-point space {0} is `Unit`. `remark_2` also proves A1, `Q_eps != empty` and the bounds for the instance.

## Attempts

The route is the paper's own. No refutation was tried, because no statement failed. No extra hypothesis was added.

## Outcomes

All items proved as printed. Non-vacuity witness: `witness_prop_2` (X_M a point, X_O = R, X_O(x_M) = [0,1], Pi(y) = y,
F(y) = (y, -y), G = 0, eps = 1/2, delta = (1,1)). Shorter proofs: none (see `shorter_proofs.md`).
Statements for the fidelity checker: `fidelity/statements.lean` (Part 1 of the Lean file, without proofs).
Report: `report/target_existence.pdf`.

## Independent check

A second agent compared the statements (`fidelity/statements.lean`, without proofs) with `paper.md`. Its record is
`fidelity/fidelity.md`: no difference, no missing item, and every declaration that a docstring names is in the file.
