"""Symmetric cuts of Arthur strings and compatibility after passing to the axes."""

from collections import Counter
from itertools import accumulate, pairwise, product
from math import comb


def strings(m, mask):
    h = m // 2
    assert 0 <= mask < 2**h
    breaks = [0] + [k for k in range(1, m) if (mask >> (min(k, m - k) - 1)) & 1] + [m]
    parts = tuple(y - x for x, y in pairwise(breaks))
    assert parts == parts[::-1] and sum(parts) == m
    assert sum(a // 2 for a in Counter(parts).values()) == mask.bit_count()
    return parts


def operators(m, mask):
    E = [0] * (m - 1)
    F = E.copy()
    H = []
    for b in strings(m, mask):
        start = len(H)
        for i in range(b - 1):
            E[start + i] = 1
            F[start + i] = (i + 1) * (b - 1 - i)
        H.extend(range(b - 1, -b, -2))
    assert E == E[::-1] and F == F[::-1]
    assert H == [-w for w in reversed(H)]
    ef = [0] + [x * y for x, y in zip(E, F)] + [0]
    assert H == [y - x for x, y in pairwise(ef)]
    assert all(not e or x - y == 2 for e, x, y in zip(E, H, H[1:]))
    return E, F, H


def dominant(L, R):
    return all(
        x >= y
        for x, y in zip(accumulate(L + (0,) * len(R)), accumulate(R + (0,) * len(L)))
    )


def smaller(m):
    h = m // 2
    hist = Counter()
    kinds = {}
    for i in range(2**h):
        operators(m, i)
    for i, j in product(range(2**h), repeat=2):
        s, t = strings(m, i), strings(m, j)
        shape = tuple(sorted(s + t, reverse=True))
        n = i.bit_count() + j.bit_count()
        hist[n] += 1
        kinds.setdefault(shape, set()).add(n)
    assert hist == {r: comb(2 * h, r) for r in range(2 * h + 1)}
    by_one = {p for p, v in kinds.items() if 1 in v}
    assert len(by_one) == h
    assert all(kinds[q] in ({0}, {1}) for w in by_one for q in kinds if dominant(q, w))
    return {
        "axes": sorted(by_one),
        "dimensions": [hist[i] for i in range(len(hist))],
        "orbits": len(kinds),
    }


def glue(linear_rows, d, p):
    # A finite analogue over F_p. Form every vector in L, then compute which
    # constants annihilate Q under every coordinate independently.
    L = {
        tuple(sum(c * x for c, x in zip(a, col)) % p for col in zip(*linear_rows))
        for a in product(range(p), repeat=len(linear_rows))
    }
    assert len(L) == p ** len(linear_rows) and all(
        any(x[i] for x in L) for i in range(d)
    )
    axes = [tuple(int(i == k) for i in range(d)) for k in range(d)]
    pure = [i for i, U in enumerate(axes) if U in L]
    annih = [
        x for x in L if all(tuple(t * x[i] for t in U) in L for i, U in enumerate(axes))
    ]
    assert len(annih) == p ** len(pure)
    return {
        "axes_in_L": pure,
        "hidden": d - len(linear_rows),
        "socle": d - len(linear_rows) + len(pure),
    }


def run():
    return {
        "cuts": {m: smaller(m) for m in range(1, 11)},
        "controls": {
            "independent": glue(
                [[int(i == j) for i in range(4)] for j in range(4)], 4, 3
            ),
            "node": glue([(1, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)], 4, 3),
            "one_sum": glue([(1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1)], 4, 3),
        },
    }
