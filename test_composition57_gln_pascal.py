import unittest

from composition.lvii_pilot.gln import pascal as p


class Pascal(unittest.TestCase):
    def test_exact(self):
        for b, L in [(2, 9), (1, 10), (0, 12)]:
            self.assertEqual(L, p.cutoff(3, b, 4, 2))
            self.assertFalse(p.full_test(5, 3, 3, 4, L, b, 2))
            self.assertTrue(p.full_test(5, 3, 3, 4, L + 1, b, 2))
            self.assertFalse(p.full_test(4, 3, 3, 4, L + 1, b, 2))
        self.assertEqual(9, p.cutoff(3, 2, 3, 2))

    def test_cancellation(self):
        self.assertEqual(p.power(p.jet(2, 5), 3)[4], 360)
        self.assertEqual([p.order(x, 2) for x in (60, 300, 360)], [2, 2, 3])
        self.assertEqual(p.cutoff(2, 5, 3, 3), 5)
        for b in (-11, -3, 5, 13, 21):
            self.assertEqual(p.full_test(4, 2, 2, 3, 5, b, 3), [])
            self.assertEqual(p.full_test(4, 2, 2, 3, 6, b, 3), [1])

    def test_tall(self):
        self.assertEqual(p.full_test(3, 5, 3, 2, 9, None, 4), [])
        self.assertEqual(p.full_test(3, 5, 3, 2, 5, None, 4), [0] * 3)
        f = p.power(p.jet(2, 5), 3)
        for K in range(9):
            A = p.smith(p.toeplitz(f, K, K), 2, 15)
            for D in range(9):
                self.assertEqual(p.smith(p.toeplitz(f, K, D), 2, 15), A[:D])

    def test_minors(self):
        self.assertEqual(p.schedule(3, 7, 2, 1), ([5, 8, 8], [2, 0, 1]))
        self.assertEqual(p.energy({0, 3, 4, 5, 6, 7, 8}, 2, 1), 14)
        self.assertEqual(p.energy({1, 3, 4, 5, 6, 7, 8}, 2, 1), 13)
        self.assertGreater(p.block_test(5, 7, 2, 1), 0)

    def test_records(self):
        self.assertEqual(p.minimum_height(2, 16), 5)
        self.assertEqual(p.minimum_height(2, 31), 1)
        self.assertEqual(p.records([0, 1, 0], 1), [0, 2])
        self.assertEqual(p.records([0, 0, 1], 1), [0, 1, 2])
