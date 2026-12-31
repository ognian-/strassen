import unittest
from fractions import Fraction as F
from itertools import product

from composition.fiftynine import hinges as h


class Hinges(unittest.TestCase):
    def test_orders(self):
        D = h.old(59, "hinges")
        self.assertEqual(len(D["flags"]), 37)
        self.assertEqual(sum(r[1] > 7558272 for r in D["flags"]), 5)
        self.assertEqual(sum(bool(r[-1]) for r in D["flags"]), 17)
        k = next(x for x in D["flags"] if x[0] == 34)
        self.assertEqual([x[1] for x in k[-1][0][-1]], [[5], [7], [5], [7]])
        self.assertEqual(h.scales(), D["scales"])
        self.assertTrue(all(u > v and 4 * u > w for k, m, d, u, v, w in D["scales"]))

    def test_chart(self):
        # The degree-seven relation after dividing by p, then restricting y.
        for u, A, I, J in product((1, 2, -3), (-1, 0, 3), range(-2, 3), range(-2, 3)):
            D = I * u + J
            B = F(3 * u * A + u * u * D, 2)
            v = 3 * A * A - B * B / (u * u) + 2 * I * u * B + J * (B + u * A)
            self.assertEqual(4 * v, (A + u * D) * (3 * A + u * D + 2 * I * u * u))
            if 3 * A + u * D + 2 * I * u * u == 0:
                self.assertEqual(B, -I * u**3)
                self.assertEqual(A**3 + I * B**2 + J * A * B, (A + I * u**2) ** 3)
        for t in range(-4, 5):
            self.assertEqual(
                3 * (1 - t * t) - 2 * (1 - t**3), (t - 1) ** 2 * (2 * t + 1)
            )
        self.assertEqual(
            [(i, j) for i in range(3) for j in range(3 - i) if 2 * i == j], [(0, 0)]
        )

    def test_large_branch(self):
        # J5 has a U zero. Its pure u and u^2 coefficients vanish at y=0.
        # With d0=t*d+T and Y=t*y+T, independently obtain the T^2
        # coefficient on every permitted quintic in u,d,y and a free z.
        from math import comb

        for i, j, k in product(range(1, 6), range(5), range(5)):
            if i + j + k > 5 or (k == 0 and i <= 2):
                continue
            for d, y in product((-1, 1, 2), (0, 1, -1)):
                term = sum(
                    comb(j, l) * comb(k, h) * d ** (j - l) * y ** (k - h)
                    for l in range(j + 1)
                    for h in range(k + 1)
                    if i + l + h == 2
                )
                if i == 1:
                    test = k * d**j * y ** (k - 1) + (
                        j * d ** (j - 1) * y**k if j else 0
                    )
                else:
                    test = d**j * y**k if i == 2 else 0
                self.assertEqual(term, test)
        # A proposed cancellation of K using uY has its shifted contribution
        # coupled to the same derivative in the previous equation.
        for ell in (-4, -1, 0, 1, 5):
            self.assertEqual((1 + ell) - ell, 1)
        self.assertEqual(
            [(j, 2 - 4 * j) for j in range(1, 6) if 2 - 4 * j >= -2], [(1, -2)]
        )
