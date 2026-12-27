"""Generate the spiral in chronological order independently of its index formula."""

import unittest
from itertools import product

from composition.fiftyfive.turnchart import chart, uniform
from composition.fiftyfour.common import past


def walk(rings):
    yield 0, 0
    for h in range(1, rings + 1):
        for j in range(1 - h, h + 1):
            yield h, j
        for j in range(1 - h, h + 1):
            yield -j, h
        for j in range(1 - h, h + 1):
            yield -h, -j
        for j in range(1 - h, h + 1):
            yield j, -h


class TestTurns(unittest.TestCase):
    def test_straddling(self):
        for r, k in [(3, 28), (4, 45)]:
            rank = {v: i for i, v in enumerate(walk(10 * r))}
            self.assertEqual(len(rank), (20 * r + 1) ** 2)
            labels = {v: chart(r, *v) for v in rank}
            self.assertEqual(set(labels.values()), set(range(k)))
            for (x, y), t in rank.items():
                if max(abs(x), abs(y)) > 9 * r:
                    continue
                seen = set()
                for i, j in product(range(-r, r + 1), repeat=2):
                    v = (x + i, y + j)
                    if max(abs(i), abs(j)) == r and rank[v] > t:
                        self.assertNotIn(labels[v], seen)
                        seen.add(labels[v])

    def test_shift(self):
        for row in past(55, "turnchart")["charts"]:
            r = row["r"]
            D = {p: j for j, p in enumerate(walk(5 * r))}
            for i, (center, a, b, f) in enumerate(row["unpatched_and_unshifted"]):
                self.assertNotEqual(chart(r, *a), chart(r, *b))
                for v in [a, b]:
                    self.assertLess(D[tuple(center)], D[tuple(v)])
                    self.assertEqual(
                        max(abs(x - y) for x, y in zip(center, v, strict=True)), r
                    )
                    self.assertEqual(chart(r, *v, patch=bool(i), seam=not i), f)

    def test_rotation(self):
        for r in range(1, 65):
            C = 2 * r * r + 6 * r + 5
            t = 2 * r + 3
            self.assertEqual((t * t + 1) % C, 0)
            for x, y in [(r, j) for j in range(1 - r, r + 1)]:
                z = uniform(r, x, y)
                for _ in range(4):
                    x, y = -y, x
                    a = uniform(r, x, y)
                    self.assertEqual((a + t * z + 3 * r + 4) % C, 0)
                    z = a
