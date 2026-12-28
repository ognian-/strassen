"""Charge incoming physical words, duplicating the seed when masked."""

import unittest
from collections import Counter

from composition.fiftysix.idleclocks import ideals
from composition.fortyseven.common import past


class Cycle(unittest.TestCase):
    def test_routes(self):
        D = past(56, "cycleprice")["proof"]
        W = D["codes"]
        self.assertEqual(len(set(W.values())), 126)
        bills = []
        for d, words in enumerate(ideals()[0][1:], 1):
            charge = 0
            masks = {}
            fees = Counter()
            for u in words:
                for z in [0, 1]:
                    route = u.translate(str.maketrans("il", "li")) if z else u
                    code = 0
                    bill = 0
                    for j in range(1, d + 1):
                        S = set(route[:j]) - {"f"}
                        if "o" in S:
                            S -= set("ko")
                        y = W["".join(sorted(S))]
                        bill += (code ^ y).bit_count()
                        code = y
                    charge += bill
                    m = tuple(sorted(route)) + (z if "a" not in route else -1,)
                    masks.setdefault(code, set()).add(m)
                    fees[code] = max(fees[code], bill)
            self.assertLessEqual(max(map(len, masks.values())), 2)
            self.assertLessEqual(
                max(fees[c] + 8 * (len(v) - 1) for c, v in masks.items()), 12
            )
            bills.append(charge)
        self.assertEqual(sum(bills), D["total"])
        self.assertEqual(D["total"], 14105)
