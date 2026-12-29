"""Independent Farey, cyclic spacing and difference-closure controls."""

from fractions import Fraction as F
from itertools import combinations
from unittest import TestCase

from composition.lvii_pilot.gln import shift_grid as h


class ShiftTest(TestCase):
    def test_windows(self):
        for d in range(1, 13):
            for k in (d + 2, d + 4, d + 6):
                m, I = h.windows(d, k)
                for q in range(1, 23):
                    for j in range(q):
                        x = F(j, q)
                        dist = min(abs(a * x - round(a * x)) for a in range(1, d + 1))
                        self.assertEqual(
                            dist * k > 1, any(l < m * k * x < r for l, r in I)
                        )

    def test_gap(self):
        for n in range(2, 17):
            for s in range(2, n + 1):
                d = n - 1
                k = h.threshold(s, d)
                self.assertEqual(k, h.threshold(n, s - 1))
                if s <= 3:
                    self.assertEqual(k, n + (1 if (s == 3 and n % 2 == 0) else 0))
                for q in range(n, k):
                    self.assertTrue(
                        any((i * a) % q == 0 for i in range(1, s) for a in range(1, n))
                    )

    def test_strict(self):
        # Raising the denominator makes the same problem strictly feasible.
        for s, d in ((4, 7), (8, 3), (4, 13)):
            h.exclusion(s, d, h.threshold(s, d))
            with self.assertRaisesRegex(AssertionError, "strictly feasible"):
                h.exclusion(s, d, h.threshold(s, d) + 1)

    def test_closure(self):
        import random

        rng = random.Random(2761)
        for n in range(3, 10):
            B = [[100 if i != j else 0 for j in range(n)] for i in range(n)]
            for _ in range(42):
                i, j = rng.sample(range(n), 2)
                x, y = sorted(rng.sample(range(-100, 101), 2))
                D = h.add_interval(B, i, j, x, y)
                M = [u.copy() for u in B]
                M[i][j] = min(M[i][j], y)
                M[j][i] = min(M[j][i], -x)
                valid = True
                for r in range(n):
                    if any(
                        M[a][b] + M[b][a] <= 0 for a, b in combinations(range(n), 2)
                    ):
                        valid = False
                        break
                    for a in range(n):
                        for b in range(n):
                            M[a][b] = min(M[a][b], M[a][r] + M[r][b])
                valid = valid and all(
                    M[a][b] + M[b][a] > 0 for a, b in combinations(range(n), 2)
                )
                self.assertEqual(valid, D is not None)
                if valid:
                    self.assertEqual(M, D)
                    B = D

    def test_jumps(self):
        self.assertEqual(h.newton([0, 8, 0, 32]), [1, 0, -4, 0, 0])
        self.assertEqual(h.newton([5, 13, 35, 97]), [1, -5, 6, 0, 0])
