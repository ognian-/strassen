"""Price every path at a specified rational point before choosing the controller."""

import unittest
from fractions import Fraction as F

from composition.fortyseven.common import past


def price(k, marks, R, W, P, t, u, h, control=False, previous=False):
    paid = (1, R, W, P, t, u, 0 if previous else u)
    rows = []
    for a, d, f, L, _ in ALL[k]:
        if a > marks or (control and f & 24 and (f & 7).bit_count() >= 2):
            continue
        if h + max(sum(x * y for x, y in zip(paid, v, strict=True)) for v in L) <= 18:
            rows.append(d)
    return min(rows, default=999)


ALL = past(56, "registerfee")["rules"]


class Continuum(unittest.TestCase):
    def test_strict(self):
        for latest in (False, True):
            for m, w, u, strict in [
                (1, F(1, 4), F(1, 4), True),
                (1, F(1, 2), F(1, 4), False),
                (3, 3, 0, True),
                (3, 3, F(1, 100), False),
                (3, F(3, 2), F(1, 100), True),
            ]:
                with self.subTest(latest=latest, marks=m):
                    x, y = [
                        price("drop", m, F(3, 2), w, 3, 0, u, 0, c, latest)
                        for c in (False, True)
                    ]
                    self.assertEqual(x < y, strict)

    def test_public_fee(self):
        for h, u in [(0, 0), (F(1, 100), 0), (0, F(1, 100))]:
            x, y = [price("full", 2, 1, 7, 0, 0, u, h, c) for c in (False, True)]
            if h + u == 0:
                self.assertEqual([x, y], [7, 999])
            else:
                self.assertEqual(x, y)
