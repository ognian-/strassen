import json
import unittest
from decimal import Decimal
from pathlib import Path

import mpmath as mp
import numpy as np

from composition.fiftysix.wavekeys import BANDS


class TestFrequencies(unittest.TestCase):
    def test_intervals(self):
        data = json.loads(Path("artifacts/campaign56/wavekeys.json").read_text())
        rng = np.random.default_rng(560056)
        self.assertEqual(
            data.pop("hidden"), [rng.permutation(4).tolist() for i in range(8)]
        )
        for r in data.values():
            f = r["panels"]
            self.assertEqual(len(set(r["indices"])), 8)
            for i, j in enumerate(r["indices"]):
                a = Decimal(r["roots"][str(j)])
                b = Decimal(r["roots"][str(j + 1)])
                self.assertEqual(a, Decimal(f["zero"][i]))
                self.assertLess(a, b)
                for q, name in enumerate(("quarter", "mid", "threequarter"), start=1):
                    self.assertLess(
                        abs(Decimal(f[name][i]) - (a + (b - a) * q / 4)),
                        Decimal("2e-19"),
                    )
                self.assertLess(
                    abs(Decimal(f["translated"][i]) - a - Decimal(".01")),
                    Decimal("1e-17"),
                )
            with mp.workdps(26):
                for i in (0, -1):
                    self.assertLess(
                        abs(mp.zeta(mp.mpc(".5", f["zero"][i]))), mp.mpf("1e-17")
                    )
        for a, b in BANDS:
            z = data[str(a)]["panels"]["zero"]
            self.assertTrue(
                all(
                    float(v) > np.pi * i * (a + b) / 8 for i, v in enumerate(z, start=1)
                )
            )
