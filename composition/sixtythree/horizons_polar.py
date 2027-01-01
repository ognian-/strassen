"""Linear equations for shifted Walsh losses against direct saturation."""

from collections import defaultdict
from functools import reduce
from itertools import combinations, permutations, product
from operator import xor

import numpy as np

from ..sixtyone import horizons_hodge as H
from ._write import emit

A = tuple(
    (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
    for a, b, c in product(range(8), repeat=3)
)
C = np.array([[1 - 2 * H.parity(i & j) for j in range(64)] for i in range(64)])
H0 = (0, 2, 3)
H1 = (4, 6, 7)


def profile(rows):
    I = set(range(1, 8))
    for g in rows:
        if g:
            I.intersection_update(i ^ j for i, j in combinations(g, 2))

    def fit(x):
        return sum(
            int(v in g and (len(g) == 2 or v ^ l != reduce(xor, g)))
            for g, v in zip(rows, x[1:], strict=True)
            if g
        )

    test = [x for x in A if all(g or not v for g, v in zip(rows, x[1:], strict=True))]
    mask = np.ones(len(test), dtype=bool)
    for l in sorted(I):
        # The origin-adjusted equations must be linear on the subspace.
        W = [fit(x) % 2 for x in test]
        ker = {}
        for x, w in zip(test, W, strict=True):
            i = x[1] + 8 * x[2] + 64 * x[4]
            val = w ^ W[0]
            while i and i.bit_length() in ker:
                a, b = ker[i.bit_length()]
                i ^= a
                val ^= b
            if i:
                ker[i.bit_length()] = (i, val)
            else:
                assert not val
        mask &= np.array(W) == 0
    return sorted(I), int(mask.sum())


def verify(rows):
    ids = [0]
    for r, g in enumerate(rows, 1):
        ids.extend(8 * r + j for j in range(8) if (j not in g if g else j == 0))
    I, n = profile(rows)
    d = H.saturation(C[ids])
    assert d == 1 + int(not n)
    return [rows, I, n, d]


def run():
    T = []
    for g in combinations(range(8), 3):
        T.append(verify([g] + [()] * 6))
    for h in (H0, H1, (1, 2, 3), (5, 6, 7)):
        T.append(verify([H0, h] + [()] * 5))
    # Fully unpinned shifts, keeping, restricting or losing the common plane.
    colour = [1, 1, 3, 2, 1, 1, 2]
    base = [tuple(i for i in range(4) if i != b) for b in colour]
    for palette in ((0, 1, 2, 3), (0, 2, 4, 6), (0, 2, 4, 1), (1, 3)):
        for mask in (0, 1, 3, 7, 9, 13, 35, 127):
            rows = [
                tuple(j ^ (4 * ((mask >> i) & 1)) for j in g)
                for i, g in enumerate(base)
            ]
            rows[0] = (
                tuple(i for i in palette if i != 0) if len(palette) == 4 else palette
            )
            T.append(verify(rows))
    table = H.frames()["tables"]
    blocks = defaultdict(set)
    receipts = defaultdict(set)
    prices = [verify([H0, g] + [()] * 5)[-1] for g in (H0, H1)]
    for a, b, c in permutations(range(1, 8), 3):
        if a ^ b == c:
            continue
        L = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        signs = tuple(H.octonion(L[i], L[j])[0] for i, j in product(range(8), repeat=2))
        words = tuple(tuple((k >> x & 1, k >> (x + 8) & 1) for k in table) for x in L)
        p = tuple(prices[1 - row[0][1]] for row in words[1:])
        assert p.index(1) + 1 == L.index(7)
        blocks[signs].add(p)
        receipts[signs, p].add(words)
    return {
        "entries": T,
        "signed": [len(blocks), sorted(set(map(len, blocks.values())))],
        "together": [len(receipts), sorted(set(map(len, receipts.values())))],
    }


if __name__ == "__main__":
    emit(run)
