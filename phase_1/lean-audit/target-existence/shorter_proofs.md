# Shorter proofs: target existence

Verdict: no shorter proof found for P1 (a) to (c) and P2 (a) to (c).

| Proof | Verdict |
|---|---|
| P1 (a), step 1 | no shorter path: one line from the definition |
| P1 (b), step 2 | no shorter path: `b <= c` carries the gap from B to C, and the transitivity of the order of sets gives the rest |
| P1 (c), step 3 | no shorter path: the three sets are single points |
| P2 (a), step 1 | no shorter path; it uses `delta_i > 0` only, not A1 |
| P2 (b), steps 2 to 6 | no shorter path: step 2 gives the maximum, step 3 moves it to O, step 4 gives (1), step 5 gives the potential and its bound, step 6 gives termination |
| P2 (c), step 7 | no shorter path: transitivity is needed to compare the end of the chain with `x_M` |

## Rejected candidates

- **Unweighted potential** `sum_j s_j` instead of `sum_j s_j / delta_j`: it decreases by `delta_i >= min_j delta_j`, so a
  `min` over `delta` is needed. It is not shorter.
- **Direct proof of P2 (c) without transitivity**: the end point must lie in `P_{eps,delta}` and beat `x_M`. A chain
  gives the first, and transitivity gives the second. No route avoids it.
- **The sequence of step 6**: Lean uses an induction on the integer part of `phi - phi_min` (`step6_7_exists`) instead of a
  sequence with dependent choice. It is the same argument, with the same length in prose. Not a shorter proof.

## Hypotheses that a proof does not use (a remark, not a shorter proof)

- **P1 (b)** holds for every `delta` in `R^k`.
- **P2 (c)** does not use `Q_eps != empty`: it follows from `x_M in Q_eps`.
