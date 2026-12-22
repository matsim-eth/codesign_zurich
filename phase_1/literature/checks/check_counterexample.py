"""Numerical check of the counterexample (My checks, item 2) and of the strict-set fix (item 3).

X_M = X_O = [0, 1], eps = 1, Pi(x, y) = -2y (y <= 1/2), -1 - x (y - 1/2) (y >= 1/2), F(x, y) = x + y.
"""
import numpy as np

ys = np.linspace(0.0, 1.0, 200001)
eps = 1.0


def Pi(x, y):
    return np.where(y <= 0.5, -2.0 * y, -1.0 - x * (y - 0.5))


def worst_value(x, strict):
    p = Pi(x, ys)
    v = p.max()
    if strict:
        mask = p > v - eps
    else:
        mask = p >= v - eps - 1e-12
    return (x + ys[mask]).max(), ys[mask].min(), ys[mask].max(), v


for x in [0.0, 1e-6, 1e-3, 0.1, 0.5, 1.0]:
    wn, lo, hi, v = worst_value(x, strict=False)
    ws, slo, shi, _ = worst_value(x, strict=True)
    print(f"x={x:<8g} max Pi={v:.3f}  BR (>=): [{lo:.4f},{hi:.4f}] worst F={wn:.6f} | "
          f"strict set: [{slo:.4f},{shi:.4f}] sup F={ws:.6f}")

# continuity of Pi across y = 1/2 for several x
for x in [0.0, 0.3, 1.0]:
    a = Pi(x, np.array([0.5 - 1e-9]))[0]
    b = Pi(x, np.array([0.5 + 1e-9]))[0]
    print(f"x={x}: Pi left of 1/2 = {a:.9f}, right of 1/2 = {b:.9f}")
