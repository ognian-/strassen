"""Small independent orderings and direct counts of last exit choices."""

import unittest
from collections import Counter
from itertools import product
from math import factorial, prod

from composition.fiftysix import ellipseloss as E


def walk_counts(edges, root):
    L = []

    def visit(x, record):
        if len(record) == sum(edges.values()):
            L.append(record)
            return
        for e, w in edges.items():
            if e[0] == x and record.count(e) < w:
                visit(e[1], record + (e,))

    visit(root, ())
    return len(L), len(
        {min(t[i:] + t[:i] for i, e in enumerate(t) if e[0] == root) for t in L}
    )


class TestEllipseLoss(unittest.TestCase):
    def test_orders(self):
        r = (0, 0)
        edges = Counter(
            [
                (r, (1, 0)),
                ((1, 0), (1, 1)),
                ((1, 1), r),
                (r, (0, 1)),
                ((0, 1), (1, 1)),
                ((1, 1), r),
            ]
        )
        for k in (1, 2, 3):
            block = Counter({x: k * y for x, y in edges.items()})
            B, F, repeated = E.orbit(block, r)
            self.assertEqual((B, F), walk_counts(block, r))
            self.assertEqual(repeated, k > 1)

    def test_trees(self):
        edges = E.patch(2, 22)
        r = (0, 0)
        points = sorted(set(E.totals(edges)) - {r})
        direct = 0
        for z in product(*[[y for (v, y) in edges if v == x] for x in points]):
            f = dict(zip(points, z, strict=True))
            for _ in range(len(points)):
                f = {x: f.get(y, r) for x, y in f.items()}
            if set(f.values()) == {r}:
                direct += prod(edges[x, y] for x, y in zip(points, z, strict=True))
        self.assertEqual(E.tree(edges, r), direct)
        self.assertEqual(E.join(edges)[5], 0)

    def test_trace(self):
        u = 1.0
        for j in range(1, 21):
            u *= ((3 * j - 1) * (3 * j - 2)) / (9 * j * j)
            self.assertAlmostEqual(
                u, factorial(3 * j) / (factorial(j) ** 3 * 3 ** (3 * j))
            )
            self.assertLess(j * u, 1 / 3)
