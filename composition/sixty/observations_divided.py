"""Private precision budgets. A prefix test and sharp one-mark min-max bounds."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import prod

from ..fiftynine.ringshift import solve, strip


@cache
def val(x):
    assert x
    v = 0
    while x % 5 == 0:
        v += 1
        x //= 5
    return v


def subsets(Z):
    for k in range(len(Z) + 1):
        yield from combinations(Z, k)


def scale(x, A):
    return sum(val(x - y) for y in A if y != x)


def order(P):
    S = []
    while len(S) < len(P):
        _, x = min((scale(x, S) - p, x) for x, p in P.items() if x not in S)
        S.append(x)
    return S


def interpolate(Y, P, full=False):
    S = order(P)

    def step(A):
        denominator = {x: prod(x - y for y in A if x != y) for x in A}
        m = max(val(d) - P[x] for x, d in denominator.items())
        c = sum(Fraction(Y[x], d) for x, d in denominator.items())
        good = not c or val(c.numerator) - val(c.denominator) >= -max(m, 0)
        return bool(good), c, m

    answers = []
    mod = 5 ** max(P.values())
    coeff = []
    for j, x in enumerate(S, 1):
        g, c, m = step(S[:j])
        assert m == scale(x, S[:j]) - P[x]
        answers.append(g)
        coeff.append(
            (c.numerator * pow(c.denominator, -1, mod)) % mod
            if c.denominator % 5
            else 0
        )
    if full:
        assert all(answers) == all(step(A)[0] for A in subsets(S) if A)
    if all(answers):
        for x, y in Y.items():
            f = 0
            for z, c in zip(S[::-1], coeff[::-1], strict=True):
                f = c + (x - z) * f
            assert (f - y) % 5 ** P[x] == 0
    return S, answers, coeff if all(answers) else None


def extrema(t, P):
    S = order(P)

    def cost(A):
        height = scale(t, A)
        left = height + max([0] + [P[z] - scale(z, A) for z in S if z not in A])
        right = height - max([0] + [scale(z, A) + val(z - t) - P[z] for z in A])
        return left, right

    c = [cost(S[:j]) for j in range(len(S) + 1)]
    U = min(x for x, y in c)
    C = [cost(A) for A in subsets(S)]
    assert U == max(y for x, y in c) == min(x for x, y in C) == max(y for x, y in C)
    witness = (
        0 if U == 0 else next(j for j in range(1, len(S) + 1) if scale(t, S[:j]) >= U)
    )
    assert c[witness][1] == U
    return [S, U, next(j for j, b in enumerate(c) if b[0] == U), witness]


def run():
    charts = set()
    for c in product(range(5), repeat=4):
        V = strip(c)
        charts.add((V[2][0], tuple(sorted(x for x, y in V if not y and x % 5 == 1))))
    prices = []
    for t, X in sorted(charts):
        row = []
        for p in (4, 5, 6):
            perm, q, u, l = extrema(t, dict.fromkeys(X, p))
            for d in (q - 1, q):
                B = ((t, 5**d), *((x, 0) for x in X))
                assert (solve(B, p) >= 0) == (d == q)
            row.append([q, u, l])
        prices.append([t, perm, row])
    mixed = []
    for t, Z, P in [
        (101, [1, -24, 96, 106, 126, 226, 726], [6, 5, 4, 3, 6, 3, 4]),
        (0, [2, 127, 25, 50, 125, 625, 3125], [7, 1, 8, 2, 8, 10, 8]),
    ]:
        K = dict(zip(Z, P, strict=True))
        T = extrema(t, K)
        mixed.append([t, Z, P, T])
    # Joint targets. Compare all subset inequalities and all prefix inequalities.
    Z = [0, 5, 25, 30, 125, 1]
    joint = []
    for p in [[1, 3, 2, 2, 3, 1], [4, 2, 1, 1, 2, 3]]:
        P = dict(zip(Z, p, strict=True))
        valid = []
        for j in range(64):
            Y = {x: 5 ** (P[x] - 1) * (j >> i & 1) for i, x in enumerate(Z)}
            S, G, C = interpolate(Y, P, True)
            if C:
                valid.append(j)
        joint.append([Z, p, S, valid])
    arms = []
    L = [1, 2, 3, 4, 11]
    for i in [1, 2]:
        V = strip((i, 0, 2, 0))
        Y = dict(V[j] for j in L)
        W = []
        for h in range(32):
            P = {x: 4 + (h >> a & 1) for a, x in enumerate(Y)}
            S, G, C = interpolate(Y, P, True)
            W.append([h, S, G, C])
        arms.append(W)
    return {"mixed": mixed, "arms": arms, "joint": joint, "prices": prices}
