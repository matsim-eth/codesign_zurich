# Lean audit notes: target existence

Status: done

## Request

Lean work of a machine-checked audit of `paper.md` (22 Dec 2026): D1, A1, D2, P1 (a), (b), (c), proof steps 1-7.
Modules `Defs.lean` and `Main1.lean`, merged into `PaperFormalization.lean`.
Lean 4.36.0-rc2, Mathlib `9d581dfff2e4`. Short name `target_existence`. `check_lean.py`: ok true, 34 theorems, no sorry,
no non-standard axiom. SHA-256 of the file: 3358bcc8eed315d4d9e05e5590e122ff57c12a9ac3112709a7f526e38f475f05
(equals `file_sha256` in `lean_check.json`).

## Inventory

| Id | Kind | Location | Text | Uses | Lean name | Outcome |
|---|---|---|---|---|---|---|
| D1-data | definition | D1, l. 9-13 | X_M, X_O, X_O(x_M), D, Pi, F, G, eps >= 0 | - | `Data`, `Data.D` | translated |
| D1-prec | definition | D1, l. 14-15 | a prec b iff a <= b and a != b | - | `Prec`, `prec_iff_lt` | translated |
| D1-sq | definition | D1, l. 15-17 | set orders | - | `SetLe`, `SetLt` | translated |
| D1-BR | definition | D1 | BR_eps | - | `Data.BR`, `Data.maxProfit`, `Assumption1.mem_BR_iff` | translated |
| D1-W | definition | D1 | W_eps | BR | `Data.W` | translated |
| D1-O | definition | D1 | O_eps | W | `Data.O` | translated |
| D1-Q | definition | D1 | Q_eps | BR | `Data.Q` | translated |
| D1-P | definition | D1 | P_eps | Q, O | `Data.P` | translated |
| A1 | assumption | A1 | X_O(x_M) nonempty, compact; Pi, F continuous | - | `Assumption1` | translated |
| D2-ord | definition | D2 | A prec_delta B | - | `shift`, `SetLtDelta` | translated |
| D2-P | definition | D2 | P_{eps,delta} | Q, O | `Data.PDelta` | translated |
| P1a | result | P1 | P_{eps,delta} nonempty | A1, steps 1-6 | `prop_1a` | proved |
| P1b | result | P1 | every x in Q minus P_delta has x* in P_delta below it | A1 | `prop_1b` | proved |
| P1c | result | P1 | P_eps subset P_{eps,delta} | A1 | `prop_1c`, `prop_1c_short` | proved |
| S1 | proof step | proof of P1, 1 | s_j attained | A1 | `step1_isGreatest` (with `Assumption1.isCompact_BR`) | proved |
| S2 | proof step | 2 | sup of O_j = s_j | S1 | `exists_maximal_above`, `step2_isGreatest`, `step2_sSup` | proved |
| S3 | proof step | 3 | inequality (1) | S2 | `step3_ineq` | proved |
| S4 | proof step | 4 | phi decreases by 1, bounded below | S3 | `step4_decrease`, `step4_lower` | proved |
| S5 | proof step | 5 | chain stops, (a) | S4 | `step5_6_exists`, `prop_1a` | proved |
| S6 | proof step | 6 | transitivity, (b) | S5 | `step6_trans`, `SetLtDelta.trans`, `prop_1b` | proved |
| S7 | proof step | 7 | (c) | S3 | `step7_strict`, `prop_1c` | proved |

No finding. No `sorry`. No open item.

## Decisions

1. **Topology.** `XO` has `[TopologicalSpace XO]` and nothing else. No proof uses a Hausdorff axiom: BR is compact because it is
   a closed subset of the subtype `X_O(x_M)`, which is a compact space (`Assumption1.isCompact_BR`). The maximum of a continuous
   function on a compact set needs no separation (`IsCompact.exists_isMaxOn`). Finding: none.
2. **The max in BR_eps.** `Data.maxProfit` is `sSup` of the image; lemma `Assumption1.isGreatest_maxProfit` shows it is attained
   (by A1); lemma `Assumption1.mem_BR_iff` gives the form without a maximum. No junk value of `sSup` enters.
