"""Small literal path checks and the failure to isolate the middle rule."""

import unittest
from itertools import pairwise, permutations, product

from composition.fiftysix import hintcuts as h


class TestEarly(unittest.TestCase):
    def test_orders(self):
        # Exhaust all three-move trajectories of four labels within one step.
        V = list(permutations(range(4)))
        base = list(range(4))
        w = (0, 3, 1)
        n = 0
        for a, b, c in product(V, repeat=3):
            path = [base, a, b, c]
            if not all(h.valid(x, y, w) for x, y in pairwise(path)):
                continue
            deps = [(i, j) for i in range(4) for j in range(i + 1, 4) if c[i] < c[j]]
            repaired, log = h.repair(path, [w] * 3, deps)
            n += bool(log)
            self.assertEqual(repaired[0], base)
            self.assertEqual(repaired[-1], list(c))
            self.assertTrue(all(q[i] < q[j] for i, j in deps for q in repaired))
            self.assertTrue(
                all(
                    max(abs(t - u) for t, u in zip(x, y, strict=True)) <= 1
                    for x, y in pairwise(repaired)
                )
            )
        self.assertGreater(n, 0)

    def test_price(self):
        G = h.Space(7)
        P = h.profiles(G, 65, {})
        x, y = (0, 5, 3), (3, 6, 3)
        T = h.Table()
        tables = []
        for z in [G.simultaneous(x, y), G.serial(x, y, False), G.serial(y, x, False)]:
            k = h.aggregate(frozenset(h.spectrum(i) for i, v in P.items() if z & v))
            tables.append(h.table(k, T))
        a, b, c = tables
        self.assertFalse(a & ~c or c & ~b)
        self.assertTrue(b & ~c and c & ~a)
        Q = h.Prefixes(14)
        channels = [h.channels(t) for t in tables]

        def width(m):
            truth = [v for j, q in enumerate(channels) if m >> j & 1 for v in q]
            panel = Q.solve(truth)[2]
            h.check(truth, panel)
            return len(panel)

        self.assertEqual([width(m) for m in range(1, 8)], [3, 3, 4, 4, 6, 6, 7])
