"""Independent high-precision differences at small and very large ring labels."""

import unittest

import mpmath as mp
import numpy as np

from composition.lvii_pilot.gln import zeta_bands as b


def J(z):
    return (1 + z) * mp.log(1 + z) - (1 - z) * mp.log(1 - z) - 2 * z


def prediction(n, window):
    def f(j):
        return mp.sqrt(j) * sum(
            2 * mp.cos(t * mp.log(j)) / (t * t + mp.mpf(".25")) for t in window
        ) + j * (mp.log(j) + J(1 / mp.mpf(j)) / 2)

    return n * (f(n + 1) - 2 * f(n) + f(n - 1))


class BandTest(unittest.TestCase):
    def test_integer(self):
        g = np.array(b.source(), float)
        n = [3970, 4096, 67069, 530017, 15637002, 16769026]
        A = list(b.integer_predictions(np.array(n, float), g))
        with mp.workdps(55):
            for i, window in enumerate(b.windows(g)):
                for j, count in enumerate((8, 32)):
                    for t, v in zip(n, A[2 * i + j], strict=True):
                        u = prediction(t, [mp.mpf(float(x)) for x in window[:count]])
                        self.assertLess(float(abs(v - u)), 1e-11)

    def test_sums(self):
        a, p = b.events(16386)
        ns = np.array([3970, 4096, 4097, 7919, 10007, 16384])
        vals = b.control_sums(p, ns.tolist())
        A = b.arithmetic(
            ns.astype(b.R) + 0.5,
            np.cumsum(a)[ns],
            np.cumsum(a[1:] / np.arange(1, len(a)))[ns - 1],
        )
        np.testing.assert_allclose(
            A, np.array([vals[n] for n in ns]), rtol=0, atol=2e-13
        )
        self.assertAlmostEqual(a[4096], np.log(2))
        self.assertEqual(a[4097], 0)
