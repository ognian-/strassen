"""Average over the actual active owners of a tuple, then apply the same tax."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod

from ..sixtyone.observations_glue import PARENTS, letters, price, reconstruct, six
from ._write import emit


def run():
    N = 10**6
    r, d, b, a, A, f, F, s = [152833, 9222, 5033, 100760, 126583, 50818, 40451, 90909]
    P = dict(zip("rdbaAfFs", [r, d, b, a, A, f, F, s], strict=True))
    z = 50816
    assert f >= z > F > d and A * F**4 > z**5 and r > b and s > b
    counts = Counter()
    for p in PARENTS:
        tags = price(p)
        assert sum(P[t] for t in tags.values()) <= N
        for O in combinations(p, 3):
            T = letters(O)
            R = [tags[t] for t in T if len(t) == 2]
            X = sorted(tags[t] for t in T if len(t) == 3)
            counts["".join(sorted(R) + X)] += 1
            if len(R) == 3:
                assert R == ["r"] * 3
            if len(R) == 1:
                assert len(X) == 2
                if R == ["b"]:
                    assert "".join(X) in ("AA", "AF", "ff")
            if not R and len(X) == 3:
                assert "".join(X) in ("Aaf", "AAF", "sss")
            if "d" in X:
                assert R == ["r"]
    assert min(a, A, f, s) >= F
    G = r**9 * min(a * A * f, A * A * F, s**3) ** 3
    C = min(
        r ** (3 + j) * b ** (6 - j) * d ** min(9, 2 * j) * z ** max(0, 9 - 2 * j)
        for j in range(7)
    )
    R = []
    K = Q(129, 10)
    for m in (7, 8):
        for h in range(m + 1):
            for u in range(m - h + 1):
                if h + 3 * u < 9 or 2 * h + 3 * (m - h - u) < 9 or (m, h) == (7, 6):
                    continue
                tax = 3 * (m - 6) + h + 3 * u - 9 - max(0, m + h - u - 9)
                for j in range(h + 1):
                    x = 2 * (h - j)
                    y = min(2 * j, 9)
                    if (m, h) == (7, 5):
                        if x > 6:
                            x = x // 2 + 3
                        v = z
                    else:
                        v = F
                    L2 = r ** (18 - x) * b**x * d ** (2 * y) * v ** (18 - 2 * y)
                    assert (L2 * G ** (2 * m - 14)) ** 3 > C ** (6 * m - 36) * K ** (
                        2 * tax
                    )
                    R.append([m, h, u, j, x, y, tax])
    assert (b * d) ** 9 * G**2 > C**3 * K**6 and G > C * K**2
    assert 9 ** (18 * 220) * G**214 * (C * K) ** 6 > N ** (18 * 220)
    # A common privileged leaf for each actual tuple. True labels, including ties.
    profile = []
    for chart in reconstruct()["seven"]:
        D = {}
        for p, O, *_ in chart:
            for t in letters(O):
                D.setdefault(t, []).append(price(p)[t])
        L = prod(prod(P[v] for v in V) ** (12 // len(V)) for V in D.values())
        assert len(D) == 18 and L >= C**12 and all(12 % len(V) == 0 for V in D.values())
        profile.append(
            [sorted(D.items()), L, prod(min(P[v] for v in V) for V in D.values())]
        )
    words = [[letters(O) for p, O, *_ in c] for c in reconstruct()["seven"]] + [
        [letters(o) for o in six()]
    ]
    cells = Counter(t for K0 in product(*words) for t in product(*K0))
    assert (
        len(cells) == 18**3
        and sum(Q(1, cells[t]) for K0 in product(*words) for t in product(*K0)) == 18**3
    )
    return {
        "prices": P,
        "types": counts,
        "lower": [G, C],
        "tests": R,
        "coowners": profile,
        "cells": sorted(Counter(cells.values()).items()),
    }


if __name__ == "__main__":
    emit(run)
