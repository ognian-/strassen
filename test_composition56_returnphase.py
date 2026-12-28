import json
import unittest
from itertools import product
from math import sqrt
from pathlib import Path

import numpy as np

from composition.fiftysix.returnphase import frequencies


class TestReturns(unittest.TestCase):
    def test_sums(self):
        data = json.loads(Path("artifacts/campaign56/returnphase.json").read_text())
        for k in range(1, 10):
            results = data[str(k)]["same_marks"]
            a = results["weights"]
            s = sorted(
                sum(t * v for t, v in zip(row, a, strict=True))
                for row in product((-1, 1), repeat=k)
            )
            self.assertEqual(len(set(s)), 1 << k)
            x = -4 * k + 2 * np.array(s) / max(a)
            e = k * (8 + 2 * sqrt(2))
            self.assertAlmostEqual(
                results["sum"][0], min(-np.diff((x / e) ** 2)), places=11
            )
            self.assertAlmostEqual(results["sum"][1], min(np.diff(x)), places=11)
            self.assertGreaterEqual(
                results["sum"][0] + 1e-12, 16 * k / (max(a) * e * e)
            )
        self.assertEqual(data["5"]["same_marks"]["consecutive"][0], 0)

    def test_direct(self):
        import mpmath as mp

        x = frequencies()
        with mp.workdps(23):
            for i in (11, 31):
                for v in x[f"{i}/true"]:
                    self.assertLess(abs(mp.zeta(mp.mpc(0.5, float(v)))), 1e-12)
                np.testing.assert_allclose(x[f"{i}/true"] + 0.01, x[f"{i}/near"])
