from unittest import TestCase

from composition.lvii_pilot.gln import operators as o


class TestOperators(TestCase):
    def test_linear(self):
        for values in ([3, 2, 1], [4, 2, 1], [0, 9, 10, 3], [2, 2, 2, 2]):
            k = o.kernel(values)
            self.assertEqual(len(k) + len(o.independent(values)), len(values))
            self.assertTrue(all(o.lin(values, x) == 0 for x in k))

    def test_symmetric(self):
        H, B = o.orders()
        self.assertEqual(abs(H.det()), 2**100)
        self.assertEqual(abs(B.det()), 2**72)
        a, b, small, w, F, _ = o.split(H)
        self.assertEqual(len(small), 286)
        self.assertEqual([len(a), len(b), len(F)], [5, 8, 7])
        self.assertEqual(len(set(w)), 3)
        self.assertEqual(o.actions(H, H, [a, b]), [5, 8])

    def test_polynomial(self):
        self.assertEqual(o.polynomial(5, 2, 8)[:3], [1, 31, 155 + 48 + 255])
        self.assertEqual(o.polynomial(4, 2, 7, shift=3)[:4], [0, 0, 0, 1])
        self.assertEqual(o.gauss(8, 2), 10795)
        self.assertEqual(sum(1 for _ in o.spaces(4)), 67)
