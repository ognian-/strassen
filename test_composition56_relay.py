"""Three-prefix prices via full scipy reoptimization and a route-trie control."""

import itertools
import unittest
from types import SimpleNamespace

from composition.fiftyfive import fourthlight as lv
from composition.fiftysix import relay as t
from composition.fortyseven.common import past


class Relay(unittest.TestCase):
    def test_control(self):
        # Two ordinary branches forced to stay disjoint, one free common
        # successor per parent. Costs 0 or 1 to choose each alternative.
        g = SimpleNamespace(seed=[0, 1], next={})
        for i in range(32):
            g.next[i] = {0: 2 * i + 2, 1: 2 * i + 3}
        bill = sum(d * 2**d for d in range(1, 5))
        self.assertEqual(t.blocks(g, True)[0], bill)
        self.assertEqual(t.blocks(g, False)[0], bill)
        # Now separate each seed by its first label. Paired successors at
        # one date may again share a name.
        g.next[1] = {2: 4, 3: 5}
        # A free pair and two charged singleton branches. Each singleton
        # merges its next two children for free, saving seven later uses.
        self.assertEqual(t.blocks(g, True)[0], bill - 14)
        self.assertGreater(t.blocks(g, False)[0], bill)

    def test_placements(self):
        g = lv.extend()
        E = lv.Extension(g)
        D = lv.fresh(g)
        result = past(56, "relay")
        for size, path, low, n, best, tie, changes in result["cycles"]["prefix"]:
            self.assertLessEqual(n, low)
            self.assertLessEqual(low, path)
            self.assertLessEqual(path, size)
            self.assertEqual(E.solve(D | changes, 19), best)
        expected = []
        Z = past(55, "fourthlight")["new"]["codes"]
        for bit in range(7):
            cost = 0
            words = [Z[s] for s in E.old + E.new]
            for H, Q, N in E.rows:
                for P, num in zip(H, N, strict=True):
                    cost += int(num) * sum(
                        ((words[x] ^ words[y]) >> bit) & 1
                        for x, y in itertools.pairwise(P)
                    )
            expected.append([1 << bit, cost])
        self.assertEqual(sorted(expected, key=lambda z: z[1]), result["basis"])
