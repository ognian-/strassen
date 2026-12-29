"""Independent correlations, exact interlacing and signed growth."""

import json
import unittest
from decimal import Decimal as D
from itertools import product
from pathlib import Path

from composition.fiftyseven import reflection as r
from composition.fiftyseven import ringidentity as t

ROOT = Path(__file__).parent / "artifacts" / "campaign57"


class Rings(unittest.TestCase):
    def test_reflection(self):
        for b, tail in ((2, 0), (10, 0), (4, 2)):
            x, y = r.arms(b, tail)
            q = len(x) // 4
            self.assertEqual(
                y, tuple(v - sum(x[i % q :: q]) // 2 for i, v in enumerate(x))
            )
            for key in (0, 1, 2, 7, q, 2 * q + 1):

                def ac(z, j=key):
                    return sum(v * z[i - j] for i, v in enumerate(z))

                self.assertEqual(ac(x), ac(y))
            a, z = r.obs(x), r.obs(y)
            self.assertEqual(a[:4], z[:4])
            self.assertEqual(a[4] - z[4], a[5] - z[5])
            self.assertEqual(a[4] - z[4], 4 * b - (5 if tail else 7))
            if not tail:
                r.match(r.stretch(x, 5, 1), r.stretch(y, 5, 1), 12)

    def test_finite_loss(self):
        seen = {}
        for u in product((-1, 1), repeat=12):
            d = tuple(r.power(u))
            m = r.obs(u)[4]
            seen.setdefault(d, set()).add(m)
        self.assertEqual(max(max(z) - min(z) for z in seen.values()), 1)

    def test_trace(self):
        for n in range(1, 8):
            for word in product((-1, 1), repeat=n):
                a, b, c, d = 1, 0, 0, 1
                for s in word:
                    if s == 1:
                        a, b, c, d = 2 * a + b, a + b, 2 * c + d, c + d
                    else:
                        a, b, c, d = a + b, a + 2 * b, c + d, c + 2 * d
                self.assertEqual(t.trace(word, 3, 6), a + d)

    def test_pressures(self):
        rows = json.loads((ROOT / "ringcompass.json").read_text())
        self.assertEqual(len(rows), 30)
        for n, mark, m, length, w, locked, _, gap, sgn, p, q in rows:
            self.assertEqual(length, 2 * n * m)
            self.assertEqual(sgn, -int(n != 10))
            self.assertEqual(gap < 0, n != 10)
            self.assertEqual(locked, n not in [12, 16])
            if mark and m == 5 and n == 32:
                self.assertTrue(D("-2e-35") < D(q) < D("-1e-35"))
        for d in json.loads((ROOT / "armlimits.json").read_text()).values():
            self.assertLess(abs(D(d["limits"][0]) - 3 * D(d["prior"])), D("2e-14"))
            for k, tail, width, e, o, steps in d["checks"]:
                self.assertTrue(all(D(s[2]) * (-1) ** width < 0 for s in steps))
                self.assertLess(abs(D(steps[-1][3]) - 1), D(".025"))