3. **prec on R^k.** `Prec a b := a <= b /\ a != b`, with `prec_iff_lt` (equal to Mathlib's `<` on `Fin k -> R`).
4. **"inf F_j > -infinity".** `BddBelow` of the image of D under F_j (`bddBelow_iff`: a lower bound on D). `Data.infF` is the
   `sInf` of that image, used for phi_min.
5. **F, Pi, G on D.** Total functions `XM -> XO -> ...`, used only at pairs of D: every definition quantifies over
   `y in XOf x`.
6. **Continuity.** `ContinuousOn (profit x) (XOf x)`, `ContinuousOn (F x) (XOf x)`: the weakest reading, since the functions are
   defined on X_O(x_M) only. `R^k` is `Fin k -> R` with the product topology. The proof needs nothing stronger.
7. **eps >= 0.** D1 states "Let eps >= 0": it is a hypothesis `hε` of each result. It is needed for (a): `eps_nonneg_needed`
   (on `witnessData` with eps = -1, P_{eps,delta} is empty although Q_eps is not).
8. **delta.** `hδ : forall i, 0 < δ i` in each result; the definitions take any `δ`.
9. **k = 0.** `PDelta_eq_Q_of_k_zero` (no index), `P_eq_Q_of_k_zero`; (a)-(c) hold, also by the general proofs. h = 0 needs no
   special treatment.
10. **Steps 5 and 6 as an induction.** The sequence x^0, x^1, ... with dependent choice becomes an induction on `n` with
    `phi x < phi_min + n` (`step5_6_exists`). It is the same argument. The conclusion of the induction is the strong form
    `x* = x or O(x*) prec_delta O(x)`, which gives (a) and (b) together.
11. **Hypotheses of P1.** All three results carry the full hypotheses as printed. `prop_1b` and `prop_1c` do not use
    `Q_eps != empty`; `prop_1c` does not use the bound on `inf F_j`. Recorded as a remark (Part 4, `prop_1c_short`).
12. **Remark on step 1.** The paper cites A1 only after "F(x_M, .) is continuous", but the closedness of BR uses the continuity of
    Pi(x_M, .), which is also in A1. Not a gap.
13. **Step 2** is proved in the stronger form "the supremum is attained" (`IsGreatest`), and `step2_sSup` gives the equality with
    `sSup` as printed.

## Attempts

Every item was proved at the first attempt of the first strategy (the paper's own route). No refutation was tried, because no
statement failed. A numerical check was not needed. The paper's hypotheses were enough everywhere: no extra hypothesis was
added.

## Outcomes

All items proved as printed. Non-vacuity witness: `witness_prop_1` (X_M a point, X_O = R, X_O = [0,1], Pi(y) = y, F(y) = (y, -y),
G = 0, eps = 1/2, delta = (1,1)). Shorter proofs: none (see `shorter_proofs.md`); `prop_1c_short` drops two hypotheses.
Statements for the fidelity checker: `fidelity/statements.lean` (299 lines, Part 1 only).
Report: `report/target_existence.pdf` (7 pages: 1 page of Sections 1 to 3, the appendix 6 pages; 0 errors, 0 undefined references,
0 overfull boxes, no missing character; every page rendered with pdftocairo and read). The outcome of the independent check
ends the Conclusion paragraph in `report/audit.json`.

## Independent check (fidelity record `fidelity/fidelity.md`, status done)

No difference that changes truth. Two cosmetic notes:

- **Q1** (Pi, F, G are defined on D in the paper, on all pairs in Lean). Answer: no change. The values outside D are never used:
  every definition reads only `XOf x` or `D` (Decision 5), and the docstring of `Data` says so.
- **Q6** (step 5 states the bound N <= phi(x^0) - phi_min; `step5_6_exists` does not). Answer: no change, no lemma added. The bound
  follows from `step4_decrease` and `step4_lower`, and (a) and (b) do not need it. The Lean file is unchanged
  (SHA-256 as above, `check_lean.py` ok: true).
