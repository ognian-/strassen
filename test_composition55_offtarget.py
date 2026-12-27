import json
import unittest
from itertools import product
from math import comb
from pathlib import Path

import numpy as np

from composition.fiftyfive import offtarget as E
from composition.fiftyfour._paired import canonical, pack


class OffTarget(unittest.TestCase):
    def test_sizes(self):
        r = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/offtarget.json").read_text()
        )
        self.assertEqual(len(E.hubs()), 4)
        self.assertEqual(E.hubs(), r["local"])
        self.assertEqual(len(r["small"]["exterior"]), 4)
        for k, row in enumerate(r["small"]["trials"], 3):
            self.assertEqual(sum(row), comb(64, k) - comb(8, k))
        for x in r["small"]["exterior"]:
            self.assertEqual(E.verify(x["products"]), x["extensions"])
        self.assertEqual([x[-1] for x in E.dual()], [376, 364, 364, 376])

    def test_local(self):
        for X in product(range(16), repeat=4):
            a, b, c, d = X
            self.assertEqual(
                E.long(X),
                (
                    len({0, a + 16 * c, b + 16 * d}) - 1,
                    len({0, a + 16 * b, c + 16 * d}) - 1,
                ),
            )
        self.assertEqual(E.block_filters()["forced"], [7, 11, 13])

    def test_exchange(self):
        # Exhaust the short-output span of a repaired pair and its transpose.
        F = canonical((0,))
        q = np.array([1, 0, 0, 0])
        F.append((q, q, q))
        for L in (1, 2):
            for m in range(1, 128):
                G = [f for j, f in enumerate(F) if m >> j & 1]
                X = sum(np.outer(t[0], t[L]) for t in G)
                if E.tradeoff.rank(X) == 1:
                    self.assertEqual(len({pack(t[0]) for t in G}), 1)
                self.assertGreater(E.tradeoff.rank(X), 0)
