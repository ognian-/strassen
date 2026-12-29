from itertools import product
from unittest import TestCase

from composition.fiftyseven import freecut as f
from composition.fortyseven.common import past


class Synchronous(TestCase):
    def test_motion(self):
        for s in product(range(1, 6), repeat=3):
            for home in (False, True):
                d, excess, *_ = f.panel(s, home)
                u, v = sorted(s[:2])
                if home and u < v and u == s[2]:
                    self.assertEqual((d, excess), (1, min(u, v - u)))
                else:
                    self.assertEqual(excess, 0)
                    self.assertGreaterEqual(d, 2)

    def test_alarms_on_actual_clock(self):
        c = f.Clock(12, 57172)
        for s in product(sorted(c.layer), repeat=3):
            for q, k in product(range(2), repeat=2):
                out, visits = f.play(c, s, q, k)
                self.assertEqual(out, s[2] == (s[0] * s[1] if q else s[0] + s[1]))
                self.assertEqual(len(visits), f.prices(s, k, False)[q])
                for i, (n, v) in zip((k, 1 - k, 2), f.fault(s, q, k), strict=True):
                    self.assertEqual(n, sum(t == i and yes for t, yes, _ in visits))
                    for m in range(1, n + 1):
                        val, seq = f.play(c, s, q, k, (i, m))
                        self.assertEqual(val, v)
                        self.assertEqual(sum(r for _, _, r in seq), 1)

    def test_coverage(self):
        x = past(57, "freecut")
        self.assertEqual([r["weight"] for r in x], [3882, 15002, 39330, 2584298])
        for r in x:
            for i, h in enumerate(r["delays"]):
                self.assertEqual(sum(v for _, v in h), r["size"] ** 3)
                for j, p in enumerate(r["left_first"][i]):
                    self.assertGreaterEqual(p, r["price_totals"][i][1 + j])
            self.assertEqual(r["worst"][2] * 2, r["size"])
            self.assertEqual(r["sensor"]["consult"], 2 * r["size"] ** 3)
            self.assertEqual(len(r["examples"]), 12)
