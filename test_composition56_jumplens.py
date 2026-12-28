"""Check the two chord tests independently away from slab centers."""

import json
import unittest
from fractions import Fraction as Q

from composition.campaign56 import ARCHIVE
from composition.fiftyfour._parametric import active, other, test
from composition.fiftysix.jumplens import proposal, slab


class TestJump(unittest.TestCase):
    def test_middle(self):
        for i in range(41, 71):
            m = i / 4
            n, w = map(float, proposal(Q(i, 4)))
            A, B = [active(m, n, w, k) for k in "EJ"]
            self.assertLess(A["endpoint"], 0)
            self.assertGreater(B["opposite"], 0)
            _, P, R, S, *_ = B["U"]
            a, b = A["T"][1], B["T"][1]
            self.assertGreater(a, b)
            for x in A, B:
                self.assertLess(abs(x["root"]), 1e-10)

            def value(t, R=R, S=S, P=P):
                return (t - R[0]) * (S[0] - t) * test(other(t, R), other(t, S), P)

            for u in (0.1, 0.5, 0.75):
                lhs = value(a * u + b * (1 - u))
                rhs = u * (1 - u) * (a - b) ** 2 * test(R[0], S[0], P)
                self.assertGreater(lhs, 0)
                self.assertAlmostEqual(lhs, rhs, 13)

    def test_contact_neighborhoods(self):
        data = json.loads((ARCHIVE / "jumplens.json").read_text())
        self.assertEqual(len(data["events"]["centers"]), 2)
        for t, k in (("10.200184883221", 0), ("17.649818947352", 1)):
            proof = slab(Q(t), Q(1, 10**4))
            self.assertLess(proof[-1][k][1], 0)

    def test_bounds(self):
        data = json.loads((ARCHIVE / "jumplens.json").read_text())
        end = Q("10.2")
        for r in data["cover"]:
            self.assertEqual(Q(r["range"][0]), end)
            end = Q(r["range"][1])
            self.assertLess(r["contraction"], 10**10)
            self.assertGreater(min(r["guards"].values()), 0)
            self.assertGreater(min(x[0] for x in r["slopes"]), 0)
        self.assertEqual(end, Q("17.65"))
