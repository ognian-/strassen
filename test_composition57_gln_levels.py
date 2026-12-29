"""Independent field norms, root subsystem orders and counts of low degree places."""

import unittest
from collections import Counter
from math import factorial

from sympy import Poly, resultant, symbols

from composition.lvii_pilot.gln import levels as l


class LevelsTests(unittest.TestCase):
    def test_orders(self):
        for v, (a, b, c) in l.table()[0].items():
            f = Counter(map(int, v))
            # Direct product of the Weyl groups D_j and A_{j-1}.
            order = 1
            for j in [0, 4]:
                n = f[j]
                order *= 2 ** max(0, n - 1) * factorial(n)
            for k in (1, 2, 3):
                order *= factorial(f[k] + f[8 - k])
            self.assertEqual(order, b)
            self.assertEqual(a, b * c)
        self.assertEqual(l.level((0, 2, 2, 2)), (6, 6, 1))
        self.assertEqual(l.level((0, 4, 4, 4)), (48, 24, 2))
        self.assertEqual(l.level((0, 0, 0, 0)), (192, 192, 1))

    def test_cubic_norm(self):
        # Descend the quartic characters to F_(17²) by resultants.
        x, h = symbols("x h")
        z = 12 + 3 * x
        t = h * z**2

        def norm(P):
            f = Poly(resultant(x**3 - x - 2, P, x), h, modulus=17).rem(
                Poly(h * h - 3, h, modulus=17)
            )
            return tuple(int(f.nth(i)) % 17 for i in [0, 1])

        a = norm(3 * t**2 * (t**2 - 3) * (t**2 - 7 * t + 3))
        self.assertEqual(l.d.tp(a, 72), l.u.ONE)
        for k in (1, 13):
            A, B = norm(z - k), norm(z + k)
            self.assertEqual(l.d.tp(A, 72), l.d.tm((16, 0), l.d.tp(B, 72)))
        self.assertEqual(l.sextic()["T"], ((0, 0, 0), (8, 4, 9)))

    def test_counts(self):
        u, d = l.u, l.d
        self.assertEqual(sum(l.census().values()), u.points()["degree_two"])
        geometries = u.classify()
        ys = Counter(d.tp(y, 4) for y in u.F)
        for k, ct in [("diagram", 48), ("b0", 9), ("b1", 0), ("b2", 24)]:
            self.assertEqual(sum(ys[u.polynomial(t)] for t in geometries[k]), ct)
        # Over a rational T where f is a nonsquare, all four roots form one orbit.
        self.assertEqual(
            [i for i in range(1, 5) if pow(11, (17**i - 1) // 4, 17) == 1], [4]
        )
        self.assertEqual(len(l.W), 192)


if __name__ == "__main__":
    unittest.main()
