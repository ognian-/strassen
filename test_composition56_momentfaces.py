"""Integer support-function checks away from the production order basis."""

import json
import unittest
from collections import defaultdict
from itertools import product
from math import comb
from pathlib import Path

from composition.fiftysix import momentfaces as p


class Checks(unittest.TestCase):
    def test_slices(self):
        points = [(j, comb(j, 2)) for j in range(1, 7)]
        oracle = defaultdict(set)
        for word in product((-1, 0, 1), repeat=6):
            pos = (sum(word[::2]), sum(word[1::2]))
            oracle[pos].add(
                tuple(
                    sum(a * b for a, b in zip(word, y, strict=True))
                    for y in zip(*points, strict=True)
                )
            )
        for (u, v), rows in oracle.items():
            xs, ys = p.merge(p.piece(points[::2], u), p.piece(points[1::2], v))
            self.assertTrue(set(zip(xs, ys, strict=True)) <= rows)
            self.assertTrue(all(p.lower((xs, ys), x, y) for x, y in rows))
            for j in range(len(xs) - 1):
                dx, dy = xs[j + 1] - xs[j], ys[j + 1] - ys[j]
                self.assertEqual(
                    min(b * dx - a * dy for a, b in rows), ys[j] * dx - xs[j] * dy
                )

    def test_six(self):
        d = json.loads(Path("artifacts/campaign56/momentfaces.json").read_text())["six"]
        h = d["h"]
        R = [
            [int(i % 2 == 0), int(i % 2 == 1), *[comb(i, j) for j in (3, 9, 26, 89)]]
            for i in range(1, 209)
        ]
        R = [x[2:] + x[:2] for x in R]
        score = [sum(k * t for k, t in zip(h, v, strict=True)) for v in R]
        self.assertEqual([j + 1 for j, t in enumerate(score) if not t], d["joints"])
        self.assertEqual(
            sum(a * b for a, b in zip(h, d["origin"], strict=True)),
            sum(map(abs, score)),
        )
        self.assertGreater(h[3], 0)
        for k, (den, u) in enumerate(d["lifts"]):
            self.assertLess(max(map(abs, u)) * 10**50, abs(den))
            for j in range(6):
                if j == k:
                    continue
                got = sum(b * R[i - 1][j] for i, b in zip(d["joints"], u, strict=True))
                self.assertEqual(got, den if j == 3 else 0)

    def test_two_counts(self):
        r = p.ordered()
        self.assertEqual(p.failures(208, r, 2), [[2, 3, -1]])
        # The supporting slope lies strictly between values at 128 and 129.
        x, y = comb(128, 26), comb(128, 89)
        u, v = comb(129, 26), comb(129, 89)
        h = [
            (2 * x * u) * comb(j, 89) - (x * v + u * y) * comb(j, 26)
            for j in range(1, 209)
        ]
        self.assertEqual(h[:25], [0] * 25)
        self.assertTrue(max(h[25:128]) < 0 < min(h[128:]))
        self.assertEqual((2 * x * u) * r[3] - (x * v + u * y) * r[2], sum(map(abs, h)))
        self.assertEqual(sum(t > 0 for t in h[1::2]) + 12, 52)


if __name__ == "__main__":
    unittest.main()
