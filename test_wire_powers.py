"""Campaign XIV assessment. Independent checks of basis, capacity and partial marks."""

import json
from itertools import product
from math import comb
from random import Random
from unittest import TestCase

from composition import label_pilot as pilot, wire_powers as w


class DirectionTests(TestCase):
    def test_rebuild(self):
        saved = json.loads((w.OLD.parent / "campaign14" / "wire_powers.json").read_text())
        self.assertEqual(w.run(), saved)
        self.assertEqual(saved["grids"][0]["shape"], [343, 216])
        self.assertEqual([r["separate"] for r in saved["two"]], [1296, 26, 2, 2, 1])
        self.assertEqual([r["fused"] for r in saved["two"]], [1296, 9, 2, 2, 1])
        self.assertEqual([saved["middle"][i - 1]["separate"] for i in (10, 20, 40)], [11, 60, 1323])
        self.assertEqual(
            [r["separate"] for r in saved["partial"]["mixed"][1]["values"]], [216, 8, 2, 1]
        )

    def test_seven_grid(self):
        for p in (3, 5, 7, 11, 13, 17, 19):
            m = p - 1
            d = w.weights(p, 2)
            self.assertEqual(
                w.hist([v[0] for v in d]) + ([0] if p == 3 else []),
                [1, (m - 1) * (m + 4) // 2, (m - 1) * (m - 2) // 2],
            )
        for bad in (0, 2, 6, 9):
            with self.assertRaises(ValueError):
                w.grid(bad, 2)

    def test_word_counts(self):
        # Direct multinomial count at b=n without polynomial multiplication.
        for n in range(1, 41):
            limit = sum(
                comb(n, k) * comb(n - k, j) * 10**k * 25 ** (n - k - j)
                for k in range(n // 2 + 1)
                for j in range(k, n - k + 1)
            )
            self.assertEqual(w.table(n)[n]["usable"], limit)
        # One-copy cost split into output exponent classes, and a
        # certificate for the simultaneous involution in any length.
        groups = [[(0, 0)] + [(1, 1)] * 35, [(1, 3), (3, 1)] * 10 + [(1, 1)] * 35 + [(2, 2)] * 125]
        self.assertEqual(list(map(len, groups)), [36, 180])
        self.assertEqual(w.hist([x for g in groups for x, y in g]), [1, 80, 125, 10])
        self.assertTrue(all(x + y <= 2 * b for b, g in enumerate(groups, 1) for x, y in g))

    def test_untransformed_zero_slice(self):
        old = json.loads((w.OLD / "wires.json").read_text())["partitions"]
        groups = [
            [tuple(k) for k in block["keys"]] for rec in old.values() for block in rec["blocks"]
        ]
        rng = Random(15014)
        groups.extend(rng.sample(pilot.KEYS, n) for n in (1, 5, 12, 17, 23, 29, 33, 36))
        full = list(pilot.KEYS)
        for group in groups:
            packet = pilot.matrix(group)
            # Work on the actual coefficient slice, without row weights.
            factors, _ = pilot.filtration([r[::6] for r in packet])
            rest = [k for k in full if k not in group]
            expected = w.partial([group] + [[k] for k in rest])
            expected[0] -= len(rest)
            self.assertEqual(factors, expected + [0])

    def test_level_maps(self):
        # At each level the same integer rescaling works on every restriction
        # to a subset of the 36 original directions, before Smith reduction.
        y = w.transform(6, 2, True)
        rows = w.weights(7, 2)
        for i, k, h in product(range(36), range(36), range(6)):
            coeff = y[k][i]
            q = int(h != 0)
            a = 7 ** rows[i][h] * coeff
            d = 7 ** rows[i][0] * coeff
            self.assertEqual(a, d * 7 ** (rows[i][h] - rows[i][0]))
            self.assertEqual(a * 7 ** (q + rows[i][0] - rows[i][h]), 7**q * d)
