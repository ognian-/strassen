"""Whole-cell adversary, spectral calibration and binary date panels."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path

from composition.fiftysix import lagcell as c


class TestLag(unittest.TestCase):
    def test_pulse(self):
        D = json.loads(
            (Path(__file__).parent / "artifacts/campaign56/lagcell.json").read_text()
        )
        for name, (rows, origin, repairs) in D.items():
            self.assertEqual(len(origin), 2)
            for s, L in zip([1, -1], origin, strict=True):
                self.assertEqual(len(L), 6)
                self.assertEqual({(a, s * b) for i, w, (a, b) in L}, {(-6, 3), (0, 6)})
                self.assertEqual(len({(w[0], b) for i, w, (a, b) in L}), 6)
            self.assertEqual(repairs[0], repairs[1])
            self.assertEqual(repairs[2], repairs[3])
            for i, (cuts, options) in enumerate(repairs):
                expected = 1 + (name == "based") + (i >= 2)
                self.assertTrue(all(m.bit_count() == expected for m in options))
                self.assertTrue(all(m & w for m in options for w in cuts))
                for T in combinations(range(27), expected - 1):
                    self.assertTrue(any(not w & sum(1 << j for j in T) for w in cuts))
            self.assertTrue(
                all(sum(n for a, b, n in stats) == 1076 for mode, stats, w in rows)
            )
        tan = Q(1, 2)
        self.assertEqual(6, 3 + 6 * tan)

    def test_cover(self):
        for Qs in [(3, 6), (7,), (11, 6), (15, 5, 10), (1, 3)]:
            v = c.survive(Qs)
            brute = []
            for row in product(range(3), repeat=4):
                if all(
                    sum(row[i] for i in range(4) if i != lost and q >> i & 1) >= 2
                    for lost in range(4)
                    for q in Qs
                ):
                    brute.append(sum(row))
            self.assertEqual(v[1], min(brute, default=-1))
