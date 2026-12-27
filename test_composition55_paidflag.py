"""Reweight every policy directly on joint pass and zero atoms."""

import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

from composition.fiftyfive import paidflag as p
from composition.fiftyfour.chartmasks import subsets


class PaidFlag(unittest.TestCase):
    def test_policy(self):
        laws = {}
        for k in sorted(range(128), key=int.bit_count, reverse=True):
            if len(p.basis(p.units(k))) != k.bit_count() + 1:
                continue
            at_least = subsets([p.population(i, k, 0) for i in range(128)])
            for v, l in laws.items():
                if v & k == k:
                    at_least = [x - y for x, y in zip(at_least, l)]
            self.assertGreaterEqual(min(at_least), 0)
            laws[k] = at_least
        self.assertEqual(len(laws), 16)
        self.assertEqual(sum(sum(row) for row in laws.values()), 2**36)
        obj = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/paidflag.json").read_text()
        )
        pts = [(x, y, Q(s)) for x, y, s in obj["frontier"]]
        self.assertEqual(p.frontier((0, 0, 0)), pts)
        for fee, _, pairs in obj["adaptive"]:
            table = {tuple(key): v for key, v in pairs}
            a = b = 0
            for k, row in laws.items():
                for m, n in enumerate(row):
                    if n == 0:
                        continue
                    x, y, ok = p.charge(table, m, k)
                    self.assertEqual(ok, m == 127)
                    a += n * x
                    b += n * y
            self.assertEqual(a + b * Q(fee), min(x + y * Q(fee) for x, y, _ in pts))

    def test_boundary(self):
        answers = p.frontier((0, 0, 0))
        self.assertEqual(answers[-1], (71823655907, 0, Q(5233, 187489)))
        self.assertEqual(len(answers), 11)
