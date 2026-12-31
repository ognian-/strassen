"""Independent checks for recorded masks, starts and annihilators."""

from functools import reduce
from itertools import combinations
from operator import xor
from unittest import TestCase

from composition.fiftyseven.movement import read


class TestRingshift(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = read("ringshift", 59)

    def test_calendar(self):
        for item in self.R["north"]:
            self.assertEqual(len(item["rows"]), 125)
            for _, F, _, m in item["rows"]:
                self.assertTrue(not m or m & item["roots"])
                self.assertTrue(all(x & y not in (x, y) for x, y in combinations(F, 2)))
            self.assertGreaterEqual(item["blind"][0], item["mean"])
        r = self.R["receiver"]["cases"][0]
        self.assertEqual(r[3], [0] * 15 + [1])
        self.assertEqual(r[4:6], [18, 24])
        self.assertEqual(r[6], [1, 3, 4, 8, 13])

    def test_guard(self):
        p = self.R["physical"]
        self.assertEqual(len(p["table"]), 228)
        self.assertEqual(p["grouped"][2], [3, 21])
        self.assertEqual(p["grouped"][-1], [31, 69])
        self.assertEqual([m for m, x in p["grouped"] if x > 64], [27, 31])
        self.assertEqual(sum(m[2] != m[3] | m[4] for _, m in p["table"]), 80)
        for w, M in p["table"]:
            self.assertFalse(M[1] & ~M[0])
            self.assertFalse(M[0] & ~M[2])
        for w, v, i, (A, B, R, L) in p["samples"]:
            self.assertEqual(R, L[0])
            self.assertEqual([x % 4 for x in L], w + v)
            for _ in range(10):
                self.assertEqual(A % 2, B % 2)
                self.assertEqual(A % 2, 1)
                A = (3 * A + 1) // 2
                B = (3 * B + 1) // 2
            self.assertEqual(B - A, 59049)

    def test_obstruction(self):
        r = self.R["switches"]
        self.assertEqual(len(r["obstructions"]), 20)
        masks = [j for j in range(2048) if j.bit_count() <= 4]
        for c, A, tests in r["obstructions"]:
            w = [c, *r["word"]]
            self.assertEqual(
                (1 + sum(x << i for i, x in enumerate(w) if A >> i & 1)) % 512, 0
            )
            v, t = tests[-1]
            word = int(t, 16)
            I = [i for i in range(1024) if word >> i & 1]
            self.assertEqual(v, reduce(xor, I))
            Y = [sum(x << j for j, x in enumerate(w) if a >> j & 1) for a in I]
            self.assertFalse(any(sum((y & m) == m for y in Y) % 2 for m in masks))

    def test_projection(self):
        for j, s in enumerate(self.R["projections"]):
            self.assertEqual(s[-1][1], [12930, 16126][j])
            for i, base, before, pruned, after in s:
                self.assertEqual(before - pruned, after)
                self.assertLessEqual(before, base)
