"""Independent physical arithmetic for both orientations and pooled visits."""

from itertools import product
from unittest import TestCase

import numpy as np

from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationswords import (
    T,
    dot,
    join,
    merge,
    operator,
    physical,
)


class Golden(TestCase):
    def test_cells(self):
        D = old(61, "calibrationsconjugates")
        past = old(59, "pentagon")
        H = np.array(
            [[(-1) ** ((i & j).bit_count()) for j in range(16)] for i in range(16)]
        )
        I = np.eye(7, dtype=np.int64)
        for g, record in enumerate(D["proof"]):
            U, V = np.array(past["maps"])[2 * g : 2 * g + 2]
            # Integer coefficient arrays over the two independent embeddings.
            P, Q = (np.array(M, dtype=np.int64) for M in (U, V))
            a = np.empty((7, 7, 16), dtype=np.int64)
            b = np.empty_like(a)
            for i, j in product(range(7), repeat=2):
                s, t = P[i].T
                x, y = Q[j].T
                a[i, j] = (s * x + t * y) @ H
                b[i, j] = (s * y + t * x + t * y) @ H
            seen = set()
            for h, F in record["answers"]:
                x = np.zeros((7, 7, 7, 7), dtype=np.int64)
                y = np.zeros_like(x)
                for i, j, w in F:
                    self.assertNotIn((i, j), seen)
                    seen.add((i, j))
                    x += w * (
                        np.multiply.outer(a[:, :, i], a[:, :, j] + b[:, :, j])
                        - np.multiply.outer(b[:, :, i], b[:, :, j])
                    )
                    y += w * (
                        np.multiply.outer(b[:, :, i], a[:, :, j])
                        - np.multiply.outer(a[:, :, i], b[:, :, j])
                    )
                np.testing.assert_array_equal(x, h * np.multiply.outer(I, I))
                self.assertFalse(y.any())
            self.assertEqual(len(seen), 222)

    def test_cycle(self):
        D = old(61, "calibrationsconjugates")
        masks = {(x, y) for _, R in D["triples"] for x, y, n in R}
        self.assertEqual(masks, {(1, 1), (11, 16), (4, 25), (16, 26), (25, 28)})
        e = [1, 0, 0, 0, 0]
        for x, y in masks:
            A = [i for i in range(5) if x >> i & 1]
            u = 0
            for z in product(range(-2, 3), repeat=len(A)):
                if sum(z) != 1:
                    continue
                a = [z[A.index(i)] if i in A else 0 for i in range(5)]
                d = [
                    e[i] + e[i - 1] + e[(i + 1) % 5] - a[i - 1] - a[(i + 1) % 5]
                    for i in range(5)
                ]
                if sum(1 << j for j, t in enumerate(d) if t) == y:
                    self.assertLessEqual(a[1] + a[3], 0)
                    u += 1
            self.assertEqual(u, 1)

    def test_distinct_words(self):
        D = old(61, "calibrationswords")
        H = operator()
        mixed = D["shifts"][-1][2]
        self.assertEqual(mixed[0] * mixed[10] - mixed[2] * mixed[8], 50)
        for v in D["doubled"]:
            self.assertEqual(v[0] * v[10] - v[2] * v[8], 0)
            self.assertEqual(dot(T, v), 25)
        U = {}
        for i, k in enumerate("ABCD"):
            A = physical(H, *D["masks"][i])
            for j, (x, y, v) in enumerate(D["shifts"]):
                self.assertEqual(list(H[x, x, y, y]), v)
                U[i, j] = join(A, [tuple(v)])
            M = merge(U[i, j] for j in range(3))
            self.assertEqual(len(M), 14)
            self.assertEqual(
                len(merge([M, join(A, list(map(tuple, D["doubled"])))])), 14
            )
            (a, b), terms, R = D["three"][k]
            self.assertEqual(abs(a * (a + b) - b * b), 1)
            for row in M:
                self.assertEqual(dot(row, T), dot(row, R))
            self.assertEqual(len(terms), 4 if k in "AD" else 5)
        for C, n, k in D["four"]:
            self.assertEqual(len(merge(U[i, j] for i, j in C)), n)
            self.assertEqual(n == 15, k == 6)
