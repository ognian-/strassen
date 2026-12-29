"""Independent residue characters, elliptic traces and descent obstructions."""

from itertools import product
from unittest import TestCase

from composition.lvii_pilot.gln import kummer as k


class KummerTest(TestCase):
    def test_powers(self):
        for p, m in [(5, 2), (5, 3), (5, 4), (7, 2), (7, 3)]:
            row = k.Field(p, m).sample(2)
            v = k.Field(p).sample(2)
            for i in (5, 6, 7):
                x, y = 2, v[i]
                for _ in range(m - 1):
                    x, y = y, v[i] * y - p * x
                self.assertEqual(y, row[i])
            self.assertEqual(row[9] - row[10], row[0] * (row[3] - row[4]))

    def test_torsion(self):
        for p in (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
            F = k.Field(p)
            for a in range(2, p - 1):
                _, _, y, t, s, *_ = F.sample(a)

                def z(v, p=p):
                    return sum(pow(i, 3, p) == v % p for i in range(p))

                self.assertEqual(
                    y,
                    6
                    + z(a - 1)
                    + z(a + 1)
                    + 3 * sum(i * i % p == p - 1 for i in range(p)),
                )
                b = z((a - 1) * pow(a + 1, -1, p))
                self.assertEqual(t, 12 + 2 * b)
                self.assertEqual(s, 2 + (1 + b) * (1 + z(1)))

    def test_sufficiency(self):
        for x, y, b, d in product(range(3), range(3), [-1, 1], [-1, 1]):
            U, V, K = k.char(x, y, b, d)
            if U == V:
                self.assertEqual(d, 1)
                self.assertTrue(any((b * z + x + y - z) % 3 == 0 for z in range(3)))
            if b == 1 and x == y:
                self.assertEqual(V, K)
            if b == -1:
                self.assertNotEqual(U, K)

    def test_point_count(self):
        self.assertEqual(k.Field(5).sample(2)[-3:], (96, 96, 56))
