"""Independent contractions in the original zero-zero convention and field checks."""

import unittest
from itertools import product

import numpy as np

from composition.fiftyfive.wirecheck import positive
from composition.fiftynine.descent import quadratic, root, unit
from composition.fortyseven.common import past


def literal(A, B, C, D):
    def flatten(X, Y):
        return (X[:, None, ::-1] * Y[None, :, ::-1]).reshape(len(X) * len(Y), -1)

    n = A.shape[1]
    H = np.array(
        [
            [(-1) ** ((~(i | j) & (n - 1)).bit_count()) for i in range(n)]
            for j in range(n)
        ]
    )
    return flatten(A, B) @ H @ flatten(C, D).T


def target(k):
    z = np.eye(7, dtype=int).reshape(-1)
    return k * z[:, None] * z[None, :]


class Pentagon(unittest.TestCase):
    def test_literal(self):
        self.assertEqual(positive(), past(57, "scalarcells")["44"])
        v = past(59, "pentagon")
        maps = np.asarray(v["maps"])
        for f, g in [(False, False), (True, True), (True, False), (False, True)]:
            tables = maps.copy()
            for i, conj in enumerate((f, f, g, g)):
                if conj:
                    tables[i, :, :, 0] += tables[i, :, :, 1]
                    tables[i, :, :, 1] *= -1
            a, b = np.zeros_like(target(0)), np.zeros_like(target(0))
            for mask in product(range(2), repeat=4):
                z = literal(*(X[:, :, j] for X, j in zip(tables, mask, strict=True)))
                a += [1, 0, 1, 1, 2][sum(mask)] * z
                b += [0, 1, 1, 2, 3][sum(mask)] * z
            self.assertEqual(
                np.count_nonzero((a != target(5)) | (b != 0)), 77 if f != g else 0
            )
        self.assertTrue(all(not r[-1] for r in v["reversals"]))

    def test_incidence(self):
        v = past(59, "pentagon")
        for p, q in (("r", "direct"), ("s", "dual")):
            S = v[p]
            self.assertEqual(set(S) | {t for r in v[q] for t in r}, set(range(1, 16)))
            self.assertEqual(
                v[q],
                [
                    [S[i] ^ S[(i + 1) % 5], S[(i + 2) % 5] ^ S[(i + 4) % 5]]
                    for i in range(5)
                ],
            )
        for i, (a, b) in enumerate(v["direct"]):
            self.assertEqual(
                [
                    j
                    for j, (c, d) in enumerate(v["dual"])
                    if ((a ^ b) & (c ^ d)).bit_count() % 2
                ],
                sorted(((2 * i + 3) % 5, (2 * i + 4) % 5)),
            )

    def test_conversion(self):
        maps = past(59, "descent")["maps"]
        A = past(59, "pentagon")["maps"]
        for price, t in zip((4, 2), maps, strict=True):
            L = [
                (np.array(v) @ np.array(h).T).reshape(7, -1)
                for v, h in zip(A, t, strict=True)
            ]
            np.testing.assert_array_equal(literal(*L), target(5 * price))
        for d in (-67, -13, -1, 2, 17, 29):
            L = literal(*(np.asarray(x).T for x in quadratic(d)))
            for i, j in product(range(4), repeat=2):
                k = i.bit_count() + j.bit_count()
                self.assertEqual(L[i, j], 0 if k % 2 else d ** (k // 2))
        for m, f in [(1, unit), (2, root)]:
            W = literal(*(np.asarray(x).T for x in f()))
            for i, j in product(range(4), repeat=2):
                self.assertEqual(
                    W[i, j], m * 5 ** ((i.bit_count() + j.bit_count()) // 2)
                )

    def test_second_division(self):
        # If all four values are odd and their sum divides by four, then
        # all four Walsh sums divide by four but the new sum is odd.
        valid = 0
        for u in product(range(1, 8, 2), repeat=4):
            if sum(u) % 4:
                continue
            entries = [
                sum(t * (-1) ** ((i & j).bit_count()) for j, t in enumerate(u))
                for i in range(4)
            ]
            self.assertTrue(all(e % 4 == 0 for e in entries))
            self.assertEqual((sum(entries) // 4) % 2, 1)
            valid += 1
        self.assertEqual(valid, 128)
