import json
import unittest
from pathlib import Path

import numpy as np

from composition.fiftysix import rarebit as r


class Rare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(Path("artifacts/campaign56/rarebit.json").read_text())

    def test_return(self):
        for row in self.rows:
            t, u, s, _f = row["prices"]
            w = r.old.rates(row["weight"])
            a = np.minimum(min(t, u) * r.old.D, 4 * r.old.L.min(axis=0))
            for i in range(len(a)):
                a = np.minimum(a, a[:, i, None] + a[None, i, :])
            self.assertEqual(min(s * w + a[:, 4]), s * w[4])
            self.assertEqual(a[2, 4], min(9 * t, 9 * u, 32))
            for k, (off, on, saved) in enumerate(row["curves"]):
                self.assertEqual(off[-1], int(k != 0) * s * w[4] + k * (36 + a[2, 4]))
                self.assertEqual(
                    on[-1], int(k != 0) * s * w[4] + k * (min(u, 4) * 9 + a[2, 4])
                )
                self.assertEqual(saved, [x - y for x, y in zip(off, on, strict=True)])

    def test_one_round(self):
        for row in self.rows:
            t, u, s, f = row["prices"]
            y, target, late, blind, *_ = r.old.data(
                row["rule"], t, u, s, row["weight"]
            )[0]
            self.assertTrue(np.all(late >= target))
            for a, b, _ in row["curves"][1:]:
                self.assertEqual(a[0], min(y.min(), target.min() + f))
                self.assertEqual(b[0], min(blind.min(), target.min() + f))

    def test_switch(self):
        self.assertEqual(
            [n + 1 for n, t in enumerate(self.rows[2]["curves"][2][2]) if t > 60], [3]
        )
        for a, b in zip(self.rows[:8], self.rows[8:], strict=True):
            for x, y in zip(a["curves"], b["curves"], strict=True):
                for v, w in zip(x, y, strict=True):
                    self.assertTrue(
                        all(
                            v[min(i, len(v) - 1)] == w[min(i, len(w) - 1)]
                            for i in range(max(len(v), len(w)))
                        )
                    )
