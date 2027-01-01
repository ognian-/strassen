"""Independent checks for the common-base obstruction."""

import unittest
from fractions import Fraction
from itertools import product

from sympy import Matrix

from composition.sixtyone import common


class Systems(unittest.TestCase):
    def test_orders(self):
        for d, p in ((3, 2), (4, 1), (4, 2)):
            q = common.test(d, p)
            self.assertEqual(q["supply"], [d - 1, 1, d])
            self.assertEqual(list(common.census(d, p)[1].values()), [1] * (p + 1))

    def test_primitive(self):
        d, p = 4, 2
        for mask, n, a, t in common.test(d, p)["branches"]:
            words = list(product(*(range(1, d) if i else (0,) for i in mask)))
            gram = Matrix(
                [[d * common.pairing(x, y, d) - 1 for x in words] for y in words]
            )
            self.assertEqual(Fraction(abs(int(gram.det())), d**n), Fraction(t))
            self.assertEqual((n - d * a) ** 2, 1)

    def test_retirement(self):
        for d, p in ((4, 3), (7, 2)):
            r = common.pairing((0,) * (p + 1), (1,) + (0,) * p, d)
            v = common.pairing((0,) * (p + 1), (0,) * (p + 1), d)
            self.assertEqual((d - 1) * r + v, 1)
            self.assertNotEqual(d * r, 1)
