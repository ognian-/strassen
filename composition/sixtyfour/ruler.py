"""LXIV. Labelled transpositions, varying gain, a collinear triangle and adaptive witnesses."""

from fractions import Fraction as Q
from itertools import combinations
from math import prod

from ..sixtythree.ruler import I, pair, ray, reading
from ..sixtytwo.displacedphase import PRICE, T, assess, condition, language, old
from ._write import emit

EDGES = tuple(combinations(I, 2))
OLD = (28, -7, 14, -14), (13, -52, 26, -26)
R = (-6, -5, -2, -4)


def table(r):
    return [reading(r, pair(*e)) for e in EDGES]


def perm(r):
    return (r[2], r[3], r[0], r[1])


def scale(v):
    return next(v0 for v0 in v if v0)


def cone(t, g):
    # Unit difference alpha-beta. Return both entries of (3).
    m = 2 * (t * t - t + 1) / 9
    k = -(t - 2) * (t + 1) / (t * t - t + 1)
    c = t * (t - 1) * k
    u = k * (2 * t - 1) / 3 - g - c / (2 * t - 1)
    P = (1 + t) * (t - 2) * (2 * t - 1) / 27
    s = k * m / 2 + u * P / m
    E = u * u + 2 * s * k - m * k * k / 2
    a, b = -(1 + t) / 3, (2 - t) / 3
    x = s + u * a + k * (a * a - m)
    y = s + u * b + k * (b * b - m)
    J = (1 - t) * E - 2 * (y * y - x * x)
    K = 16 * x * x - 2 * (t + 1) * J - (t + 1) ** 2 * E
    return J, K


def identities():
    # A conservative interpolation check after clearing denominators.
    for i in range(3, 104):
        t = Q(i)
        r = (t - 2) / (2 * t - 1)
        for g in (-1, 0, 1):
            j, k = cone(t, g)
            u, v = cone(r, g)
            d, e = t * t - t + 1, 2 * t - 1
            q = t * (t - 2) * (t - 1) * (t + 1)
            assert e * d * (k - v + 2 * t * (t - 2) / e * (j - u)) == -8 * q * g
            if g == 0:
                assert e**3 * d * (j - u) == -2 * q * q


def collinear():
    P = [Q(1, prod(x - y for y in R if x != y)) for x in R]
    V = [(d, r * d, r * r * d) for r, d in zip(R, P, strict=True)]
    D, F = ([V[i][j] - V[0][j] for j in (0, 2)] for i in (1, 3))
    t = (P[2] - P[0]) / D[0]
    assert (V[2][2] - V[0][2]) == t * D[1]
    X = table(R)
    g = -D[0] * X[0][1] / X[0][0]
    delta = -D[0] * (X[1][1] / X[1][0] - X[3][1] / X[3][0])
    J, K = cone(t, g / delta)
    assert 2 * J * delta**2 == D[0] * F[1] + D[1] * F[0]
    assert K * delta**2 == F[0] * F[1]
    other = cone((t - 2) / (2 * t - 1), g / delta)
    assert (J, K) != other
    return [R, *map(str, (t, g, delta, J, K, *other))]


def witnesses():
    out = []
    for i, j in [OLD, (OLD[0], perm(OLD[0])), tuple(perm(x) for x in OLD)]:
        X, Y = table(i), table(j)
        common = [a for a in range(6) if X[a] == Y[a]]
        variable = [a for a in range(6) if ray(X[a]) == ray(Y[a])]
        assert len(variable) == 4
        out.append([i, j, common, variable])
    for z in range(1, 6):
        assert any({0, 1, z} <= set(rows) for _, _, _, rows in out)
    assert sum(1 for m, n in EDGES if m == 0) == 3
    return out


def budget():
    ans = []
    for d, z in zip(old(61, "displacedphase"), old(62, "displacedphase"), strict=True):
        assert d["chart"]["sign"] == z["sign"]
        low, high, *_ = map(Q, z["intervals"])
        a, b, c, e = 0, 1, 1, 0
        while True:
            v = Q(a + c, b + e)
            if v < low:
                a, b = v.numerator, v.denominator
            elif v > high:
                c, e = v.numerator, v.denominator
            else:
                break
        assert b * c - a * e == 1 and Q(a, b) < low < high < Q(c, e)
        table = d["designs"]["localone"]
        L = language(d["chart"])
        U = {
            j: Q(q[0]).limit_denominator(25000 // 3 if abs(Q(q[0])) > 1 else 25000)
            for j, q in table.items()
        }
        W = {j: Q(q[1]) for j, q in table.items()}
        U["b"] = -v
        rows = []
        for w in (Q(2112082, 2112067), Q(140806, 140805)):
            W["b"] = w
            peak = max(
                condition(x, y)
                for j in W
                for x, y in combinations((Q(0), Q(1), U[j], W[j]), 2)
            )
            assert int(peak) == (140804 if w.numerator > 500000 else 140805)
            height = max(
                max(abs(t.numerator), t.denominator) for t in (*U.values(), *W.values())
            )
            assert height == max(v.numerator, w.numerator)
            quote = assess(L, U, W)[1][0]
            bill = d["reports"]["localone"][1][0][1]
            assert (quote[0] + 10**6) * PRICE < bill * T
            rows.append([str(w), height, str(peak), bill, quote])
        ans.append([z["sign"], [a, b, c, e], {j: str(x) for j, x in U.items()}, rows])
    return ans


def run():
    identities()
    return {
        "budget": budget(),
        "lower": witnesses(),
        "collinear": collinear(),
        "identity_grid": [3, 103, -1, 1],
    }


if __name__ == "__main__":
    emit(run)
