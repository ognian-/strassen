"""Independent short controls for the LX Gaussian and measured bridge."""

import unittest
from fractions import Fraction
from itertools import combinations
from math import gcd, isclose, sqrt

import numpy as np

from composition.lvi_pilot.transport import E, mul
from composition.sixty import measured as m
from composition.sixty import measured_angles as rays
from composition.sixty import measured_gamma as hp
from composition.sixty import measured_heat as ht
from composition.sixty import measured_records as rec
from composition.sixty import measured_transport as tr
from composition.sixty import measured_unit as unit


class MeasuredTests(unittest.TestCase):
    def test_gaussian(self):
        for p, (x, y) in m.SPLIT.items():
            a, sign = m.phase(p)
            t, u = rays.power(x, y, 8)
            self.assertEqual(t * t + u * u, p**8)
            self.assertEqual(sign, 1 if u > 0 else -1)
            self.assertTrue(
                isclose(np.cos(2 * np.pi * a / m.TICKS), t / p**4, abs_tol=1e-14)
            )

    def test_all_dates_at_small_order(self):
        # Count actual discrete starts, including endpoint starts.
        for n in (10, 16):
            for a in range(1, 1 + n // 2):
                for w in range(1, n):
                    for r in range(1, 7):
                        words = [
                            [(x + j * a) % n >= w for j in range(r + 1)]
                            for x in range(n)
                        ]
                        ever = sum(all(v) for v in words)
                        self.assertEqual(ever, m.joint(a, n, n - w, r))
                        self.assertEqual(
                            sum(
                                v == [(j % 2 == 0) for j in range(r + 1)] for v in words
                            ),
                            m.alternating(a, n, n - w, r),
                        )

    def test_two_populations(self):
        a = m.phase(5)[0]
        row = m.check_law(a, m.TICKS, 7 * m.TICKS // 10, 2, True)
        self.assertAlmostEqual(row["real_mass"], 0.2193310587965338)
        self.assertAlmostEqual(row["ambiguity"], 0.4193310587965338)
        self.assertEqual(m.pooled()["budgets"][1]["missing"], 8)

    def test_first_disagreement(self):
        # A direct one-sided record search, independent of the slope argument.
        a = m.phase(41)[0]
        h = m.TICKS // 2
        for r in (1, 3, 7):
            t = [a * k % h for k in range(1, r + 1)]
            j = next(
                k for k in range(r + 1, 2 * r + 1) if not min(t) < k * a % h < max(t)
            )
            row = rec.first(a, m.TICKS, r)
            self.assertEqual(row["first"], j)
            self.assertAlmostEqual(row["errors"][1][1], sqrt(3) / 4)
        self.assertEqual(rec.finite(1, 3)["cells"], 6)

    def test_native(self):
        P = np.diag([0, 1])
        Q = np.ones((2, 2)) * 0.5
        aug, top = tr.chain(P, Q)
        self.assertEqual(np.linalg.norm(aug @ top, ord=2), 0.5)
        self.assertGreater(tr.repair(5, 2, points=4)["op"], 1.99)
        self.assertEqual(tr.repair(41, 4, points=4)["next_date_commutator"], 0)

    def test_multiplication(self):
        A, B, C = [ht.A(x[:4]) for x in E[1:4]]
        self.assertEqual(A * B, C)
        self.assertNotEqual(B * A, C)
        self.assertNotEqual(mul(mul(E[1], E[2]), E[4]), mul(E[1], mul(E[2], E[4])))
        self.assertTrue(ht.auto(C))

    def test_laws(self):
        S = ht.sampled()
        self.assertLess(S[4096]["power"]["0.25"], 1.5)
        self.assertGreater(S[4096]["power"]["1.0"], 10000)
        self.assertTrue(np.all(ht.thermal([8] * 4) == np.array([[384], [4096]])))

    def test_graded_erasure(self):
        import random

        rng = random.Random(600315)
        X = [ht.thermal([rng.randint(1, 8) for j in range(4)]) for i in range(10)]
        for idx in combinations(range(10), 8):
            A = np.vstack([np.ones(16), *(X[i] for i in idx)])
            self.assertEqual(np.linalg.matrix_rank(A), 16)

    def test_gamma(self):
        self.assertEqual(hp.originals()["gap"], "-1/6400")
        self.assertAlmostEqual(hp.heat_cost(2)["multiplier"], 16)
        weights = hp.clipped(Fraction(3, 8), 7)
        self.assertEqual(sum(weights.values()), 1)

    def test_prelog(self):
        self.assertEqual(unit.clients()[1]["equal_degree_pairs"], 5)
        B = unit.expand((2, 1, 1, 0, 0))
        for k in range(1, 17):
            signal = 0j
            for i in range(6):
                for j in range(10):
                    if gcd(i, 6) == gcd(j, 10) == 1:
                        signal += np.exp(2j * np.pi * k * (i / 6 - j / 10))
            self.assertAlmostEqual(
                signal, sum(d * a for d, a in B.items() if k % d == 0)
            )
        self.assertEqual(unit.niven()[30], [[22, 21], [33, 55]])

    def test_spiral_label(self):
        for r in (180, 180 * 61, 180 * 67):
            _, Q, _ = rays.kernel(r, 0)
            self.assertGreaterEqual(Q.shape[1], 2)
            self.assertTrue(np.allclose(Q.T @ Q, np.eye(Q.shape[1])))
            self.assertEqual(rays.kernel(r, 2)[1].shape[1], 0)


if __name__ == "__main__":
    unittest.main()
