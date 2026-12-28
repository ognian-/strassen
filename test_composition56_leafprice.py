"""LVI. Rebuild the K ranks directly on the unpadded examples."""

from collections import Counter
from itertools import product
from unittest import TestCase

import numpy as np
from scipy.linalg import block_diag

from composition.fiftyfour.common import past
from composition.fiftysix.leafprice import blocks, compress, piece, raw, spaces
from composition.fiftythree.tradeoff import rank


def direct(rows):
    model = raw()
    total = 0
    for p, q, e in ((0, 3, 1), (2, 1, 1), (0, 1, -1)):
        T, U, V = zip(*(piece(model, p, q, i, g) for i, g in rows))
        D = block_diag(*T)
        gain = rank(D) - rank((D + np.vstack(U) @ np.hstack(V)) % 2)
        A, B, Z = zip(*(compress(t, u, v) for t, u, v in zip(T, U, V, strict=True)))

        def expand(items):
            return np.array(
                [[(b >> k) & 1 for k in range(24)] for L in items for b in L]
            ).reshape(-1, 24)

        R = np.eye(24, dtype=int) ^ np.bitwise_xor.reduce(
            expand(Z).reshape(-1, 24, 24), axis=0
        )
        E, F = expand(A), expand(B)
        full = np.block([[R, F.T], [E, np.zeros((len(E), len(F)), dtype=int)]])
        assert gain == 24 - rank(full.astype(int))
        total += e * gain
    return total


class Leaf(TestCase):
    def test_subspaces(self):
        for d in (1, 2, 4):

            def span(S):
                T = {0}
                for v in S:
                    T |= {x ^ v for x in T}
                return tuple(sorted(T))

            X = list(spaces(d))
            self.assertEqual(len(X), len({span(R) for R in X}))
            self.assertEqual(
                {span(R) for R in X},
                {span(R) for R in product(range(1 << d), repeat=d)},
            )

    def test_cards(self):
        A = past(56, "leafprice")
        self.assertEqual(
            Counter(k for k, c, v in A["input"] if c < 0 and v != 3),
            {7: 1, 11: 2, 12: 1},
        )
        for row in A["savings"]:
            self.assertEqual(sum(m for s, m in row), 2825 * 16 * 16 * 2)
            self.assertLess(max(s for s, m in row), 16)

    def test_shared(self):
        for t in (1, 2):
            rows = [
                (-1, ((2, 2), (3, t))),
                (0, ((2, 3), (1, 2))),
                (0, ((1, 1), (0, 2))),
            ]
            self.assertEqual(direct(rows), 16)
            types, groups = blocks(t)
            items = list(types)
            for i in [0, 1, 135, 1822, 2824]:
                L = [0]
                for part, j in zip(groups, [i, 5, 11, 1], strict=True):
                    L += part[j]
                q = direct([items[j] for j in L])
                self.assertIn(
                    q, {u for u, n in past(56, "leafprice")["savings"][t - 1]}
                )
