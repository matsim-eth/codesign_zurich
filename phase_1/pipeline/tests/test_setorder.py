"""The set order of scoping.tex, Target (minimisation)."""
from __future__ import annotations

import numpy as np
import pytest

torch = pytest.importorskip("torch")   # zrt.search needs PyTorch and BoTorch: without them these tests are skipped
pytest.importorskip("botorch")

from zrt.game import truth as tr
from zrt.search.setorder import beats_delta, front_indices, front_indices_delta, set_leq, set_lt, strictly_less, worst_indices


def test_strictly_less():
    assert strictly_less([1, 1], [1, 2])
    assert strictly_less([0, 0], [1, 1])
    assert not strictly_less([1, 1], [1, 1])
    assert not strictly_less([1, 2], [2, 1])
    assert not strictly_less([2, 2], [1, 3])


def test_worst_indices():
    pts = [[1, 1], [2, 2], [3, 0], [0, 3], [2, 2]]
    # [1,1] is below [2,2]; the two copies of [2,2] are both kept
    assert worst_indices(pts) == [1, 2, 3, 4]
    assert worst_indices([[1.0, 2.0]]) == [0]
    assert worst_indices(np.array([[0, 0], [1, 1]])) == [1]


def test_set_leq():
    A = [[1, 1], [0, 2]]
    B = [[2, 2]]
    assert set_leq(A, B)
    assert not set_leq(B, A)
    assert set_leq(A, A)
    assert set_leq([], B)
    assert not set_leq(B, [])


def test_set_lt():
    A = [[1, 1]]
    B = [[2, 2], [0, 5]]
    assert set_leq(A, B) and not set_leq(B, A)
    assert set_lt(A, B)
    assert not set_lt(B, A)
    assert not set_lt(A, A)
    # incomparable sets
    assert not set_lt([[0, 3]], [[3, 0]])
    assert not set_lt([[3, 0]], [[0, 3]])


def test_front_indices():
    sets = [
        np.array([[1.0, 1.0]]),            # 0: below 1
        np.array([[2.0, 2.0]]),            # 1: dominated by 0
        np.array([[0.0, 3.0]]),            # 2: incomparable with 0
        np.array([[1.0, 1.0], [5.0, 0.0]]),  # 3: contains the point of 0 and one more
    ]
    assert front_indices(sets) == [0, 2]
    assert front_indices([]) == []
    assert front_indices([np.array([[1.0]])]) == [0]


def test_beats_delta_boundary():
    A, B = [[0.0, 0.0]], [[0.5, 0.0]]
    assert beats_delta(A, B, [0.5, 0.5])            # A is below B and max A_1 + 0.5 <= max B_1
    assert not beats_delta(A, B, [0.51, 0.51])
    assert not beats_delta(B, A, [0.5, 0.5])
    with pytest.raises(ValueError):
        beats_delta(A, B, [0.5])


def test_bounded_set_never_beats_itself():
    rng = np.random.default_rng(0)
    for _ in range(20):
        A = rng.random((rng.integers(1, 5), 3))
        assert not beats_delta(A, A, [1e-9, 1.0, 5.0])
    assert not beats_delta([], [[1.0]], [1.0])


def test_front_p_eps_lies_within_front_with_delta():
    rng = np.random.default_rng(1)
    for _ in range(30):
        sets = [rng.random((rng.integers(1, 4), 2)) for _ in range(8)]
        for delta in ([0.01, 0.01], [0.1, 0.3], [2.0, 2.0]):
            assert set(front_indices(sets)) <= set(front_indices_delta(sets, delta))


def test_front_indices_delta_example():
    sets = [np.array([[1.0, 1.0]]), np.array([[1.3, 1.0]]), np.array([[0.0, 3.0]])]
    assert front_indices(sets) == [0, 2]
    assert front_indices_delta(sets, [0.2, 0.2]) == [0, 2]     # 0 beats 1: 1 + 0.2 <= 1.3 in the first objective
    assert front_indices_delta(sets, [0.5, 0.5]) == [0, 1, 2]  # 0.5 is more than the gap: 1 is kept


def _random_sets(rng, n: int, dim: int) -> list[np.ndarray]:
    """Sets of 1 to 4 points with small integer coordinates, so that ties occur."""
    return [rng.integers(0, 4, (rng.integers(1, 5), dim)).astype(float) for _ in range(n)]


@pytest.mark.parametrize("dim", [1, 2, 3])
def test_beats_delta_is_a_strict_partial_order_and_agrees_with_the_truth(dim):
    rng = np.random.default_rng(dim)
    delta = [1.0, 2.0, 1.0][:dim]
    n_beats = 0
    for _ in range(20):
        sets = _random_sets(rng, 12, dim)
        beats = np.array([[beats_delta(a, b, delta) for b in sets] for a in sets])
        n_beats += beats.sum()
        assert not beats.diagonal().any()                              # irreflexive
        two_steps = (beats.astype(int) @ beats.astype(int)) > 0
        assert not (two_steps & ~beats).any()                          # transitive
        front = front_indices_delta(sets, delta)
        assert front == tr.pareto_sets(sets, np.array(delta))
        assert set(front_indices(sets)) <= set(front)                  # P_eps lies in P_{eps,delta}
    assert n_beats > 0


def test_beats_delta_with_one_objective_compares_the_maxima():
    rng = np.random.default_rng(4)
    for _ in range(200):
        A, B = _random_sets(rng, 2, 1)
        for d in (0.5, 1.0, 2.0):
            assert beats_delta(A, B, [d]) == bool(A.max() + d <= B.max())


def test_beats_delta_without_a_shift_of_all_points():
    A, B = np.array([[0.0, 1.0], [1.0, 0.0]]), np.array([[0.0, 1.0], [3.0, 0.0]])
    delta = [1.0, 1.0]
    for i in range(2):                                                  # no shifted copy of A is below B
        shifted = A.copy()
        shifted[:, i] += delta[i]
        assert not set_leq(shifted, B)
    assert beats_delta(A, B, delta) and not beats_delta(B, A, delta)
    assert front_indices_delta([A, B], delta) == [0] == tr.pareto_sets([A, B], np.array(delta))
