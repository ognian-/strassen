"""Reinsert the recorded 506 planar circuits and check independent prices."""

import unittest

from composition.fiftyfive import pricecut
from composition.fiftyfour import _signed as s
from composition.fiftysix import paidbase as b
from composition.fortyseven.common import past


class PaidBaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.par, cls.w, cls.blocks, cls.fixed = b.instance()
        cls.proof = past(56, "paidbase")

    def test_subsequences(self):
        for case in self.proof["minimum"]:
            for trace in case["rows"]:
                removed = set(trace["deleted"])
                if case["original_required"]:
                    self.assertFalse(removed & self.fixed)
                chosen = [z for j, z in enumerate(self.w) if j not in removed]
                self.assertEqual(len(chosen), 2 * case["joins"])
                self.assertEqual(s.ledger(chosen), {})
                for key in ["free", "keep"]:
                    result = trace[key]
                    omit = {j for a, k in result["hide"] for j in range(a, k)}
                    base = [z for j, z in enumerate(chosen) if j not in omit]
                    proof = s.history(*self.par, chosen, dict(result["hide"]))
                    self.assertTrue(
                        all(len(item[-1]) <= 2 for item in proof["records"])
                    )
                    self.assertEqual(
                        s.history(*self.par, base)["slots"], proof["slots"]
                    )
                    self.assertEqual(len(base), 2 * result["base"])
                    self.assertEqual(b.charge(base), 0)
                    self.assertEqual(s.balances(s.ledger(base)), result["defect"])

    def test_projection(self):
        v = s.source()[506]
        for flags, n, charge, counts in self.proof["charges"]:
            self.assertEqual(n, 31 + flags[0] * 14 + flags[1] * 8)
            self.assertEqual(charge, 1)
            self.assertTrue(all(u[1] == 0 for u in counts))
        self.assertEqual(b.charge(v), 1)

    def test_minimum(self):
        for strict in (False, True):
            self.assertEqual(pricecut.delete(self.par, self.w, strict)[2], 346)
