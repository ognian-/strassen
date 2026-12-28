"""Literal signed leaf elimination on both 3-bank constructions."""

import json
import unittest
from pathlib import Path

from composition.fiftyfour._clauses import unpack_words
from composition.fiftysix.threebanks import components, worlds
from test_composition55_blindsuffix import decode


class TestSuffix(unittest.TestCase):
    def test_loss(self):
        W = worlds()
        data = json.loads(
            (Path(__file__).parent / "artifacts/campaign56/threebanks.json").read_text()
        )
        for m, k, N, G, size, t, s, h, blocks, turn, enc in data["readers"]:
            A = {x & 32767: (x >> 15 & 2047, x >> 26) for x in unpack_words(enc, 5)}
            self.assertEqual(N, len(W[m]))
            self.assertEqual(size, len(A))
            self.assertEqual(h[0], (k + 2) // 3)
            x, a, b, _, _ = turn
            Q = A.copy()
            Q[x] = (a, b)
            L = max((f for f in W[m] if x in f), key=len)
            for V, cost in [(A, s), (Q, h)]:
                self.assertEqual(cost[1], (k + 3) * sum(map(len, W[m])))
                for F in [L, max(W[m], key=len)]:
                    for e in {0, a, b, *A[x], k + 2}:
                        self.assertTrue(decode(F, V, k + 3, e))
            self.assertGreater(
                max(map(len, components(0, k + 3, Q.values()))), h[0] + 1
            )
            if m == 1:
                own = {
                    tuple(components(0, 19, [Q[x] for x in f]))
                    for f in W[m]
                    if len(f) == 16
                }
                self.assertGreater(len(own), 1)
