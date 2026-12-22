# Shorter proofs: target existence

Verdict: no shorter proof found for P1 (a), (b), (c). One remark on hypotheses (below).

| Proof | Verdict |
|---|---|
| P1 (a), steps 1 to 5 | no shorter path: every step is used (step 1 gives the maximum, step 2 gives sup = max over `W`, step 3 gives (1), step 4 gives the potential and its bound, step 5 gives termination) |
| P1 (b), step 6 | no shorter path: transitivity is needed to compare the end of the chain with `x_M` |
| P1 (c), step 7 | no shorter path; two hypotheses of P1 are not used (see below) |

## Rejected candidates

- **Unweighted potential** `sum_j s_j` instead of `sum_j s_j / delta_j`: it decreases by `delta_i >= min_j delta_j`, so a
  `min` over `delta` is needed. It is not shorter.
- **Direct proof of (b) without transitivity**: the end point must lie in `P_{eps,delta}` and below `x_M`. A chain
  gives the first, and transitivity gives the second. No route avoids it.
- **The sequence of step 5**: Lean uses an induction on the integer part of `phi - phi_min` (`step5_6_exists`) instead of a
  sequence with dependent choice. It is the same argument, with the same length in prose. Not a shorter proof.

## Hypotheses that a proof does not use (a remark, not a shorter proof)

- **(c)** is proved without `Q_eps != empty` and without `inf F_j > -infinity`: `prop_1c_short` (Part 4). Step 7 of the
  paper uses only (1), that is A1 and `eps >= 0`. The paper may state (c) outside the two hypotheses.
- **(b)** does not use `Q_eps != empty`: it follows from `x_M in Q_eps`.

Suggested text, in the style of the paper, after P1: "Part (c) needs neither $Q_\varepsilon \ne \emptyset$ nor the bound on
$\inf_{\mathcal{D}} F_j$." (Lean: `prop_1c_short`.)
