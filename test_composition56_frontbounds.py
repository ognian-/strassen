"""Cross-check disjoint endpoint families before summing frontier guarantees."""

import unittest
from collections import Counter

from composition.fiftyfour._borrow import Routes
from composition.fiftysix.frontbounds import unavailable
from composition.fiftysix.gateproof import bits
from composition.fiftysix.transfercuts import selected
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class Frontiers(unittest.TestCase):
    def test_unavailable_group(self):
        P, L = sources()
        B = Routes(P, L[1])
        C = bits(73, 119, 189)
        self.assertEqual(B.H[P[71]], C)
        # In a floor calendar the other requests cannot connect the
        # component of 71 to an owner outside it.
        for m in set(B.H.values()):
            if m & C and not m & ~B.initial:
                self.assertEqual(m & C, m)
        prices = past(55, "longdates")[1]
        loss = Counter()
        guaranteed = 0
        for row, token in zip(selected(B, 1), prices["codes"], strict=True):
            i, j, a, b, d, p, f, n, z = row
            if 71 not in (i, j):
                continue
            self.assertFalse(f)
            self.assertIn(71, (a, b))
            loss[d] += n
            if p == 95:
                # The last date for this component changed. In particular
                # moving the address earlier cannot leave C on 71 too.
                if 71 == j:
                    self.assertFalse(z & C)
                else:
                    self.assertEqual(z, C)
            if d == 5:
                self.assertGreater(p, 95)
            elif p == 95:
                self.assertNotEqual(token, "A")
                guaranteed += n * (token == "B")
            else:
                guaranteed += n * (ord(token) - ord("A") == p - 95)
        self.assertEqual(
            sorted(loss.items()),
            [tuple(r) for r in past(56, "fivecarry")[1]["distances"]],
        )
        self.assertEqual(guaranteed, 3207)
        with self.assertRaises(ValueError):
            unavailable(B, 1, {"codes": prices["codes"][:-1]})

    def test_disjoint_totals(self):
        out = past(56, "frontbounds")
        for g, row in enumerate(out["by_plan"]):
            N, D, q, lost, stop, extra, joint, ordinary, protected = row
            history = past(55, "longdates")[g]["fees"]
            self.assertEqual(N, sum(m for _, m in history))
            short = past(56, "fourcarry")[g]
            fifth = past(56, "fivecarry")[g]
            self.assertEqual(D, short["short"] + fifth["five"])
            pre = past(56, "cutwitness")[g]["both"]
            self.assertEqual(
                ordinary,
                pre
                + q
                + 1
                + sum(
                    n for (_, c), n in past(56, "transfercuts")[g]["closed"] if c == 96
                ),
            )
            self.assertEqual(joint, pre + fifth["floor"] + stop + 1 + extra)
            self.assertEqual(
                protected - joint, lost - extra - fifth["lost_floor"] + int(g == 0)
            )
            self.assertLessEqual(joint, min(ordinary, protected))
        self.assertEqual(
            out["totals"], [sum(col) for col in zip(*out["by_plan"], strict=True)]
        )
        self.assertEqual(out["totals"][-3:], [27903032, 27921824, 27906420])
