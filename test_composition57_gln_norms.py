import unittest
from itertools import product

from composition.lvii_pilot.gln import norms as n


class Norms(unittest.TestCase):
    def test_bounds_and_multiplicity(self):
        for ps in ((2, 3), (3, 7), (2, 3, 5), (5, 7, 11, 17)):
            for t in range(5):
                self.assertEqual(
                    n.value(ps, t),
                    min(
                        sum((p + 1) * z for p, z in zip(ps, u))
                        for u in product(range(t + 1), repeat=len(ps))
                        if sum(u) - max(u) >= t
                    ),
                )
        self.assertEqual(
            [n.optimum([2, 3], a) for a in ([1, 5], [2, 4], [3, 3], [5, 7])],
            [7, 7, 8, 15],
        )
        self.assertEqual(n.optimum([2, 3, 5], [5, 6]), 14)

    def test_graph(self):
        self.assertEqual(n.lattice(n.paths([[2, 3], [2, 3]]))["slots"], [5, 7])
        even = n.lattice(n.cycle([3, 5]))
        self.assertEqual(even["absolute_two"], 10)
        unsigned = n.cycle([3, 5], False)
        self.assertEqual(n.minor([d for p, l, d in unsigned if p != 3 or l]), 0)

    def test_lift(self):
        x = n.path_lift()
        self.assertEqual(x["input_entries"], 6)
        self.assertEqual(x["checked_coefficients"], 1764)
