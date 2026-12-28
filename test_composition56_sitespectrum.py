import json
import unittest
from pathlib import Path

import numpy as np
from sympy import isprime

from composition.fiftyfive.ulamrank import matrix
from composition.fiftysix.siteaddress import schedules
from composition.fiftysix.sitespectrum import numeric


class TestSiteSpectrum(unittest.TestCase):
    def test_limit_by_fourier(self):
        data = json.loads(Path("artifacts/campaign56/sitespectrum.json").read_text())
        self.assertTrue(isprime(1543))
        self.assertEqual(pow(195, 257, 1543), 1)
        for m in (3, 4):
            q = 2 * m
            for key, v in schedules(m):
                n, b, orders = data[str(q)]["exact"][key]
                x = [8 * i + t for i, t in enumerate(v)]
                E = matrix(x)
                self.assertEqual(E.rank(), n)
                self.assertEqual(b != 0, n == E.cols)
                self.assertEqual(orders[-1], E.cols)
                if m == 4:
                    self.assertLess(orders[1], E.cols)

    def test_decay(self):
        for m in (3, 4):
            for key in ("base", "0_3"):
                shifts = np.array(dict(schedules(m))[key])
                vals = []
                for r in (m * 200, m * 400):
                    s = (
                        (2 * r - 1) ** 2
                        + 2
                        + 4 * r // m * np.arange(2 * m)
                        + 6 * shifts
                    )
                    omega = 16 * np.pi * m * r * np.arange(1, 129) / 257
                    vals.append(numeric(m, s, omega)[0])
                self.assertAlmostEqual(vals[0] / vals[1], 2 ** (m - 2), delta=0.1)
