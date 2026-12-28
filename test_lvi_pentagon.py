"""Recompute edge signs from oriented Fano lines and test independent decoding."""

import unittest
from itertools import pairwise, product

from composition.lvi_pilot import pentagon as p
from composition.lvi_pilot import transport as t


def fano():
    a = {(i, j): 1 if i * j == 0 else -1 for i, j in product(range(8), repeat=2)}
    for line in ("123", "145", "176", "246", "257", "347", "365"):
        for i, j in pairwise(map(int, line + line[0])):
            a[i, j] = 1
    return a


def records(words, path):
    edges = [i if (i + 1) % 5 == j else j for i, j in pairwise(path)]
    return [sum(w[k] << j for j, k in enumerate(edges)) for w in words]


class PentagonTests(unittest.TestCase):
    def test_labels(self):
        a = fano()
        self.assertEqual(p.table(), a)
        for g in product(range(8), repeat=3):
            values = p.code(a, *g)
            self.assertEqual(
                len(set(values)),
                8 if p.independent(*g) else 1 if len(set(g) - {0}) < 2 else 2,
            )
            for x, v in enumerate(values):
                m = p.signs(a, x, *g)
                self.assertEqual([u % 2 for u in m], [1] * 5)
                self.assertEqual(
                    [int((u - z) % 4 != 0) for u, z in pairwise(m + m[:1])], list(v)
                )

    def test_wrong_sign(self):
        data = p.run()
        words = data["negative_bits"]
        for path in data["walks_by_minimum_distance"]["3"].values():
            seen = set()
            for word in records(words, path):
                ball = {word} | {word ^ (1 << i) for i in range(len(path) - 1)}
                self.assertTrue(seen.isdisjoint(ball))
                seen.update(ball)
        self.assertEqual(data["adaptive_one_wrong_sign"], [7, 7, 8])

    def test_frame(self):
        group = p.monomials(fano())
        self.assertEqual(len({tuple(map(abs, g)) for g in group}), 168)
        self.assertEqual(len({(g[0], g[1], g[3]) for g in group}), 1344)
        self.assertEqual(sum(tuple(map(abs, g)) == t.I for g in group), 8)
        self.assertNotIn((-1, 2, 3, 4, 5, 6, 7), group)
        for g in group:
            self.assertIn(t.inverse(g), group)
            for h in [t.A, t.B, t.C]:
                self.assertIn(t.compose(g, h), group)
