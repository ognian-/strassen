"""Replay without trusting the packed height auditor or the price table."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.fiftyfour._batchcuts import prices
from composition.fiftyfour.common import old, past
from composition.fiftyfour.tripleslots import build, expand, graph, physical, stock


def independent(values, w):
    left = 0
    right = [0]
    for v in reversed(values):
        right.append(right[-1] | v)
    ans = w
    for i, t in enumerate(values, 1):
        left |= t
        h = (left & right[-1 - i]).bit_count()
        ans = max(ans, h + min(w - i % w, len(values) - i))
    return ans


class Prices(TestCase):
    def test_pairs(self):
        # The triple enumerator at w=2 checks all endpoint profiles
        # against the previous Python recursion.
        with TemporaryDirectory() as d:
            joint, _, bad, _ = prices(build(d), physical(*graph(1), 0), 2)
        want = {(i, j, c): v + 1 for i, j, c, v in old("barriers")["twice"]["scores"]}
        self.assertEqual(joint, want)
        self.assertFalse(bad)

    def test_paid(self):
        root = Path(__file__).parent / "composition" / "fiftyfour"
        data = json.loads((root / "_copy_orders.json").read_text())
        self.assertEqual(len(data), 14)
        sides, edges = graph(1)
        for p, w, B, paid, pi in data:
            u = expand(stock(sides, edges, p), 8, paid, edges)
            v = sorted(x for x in u for _ in u[x])
            self.assertEqual(sorted(pi), list(range(len(v))))
            self.assertEqual(independent([v[j] for j in pi], w), B)

    def test_coverage(self):
        prior = old("barriers")
        for r in past(54, "batchprices")["results"]:
            p, w = r["policy"], r["width"]
            prices = {cost + 1: b for cost, _, b, *_ in prior["exact"][p]}
            no_copy = (
                next(row[2] for row in prior["twice"]["upper"] if row[:2] == [p, 1])
                if w == 2
                else past(54, "tripleslots")["results"][p]["graphs"][0][2]
            )
            for B, b, src, paid, q in r["upper"]:
                self.assertEqual(b, len(set(paid)))
                self.assertEqual(q[0], [232, 224, 220][p] + b)
                self.assertLessEqual(q[2], B)
                for k in range(b):
                    proved = (
                        B < no_copy
                        and k == 0
                        or prices.get(B, 0) > k
                        or any(
                            not ok and c == k and A >= B and n[0] > 0
                            for A, c, _, ok, n in r["proof"]
                        )
                    )
                    self.assertTrue(proved, (w, p, B, k))

    def test_independent_fee(self):
        # Fixed larger width can still be cheaper at a particular cut.
        self.assertEqual(independent([1, 1, 1, 1], 2), 3)
        self.assertEqual(independent([1, 1, 1, 1], 3), 3)
        self.assertLess(independent([1, 7, 7, 8], 3), independent([1, 7, 7, 8], 2))
