import unittest
from itertools import product

import numpy as np

from composition.fiftysix import raystrip as r


def basis(cols):
    A = np.array(cols, dtype=int) % 5
    k = 0
    for j in range(A.shape[1]):
        p = np.flatnonzero(A[k:, j])
        if len(p):
            x = k + int(p[0])
            A[[k, x]] = A[[x, k]]
            A[k] = A[k] * pow(int(A[k, j]), -1, 5) % 5
            A[k + 1 :] = (A[k + 1 :] - A[k + 1 :, j : j + 1] * A[k]) % 5
            k += 1
    return A[:k]


def powers(row, m):
    v = np.zeros((25, 5), dtype=int)
    v[:, 0] = 1
    out = []
    for _ in range(m):
        out.append(v.copy())
        v = (
            sum(
                np.pad(a[:, None] * v[:, : 5 - j], ((0, 0), (j, 0)))
                for j, a in enumerate(np.array(row).T)
            )
            % 5
        )
    return out


class Strip(unittest.TestCase):
    def test_middle_ideals(self):
        for c in range(5):
            data = r.strip([c] * 5, start=5)
            X = powers(
                [[d * u, u] for d, _, i, _, _ in data for u, v in [r.SITES[i]]], 14
            )
            Y = powers(
                [[d * v, v] for d, _, i, _, _ in data for u, v in [r.SITES[i]]], 14
            )
            W = powers(
                [[n, 8 * d + r.SLOPES[i] + 8 * (i < c), 4] for d, _, i, n, _ in data],
                15,
            )
            V = []
            for i, j in product(range(14), repeat=2):
                if i + j < 14:
                    V.append(
                        np.array(
                            [
                                np.convolve(x, y)[:5]
                                for x, y in zip(X[i], Y[j], strict=True)
                            ]
                        )
                    )

            def shift(A):
                return [
                    np.pad(a[:, : 5 - k], ((0, 0), (k, 0))).ravel()
                    for a in A
                    for k in range(5)
                ]

            if c == 0:
                a = list(basis(shift(V)))
                self.assertEqual(125 - len(a), 14)
            b = list(basis(shift(W)))
            self.assertEqual(125 - len(b), 68)
            self.assertEqual(125 - len(basis(a + b)), r.germ(c)["sum_missing"])

    def test_alternatives(self):
        for start, res in [(6, 0), (7, 2)]:
            for cuts in product([0, 1], repeat=5):
                hits = set()
                for d, c in enumerate(cuts):
                    row = r.strip([c], start=start + 5 * d)[0 if c else 2]
                    self.assertEqual(row[3] % 5, res)
                    hits.add(row[3] % 25)
                self.assertGreaterEqual(len(hits), 3)
        self.assertEqual(r.conduct(r.AVOID * 5), [40, [[4, 125]], []])

    def test_repeated_nodes(self):
        rows = r.strip([0])
        self.assertIsNone(r.profile(rows * 2, True))
        for j in range(5):
            self.assertIsNotNone(r.profile((rows[:j] + rows[j + 1 :]) * 2, True))
        self.assertEqual(r.profile(rows + rows), r.profile(rows))
