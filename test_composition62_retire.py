"""Sharp binary cap control and physical reissue identities."""

import json
import unittest
from functools import reduce
from itertools import combinations
from math import comb
from operator import xor

from composition.sixtytwo.retire import ROOT, read


class TestRetire(unittest.TestCase):
    def test_identity(self):
        for suffix, p in [("", 2), ("_advanced", 3)]:
            a = json.loads((ROOT / f"campaign62/retire{suffix}.json").read_text())
            x, y = a["positive"]
            z = a["negative"]
            self.assertEqual(
                read(a["old"][1:]),
                [s + t - u for s, t, u in zip(read(x), read(y), read(z), strict=True)],
            )
            self.assertEqual(a["without_last"][-1], p)
            self.assertEqual(a["triple_count"], comb(81, 3))
            self.assertEqual(
                a["height"], 2 * a["section"] + 256 * 45 * a["section"] * a["peak"] ** 4
            )

    def test_affine(self):
        words = [128 + x for x in [*range(72), 72, 73, 74, 76, 80, 87]]
        self.assertEqual(reduce(xor, words), 0)
        self.assertEqual(len(set(words)), 78)
        self.assertEqual(
            min(sum((w & m).bit_count() % 2 for w in words) for m in range(1, 256)), 14
        )
        self.assertTrue(all(x ^ y not in words for x, y in combinations(words, 2)))

    def test_circuit(self):
        c = {1, 2, 4, 8, 15}
        self.assertEqual({a ^ b for a in c for b in c}, set(range(16)) - c)
        full = [(t << 4) + q for q in c for t in range(16)]
        self.assertEqual(reduce(xor, full), 0)
        self.assertTrue(all(x ^ y for x, y in combinations(full, 2)))
