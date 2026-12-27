from itertools import combinations
from unittest import TestCase

from gmpy2 import mpq as Q

from composition.fiftyfive import clockwall as C
from composition.fiftyfive._driftwall import FAM


def gap(j, q, h, changes):
    rows = C.jobs()[j]
    A = []
    B = []
    for i, (x, y, z) in enumerate(rows):
        B.append(abs(x + h * y))
        A.append(abs(x + h * (y + q * z * (1 + changes.get(i, 0)))))
    return sorted(A)[-5] * max(B) - max(A) * sorted(B)[-5]


class ClockWall(TestCase):
    def test_literal_barrier(self):
        for s in (Q(".277"), Q(".28"), Q(".29")):
            h = C.cutoff(s, False)
            for q in (Q(1, 2), Q(1, 10), Q(256877, 532469), Q(1)):
                for j in FAM:
                    self.assertGreaterEqual(gap(j, q, h, {20: -s}), 0)
            q = Q(256877, 532469)
            self.assertLess(gap(58, q, h - Q("1e-18"), {20: -s}), 0)
            self.assertGreater(gap(58, q, h + Q("1e-18"), {20: -s}), 0)

    def test_private_before_barrier(self):
        q = Q(256877, 532469)
        for s in (Q(".264"), Q(".276")):
            a, b = C.newradius(q, 0, s)
            for i in (18, 22):
                self.assertLess(gap(i, q, a, {20: -s}), 0)
                self.assertGreater(gap(i, q, b, {20: -s}), 0)
            self.assertLess(gap(6, q, b, {20: -s}), 0)

    def test_no_binary_partition(self):
        # Three mutually incompatible states at the informed value.
        for n in (532468, 532469):
            s = Q(".264")
            groups = ((8, 9), (9, 20), (8, 20))
            goal = min(C.score(C.quote(n, g), g, s) for g in groups)
            for u, v in combinations(groups, 2):
                q = min(C.quote(n, u), C.quote(n, v))
                self.assertLess(min(C.score(q, g, s) for g in (u, v)), goal)
