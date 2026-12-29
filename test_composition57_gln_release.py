"""Independent finite tests for the actual status table and the cofiber lifts."""

import unittest
from itertools import permutations

from composition.lvii_pilot.gln import release as r


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.h = {7, 24, 36, 44, 56, 60}

    def test_exact_boolean_polynomial(self):
        mob = r.moebius(self.h, 6)
        for mask in range(64):
            self.assertEqual(
                sum(m for s, m in enumerate(mob) if s & mask == s), int(mask in self.h)
            )
        self.assertEqual(
            [s for s, c in enumerate(mob) if c and s.bit_count() >= 5], [47, 61, 62]
        )
        sym = [
            p
            for p in permutations(range(6))
            if {sum(1 << p[i] for i in range(6) if s >> i & 1) for s in self.h}
            == self.h
        ]
        self.assertEqual(sym, [tuple(range(6)), r.SWAP])
        self.assertEqual([r.trace(self.h, p) for p in sym], [0, -2])
        self.assertEqual([r.trace(self.h, p, False) for p in sym], [0, 0])

    def test_orders_and_depth(self):
        self.assertEqual(r.cost(self.h, 6)["minimum"], 6)
        self.assertEqual(r.variation(self.h, 6), {"0": 524, "2": 188, "4": 8})
        self.assertEqual(r.cost(r.diagonal(self.h, r.SWAP), 5)["minimum"], 5)

    def test_chain_alternation(self):
        all_masks = set(range(16))
        D = r.columns(all_masks, 4, r.edges(all_masks, 4))
        for col in D.values():
            self.assertFalse(r.apply_d(col, D))
        for p in permutations(range(4)):
            self.assertTrue(r.chain_map(all_masks, p, D))
            self.assertFalse(r.trace(all_masks, p))
        self.assertEqual(r.trace(all_masks, (1, 0, 3, 2), False), 4)
        self.assertFalse(any(r.betti(all_masks, 4, D)))
        bad = r.columns(self.h, 6, r.edges(self.h, 6))
        self.assertEqual(
            [
                (i, r.apply_d(bad[i], bad))
                for i in sorted(self.h)
                if r.apply_d(bad[i], bad)
            ],
            [(24, {60: -1}), (36, {60: 1})],
        )
        cases = r.shuffles(self.h)["all"]
        for c in cases:
            self.assertEqual(sum(c["betti"]), 6 - 2 * len({y for x, y in c["arrows"]}))
            self.assertEqual(sum(c["minus"]), sum(c["betti"]) - 1)
        self.assertEqual(len(cases), 9)


if __name__ == "__main__":
    unittest.main()
