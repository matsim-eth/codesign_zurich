from __future__ import annotations

from decimal import Decimal, localcontext

import numpy as np
import pytest

from zrt.data import AggregatorSpec
from zrt.metrics import aggregate


def spec(name, **params):
    return AggregatorSpec(name=name, params=params)


Y = np.array([1.0, 2.0, 4.0, 8.0])
W = np.array([1.0, 2.0, 3.0, 4.0])


def test_basic_weighted():
    assert aggregate(spec("sum"), Y, W) == 15.0
    assert aggregate(spec("max"), Y, W) == 8.0
    assert aggregate(spec("min"), Y, W) == 1.0
    assert aggregate(spec("mean"), Y, W) == pytest.approx((1 + 4 + 12 + 32) / 10)
    assert aggregate(spec("mean"), Y) == pytest.approx(3.75)


def test_share_above():
    assert aggregate(spec("share_above", theta=2.0), Y, W) == pytest.approx(7 / 10)
    assert aggregate(spec("share_above", theta=2.0), Y) == pytest.approx(0.5)


def test_quantile_weighted():
    assert aggregate(spec("quantile", zeta=0.5), Y) == 2.0
    assert aggregate(spec("quantile", zeta=0.5), Y, np.array([1, 1, 1, 7.0])) == 8.0
    assert aggregate(spec("quantile", zeta=0.5), Y, W) == 4.0  # cumulative 0.1, 0.3, 0.6, 1
    assert aggregate(spec("quantile", zeta=0.99), Y) == 8.0


def test_empty_sum_is_zero_and_the_others_are_nan():
    empty = np.array([])
    assert aggregate(spec("sum"), empty) == 0.0
    assert aggregate(spec("sum"), empty, empty) == 0.0
    for s in [spec("mean"), spec("max"), spec("min"), spec("share_above", theta=1.0), spec("quantile", zeta=0.5),
              spec("power_mean", rho=2.0), spec("kolm_pollak", alpha=1.0)]:
        assert np.isnan(aggregate(s, empty))
        assert np.isnan(aggregate(s, empty, empty))


def test_nan_value_or_weight_gives_nan():
    y = np.array([1.0, float("nan")])
    for s in [spec("sum"), spec("max"), spec("share_above", theta=0.0), spec("quantile", zeta=0.4)]:
        assert np.isnan(aggregate(s, y))
    for s in [spec("mean"), spec("share_above", theta=0.0), spec("quantile", zeta=0.4)]:
        assert np.isnan(aggregate(s, np.array([1.0, 2.0]), y))


def test_power_mean_one_is_mean_and_zero_is_geometric():
    assert aggregate(spec("power_mean", rho=1.0), Y, W) == pytest.approx(aggregate(spec("mean"), Y, W))
    geo = np.exp((W * np.log(Y)).sum() / W.sum())
    assert aggregate(spec("power_mean", rho=0.0), Y, W) == pytest.approx(geo)
    with pytest.raises(ValueError):
        aggregate(spec("power_mean", rho=2.0), np.array([1.0, -1.0]))


def test_power_mean_limits():
    assert aggregate(spec("power_mean", rho=-300.0), Y, W) == pytest.approx(1.0, rel=1e-2)
    assert aggregate(spec("power_mean", rho=300.0), Y, W) == pytest.approx(8.0, rel=1e-2)


def test_kolm_pollak_translation():
    for alpha in (-2.0, 0.5, 3.0):
        k = aggregate(spec("kolm_pollak", alpha=alpha), Y, W)
        k_c = aggregate(spec("kolm_pollak", alpha=alpha), Y + 5.0, W)
        assert k_c == pytest.approx(k + 5.0)


def test_kolm_pollak_limits():
    mean = aggregate(spec("mean"), Y, W)
    assert aggregate(spec("kolm_pollak", alpha=1e-6), Y, W) == pytest.approx(mean, rel=1e-4)
    assert aggregate(spec("kolm_pollak", alpha=300.0), Y, W) == pytest.approx(1.0, abs=2e-2)
    assert aggregate(spec("kolm_pollak", alpha=-300.0), Y, W) == pytest.approx(8.0, abs=2e-2)


