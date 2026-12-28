import unittest
from itertools import product

from composition.fiftyfour.common import past
from composition.fiftysix.turnbooks import induced, odd, parity


class TestTurns(unittest.TestCase):
    def test_graph(self):
        # C5 as disjointness of five two-sets
        self.assertEqual(
            induced({i: (1 << i) + (1 << ((i + 2) % 5)) for i in range(5)}), [[5, 1]]
        )
        groups = [[2 * i + 1, 2 * i + 2] for i in range(5)]
        self.assertEqual([odd(groups, t)[0] for t in (False, True)], [5, 11])

    def test_three(self):
        groups = [[1, 2], [3, 4, 5], [6, 7]]
        k, a, _ = parity(groups)
        rows = a + [[6, 1], [7, 2], [5, 5]]
        self.assertEqual(k, len(rows))
        fails = [
            {j for j, t in enumerate(rows) if set(t) <= set(p)}
            for p in product(*groups)
        ]
        self.assertTrue(all(fails))
        self.assertTrue(all({j} in fails for j in range(k)))

    def test_explicit_four(self):
        # The three local plans exclude a different leaf. Each A plan
        # can use one of the two short columns on B.
        modes = [{3}] + [set(range(3)) - {i} for i in range(3)]
        pairs = [a | b for a in modes for b in modes]
        self.assertEqual(max(map(len, pairs)), 3)
        for j in range(4):
            self.assertIn(set(range(4)) - {j}, pairs)
        self.assertEqual(
            past(56, "turnbooks")["four"], [[257, 5], [260, 5], [262, 5], [0, 6]]
        )

    def test_bytes(self):
        r = past(56, "turnbooks")
        self.assertEqual(r["byte_losses"], 12074843)
        self.assertEqual(
            [row[-1][-1][2] for row in r["streams"]],
            [137361, 137360, 137360, 137360, 137360],
        )
