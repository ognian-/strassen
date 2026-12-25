"""Locate three successive, disjoint optimum sets with the same prices."""

from collections import Counter
from fractions import Fraction as F
from itertools import product

from ..fiftythree.marksprice import menus
from ._markcells import cells
from ._marks import classes, diff, eliminate, envelope, price, tariff


def limit(B):
    tier = [envelope(tariff(r, 0) for r in B if r[3] == m) for m in range(3)]

    def refund(v):
        return v[:3] + (v[3] - 1,) + v[4:]

    best = None
    for a, b, c in product(*tier):
        H = [
            (*diff(l, row), 0)
            for row, s in (
                (a, tier[1]),
                (b, tier[2]),
                (refund(b), tier[0]),
                (refund(c), tier[1]),
            )
            for l in s
        ]
        H.extend([(0, -1, 0, -1, 0, 0, 1), (0, 0, -1, -1, 0, 0, 1)])
        A, _ = eliminate(H, True, 5)
        if A is not None:
            assert all(v[-1] > 0 for v in A)
            cut = max([F(0)] + [F(-v[0], v[-1]) for v in A])
            if best is None or cut < best:
                best = cut
    return best


def winners(B, x):
    out = []
    for m in range(3):
        F = [price(tariff(r, m), x) for r in B]
        out.append([min(F), [j for j, f in enumerate(F) if f == min(F)]])
    return out


def run(times, inputs):
    hist = Counter()
    first = {}
    singles = Counter()
    P, R = list(menus())[-1]
    G = classes(P, R)
    for B, (*count, T) in G.items():
        t = limit(B)
        if t is None:
            continue
        masks, *_ = cells(B)
        assert any(not (a & b or b & c or a & c) for a, b, c, k in masks)
        unique = any(
            not (a & b or b & c or a & c) and all(v.bit_count() == 1 for v in (a, b, c))
            for a, b, c, k in masks
        )
        for i, k in enumerate(count):
            if k:
                hist[i, str(t)] += k
                singles[i, int(unique)] += k
                if i not in first or t < first[i][0]:
                    first[i] = (t, B)
    result = []
    for i, (t, B) in sorted(first.items()):
        T = G[B][-1]
        result.append([i, str(t), T, [(j, k) for j, k in enumerate(B) if k[3]]])
    assert sum(hist.values()) == 2218
    return {
        "by_edit": sorted(hist.items()),
        "unique": sorted(singles.items()),
        "first": result,
    }
