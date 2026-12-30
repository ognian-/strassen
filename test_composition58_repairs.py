"""Independent integral replay of repairs and local braid information."""

import unittest
from collections import Counter

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfive.oddmotion import mask, rows
from composition.fortyseven.common import past


class TestBoards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sites, X, _, _ = rows(8)
        cls.rows = {mask(t): tuple(map(int, v)) for t, v in zip(sites, X, strict=True)}

    def route(self, word, limit):
        p = list(range(16))
        readings = []
        for i in word:
            if i < 0:
                break
            p[i], p[i + 1] = p[i + 1], p[i]
            self.assertLessEqual(
                sum(a > b for j, a in enumerate(p) for b in p[j + 1 :]), limit
            )
            readings.append(self.rows[mask((p + p)[i + 1 : i + 9])])
        return p, readings

    def test_repairs(self):
        old = past(57, "erased")
        for doc in past(58, "repairs"):
            ref = old["ends"][doc["order"] - 1]
            bills = [len(t[1]) for t in ref["costs"]]
            self.assertEqual(len(doc["pairs"]), 1)
            for i, (_, _, menu, pack) in enumerate(doc["levels"]):
                self.assertEqual(len(menu), len(pack))
                self.assertEqual(len(menu), doc["minima"][i])
            banks = (
                [[list(range(1, 6)), doc["minima"], None, doc["joint"]]]
                if doc["joint"]
                else doc["other_dates"]
            )
            verified = set()
            for dates, prices, _, paths in banks:
                self.assertEqual(
                    [len({tuple(p[:d]) for p, _ in paths}) for d in dates], prices
                )
                self.assertEqual(
                    {i for _, ids in paths for i in ids}, set(range(-1, 30))
                )
                for p, ids in paths:
                    _, log = self.route(ref["word"] + p, 13)
                    for i in ids:
                        self.assertEqual(len(log) - 32, bills[i + 1])
                        key = (tuple(p), i)
                        if key in verified:
                            continue
                        verified.add(key)
                        pos = ref["dates"].index(i)
                        kept = log[:pos] + log[pos + 1 :]
                        self.assertEqual(
                            hermite_normal_form(Matrix(kept).T), Matrix.eye(30)
                        )

    def test_braid(self):
        signs = Counter()
        for case in past(58, "resets"):
            w = case["source"]
            p, readings = self.route(w, case["peak"])
            self.assertEqual(p, list(range(16)))
            for _, residual, cert in case["changed"]:
                i, j, r, t, *rest = cert
                others = readings.copy()
                others.remove(self.rows[i])
                if r == 29:
                    [f] = rest

                    def charge(row, f=f):
                        return sum(a * b for a, b in zip(row, f, strict=True))

                    self.assertFalse(any(charge(row) for row in others))
                    self.assertEqual(charge(self.rows[i]), 1)
                    self.assertEqual(charge(self.rows[j]), t)
                    self.assertEqual(residual[0], 29 + int(t != 0))
                    signs[t] += 1
                else:
                    self.assertEqual(
                        hermite_normal_form(Matrix(others).T), Matrix.eye(30)
                    )
        self.assertEqual(signs, {0: 14, 3: 1, -3: 1})
