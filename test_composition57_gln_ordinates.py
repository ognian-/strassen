"""Independent quadrature and finite-dimensional overlap controls."""

import cmath
import unittest
from math import cos, log, pi, sin

import numpy as np
from scipy.integrate import quad

from composition.lvii_pilot.gln import ordinates as o


class OrdinatesTest(unittest.TestCase):
    def test_quadrature(self):
        for beta in o.BETA:
            for a in o.SHIFT:
                # y=x² makes even the beta=3/2 endpoint bounded.
                def f(x, beta=beta):
                    return 4 * sin(x * x / 2) ** 2 * x ** (-1 - 2 * beta) if x else 1.0

                y = quad(
                    lambda x, a=a: f(x) * cos(a * x * x), 0, o.K**0.5, epsabs=1e-12
                )[0]
                z = quad(
                    lambda x, a=a: f(x) * sin(a * x * x), 0, o.K**0.5, epsabs=1e-12
                )[0]
                self.assertLess(abs(o.profile(beta, a) - complex(y, z)), 1e-11)

    def test_two_copy(self):
        g = np.array(o.zeta_bands.source(), float)
        for h in np.log([2, 6, 9, 97]):
            t, W = o.weights(g)
            for i, b in enumerate(o.BETA):
                v = [
                    (cmath.exp(1j * u * t) - 1) / (0.25 + u * u) ** ((1 + b) / 4)
                    for u in g
                ]
                z = [a * (1 - cmath.exp(1j * u * h)) / 2 for a, u in zip(v, g)]
                ratio = (
                    2 * sum(abs(a) ** 2 for a in z) / sum(abs(a) ** 2 for a in v) - 1
                )
                self.assertAlmostEqual(
                    ratio, -(W[i] @ np.cos(g * h)) / sum(W[i]), places=13
                )

    def test_density(self):
        for j, g in enumerate(o.density(40), 1):
            self.assertAlmostEqual(
                g / (2 * pi) * (log(g / (2 * pi)) - 1) + 7 / 8, j, places=11
            )

    def test_footprint(self):
        for j in [1.01, 2.0, 5.0, 12.0]:
            self.assertLess(o.shape(0.5, j), 0)
            self.assertAlmostEqual(o.shape(1, j), 0, places=14)
            self.assertGreater(o.shape(1.5, j), 0)
        for b in o.BETA:
            self.assertEqual(o.shape(b, 0), 1)
            self.assertAlmostEqual(o.shape(b, 1), 2 ** (b - 1) - 1)