def reference(name, a, y, w):
    """power_mean (a = rho) or kolm_pollak (a = alpha), computed with 60 digits."""
    with localcontext() as ctx:
        ctx.prec = 60
        a = Decimal(float(a))
        y = [Decimal(float(v)) for v in y]
        w = [Decimal(float(v)) for v in w]
        x = [v.ln() if name == "power_mean" else -v for v in y]
        k = (sum(wi * (a * xi).exp() for wi, xi in zip(w, x)) / sum(w)).ln() / a
        return float(k.exp() if name == "power_mean" else -k)


def parametrised(name, a):
    return spec(name, **{"rho" if name == "power_mean" else "alpha": a})


def test_power_mean_near_zero_is_the_geometric_mean():
    assert aggregate(spec("power_mean", rho=1e-12), np.array([2.0, 8.0])) == pytest.approx(4.0, rel=1e-11)


def test_kolm_pollak_near_zero_is_the_mean():
    assert aggregate(spec("kolm_pollak", alpha=1e-12), np.array([2.0, 8.0])) == pytest.approx(5.0, rel=1e-11)


@pytest.mark.parametrize("name", ["power_mean", "kolm_pollak"])
@pytest.mark.parametrize("a", [s * v for v in (1e-15, 1e-9, 1e-6, 1e-3) for s in (1, -1)])
def test_a_parameter_near_zero_keeps_the_precision(name, a):
    y = np.array([2.0, 8.0, 3.5, 100.0])
    w = np.array([1.0, 2.0, 0.5, 0.25])
    assert aggregate(parametrised(name, a), y, w) == pytest.approx(reference(name, a, y, w), rel=1e-13, abs=0)


@pytest.mark.parametrize("name", ["power_mean", "kolm_pollak"])
@pytest.mark.parametrize("a", [1e-12, -1e-12, 0.5, -0.5])
def test_a_value_of_weight_zero_does_not_count(name, a):
    y, w = np.array([2.0, 8.0, 1e6]), np.array([1.0, 1.0, 0.0])
    expected = reference(name, a, y[:2], w[:2])
    assert aggregate(parametrised(name, a), y, w) == pytest.approx(expected, rel=1e-13, abs=0)


@pytest.mark.parametrize("name", ["power_mean", "kolm_pollak"])
@pytest.mark.parametrize("sign", [1, -1])
def test_no_jump_where_the_form_of_the_computation_changes(name, sign):
    y = np.array([2.0, 8.0, 3.0])
    x = np.log(y) if name == "power_mean" else y
    a = sign / np.abs(x - x.mean()).max()           # here the largest |a (x_i - centre)| is 1
    for b in (a * (1 - 1e-9), a * (1 + 1e-9)):
        value = aggregate(parametrised(name, b), y)
        assert value == pytest.approx(reference(name, b, y, np.ones(3)), rel=1e-13, abs=0)


@pytest.mark.parametrize("s", [spec("sum"), spec("mean"), spec("share_above", theta=0.5), spec("quantile", zeta=0.3),
                               spec("power_mean", rho=0.0), spec("power_mean", rho=2.5), spec("kolm_pollak", alpha=0.7)],
                         ids=lambda s: s.name)
def test_the_order_of_the_values_changes_no_digit(s):
    rng = np.random.default_rng(1)
    y, w = rng.lognormal(size=5000), rng.random(5000)
    orders = [rng.permutation(5000) for _ in range(20)]
    assert {aggregate(s, y[o], w[o]) for o in orders} == {aggregate(s, y, w)}


def test_bad_weights():
    with pytest.raises(ValueError):
        aggregate(spec("mean"), Y, np.array([1.0, 1.0]))
    with pytest.raises(ValueError):
        aggregate(spec("mean"), Y, -W)
