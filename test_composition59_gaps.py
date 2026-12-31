"""Independent damaged clocks, exhaustive through ten dates and at selected late masks."""

import json
from collections import Counter
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine.gaps import INFTY, UNIVERSE, allowance, loss, witness
from composition.fiftynine.together import masks


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


class TestGaps(TestCase):
    def test_short(self):
        for n in range(1, 11):
            small = [min((m & w).bit_count() for m in masks()) for w in range(1 << n)]
            for h in range(1 << n):
                a = min(
                    (
                        n - w.bit_count()
                        for w, d in enumerate(small)
                        if (h & w).bit_count() < d
                    ),
                    default=None,
                )
                self.assertEqual(allowance(h, n), a)
                if a is not None:
                    self.assertEqual(len(witness(h, n)), a)

    def test_dates(self):
        table = data("holelaw")
        D = Counter()
        for k, r, count, h, t in table:
            D[r] += count
            self.assertEqual(loss(h), (k, r))
            if k == INFTY:
                self.assertTrue(any(h & m == m for m in masks()))
                continue
            self.assertEqual(len(set(t)), k)
            s = ((1 << r) - 1) ^ sum(1 << (i - 1) for i in t)
            self.assertLess(
                ((h | (h << 30)) & s).bit_count(),
                min(((m | (m << 30)) & s).bit_count() for m in masks()),
            )
        self.assertEqual(sum(D.values()), 1 << 30)
        self.assertEqual((D[0], max(D), D[46]), (4168, 46, 59))
        self.assertEqual(sum(z for k, z in D.items() if k > 30), 785340)
        h = UNIVERSE ^ sum(1 << (j - 1) for j in [2, 4, 8, 10, 14, 15, 16, 30])
        self.assertEqual(loss(h), (6, 46))
        self.assertEqual(witness(h, 46), [5, 20, 22, 25, 26, 28])
        self.assertEqual(allowance(h, 30), 8)

    def test_prices(self):
        expected = [
            [[0, 8], [2, 10], [12, 11]],
            [[0, 8], [2, 10], [12, 11]],
            [[0, 8], [2, 10], [12, 12]],
            [[0, 8], [2, 10], [4, 11], [8, 12], [12, 15]],
            [[0, 14], [8, 16]],
            [[0, 14], [8, 16]],
            [[0, 14], [5, 16], [14, 18]],
            [[0, 16], [5, 18], [8, 22]],
        ]
        for tab, c in zip(data("gaps"), expected, strict=True):
            prev = 0
            q = []
            for d, k, v, h in tab["passes"]:
                self.assertEqual(k, sum(v))
                self.assertGreaterEqual(min(v), tab["low"])
                self.assertEqual(sorted(x for s in h for x in s), list(range(9)))
                self.assertLessEqual(len(h), tab["names"])
                if k != prev:
                    q.append([d, k])
                prev = k
            self.assertEqual(q, c)
            for d, proof in tab["lower"]:
                for i, j, row, D in proof:
                    # Even if the products differ on every unspecified
                    # residue the omitted dates are still affordable.
                    rival = UNIVERSE ^ sum(1 << k for k in D)
                    self.assertLessEqual(loss(rival)[0], d)
        a = data("returngaps")
        self.assertEqual(sum(n for k, t, n in a["seen"]), 402)
        self.assertEqual(max(t for k, t, n in a["seen"]), 33)
        self.assertEqual(max(t["last_edge"] for t in a["results"]), 18)
