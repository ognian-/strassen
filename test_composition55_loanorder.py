"""Small independent witnesses for the signed repair order graph."""

import json
import unittest

from composition.fiftyfive import loanorder as q
from composition.fiftyfour import _signed as s
from composition.fortyseven.common import past


class LoanOrders(unittest.TestCase):
    def test_middle_loan(self):
        data = json.loads(s.FILE.read_text())
        key = "539"
        P = s.from_inputs(past(54, "stock")["inputs"], 539)
        W = s.insert(s.source()[539], data["circuits"][key], data["pairs"])[0]
        g = next(
            t
            for t in past(54, "signedorder")["words"][key]["groups"]
            if len(t["classes"]) == 2
        )
        Y = W[g["start"] : g["start"] + g["length"]]
        slot = s.history(*P, W)["slots"][g["start"]]
        cases = q.enlarge(Y, slot, P[2], g)
        self.assertEqual([u[-1] for u in cases], [[0, 1, 3], [0, 2, 3]])
        self.assertEqual([u[3] for u in cases], [3, 3])

    def test_cross_date(self):
        data = json.loads(s.FILE.read_text())
        P = s.from_inputs(past(54, "stock")["inputs"], 507)
        _, moves = q.relocations(
            s.source()[507], P, data["circuits"]["507"], data["pairs"]
        )
        self.assertEqual(
            [(i, x, y) for i, x, y, *_ in moves], [(2, 40, 39), (2, 40, 44)]
        )
