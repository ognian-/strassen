import unittest
from itertools import combinations, product
from math import gcd, lcm

from composition.fiftysix import quarter as q


class QuarterChecks(unittest.TestCase):
    def test_trace_on_ker(self):
        for p, k in ((3, 2), (4, 3), (4, 4)):
            for a in list(combinations(range(2 * p), k))[:4]:
                W = q.crossing(p, a)
                U, _ = q.basis(p)
                masks = {}
                for j in product(range(4), repeat=k):
                    if sum((-1) ** i * r for i, r in zip(a, j, strict=True)) % 4:
                        continue
                    for m, t in q.move(W, a, j).items():
                        masks[m] = masks.get(m, 0) + t
                self.assertEqual(masks, {m: (2 ** (k - 1)) * t for m, t in U.items()})

    def test_shared(self):
        for p in (2, 3):
            M = 2**p
            a = q.shared(p)
            self.assertEqual([x[-1] for x in a], [M, 2 * M, 2 * M, 2 * M, 2 * M])
            for i in [0, 1]:
                Z = q.probe(p, {0} if i else set())
                self.assertEqual(q.move(Z, [0, 1], [1, 1]), Z)
                self.assertEqual(q.move(Z, [0, 1], [2, -2]), Z)

    def test_fractional_zero_sum(self):
        for s in product(range(1, 7), repeat=3):
            k = lcm(*s)
            x = [
                t
                for t in product(*(range(d) for d in s))
                if sum(r * k // d for r, d in zip(t, s, strict=True)) % k == 0
            ]
            m = max(
                lcm(*(d // gcd(d, r) for d, r in zip(s, t, strict=True))) for t in x
            )
            self.assertEqual(m, lcm(*(gcd(a, b) for a, b in combinations(s, 2))))
            self.assertEqual(len(x), m * gcd(*s))

    def test_different_exponents(self):
        r = q.area(3, ((2, 3), (4, 5), (8, 7)))
        self.assertEqual(r[-2:], [2, 4])
