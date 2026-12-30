from unittest import TestCase

from composition.lvii_pilot.gln import boundary as b


class TestBoundary(TestCase):
    def test_minimal(self):
        for p, r in ((2, 2), (3, 1)):
            f = b.brute(p, r)
            self.assertEqual(f["miss_counts"][0], 0)
            self.assertEqual(f["miss_one"], [1] * p**r)

    def test_first_two_profiles(self):
        self.assertEqual(b.target(3, 3), (2, 1, 1))
        self.assertEqual(b.target(4, 2), (5, 4))
        self.assertEqual(b.grouped(2, 4, 1, 1), [(2, 1), (1, 1), (1, 1), (1, 1)])
        self.assertIsNone(b.grouped(3, 3, 1, 1))
        self.assertEqual(b.grouped(3, 3, 1, 3), [(4, 1, 1), (1, 1, 1), (1, 1, 1)])

    def test_prime_degree(self):
        self.assertEqual(b.prime_case(3, 2, 10)["degree"], 89)
        self.assertEqual(b.prime_case(3, 3, 4)["degree"], 107)

    def test_mod_four(self):
        self.assertEqual(b.modfour(2), 8)
        self.assertEqual(b.modfour(3), 128)

    def test_product_after_rank_change(self):
        f = b.family(3, 2)
        self.assertEqual(f["proper_checks"], 72)
        self.assertEqual(f["histogram"], (22, 21, 21))
