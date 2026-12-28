"""A challenged public service and a legal alternate realization."""

import unittest
from itertools import product

from composition.fiftyfour._borrow import Routes
from composition.fiftysix.carrypair import protect
from composition.fiftysix.gateproof import bits
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class PairTransformation(unittest.TestCase):
    def test_private_expiry_repair(self):
        for a, b in past(56, "carrypair")[1]["traces"]:
            self.assertTrue(any(x[3] for x in a))
            self.assertFalse(any(x[3] for x in b))
            self.assertEqual(a[-1][2:], b[-1][2:])
            self.assertTrue(all(u[2] >= v[2] for u, v in zip(a, b, strict=True)))

    def test_long_chain_with_consecutive_public_recoveries(self):
        P, L = sources()
        B = Routes(P, L[1])
        fresh = [B.unused[bits(x)][0] for x in [73, 119, 189, 101, 116, 107, 146]]
        u, v, w, a, b, c, d = fresh
        path = [[60, u], [65, a], [60, v], [65, w], [60, b], [65, u], [60, c], [65, d]]
        x, y = protect(B, path)
        self.assertTrue(sum(1 for t in x if t[3]) >= 3)
        self.assertFalse(any(t[3] for t in y))
        self.assertEqual(x[-2][0:2], y[-2][0:2])
        self.assertEqual(x[-1], y[-1])

    def test_paid_expiry_from_two_entangled_masks(self):
        P, L = sources()
        B = Routes(P, L[1])
        for a, b in product([(119,), (40, 119, 177)], [(189,), (43, 124, 189)]):
            for x, y in [(60, 65), (65, 60)]:
                path = [
                    [x, B.unused[bits(*a)][0]],
                    [y, B.unused[bits(*b)][0]],
                    [x, B.unused[bits(101)][0]],
                ]
                A, C = protect(B, path)
                self.assertEqual([z[3] for z in A], [False, True, False])
                self.assertTrue(all(not z[3] for z in C))
