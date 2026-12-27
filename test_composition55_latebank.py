"""Recompute the delayed common-root frontier and inspect every physical script."""

import unittest

from composition.fiftyfive.latebank import compare
from composition.fiftyfour.common import old
from composition.fortyseven.common import past


class LateBank(unittest.TestCase):
    def test_front(self):
        h, i, w, c, E, _ = old("overlaps")["cases"][80]
        R = compare(h, i, w, c, E, (3, 6), 1, 5, 1)
        self.assertEqual([x[:2] for x in R[(3, 6), 0]], [(17, 1900)])
        self.assertEqual([x[:2] for x in R[(3, 6), 1]], [(17, 1976), (18, 1915)])
        for *_, X, Y in R[(3, 6), 1]:
            self.assertEqual(X[2][0], Y[2][0])

    def test_deadlines(self):
        r = past(55, "latebank")["fronts"]
        self.assertEqual(len(r), 936)
        self.assertEqual(
            sum(bool(v[3]) and v[4] == 6 and v[7][0][0] < v[8][0][0] for v in r), 12
        )
        for k, a, b, s, d, p, solo, joint, late in r:
            for p, q in (solo, joint), (joint, late):
                self.assertTrue(all(any(x <= u and y <= v for x, y in p) for u, v in q))
