"""Independent cyclotomic polynomial, delay and prime-power checks."""

import unittest
from fractions import Fraction
from math import gcd

import sympy as sp

from composition.lvii_pilot.gln import covariance as b


class CovarianceTest(unittest.TestCase):
    def test_derivative(self):
        z = sp.Symbol("z")
        for m, c in b.rows(48).items():
            f = sp.Poly(sp.cyclotomic_poly(m, z), z)
            # P(z) * Φ(1/z) = (1-z^m) * Φ'(1/z) / z.
            fac = f.all_coeffs()
            a = sp.Poly.from_list(list(reversed(fac)), z)
            v = sp.Poly.from_list(list(reversed(f.diff().all_coeffs())), z)
            self.assertEqual(
                sp.Poly.from_list(list(reversed(c)), z) * a, (1 - sp.Poly(z**m, z)) * v
            )

    def test_integral_square(self):
        rows = b.rows(96)
        for q in range(2, 8):
            for c in rows.values():
                self.assertEqual(
                    b.at_root(c, q * q), (sum(t * q**j for j, t in enumerate(c)), 0)
                )
                self.assertGreater(b.at(c, Fraction(1, q)), 0)

    def test_prime_power_bases(self):
        v = b.weights(81)
        self.assertEqual([j for j in range(len(v)) if v[j] == 3], [3, 9, 27, 81])
        self.assertEqual(v[30], 0)
        self.assertEqual(v[64], 2)
        for m, c in b.rows(70).items():
            self.assertEqual(c[0], sum(1 for j in range(1, m + 1) if gcd(j, m) == 1))
            self.assertEqual(sum(c), int(m == 1))
            self.assertEqual(sum(t * t for t in c), m * c[0])

    def test_primitive_rotation(self):
        # Independent complex sum at every address including zero.
        import cmath

        for m, c in b.rows(40).items():
            for j, t in enumerate(c):
                v = sum(
                    cmath.exp(2j * cmath.pi * a * j / m)
                    for a in range(m)
                    if gcd(a, m) == 1
                )
                self.assertLess(abs(t - v), 1e-10)
