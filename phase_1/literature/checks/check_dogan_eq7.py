# Check of the test problem mb_1_1_17 as printed in Dogan, Prestwich, O'Sullivan 2024, Eq. 7 (p. 4).
# Leader: F(xu, xl) = xu^2 - xl (minimise). Follower: f(xu, xl) = ((xl - 1 - xu/10)^2 - xu/2 - 1/2)^2.
# Domain: 0 <= xu <= 1, 0 <= xl <= 3.
import math

def f(xu, xl):
    return ((xl - 1 - xu / 10) ** 2 - xu / 2 - 0.5) ** 2

def F(xu, xl):
    return xu ** 2 - xl

def roots(xu):
    c = 1 + xu / 10
    r = math.sqrt(xu / 2 + 0.5)
    return c - r, c + r

# 1. Both roots are global follower optima (f = 0) inside [0, 3] for every xu in [0, 1].
worst = 0.0
for i in range(1001):
    xu = i / 1000
    lo, hi = roots(xu)
    assert 0 <= lo <= 3 and 0 <= hi <= 3
    worst = max(worst, f(xu, lo), f(xu, hi))
print("max f at the two roots over the grid:", worst)

# 2. Pessimistic and optimistic leader values on a fine grid.
best_p = min((F(i / 100000, roots(i / 100000)[0]), i / 100000) for i in range(100001))
best_o = min((F(i / 100000, roots(i / 100000)[1]), i / 100000) for i in range(100001))
print("pessimistic: F = %.6f at xu = %.5f, xl = %.6f" % (best_p[0], best_p[1], roots(best_p[1])[0]))
print("optimistic : F = %.6f at xu = %.5f, xl = %.6f" % (best_o[0], best_o[1], roots(best_o[1])[1]))

# 3. The added objective -f is the same at both follower optima, for every xu.
print("-f at the two optima, xu = 0, 0.5, 1:", [(-f(xu, roots(xu)[0]), -f(xu, roots(xu)[1])) for xu in (0, 0.5, 1)])

# 4. Table 2 (p. 4): xu = 0 in all 30 runs; extremes and median of xl.
true_xl = roots(0)[0]
for name, xl in (("min xl", 0.280132), ("median xl", 0.293125), ("max xl", 0.306742)):
    print("%s = %.6f: error in xl %.6f; follower value f = %.3e; F = %.6f; error in F %.6f"
          % (name, xl, xl - true_xl, f(0, xl), F(0, xl), F(0, xl) - (-true_xl)))

# 5. Table 2: the 30 values of xl, their median, mean and count above the true value.
xls = [0.295984, 0.284260, 0.302214, 0.293317, 0.291576, 0.299777, 0.283305, 0.306050, 0.290590, 0.291880,
       0.298138, 0.295053, 0.287621, 0.290137, 0.285583, 0.298160, 0.291455, 0.300341, 0.290959, 0.306742,
       0.290348, 0.288043, 0.280132, 0.300028, 0.287369, 0.290636, 0.298473, 0.288104, 0.291824, 0.295658]
s = sorted(xls)
print("n =", len(xls), "median =", (s[14] + s[15]) / 2, "mean =", sum(xls) / len(xls))
print("runs with xl above the true pessimistic xl (F better than the true pessimistic value):",
      sum(1 for x in xls if x > true_xl))
print("largest |error| in F:", max(abs(x - true_xl) for x in xls))
rt = [11.568, 12.394, 12.167, 8.988, 7.567, 8.752, 9.533, 4.694, 6.444, 11.532, 12.341, 7.966, 7.497, 6.396,
      7.963, 10.752, 6.269, 10.180, 10.129, 10.095, 8.422, 8.974, 14.473, 8.651, 11.703, 8.040, 6.208, 10.138,
      10.549, 5.953]
r = sorted(rt)
print("runtime median =", (r[14] + r[15]) / 2, "min =", r[0], "max =", r[-1])
