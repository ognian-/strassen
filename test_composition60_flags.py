"""Independent tests for the two meanings of a visible cancellation."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixty import flags

ROOT = Path(__file__).parent / "artifacts" / "campaign60"


class TestOrder(unittest.TestCase):
    def test_branch(self):
        old, new = flags.clients()
        self.assertEqual(old["menus"], [(0, 1), (0, 2)])
        self.assertEqual(new["menus"], [(0, 1), (0, 2), (1, 3)])
        for data in (old, new):
            self.assertFalse(any((a, b) == (0, 2) for a, b, n in data["locked"]))
        v = flags.binding(4, [(0, 1), (0, 2), (1, 3), (2, 3)])
        self.assertEqual(v["menus"], [(0, 3), (1, 2)])

    def test_four(self):
        x = flags.blocks((4,))
        self.assertEqual([x["degree"], x["leading"], x["local"]["2"]], [2, 2, 4])
        self.assertEqual(flags.blocks((2, 1, 1, 1))["interleave"], [1, 2])

    def test_integral_family(self):
        data = json.loads((ROOT / "flags.json").read_text())
        self.assertEqual(len(data["partitions"]), 28)
        for t in data["partitions"]:
            self.assertEqual(t["degree"] + t["interleave"][0], sum(t["sizes"]) // 2)
            self.assertEqual(t["minimum_marks"], sum(m // 2 for m in t["sizes"]))


class TestPositive(unittest.TestCase):
    def test_direct_match(self):
        for k, n in [(2, 3), (2, 7), (3, 11), (4, 15)]:
            # Visible solution has exactly one route to every site.
            q = flags.geometric(n)
            r = flags.geometric(n, k)
            self.assertEqual(flags.mul(q, flags.geometric(k, n)), [1] * (k * n))
            self.assertEqual(flags.mul(r, flags.geometric(k)), [1] * (k * n))
            self.assertFalse(flags.divides(q, k))

    def test_translate(self):
        for k, n in [(2, 7), (3, 11), (4, 13)]:
            shape = [0] * (2 * n + 1)
            shape[0] = shape[2 * n] = shape[n - 1] = shape[n + 1] = 1
            shape[n] = -1
            q = flags.mul(shape, flags.geometric(k))
            self.assertEqual(sum(q), 3 * k)
            self.assertTrue(flags.divides(flags.mul(q, flags.geometric(k, n)), k))
            self.assertFalse(flags.divides(q, k))
            self.assertFalse(any(flags.remainder(q, k)))
            self.assertEqual(min(sum(shape[i::k]) for i in range(k)), -1)

    def test_six_is_needed(self):
        # For step seven try one or two distinct negative positions and
        # total signed mass two, allowing all unit placements on 15 sites.
        for m in (1, 2):
            for plus in combinations(range(15), m + 2):
                for minus in combinations(set(range(15)) - set(plus), m):
                    v = [int(i in plus) - int(i in minus) for i in range(15)]
                    if (
                        all(v[i] + v[i + 1] >= 0 for i in range(14))
                        and v[0] >= 0
                        and v[14] >= 0
                    ):
                        self.assertLess(min(flags.mul(flags.geometric(2, 7), v)), 0)
