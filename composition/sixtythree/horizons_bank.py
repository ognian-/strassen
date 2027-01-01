"""Reserving the last two writes with one step between hints."""

from itertools import combinations, product
from math import exp, pi, sin, sqrt

from ..sixtyone.horizons_bank import heat, trank
from ._write import emit


def supports(k, t):
    chain = [(j, j + 1) for j in range(t - 1)]
    rest = [
        e for l in range(2, t + 1) for e in combinations(range(t), l) if e not in chain
    ]
    Y = rest[: k - t + 1] + chain
    assert len(set(Y)) == k
    return Y


def assign(k, t):
    # Three alternating chain edges per stream on side 0 where possible.
    heads = [k - t + 1 + j for j in range(min(t - 1, 6, k // 2))]
    heads += [i for i in range(k) if i not in heads][: k // 2 - len(heads)]
    return [int(j not in heads) for j in range(k)] + [j % 2 for j in range(t)] + [1]


def pick(E, s, P, side):
    k, t = len(P), len(P[0]) - 1
    bad = [i for i in E if i < k]
    ok = [i for i in range(k) if i not in E]
    for u in [None] + [i for i in ok if i % 2 != s]:
        miss = bad + ([] if u is None else [u])
        if not miss:
            continue
        vs = [tuple(int(i == j) for j in miss) for i in miss if i % 2 == s]
        if len(vs) >= len(miss):
            continue
        for piv in combinations(
            [i for i in range(t + 1) if i + k not in E], len(miss) - 1
        ):
            keep = [i for i in ok if i != u] + [i + k for i in piv]
            c0 = k // 2 + 1 - sum(side[j] == 0 for j in (*keep, *E))
            if not 0 <= c0 <= 2:
                continue
            checks = [tuple(P[j][v] for j in miss) for v in piv]
            if checks and (
                trank(checks) != len(checks) or trank(checks + vs) != len(checks)
            ):
                continue
            return keep, c0


def test(k, t):
    Y = supports(k, t)
    n = k + t + 1
    P = [tuple(int(i in u) for i in range(t)) + ((1 - len(u)) % 3,) for u in Y]
    H = P + [tuple(int(i == j) for j in range(t + 1)) for i in range(t + 1)]
    cols = list(zip(*P, strict=True))
    old = [(0,) * k] * (t + 1)
    for j in range(k):
        for i in [Y[j][0]] if j < k - 1 else [t - 2, t - 1, t]:
            old[i] = cols[i][: j + 1] + (0,) * (k - 1 - j)
        assert all(any(c[x] for c in old) for x in range(j + 1))
    assert old == cols
    assert all(trank(x) == 3 for x in combinations(H, 3))
    side = assign(k, t)
    assert side.count(0) == n // 2
    data = []
    for E, s in product(combinations(range(n), 2), range(2)):
        v = pick(E, s, P, side)
        if v is None:
            return [k, t, E, s]
        keep, c0 = v
        rest = [i for i in range(n) if i not in E and i not in keep]
        assert rest and len(rest) == t
        assert sum(side[j] == 0 for j in rest) - c0 == t // 2 - 1
        data.append(
            [
                E,
                s,
                [j for j in range(k) if j not in keep],
                [i - k for i in keep if i >= k],
                c0,
            ]
        )
    return {"k": k, "t": t, "rows": data, "sides": side, "pairs": Y}


def contact(d, l):
    from scipy.optimize import brentq
    from scipy.special import gamma, gammaincc

    C = 8 * sin(pi * l / 5) ** 2
    p = 1 / (2 * d)
    K = 16 * sqrt(pi) / (2 * pi * l * sqrt(13) / 5)

    def f(i, t):
        return p * gamma(p) * (C * t) ** (-p) * gammaincc(p, C * t * i)

    def g(i, t):
        return -(p / t) * (f(i, t) + i * exp(-C * t))

    def J(t):
        return K / sqrt(t)

    def known(x):
        return f(1, 1 - x) - f(0, 4 + x)

    def free(x):
        return f(1, 4 + x) * f(0, 5 + x) - f(1, 5 - x) * f(0, 1 - x)

    x = brentq(known, 0, 1 - 1e-10)
    y = brentq(free, 0, 0.5)
    u = -(J(1 - x) - J(4 + x)) / (-g(1, 1 - x) - g(0, 4 + x))
    D = [(1, 4 + y, 1), (1, 5 - y, -1), (0, 1 - y, -1), (0, 5 + y, 1)]
    v = -sum(a * J(t) / f(i, t) for i, t, a in D) / sum(
        g(i, t) / f(i, t) for i, t, a in D
    )
    assert u < 0 and v < 0
    return [d, l, K, [x, u], [y, v], heat(d, l)["collision"]]


def run():
    return {
        "cases": [
            test(k, t) for t in (4, 6, 8, 10) for k in range(t, 15 if t > 4 else 11, 2)
        ],
        "contact": [contact(d, l) for d, l in product((2, 3), (1, 2))],
    }


if __name__ == "__main__":
    emit(run)
