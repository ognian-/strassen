from fractions import Fraction as Q
from itertools import product
from random import Random
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.pathprices import capacity, relax, tariff
from composition.fiftythree.tariffs import bound


class Paths(TestCase):
    def test_terminal(self):
        D = past(54, "paritytree")
        self.assertEqual([D["states"], D["actions"], D["beats"]], [302, 4217, [434, 0]])
        W = list(product(range(3), repeat=4))
        for c, group in D["terminal"]:
            A = {
                w: [
                    sum(
                        c if x == 2 else 12 * (x ^ (v >> i & 1))
                        for i, x in enumerate(w)
                    )
                    for v in range(16)
                ]
                for w in W
            }
            for T, (cost, X, Y) in group:
                X = [(A[tuple(q)], Q(x)) for q, x in X]
                Y = [(i, Q(y)) for i, y in Y]
                self.assertTrue(all(T >> i & 1 for i, y in Y))
                for P in (X, Y):
                    self.assertTrue(all(z > 0 for _, z in P))
                    self.assertEqual(sum(z for _, z in P), 1)
                self.assertEqual(
                    max(sum(q[v] * x for q, x in X) for v in range(16) if T >> v & 1),
                    Q(cost),
                )
                self.assertEqual(
                    min(sum(q[i] * y for i, y in Y) for q in A.values()), Q(cost)
                )

    def test_threshold(self):
        for n in range(1, 513):
            b = bound(n, 0, 1)
            u, p = n, b
            v = tariff(n, u, p, 6, n * p)[0]
            self.assertEqual(v < n * p, n not in (1, 3, 4))
            k = b - n
            for m in range(1, k):
                self.assertEqual(
                    capacity(m, k), sum((1 << (k - j)) - 1 for j in range(1, m + 1))
                )
        self.assertEqual(tariff(11, 11, 15, 6, 165)[0], 164)

    def test_uneven(self):
        rng = Random(54)
        for n in (1, 2, 4, 5, 7, 11, 16, 19, 25):
            for _ in range(24):
                u, p, c, s = [rng.randrange(d) for d in (10, 15, 10, 75)]
                self.assertEqual(tariff(n, u, p, c, s)[0], relax(n, u, p, c, s))
