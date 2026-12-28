import unittest
from itertools import product

from composition.fiftysix.powerfibres import exact, joins


class TestFibre(unittest.TestCase):
    def test_explicit_digits(self):
        for k in range(1, 10):
            total = diag = 0
            for d in product((-1, 0, 1), repeat=k):
                u = v = 0
                for t in d:
                    y, r = divmod(k - t + v - 2 * u, 2)
                    if r:
                        break
                    u, v = v, y
                else:
                    if u or v:
                        continue
                    total += 2 ** d.count(0)
                    if d == d[::-1] and (k % 2 == 0 or d[k // 2]):
                        diag += 2 ** (d.count(0) // 2)
            self.assertEqual(joins(k)[:2], ((total - diag) // 2, diag))

    def test_witness(self):
        self.assertEqual(exact(5), [(9, 16), (1, 18), (27, 31)])
        self.assertEqual(joins(14)[0], 66)
        self.assertEqual(joins(19)[0], 24271)
