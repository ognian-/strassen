"""Small physical departures from, and returns to, a private service."""

import unittest
from itertools import pairwise

from composition.fiftyfour._borrow import Routes
from composition.fiftysix._carried import replay
from composition.fiftysix.gateproof import bits
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class FifthStep(unittest.TestCase):
    def setUp(self):
        self.P, L = sources()
        self.B = Routes(self.P, L[1])

    def new(self, h, *key):
        return [h, self.B.unused[bits(*key)][0]]

    def test_irreversible_vacancy(self):
        B = self.B
        owners = [m for x, m in B.H.items() if m >> 73 & 1 and x != self.P[71]]
        self.assertEqual(set(owners), {1 << 73})
        for x, y in [(60, 65), (65, 60)]:
            path = [
                self.new(x, 119),
                self.new(y, 189),
                self.new(71, 73),
                [x, self.P[71]],
                [y, self.P[y]],
            ]
            _v, out = replay(B, path, False)
            self.assertEqual([q[3] for q in out], [False, True, True, False, False])
            with self.assertRaises(AssertionError):
                replay(B, path, True)

    def test_first_release_of_11(self):
        p = [
            self.new(60, 40, 119, 177),
            self.new(65, 43, 124, 189),
            self.new(11, 70),
            [60, self.P[11]],
            [65, self.P[65]],
        ]
        x, h = replay(self.B, p, False)
        self.assertTrue(any(a[3] and not b[3] for a, b in pairwise(h)))
        p[0] = self.new(60, 177)
        y, q = replay(self.B, p, True)
        self.assertLessEqual(y, x)
        self.assertTrue(all(b[2] <= a[2] for a, b in zip(h, q, strict=True)))

    def test_counts(self):
        locked = past(56, "fivecarry")[1]
        self.assertEqual(sum(m for d, m in locked["distances"]), 6639)
        self.assertEqual(sum(m for _, rows in locked["frozen"] for _, m in rows), 6639)
        self.assertEqual(locked["five"] - locked["preserved"], 90)
