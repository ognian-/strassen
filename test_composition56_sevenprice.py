"""Audit the register winner on all input pairs and check the new score order."""

from unittest import TestCase

import test_composition56_twoslots as earlier
from composition.fiftyfour.common import past
from composition.fiftyfour.release import unpack


class TestPrices(TestCase):
    def test_switch(self):
        T = past(56, "sevenprice")
        self.assertEqual([min(v) for v in zip(*T["scores"], strict=True)], [44, 34, 34])
        self.assertEqual(len(T["cost"]), 138)
        self.assertEqual(
            [(i, c) for i, _, _, c in T["cost"] if c <= 44], [(26, 44), (51, 44)]
        )
        self.assertEqual(T["scores"][51], [52, 35, 35])
        self.assertEqual(T["witness"][:3], [27, 2, 23])
        W = [unpack(q) for d, *q in past(56, "sevenlabels")["packed"] if d == 7]
        earlier.TestTwoSlots.check_order(self, T, W[51], 44)
