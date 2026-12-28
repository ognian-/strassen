"""Enumerate the complete small endpoint transcript and verify a nonunique case."""

import unittest
from itertools import product

from composition.fiftyfour.common import past
from composition.fiftysix.endletters import infer, solve


class Literal(unittest.TestCase):
    def test_partial(self):
        for z in past(56, "endletters"):
            for f in z:
                k = f["lengths"][3]
                self.assertTrue(
                    len(f["totals"]) <= 2 or (3 * k - 1) // 8 == (3 * k - 2) // 8
                )
        for r in past(56, "endletters")[0]:
            h = r["lengths"]
            v = bytes.fromhex(r["directory"])
            t = r["raw_words"]
            ref = infer(h, v, r["body_words"], (1 << t) - 1)[0]
            options = [t] * (len(ref) + 1)
            for s in range(1 << t):
                row, *_ = infer(h, v, r["body_words"], s)
                for i in range(len(ref) + 1):
                    if ref[:i] == row[:i]:
                        options[i] = min(options[i], s.bit_count())
            self.assertEqual(options, [z.bit_count() for z in r["masks"]])

    def test_swaps(self):
        # Three equal descriptor rows, with one mandatory long whose index is unspecified.
        r = solve(1, 2, [[1, 2, 2, 0], [2, 2, 2, 0], [1, 2, 2, 0]])
        self.assertIn("open", r)

    def test_hidden(self):
        for a, b in product([1, 4], [12, 40]):
            P = [[b, 1, 1, 0], [a, 1, 1, 0], [a, 1, 1, 0]]
            r = solve(a, b, P)
            n = sum(s[0] for s in P)
            self.assertIn(1, r["totals"])
            self.assertEqual(r["lengths"][2], n)
