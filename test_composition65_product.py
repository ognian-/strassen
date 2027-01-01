"""Independent witnesses for two-site rational damage and the coupled minors."""

import json
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from unittest import TestCase

from composition.lxii_hodge.verify import chi
from composition.sixtyfive.product import WORDS, V
from composition.sixtyfive.product_grid import EDGES, LOOPS

HERE = Path(__file__).parent / "artifacts/campaign65"


class TestMixed(TestCase):
    def test_sums(self):
        for edges, expected in [(EDGES, {1: 60, 4: 15}), (LOOPS, {2: 60, 5: 15, 6: 6})]:
            sums = Counter(
                chi(tuple((a + b).count(i) for i in range(6)))
                for a, b in combinations_with_replacement(edges, 2)
            )
            self.assertEqual(Counter(sums.values()), expected)
            for i in range(6):
                for a, b in combinations(sorted(set(range(6)) - {i}), 2):
                    self.assertEqual(
                        sums[chi(tuple((i, i, a, b).count(j) for j in range(6)))],
                        min(expected),
                    )
        # A star can have six distinct coordinate readings but cannot supply three values everywhere.
        phases = [
            p
            for p in product(range(3), repeat=6)
            if p[0] == 0 and not sum(p) % 3 and any(p)
        ]
        for p in phases:
            self.assertEqual(len({(p[i] + p[j]) % 3 for i, j in EDGES}), 3)
        p = (0, 0, 0, 1, 1, 1)
        self.assertEqual(len({(p[i] + p[j]) % 3 for i, j in EDGES if i == 0}), 2)

    def test_sextic(self):
        data = json.loads((HERE / "product.json").read_text())
        self.assertTrue(all(not any(data[key][1][-1]) for key in ["five", "six"]))
        self.assertEqual(len(data["forced"]), 21)
        weak = {(a, b) for a, b, n, v, k in data["forced"] if v < 144 or k < 30}
        self.assertEqual(weak, {tuple(u[:2]) for u in data["damaged"]})
        self.assertEqual(len(weak), 7)
        self.assertEqual(set(V.values()), {w[1:5] + w[:1] + w[5:] for w in V.values()})
        # The final grade-two rescue row, computed by scanning every permutation word.
        z = data["last"]
        terms = []
        for w in WORDS:
            x = [a - b for a, b in zip(z, w, strict=True)]
            if min(x) >= 0 and not any(q % 3 for q in x):
                x = [q // 3 for q in x]
                if not x[0] and all(x[1:]) or all(x):
                    terms.append(x)
        self.assertEqual(terms, [[0, 2, 1, 1, 1, 1]])

    def test_ordinary_square(self):
        words = [
            list(map(row.count, range(6)))
            for row in combinations_with_replacement(range(6), 4)
        ]
        h = (31, 28, 16, 10, 4, 1)
        for i, j in EDGES:
            target = [2 * int(k in (i, j)) for k in range(6)]
            self.assertEqual(
                [w for w in words if [v % 3 for v in w] == target], [target]
            )
        for x in words:
            if [v % 3 for v in x] != [1, 0, 0, 0, 0, 0]:
                continue
            u = [
                a + b - 4 * int(i == 0)
                for i, (a, b) in enumerate(zip(h, x, strict=True))
            ]
            self.assertTrue(
                u == list(h) or u == [28, 31, 16, 10, 4, 1] or u.count(28) == 2
            )
