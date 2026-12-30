import unittest

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import affine as a


class AffineTest(unittest.TestCase):
    def test_smith_on_raw_tables(self):
        for p, r in [(2, 3), (3, 2), (5, 2)]:
            for d in range(1, r + 1):
                M = a.incidence(p, r, d)
                diag = smith_normal_form(Matrix(M.tolist()), domain=ZZ)
                expected = sorted(p ** a.denominator(p, d, e) for e in a.grids(p, r))
                self.assertEqual([abs(diag[j, j]) for j in range(p**r)], expected)
                self.assertEqual(a.verify(p, r, d)["rows_mod_p"], expected.count(1))

    def test_rank_with_empty_columns(self):
        self.assertEqual(a.rank(np.array([[0, 1, 1], [0, 2, 2], [0, 1, 4]]), 3), 1)
        self.assertEqual(a.rank(np.array([[0, 1, 1], [0, 2, 2], [0, 1, 4]]), 5), 2)

    def test_quotients(self):
        self.assertEqual(len(set(a.frames(2, 4, 2))), 35)
        self.assertEqual(a.verify(3, 3, 2)["exponents"], {0: 23, 1: 4})
