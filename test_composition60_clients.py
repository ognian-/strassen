"""Reprice the eight name sets from their archived stocks."""

import json
import unittest
from collections import Counter
from itertools import combinations

from composition.sixty import clients, cuts


class Clients(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(clients.BASE.read_text())
        cls.answer = json.loads(clients.BASE.with_name("cuts.json").read_text())
        cls.layouts = json.loads(
            clients.BASE.with_name("cuts_witness.json").read_text()
        )

    def test_return(self):
        full = next(cuts.menus(self.data))[1]
        earlier = clients.load(clients.OUT / "supports.json")
        back = Counter()
        for m, v in full.items():
            if m & 63:
                back[m & 63] += v
        old = Counter({int(k): v[0] for k, v in earlier["other"].items()})
        old.update(earlier["hidden"].values())
        self.assertEqual(back, old)
        self.assertEqual(
            self.data["counts"],
            [sum(v for m, v in full.items() if m >> i & 1) for i in range(8)],
        )

    def test_selections(self):
        for (k, M), (keys, rows) in zip(
            list(cuts.menus(self.data))[:3], self.layouts, strict=True
        ):
            for d, counts in enumerate(rows, 1):
                self.assertTrue(
                    all(0 <= c <= M[m] for m, c in zip(keys, counts, strict=True))
                )
                price = {
                    "all": max((5 * d + 1) // 2, 3 * d - 10, 4 * d - 136),
                    "old": max(4, (7 * d + 1) // 2 - 1, 4 * d - 12),
                    "internal": max((7 * d + 1) // 2, 4 * d - 11),
                }
                self.assertEqual(sum(counts), price[k])
                words = [
                    sum((m >> i & 1) << j for j, m in enumerate(keys)) for i in range(8)
                ]
                for u, v in combinations(words, 2):
                    self.assertGreaterEqual(
                        sum(c for j, c in enumerate(counts) if (u ^ v) >> j & 1), d
                    )

    def test_reference(self):
        data = cuts.parity()
        self.assertEqual(data["cross"][-2:], [[4, 4], [4, 4]])
        flags = [
            sum((m >> i & 1) << j for j, m in enumerate(data["new"])) for i in range(8)
        ]
        for i in range(8):
            self.assertEqual(flags[i] ^ flags[i ^ 1], 52)

    def test_before_purchase(self):
        self.assertEqual(cuts.before(self.data), self.answer["paid"])
        self.assertEqual(
            [len(s) for _, s in self.answer["paid"]["all"]["joint"]], [2, 3, 4]
        )
        self.assertEqual(
            [len(z["pentagons"]) for z in self.answer["gaps"].values()],
            [11, 20, 24, 24, 20],
        )
