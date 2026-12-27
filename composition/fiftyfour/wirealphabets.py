"""Finite boundary for carries on products of independent alphabets."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import prod

import numpy as np

from .wirefive import bank
from .wireminimal import rank

WITNESSES = (
    (("01", "01", "01", "01", "03", "03", "03"), 3),
    (("01", "01", "01", "024", "024", "024"), 4),
    (("01", "01", "02", "03", "0134", "0134"), 4),
    (("01", "013", "015", "0134", "0134"), 2),
    (("012", "012", "013", "013", "0123"), 4),
    (("01", "01", "012345", "012345", "012345"), 0),
)
NO = ((2, 2, 5, 7, 7), (2, 3, 3, 3, 7), (3, 3, 3, 3, 3), (2, 2, 2, 2, 3, 7))


def contains(s, t):
    return len(s) >= len(t) and all(x >= y for x, y in zip(s[::-1], t[::-1]))


def translate(a):
    return min(tuple(sorted((v - j) % 7 for v in a)) for j in a)


def forms(shape):
    groups = []
    for n, k in Counter(shape).items():
        reps = [g for g in combinations(range(7), n) if translate(g) == g]
        groups.append(list(combinations_with_replacement(reps, k)))
    seen = set()
    for data in product(*groups):
        a = tuple(t for g in data for t in g)
        if a in seen:
            continue
        for c in range(1, 7):
            res = [translate([c * x for x in t]) for t in a]
            seen.add(tuple(sorted(res, key=lambda y: (len(y), y))))
        yield a
    assert len(seen) == prod(map(len, groups))


def calc(X, A, a, b):
    v = sum(np.array(t)[row] for row, t in zip(X.T, a)) - b
    mask = v % 7 == 0
    M = A[:, mask]
    f = v[mask] // 7
    r = rank(M)
    return len(f), r, rank(np.vstack([M, f])) if r < len(f) else r


def run(times, inputs):
    pos = []
    for letters, b in WITNESSES:
        shape = tuple(map(len, letters))
        n, r, s = calc(*bank(shape), [list(map(int, t)) for t in letters], b)
        assert s == r + 1
        pos.append(
            {
                "shape": shape,
                "letters": letters,
                "b": b,
                "size": n,
                "initial": r,
                "augmented": s,
            }
        )
    neg = []
    for shape in NO:
        X, A = bank(shape)
        data = Counter()
        for a in forms(shape):
            for b in range(7):
                n, r, s = calc(X, A, a, b)
                assert r == s
                data[n, r] += 1
        neg.append(
            {
                "shape": shape,
                "checked": sum(data.values()),
                "ranks": sorted(data.items()),
            }
        )
    census = []
    for k in (5, 6):
        counts = Counter()
        for shape in combinations_with_replacement(range(2, 8), k):
            yes = any(contains(shape, w["shape"]) for w in pos)
            no = any(contains(v, shape) for v in NO)
            assert yes != no
            counts["yes" if yes else "no"] += 1
        census.append((k, counts))
    return {"positive": pos, "negative": neg, "census": census}
