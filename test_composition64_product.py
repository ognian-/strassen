"""Independent shape arithmetic for the degree-33 mixed detector."""

import json
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from unittest import TestCase

from composition.lxii_hodge.verify import chi
from composition.sixtyfour.product import SEXTICS, WORDS, V, read
from composition.sixtyfour.product_grid import GRID, normal, triple

HERE = Path(__file__).parent / "artifacts/campaign64"


class Product(TestCase):
    def test_orders(self):
        data = json.loads((HERE / "product.json").read_text())
        self.assertEqual(sum(data["aligned"][-1]), 0)
        self.assertTrue(all(any(row) for row in data["aligned"][:-1]))
        self.assertEqual(set(V.values()), {w[1:5] + w[:1] + w[5:] for w in V.values()})
        for d, length, results in data["residues"]:
            self.assertEqual(
                sum(1 for r in product(range(3), repeat=6) if sum(r) == 19 - 3 * d),
                len(
                    {
                        tuple(r[k:5] + r[:k] + r[5:])
                        for r, _ in results
                        for k in range(5)
                    }
                ),
            )
        self.assertEqual(len(SEXTICS), 462)

    def test_damaged(self):
        row = (8, 29, 2, 32, 32, 14)
        good = []
        for w in sorted(WORDS):
            if all(a >= b and (a - b) % 3 == 0 for a, b in zip(row, w, strict=True)):
                good.append(w)
                if w != V[23]:
                    for v in V.values():
                        if set(v) != set(w):
                            continue
                        p = tuple(w.index(k) for k in v)
                        self.assertEqual(p[5], 5)
                        self.assertNotEqual((p.index(0) - p.index(4)) % 5, 1)
        self.assertEqual(len(good), 4)

    def test_circuit(self):
        w = (0, 1, 5, 7, 8, 10)
        values = {3 * x + 1 for x in w}
        edges = {
            (4 * t % 33, 16 * t % 33)
            for t in V
            if {t * x % 33 for x in values} == values
        }
        path = [4]
        for _ in range(5):
            path.append(dict(edges)[path[-1]])
        self.assertEqual(set(path), values - {22})
        self.assertEqual(path[0], path[-1])
        for z in [
            (0, 6, 6, 7, 8, 10),
            (0, 5, 6, 7, 9, 10),
            (1, 4, 6, 7, 9, 10),
            (0, 4, 6, 8, 9, 10),
            (0, 2, 6, 8, 9, 10),
        ]:
            self.assertEqual(len(read(z)), 2)

    def test_literal_splits(self):
        points = [(i, j) for i in range(3) for j in range(3)]
        for right in combinations(range(1, 6), 3):
            left = sorted(set(range(6)) - set(right))
            bases = [
                tuple(int(j in (left[i], right[k])) for j in range(6))
                for i, k in points
            ]
            lifted = {triple(g): g for g in GRID}

            def label(x, y):
                return chi(tuple(i + j for i, j in zip(x, y, strict=True)))

            count = Counter(
                label(a, b) for a, b in combinations_with_replacement(bases, 2)
            )
            self.assertEqual(Counter(count.values()), {1: 18, 3: 9})
            for i, j in combinations(range(9), 2):
                a, b = lifted[points[i]], lifted[points[j]]
                self.assertEqual(
                    count[label(bases[i], bases[j])] == 1,
                    sum((u - v) * k for u, v, k in zip(a, b, normal(a), strict=True))
                    % 3
                    != 0,
                )

    def test_all_phases(self):
        pts = [
            tuple(int(k == i) + int(k == j) for k in range(6))
            for i, j in combinations_with_replacement(range(6), 2)
        ]
        sums = Counter(
            chi(tuple(u + v for u, v in zip(x, y, strict=True)))
            for x, y in combinations_with_replacement(pts, 2)
        )
        self.assertEqual(Counter(sums.values()), {2: 60, 5: 15, 6: 6})
