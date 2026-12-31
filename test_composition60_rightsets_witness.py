"""Cross-check hardware on the paid witness instructions."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixty.rightsets_witness import FULL, active, fit, lv, union


class Witness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.X = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign60/rightsets_witness.json"
            ).read_text()
        )

    def test_sites(self):
        D = self.X
        self.assertEqual(
            [u for u, row in enumerate(D["counts"]) if row[2][1]],
            [576, 704, 831, 887, 895],
        )
        self.assertEqual(
            [x[:3] for x in D["fixed"]], [[576, 7, 3], [887, 6, 2], [895, 6, 2]]
        )
        self.assertEqual(sorted(v[0][2][0] for v in D["uniform3"]), [13, 15, 49, 51])
        self.assertEqual(
            D["actual"]["postpone"], [[15, [1, 4, 8, 16], [63]], [48, [64], []]]
        )
        for t in (0, 10):
            self.assertEqual(
                [len(fit(D["top"][i]) or ()) for i in (t, t + 11, t + 22)], [4, 0, 0]
            )
        for h, J in enumerate(D["solutions"]):
            self.assertEqual(len(J), [9, 5, 5][h])
            for u, plan, _, raw in J:
                self.assertEqual(union(raw), FULL)
                self.assertEqual(len(fit(raw)), len(plan))
                self.assertEqual(D["counts"][u][h][1], len(plan))

    def test_replay(self):
        G = active()
        entries = list(combinations(sorted(G), 2))
        _, ok = lv.direct(G)
        D = self.X
        menus = [t[-1] for t in D["fixed"]] + [
            P for _, _, T in D["uniform3"] for _, P in T
        ]
        self.assertEqual(len(menus), 19)
        for menu, (traces, served) in zip(menus, D["actual"]["layouts"], strict=True):
            for pair, j in zip(entries, served, strict=True):
                self.assertTrue(set(pair) <= set(traces[j][3]))
            for (w, q, (u, a, C)), (v, r, f, ids, log) in zip(
                menu, traces, strict=True
            ):
                self.assertEqual((w, q, u), (v, r, f))
                self.assertEqual([t[0] for t in log], [c for c in C if c])
                for c, A, calls in log:
                    for m, x in zip(D["actual"]["stock"], calls, strict=True):
                        self.assertIn(x, A)
                        self.assertNotEqual(u, x)
                        self.assertLessEqual(a + x.bit_count().bit_length(), 2)
                        self.assertFalse(x & ~(m | (1 << q)))
                        self.assertTrue(all(ok(i, u, c, x) for i in ids))
