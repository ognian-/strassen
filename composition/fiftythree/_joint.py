"""Common prices for the remaining products after eliminating leaf pairs."""

from collections import Counter
from itertools import product

import numpy as np

from .eight import matrix
from .rigidboxes import mixed, rank

SCALARS = (6, 9, 7, 11, 13, 14)
WEIGHTS = (3, 3, 1, 1, 1, 1, 4, 4)


def panels():
    rows = list(map(mixed, np.eye(4, dtype=int)))
    cols = [rows[i].T for i in (0, 2, 1, 3)]
    scalar = [[np.array([[(v >> j) & 1]]) for j in range(4)] for v in SCALARS]
    return [*scalar, rows, cols]


def leaf(p, i):
    # Project out the image of the free row and restrict to the
    # kernel of the free column, using the bordered rank identity.
    a, b, c = p[i], p[i ^ 1], p[i ^ 2]
    return rank(np.block([[a, b], [c, 0 * a]])) - rank(b) - rank(c)


def double(p):
    # Two equal true arcs, after changing basis on the two blocks.
    a, b, c, d = p
    z = 0 * a
    return (
        rank(np.block([[c, d, z, z], [a, z, b, z], [z, z, d, c], [z, b, z, z]]))
        - rank(b)
        - rank(c)
    )


def cost(row):
    return sum(a * b for a, b in zip(row, WEIGHTS, strict=True))


def prices():
    maps = panels()
    short = [
        [rank(sum(v * ((s >> j) & 1) for j, v in enumerate(p))) for p in maps]
        for s in range(1, 16)
    ]
    assert max(map(cost, short)) == 28
    whole = [rank(matrix(p, [], True)) for p in maps]
    assert cost(whole) == 84
    leaves = [[leaf(p, i) for p in maps] for i in range(4)]
    assert {cost(row) + 56 for row in leaves} == {75}
    pairs = [double(p) for p in maps]
    assert cost(pairs) + 56 == 159
    hist = Counter()
    for n in (1, 2):
        for T in product(product(range(2), range(2), range(4)), repeat=n):
            equal = all(t == T[0] and t[2] == 2 * t[0] + t[1] for t in T)
            row = [rank(matrix(p, T)) for p in maps]
            val = cost(row)
            if not equal:
                assert val > 75 * n
            hist[n, equal, val] += 1
    assert 3 * (84 - 75) > sum(
        w * max(z)
        for w, z in zip(WEIGHTS, zip(*(short[(1 << i) - 1] for i in range(4))))
    )
    return {
        "weights": WEIGHTS,
        "short": short,
        "intact": whole,
        "leaf": leaves,
        "paired": pairs,
        "cycles": sorted(hist.items()),
    }
