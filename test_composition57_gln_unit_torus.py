from unittest import TestCase

from composition.lvii_pilot.gln import unit_torus as u


class TorusTests(TestCase):
    def test_products(self):
        self.assertTrue(u.symmetry())
        self.assertEqual(u.at_two()["products"][:4], [247, 255, 255, 247])
        s = u.s
        for sign in (-1, 1):
            v = u.modified(3 * sign, 7, 2, 3, 4)
            self.assertEqual(s.faces(v), s.faces(s.prior(3, 7)))

    def test_identities(self):
        self.assertEqual(u.determinant()["terms"], 2304)
        self.assertEqual(u.leading_coefficients(), [17, 23, 80])
        self.assertTrue(all(u.cubic()))
