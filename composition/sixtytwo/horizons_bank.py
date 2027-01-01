"""Cube-cap bank recovery and the jitter boundary of the displaced contact."""

from itertools import combinations, product
from math import exp, pi, sin

from ..sixtyone.horizons_bank import heat, trank
from ._write import emit


def bank(k, t, h):
    q = t // 2
    a = k // 2
    r = t + 1
    n = k + r
    Y = []
    lead = 9 if h == 1 else 0
    for i in range(0, lead, 3):
        Y.extend(
            [(i, i + 1), (i, i + 2), (i, i + 1, i + 2), (i + 1, i + 2), (i + 2, t - 1)]
        )
    tail = [(i, t - 1) for i in range(lead, t - 1)]
    for j in range(2, t - lead + 1):
        for v in combinations(range(lead, t), j):
            if len(Y) + len(tail) < k and v not in tail:
                tail.append(v)
    Y += sorted(tail)
    assert len(set(Y)) == k and Y[-1] == (t - 2, t - 1)
    P = [tuple(int(i in u) for i in range(t)) + ((1 - len(u)) % 3,) for u in Y]
    I = [tuple(int(i == j) for i in range(k)) for j in range(k)]
    C = list(zip(*P, strict=True))
    old = [(0,) * k] * n
    writes = 0
    for j in range(k):
        old[j] = I[j]
        writes += 1
        for i in [Y[j][0]] if j < k - 1 else [t - 2, t - 1, t]:
            old[k + i] = C[i][: j + 1] + (0,) * (k - j - 1)
            writes += 1
        for x in range(j + 1):
            assert any(c[x] for c in old[k:])
    assert old[k:] == C and writes == 2 * k + 2
    H = P + [tuple(int(i == j) for i in range(r)) for j in range(r)]
    damaged = 0
    for j in combinations(H, 3):
        assert trank(j) == 3
        damaged += 1
    side = [j % 2 for j in range(k)] + [0] * q + [1] * (q + 1)
    if lead:
        for i in (0, 5, 10):
            side[i : i + 4] = [0, 0, 1, 1]
    margins = []
    for E in combinations(range(n), 2):
        bad = [j for j in E if j < k]
        piv = next(
            D
            for D in combinations([x for x in range(t) if x + k not in E], len(bad))
            if not bad or trank([tuple(P[j][v] for j in bad) for v in D]) == len(bad)
        )
        R = [x for x in range(k) if x not in E] + [k + x for x in piv]
        for s in (0, 1):
            keep = R.copy()
            if lead:
                i = next(
                    i
                    for i in (0, 5, 10)
                    if not any(j in piv for j in range(i // 5 * 3, i // 5 * 3 + 3))
                )
                J = [x for x in range(i, i + 4) if x % 2 != s]
                assert all(x in keep and all(P[x][v] == 0 for v in piv) for x in J)
                keep.remove(next(x for x in J if side[x] == 0))
            slots = [a + h + j - sum(side[x] == j for x in (*keep, *E)) for j in (0, 1)]
            assert min(slots) >= 0 and sum(slots) >= h + 1
            margins.append(slots)
    return {
        "a": a,
        "q": q,
        "h": h,
        "total": n,
        "writes": writes + 2 * h + q - h,
        "patterns": damaged,
        "streams": len(margins),
        "choices": sorted(set(map(tuple, margins))),
        "pairs": Y,
    }


def jitter(d, l):
    from scipy.integrate import quad
    from scipy.optimize import brentq

    C = 8 * sin(pi * l / 5) ** 2
    v = 1 / (2 * d)

    def g(t):
        # Remove the leading exponential before taking a ratio.
        return quad(lambda w: exp(-C * t * (w ** (2 * d) - 1)), 1, 20, epsabs=1e-14)[0]

    def margin(x):
        return exp(C * (1 - 2 * x)) * g(4 + x) / g(5 - x) - ((5 + x) / (1 - x)) ** v

    y = brentq(margin, 0, 0.5)
    assert margin(y - 1e-6) > 0 > margin(y + 1e-6)
    return [d, l, y, heat(d, l)["collision"]]


def run():
    return {
        "samples": [bank(*x) for x in [(4, 4, 2), (10, 4, 2), (12, 6, 3), (18, 12, 1)]],
        "contact": [jitter(d, l) for d, l in product((2, 3), (1, 2))],
    }


if __name__ == "__main__":
    emit(run)
