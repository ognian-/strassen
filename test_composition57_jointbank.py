"""Independent short words, common ranks, exceptional columns and absolute margins."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftyseven import jointbank as b

I = b.I
ROOT = Path(__file__).parent / "artifacts/campaign57"


class Bank(unittest.TestCase):
    def test_shortest(self):
        # Exhaust the physical positive words before any normal-form reduction.
        goals = {}
        for n in range(11):
            for w in product("24", repeat=n):
                K = b.phase_key(I.product(w), 4)
                if len(set(K)) > 1:
                    goals.setdefault(K, n)
        _, ts = b.columns(10)
        self.assertEqual(goals, {x: n for n, w, x in ts})

    def test_arbitrary_dates(self):
        for h in (1, 2, 3, 4, 8, 12, 17, 29):
            f = b.verify_bank(h, False)
            g = b.verify_bank(h, True)
            self.assertEqual(b.cost(f)[1], sum(b.separate(k) for k in range(h, 0, -3)))
            self.assertEqual(len(g), (2 * h + 1) // 3)

    def test_exceptions(self):
        for w, count in (("24224222422422422424", 6), ("24224224222422422424", 4)):
            phases = [
                I.phase(I.product(a + w)) for k in range(1, 6) for a in I.header(k)
            ]
            self.assertEqual(sum(bool(x[0]) for x in phases), count)
            if count == 4:
                self.assertEqual(phases[0], phases[5])
            else:
                self.assertEqual(phases[::2], phases[1::2])

    def test_hidden_four(self):
        d = json.loads((ROOT / "jointbank.json").read_text())
        self.assertEqual(sum(d["visits"].values()), 1638553)
        p = d["optimal"][-1][2][0]
        self.assertEqual((p[0], p[1][0][:2]), (26, [3, 47]))
        phases = [
            tuple(I.phase(I.product(a + w)) for w in p[1][0][2])
            for k in range(1, 5)
            for a in I.header(k)
        ]
        self.assertEqual(len(set(phases)), 8)

    def test_line(self):
        rows = json.loads((ROOT / "bankline.json").read_text())["lines"]
        self.assertEqual([x[1][0] for x in rows[:2]], [1, 34])
        self.assertEqual([x[2][0] for x in rows[:2]], [2, 29])
        for _, p, q in rows:
            self.assertLess(float(p[-1]), 1.10)
            self.assertGreater(float(q[-1]), 1.29)
            for i in [1, 2]:
                self.assertGreater(abs(float(p[i]) - float(q[i])), 0.007)
