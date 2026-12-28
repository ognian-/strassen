"""Audit the nonmonotone loans against independent address traces."""

import unittest
from itertools import pairwise

from composition.fiftyfour._borrow import Routes
from composition.fiftysix._carried import replay
from composition.fiftysix.gateproof import bits
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class Four(unittest.TestCase):
    def test_returning_a_loan(self):
        P, L = sources()
        B = Routes(P, L[0])
        for (c, d), (path, relay) in past(56, "fourcarry")[0]["examples"]:
            self.assertTrue(any(x[3] and not y[3] for x, y in pairwise(path)))
            h = path[0][0]
            self.assertEqual((path[-1][0], path[-1][1]), (h, P[h]))
            self.assertEqual(path[1][0:2], relay[1][0:2])
            self.assertEqual(path[2][0:2], relay[2][0:2])
            q, t = replay(B, [r[:2] for r in relay], True)
            self.assertEqual((q, t), (d, relay))
            self.assertLessEqual(d, c)

    def test_special_first_writes(self):
        P, L = sources()
        for B, report in zip(
            (Routes(P, F) for F in L), past(56, "fourcarry"), strict=True
        ):
            rows = set()
            for v, m in B.H.items():
                if v in P or not m & bits(73, 119, 189, 149, 164):
                    continue
                for h in range(83):
                    s = 0
                    for i, p in enumerate(P):
                        s |= B.H[p] if h != i else m
                    if B.initial & ~s:
                        continue
                    self.assertLess(h, 81)
                    rows.add((h, m))
            self.assertEqual(rows, {(h, bits(*m)) for h, m in report["first"]})
