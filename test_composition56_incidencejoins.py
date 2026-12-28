from collections import Counter
from itertools import combinations, product
from unittest import TestCase

from composition.fiftysix import incidencejoins as g


class Shared(TestCase):
    def test_graph(self):
        # Build every subset in order, finding the first dependent edge by components.
        counts = Counter()
        for bits in product(range(2), repeat=10):
            roots = list(range(5))
            for used, (x, y) in zip(bits, combinations(range(5), 2)):
                if not used:
                    continue
                if roots[x] == roots[y]:
                    counts[sum(bits)] += 1
                    break
                roots = [roots[x] if i == roots[y] else i for i in roots]
        D = g.union_profile()
        self.assertEqual(D["by_size"], [counts[j] for j in range(11)])
        self.assertEqual(D["top"], sum((-1) ** k * v for k, v in counts.items()))

    def test_tree(self):
        _, E = g.polygons(7)
        for p in (3, 5, 7):
            allowed = {
                (x, y) for x, y in product(E[p], repeat=2) if (x - y) % 1 in E[p]
            }
            total = sum(
                (x, y) in allowed and (y, z) in allowed
                for x, y, z in product(E[p], repeat=3)
            )
            self.assertEqual(total * (p - 1), len(allowed) ** 2)
        self.assertFalse(
            any(
                (x + y) % 1 == 0 and (x - y) % 1 == 0
                for x, y in product(E[3], repeat=2)
            )
        )

    def test_primitive(self):
        out = g.primitive()
        self.assertEqual(out["projection"], 1)
        self.assertEqual(sum(r[2] for r in out["table"]), 1)
        self.assertEqual(len(g.proper(3, 4)), 14)
        self.assertEqual(g.erasures()[-1][-1], [2, 3, 5, 6, 10, 15])
