from math import ceil, exp, log
from unittest import TestCase

import numpy as np

from composition.lvii_pilot.gln.gain import direct, frequencies, grid, prediction, win


class TestGain(TestCase):
    def test_cells(self):
        f = frequencies(range(1, 34))
        a = np.arange(1024) % 3
        b, v = grid(f, a, 13)
        for h in (1, 2):
            for i in range(7):
                x = i / 4
                for k, r in f.items():
                    np.testing.assert_allclose(
                        win(b[k], h, i), direct(r, a, x, h), rtol=2e-12, atol=1e-12
                    )
                s = sum(
                    (a[j] - 1) ** 2 * (h - abs(log(j) - x - h)) / (h * h)
                    for j in range(max(2, ceil(exp(x))), ceil(exp(x + 2 * h)))
                )
                self.assertAlmostEqual(float(win(v, h, i)), s)

    def test_phase(self):
        self.assertAlmostEqual(prediction("1pi/2", [], 0, 2), -2 - 16 / np.pi**2)
        self.assertAlmostEqual(prediction("2pi/2", [], 0, 2), -2)
        self.assertEqual(prediction("zeros8", range(8), 0, 1), 16)
