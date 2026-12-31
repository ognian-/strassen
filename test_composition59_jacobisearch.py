"""Small independent count and determinant checks."""

import json
import unittest
from itertools import combinations, product
from math import gcd
from pathlib import Path

from composition.fiftynine.jacobisearch import census


class Tests(unittest.TestCase):
    def test_literal(self):
        slots = list(combinations(range(5), 2))

        def mask(a, b):
            return sum(
                1 << (2**i + 2**j)
                for i, j in {
                    tuple(sorted((i, j)))
                    for i in range(*a)
                    for j in range(*b)
                    if i != j
                }
            )

        responses = {(a, b): mask(a, b) for a, b in product(slots, repeat=2)}
        words = {
            tuple(responses[k] for k in combinations(w, 2))
            for w in product(slots, repeat=4)
        }
        self.assertEqual(len(words), census(4, 4)["count"])

    def test_physical(self):
        data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/jacobisearch.json"
            ).read_text()
        )
        self.assertEqual(len(data["physical"]), 14)
        for t in data["physical"]:
            d = gcd(
                *(a * d - b * c for (a, b), (c, d) in combinations(t["projections"], 2))
            )
            self.assertEqual(2, d)
            self.assertEqual(len(t["path"]), 4)
            self.assertFalse(set(t["one"][0]) & set(t["one"][1]))
        self.assertEqual(
            [x["count"] for x in data["levels"][:3]], [8873, 47719, 515007]
        )
