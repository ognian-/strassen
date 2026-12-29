"""The detection date and both precision maps after a known pair loss."""

from collections import Counter
from itertools import combinations, pairwise
from math import prod

from ..fortyseven.common import get
from ._erasure import mult, normal, plus, span

REQUIRES = ("twoholes",)


def analysis(p, h, a):
    N = p**h
    D, A = normal(p, h, a, h)
    R = []
    for t in range(1, h + 1):
        m = [min(d, p**t) for d in D]
        C = [span(x, p**t, m) for x in A]
        R.append((m, C))
    volumes = [1] + [prod(m) for m, C in R]
    patterns = Counter()
    detection = []
    survivors = 0
    levels = {}
    for i, j in combinations(range(N), 2):
        residue = [1]
        images = []
        fixed = []
        orders = []
        nested = p == 2 and j == 1 and a < h
        q = N * N // (2 if nested else 1)
        f = [q]
        b = [q - 2 * N // (2 if nested else 1) + 1]
        for t, (m, C) in enumerate(R, 1):
            M = p**t
            K, U = C[i], C[j]
            d = len(K) * len(U) // len(K & U)
            W = M * M // d
            images.append(d)
            orders.append(W)
            residue.append(prod(m) // d)
            f.append(W * p ** (2 * (h - t)))
            b.append(f[-1] - p ** (h - t) * (M // len(K) + M // len(U)) + 1)
            x = mult(A[0], N // p, m)
            alive = x not in K and x not in U and not any(plus(x, y, m) in U for y in K)
            fixed.append(int(alive))
        assert not any(fixed[:-1])
        survivors += fixed[-1]
        assert all(g >= l for v in (f, b) for g, l in pairwise(v))
        detected = [[v[t] - v[t + 1] for t in range(h)] + [v[-1]] for v in (f, b)]
        # Arrows on Q/p^tQ -> Q/p^(t+1)Q and back. On the torsion
        # summand the dual cardinalities are exchanged.
        if tuple(residue) not in levels:
            levels[tuple(residue)] = [
                [residue[t + 1] // residue[1], residue[t]] for t in range(h)
            ]
        increments = [s // t for t, s in pairwise(residue)]
        assert sorted(increments, reverse=True) == increments
        patterns[tuple(orders), tuple(fixed), tuple(residue)] += 1
        detection.append([[i, j], *detected])
    return {
        "case": [p, h, a],
        "complete": volumes,
        "survives": survivors,
        "changes": sorted(patterns.items()),
        "arrows": sorted(levels.items()),
        "dates": detection,
    }


def run(times, inputs):
    z = get("twoholes", inputs)["groups"]
    out = []
    for r in z:
        p, h, a = r["chart"]
        if p**h <= 32:
            v = analysis(p, h, a)
            assert v["survives"] == r["survives"]
            out.append(v)
    return out
