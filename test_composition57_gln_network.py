"""Independent finite-ring counts, determinant lifts and preservation of the equations."""

import unittest
from itertools import combinations, product
from random import Random

from sympy import Matrix

from composition.lvii_pilot.gln import network as n


def direct(M, E, p, k):
    for a, b, h, q in E:
        if h >= k:
            continue
        for i, j in product(range(len(M)), repeat=2):
            u = M[b][j] if i == a else 0
            v = q * M[i][a] if j == b else 0
            if (u - v) % (p ** (k - h)):
                return False
    return True


def brute3(E, p, k):
    total = units = 0
    best = 3 * k
    vals = range(p**k)
    rows = list(product(vals, repeat=3))
    pairs = list(combinations(range(3), 2))
    for M in product(rows, repeat=3):
        if not direct(M, E, p, k):
            continue
        total += 1
        (a, b, c), (d, e, f), (g, h, i) = M
        D = a * (e * i - f * h) + b * (f * g - i * d) + c * (d * h - g * e)
        units += int(D % p != 0)
        if best > 0:
            best = min(best, n.ordp(D, p))
        if best > k:
            for (i, j), (u, v) in product(pairs, repeat=2):
                best = min(best, k + n.ordp(M[i][u] * M[j][v] - M[i][v] * M[j][u], p))
        if best > 2 * k:
            best = min(best, 2 * k + min(n.ordp(x, p) for row in M for x in row))
    return best, total, units


class NetworkTests(unittest.TestCase):
    def test_graph(self):
        for p, k, edges in [
            (2, 1, []),
            (3, 1, [(0, 1, 0, 2)]),
            (3, 1, [(0, 1, 0, 2), (1, 2, 0, 2), (2, 0, 0, 2)]),
            (3, 1, [(0, 1, 0, 2), (1, 2, 0, 2), (0, 2, 0, 2)]),
            (2, 2, [(1, 0, 0, 5), (2, 0, 1, 3)]),
            (2, 2, [(0, 1, 1, 3), (0, 2, 0, 3), (1, 2, 0, 7), (0, 2, 0, 5)]),
        ]:
            R = n.solve(3, edges, p, k)
            self.assertEqual(
                (R["minimum"], R["total"], R["units"]), brute3(edges, p, k)
            )

    def test_sparse(self):
        rng = Random(139)
        for size in (2, 3, 4, 5, 6):
            for _ in range(20):
                p = rng.choice((2, 3, 5))
                k = rng.randrange(1, 11)
                E = [
                    (
                        *rng.sample(range(size), 2),
                        rng.randrange(6),
                        p * rng.randrange(8) + rng.randrange(1, p),
                    )
                    for _ in range(rng.randrange(50))
                ]
                C = [E[i] for i in n.compress(size, E, p)]
                self.assertLessEqual(len(C), 2 * size - 1)
                self.assertEqual(
                    n.component(size, E, p, k)[0], n.component(size, C, p, k)[0]
                )
                for _ in range(8):
                    M = [
                        [rng.randrange(-9, 9) for _ in range(size)] for _ in range(size)
                    ]
                    self.assertEqual(n.agreement(M, E, p), n.agreement(M, C, p))
                R = n.solve(size, E, p, k)
                M = R["witness"]
                self.assertTrue(direct(M, E, p, k))
                self.assertEqual(R["minimum"], n.ordp(int(Matrix(M).det()), p))

    def test_triangle(self):
        a, b, c = (0, 1, 0, 3), (1, 2, 0, 3), (2, 0, 0, 3)
        f = n.solve(3, [a, b, c], 2, 3)
        g = n.solve(3, [a, b, (0, 2, 0, 3)], 2, 3)
        self.assertEqual(f["diagonal"], [2, 2, 2])
        self.assertEqual(g["diagonal"], [2, 2, 2])
        self.assertEqual((f["minimum"], g["minimum"]), (6, 5))

    def test_essential(self):
        for m in (2, 3, 4, 8, 16):
            E, k, W = n.sharp(m)
            for i, M in enumerate(W):
                self.assertFalse(direct(M, E, 2, k))
                self.assertTrue(direct(M, E[:i] + E[i + 1 :], 2, k))


if __name__ == "__main__":
    unittest.main()
