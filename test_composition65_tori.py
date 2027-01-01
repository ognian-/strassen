"""Independent physical and parity checks on the carry comparison."""

import json
from itertools import product
from pathlib import Path
from unittest import TestCase

import numpy as np

HERE = Path(__file__).parent / "artifacts/campaign65"
R = range(8)


def record(name):
    return json.loads((HERE / f"tori{name}.json").read_text())


def box(x, r=1):
    return {(x + i) % 8 for i in range(-r, r + 1)}


class TestTori(TestCase):
    def test_examples(self):
        data = record("")
        self.assertEqual(data["local"], 1870)
        self.assertEqual(len(data["cases"]), 38)
        self.assertEqual(sum(r[2] for r in data["cases"]), 1606)
        self.assertEqual(sum(r[3] for r in data["cases"]), 17226)
        norm = {p: n for p, n, d in data["normalized"] if d == 1}
        self.assertEqual(sum(norm.values()), 537884985)
        self.assertEqual(norm[8], 2)
        self.assertEqual(norm[64], 2 * 16**7 - 1)
        for level, (p, g) in data["examples"]:

            def read(u, i):
                return (u + (-3 if u >= 8 else 3) * i) % 8

            sites = [
                (i, read(p[j], i), j, read(g[i], j)) for i, j in product(R, repeat=2)
            ]
            hits = set()
            for s in sites:
                hits.update(product(*(box(u) for u in s)))
            self.assertEqual(len(hits), 4096)
            score = max(
                sum((s[j] - 3 * e * s[i]) % 8 == t for s in sites)
                for i, j in [(0, 1), (2, 3)]
                for t, e in product(R, (-1, 1))
            )
            self.assertEqual(score, level)
        example = record("_controls")["reconstruction"]
        self.assertEqual(max(example[3]), 40)
        self.assertEqual(example[2], [[24] * 8] * 4)

    def test_antipodes(self):
        k = np.array([[int(j in box(i)) for i in R] for j in R])
        t = np.array([[int((j - i) % 8 in (1, 4, 7)) for i in R] for j in R])
        inv = 3 * t - 1
        self.assertTrue(np.array_equal(k @ inv, 3 * np.eye(8)))
        # Check each unit increment (before imposing total mass).
        for i in R:
            e = np.zeros((8, 8), int)
            e[i, (3 * i + 4) % 8] = 3
            row = (inv @ e @ inv.T)[list(R), [(3 * j) % 8 for j in R]]
            a = np.eye(8, dtype=int)[i]
            self.assertTrue(
                np.array_equal(
                    row, 3 + 9 * (np.roll(a, 1) + np.roll(a, -1) - a - np.roll(a, 4))
                )
            )
        for a, b, c, d in product((-1, 0, 1), repeat=4):
            q = np.array([a, b, c, d, -a, -b, -c, -d])
            if not np.any(q + np.roll(q, 2)):
                self.assertFalse(any(q))

    def test_hidden_alignment(self):
        plans, limits, opposite = record("_controls")["common"]
        self.assertEqual(limits, [5, 4, 3, 3])
        self.assertEqual(len(plans), 11)

        # Reconstruct the physical masks by the sign flips at the disclosed carry.
        def hit(a):
            p = np.array([-1 if i < a else 1 for i in R])
            return {c for c in R if abs(sum(p) - 2 * sum(p[:c])) >= 6}

        self.assertEqual([hit(i) for i in R], [box(i) for i in R])
        covered = set()
        for word in plans:
            covered.update(product(*(hit(i) for i in word)))
        self.assertTrue(
            all((u, v, (v + a) % 8) in covered for u, v, a in product(R, R, (0, 1)))
        )
        for pair in opposite:
            self.assertEqual(
                len(set().union(*(set(product(box(x), box(y))) for x, y in pair))), 36
            )
        masks = record("_controls")["controls"]
        self.assertEqual([len(o) for o in masks], [8, 7, 4])
        self.assertEqual(masks[-1], [3, 12, 48, 192])

    def test_fractional_point(self):
        w = np.array([8 * int(j in (1, 4, 7)) - 3 for j in R])
        y = np.array(np.meshgrid(*([w] * 5), indexing="ij"))
        numerator = 171 + y.sum(0) + 3 * (y.sum(0) ** 2 - (y**2).sum(0)) // 2
        scale = 8**5
        self.assertEqual(numerator.sum(), 171 * scale)
        self.assertLess(numerator.max(), scale)
        self.assertGreater(numerator.min(), 0)
        pairs = numerator.sum(axis=(2, 3, 4))
        for i, j in product(R, repeat=2):
            self.assertEqual(
                pairs[i, j],
                scale * (4 if w[i] == w[j] == 5 else 3 if w[i] == w[j] else 2),
            )
        for i, s in enumerate([512, 512, 505, 499, 494]):
            numerator = (
                numerator
                + np.roll(numerator, 1, axis=i)
                + np.roll(numerator, -1, axis=i)
            )
            x = numerator.reshape(8 ** (i + 1), -1).sum(1)
            self.assertEqual(3 * 8 ** (i + 1) * int(x.min()), s * scale * 3 ** (i + 1))

    def test_shift_prices(self):
        levs = [{(u, (u + h) % 8) for u in R} for h in R]
        regions = [set(product(box(x), box(y))) for x, y in product(R, repeat=2)]
        peaks = [max(len(q & (levs[0] | a)) for q in regions) for a in levs[1:]]
        self.assertEqual(peaks, [5, 4, 3, 3, 3, 4, 5])
        self.assertEqual(
            {
                (y - x) % 8
                for x, y in product(R, repeat=2)
                if len(regions[8 * x + y] & (levs[0] | levs[2])) == 4
            },
            {0, 1, 2},
        )
        for h in (1, 3, 5, 7):
            self.assertIn(5, {(h - 2 * u) % 8 for u in R})
        points = set(product([2, 6], repeat=2))
        for x, y in points:
            alone = set(product(box(x), box(y)))
            corner = ((x // 4) * 4, (y // 4) * 4)
            self.assertEqual(len(alone), 9)
            near = [(x + i, y + (i if x == y else -i)) for i in (-1, 1)]
            for a in near:
                self.assertEqual(
                    {p for p in points if any(p in q and a in q for q in regions)},
                    {(x, y)},
                )
            self.assertEqual(
                [p for p, q in zip(product(R, repeat=2), regions) if set(near) <= q],
                [(x, y)],
            )
            self.assertNotIn(corner, alone)
