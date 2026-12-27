"""Independent checks for the fixed-triangle exception."""

from itertools import combinations, product
from unittest import TestCase

from pysat.solvers import Glucose4

from composition.fiftyfive.splitcores import OLD, PAID, ambiguous, intervals, patches


class SplitCores(TestCase):
    def test_patterns(self):
        # Independent colour CNF. Also place the split equality at the first anchor.
        def lit(i, c):
            return 3 * i + c + 1

        with Glucose4() as sat:
            for i in range(15):
                sat.add_clause([lit(i, c) for c in range(3)])
                for a, b in combinations(range(3), 2):
                    sat.add_clause([-lit(i, a), -lit(i, b)])
            for j, (u, v) in enumerate(PAID):
                for c in range(3):
                    sat.add_clause([-lit(14 if j == 0 else u, c), -lit(v, c), 46 + j])
            for c in range(3):
                sat.add_clause([-lit(0, c), lit(14, c), 71])
            on = list(range(-71, -45))
            for xyz in product(range(3), repeat=3):
                self.assertEqual(
                    sat.solve(on + [lit(i, c) for i, c in enumerate(xyz)]),
                    len(set(xyz)) == 1,
                )
            for x in on:
                self.assertTrue(
                    sat.solve([i for i in on if i != x] + [lit(i, i) for i in range(3)])
                )
        self.assertEqual(len(PAID), 25)

    def test_intervals(self):
        for i in range(3):
            P, _, legal = intervals(14, PAID, OLD, i)
            self.assertEqual(len(P), 3)
            self.assertEqual(legal, set(range(1, 7)))

    def test_sharp(self):
        self.assertEqual(sum(len(patches(n)) for n in range(7, 14)), 50)
        self.assertIn((4, 5, 5), patches(14))
        self.assertIsNone(ambiguous([0] * 3 + [1] * 4 + [2] * 4, Glucose4))
        # Confirm planted rows really allow the large ambiguous case.
        c = [0] * 4 + [1] * 5 + [2] * 5
        self.assertTrue(all(c[i] != c[j] for i, j in PAID))
