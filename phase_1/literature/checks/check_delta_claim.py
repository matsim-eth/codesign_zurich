"""Random check of the claim of record L1 on finite instances.

Policies x = 0..N-1; each has a finite outcome set A(x) in R^k (compact); O(x) = Max A(x) (componentwise maximal points).
Checks, for every instance:
  (a) <_delta is irreflexive and transitive on the outcome sets;
  (b) <_delta implies the strict u-type order (A < B iff A <= B and not B <= A);
  (c) each <_delta step lowers both potentials eta = sum_j s_j/delta_j and m = max_a sum_j a_j/delta_j by >= 1;
  (d) P (minimal for the strict u-order) is a subset of P_delta;
  (e) P_delta is non-empty and every policy outside it is <_delta-dominated by a policy inside it;
  (f) the counterexample of L1, My checks, item 3 (an unbounded coordinate): on the chain O(x_n) = {(0, -n)},
      delta = (1, 1), every x_n is <_delta-dominated by x_{n+1}, and in each truncation x_0..x_t the only policy that
      no other dominates is the last one, x_t. So no policy of the infinite chain is minimal, and P_delta is empty.
Limit: on a finite set, (e) follows from (a) alone: an irreflexive and transitive relation on a finite set has
elements that no other dominates, and every other element is dominated by one of them. So the random instances do
not test the role of the bound below, which is what the claim is about. They test (a)-(d), among them the drop (c)
of the potentials, which the proof combines with the bound. Only (f) bears on the bound, and it is one example.
Usage: python -I check_delta_claim.py
"""
import itertools
import random


def maximal(points):
    out = []
    for p in points:
        if not any(all(q[j] >= p[j] for j in range(len(p))) and q != p for q in points):
            out.append(p)
    return sorted(set(out))


def leq_u(A, B):
    # A ⊑ B : for all a in A exists b in B with a <= b
    return all(any(all(a[j] <= b[j] for j in range(len(a))) for b in B) for a in A)


def less_u(A, B):
    return leq_u(A, B) and not leq_u(B, A)


def less_delta(A, B, delta):
    k = len(delta)
    for i in range(k):
        shifted = [tuple(a[j] + (delta[i] if j == i else 0.0) for j in range(k)) for a in A]
        if leq_u(shifted, B):
            return True
    return False


def eta(O, delta):
    k = len(delta)
    return sum(max(a[j] for a in O) / delta[j] for j in range(k))


def mpot(O, delta):
    return max(sum(a[j] / delta[j] for j in range(len(delta))) for a in O)


def one_instance(rng, N, k, npts):
    delta = tuple(rng.choice([0.5, 1.0, 1.5, 2.0]) for _ in range(k))
    O = []
    for _ in range(N):
        pts = [tuple(float(rng.randint(0, 6)) for _ in range(k)) for _ in range(rng.randint(1, npts))]
        O.append(maximal(pts))
    R = [[less_delta(O[a], O[b], delta) for b in range(N)] for a in range(N)]
    S = [[less_u(O[a], O[b]) for b in range(N)] for a in range(N)]
    # (a)
    assert not any(R[a][a] for a in range(N))
    for a, b, c in itertools.product(range(N), repeat=3):
        if R[a][b] and R[b][c]:
            assert R[a][c]
    # (b), (c)
    for a, b in itertools.product(range(N), repeat=2):
        if R[a][b]:
            assert S[a][b]
            assert eta(O[a], delta) <= eta(O[b], delta) - 1 + 1e-9
            assert mpot(O[a], delta) <= mpot(O[b], delta) - 1 + 1e-9
    P = [b for b in range(N) if not any(S[a][b] for a in range(N))]
    Pd = [b for b in range(N) if not any(R[a][b] for a in range(N))]
    # (d)
    assert set(P) <= set(Pd)
    # (e)
    assert Pd
    for b in range(N):
        if b not in Pd:
            assert any(R[a][b] for a in Pd)
    return len(P), len(Pd)


def main():
    rng = random.Random(20261222)
    stats = []
    for _ in range(3000):
        N = rng.randint(2, 9)
        k = rng.randint(1, 3)
        stats.append(one_instance(rng, N, k, 4))
    # (f) unbounded second coordinate: O(x_n) = {(0, -n)}, delta = (1, 1): x_{n+1} <_delta x_n for all n
    L = 50
    d2 = (1.0, 1.0)
    chain = [[(0.0, -float(n))] for n in range(L + 1)]
    R2 = [[less_delta(chain[a], chain[b], d2) for b in range(L + 1)] for a in range(L + 1)]
    # in each truncation x_0..x_t, only the last policy is not dominated, and x_{t+1} dominates it
    for t in range(L):
        undominated = [b for b in range(t + 1) if not any(R2[a][b] for a in range(t + 1))]
        assert undominated == [t]
        assert R2[t + 1][t]
    print("instances:", len(stats), "all checks passed")
    print("chain (f):", L + 1, "policies; in each truncation only the last is undominated, and the next dominates it")
    print("mean |P|:", sum(s[0] for s in stats) / len(stats), "mean |P_delta|:", sum(s[1] for s in stats) / len(stats))


if __name__ == "__main__":
    main()
