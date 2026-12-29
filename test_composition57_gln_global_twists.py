import unittest

from composition.lvii_pilot.gln import global_twists as p


class GlobalTwists(unittest.TestCase):
    def test_cofactors(self):
        c = p.cofactor()
        self.assertEqual(c["terms"], [6] * 4)
        self.assertEqual(c["product_terms"], 36)
        u = p.unrelated()
        self.assertNotEqual(u["positive"], u["negative"])

    def test_arcs(self):
        for d in (3, 4, 5, 6, 11, 23):
            x, y = p.collision(d, p.FIXED)
            self.assertNotEqual(x, y)
            self.assertEqual(len(y[3]), d * d)
        self.assertEqual(p.euler_check((2, 1))["degree"], 64)

    def test_rank_two_sign(self):
        # The first factor enforces symmetry at the first test and
        # the second factor enforces it at the second test.
        A = ([(0, 0)] * 2, [(0, 1)] * 2)
        B = ([(0, 0)] * 2, [(-17, 1)] * 2)
        C = ([(0, 1)] * 2, [(-17, 0)] * 2)
        X, Y = (p.labels(A, V, 2) for V in (B, C))
        self.assertNotEqual(X, Y)
        self.assertEqual(
            [p.measure(X, w, 2) == p.measure(Y, w, 2) for w in p.shifts(p.FIXED, 2)],
            [True, True, False],
        )

    def test_adaptive(self):
        self.assertEqual(p.independent_placements(2, 2)["installed"], 7)
        self.assertEqual(p.independent_placements(2, 2)["aliases"], 6)
