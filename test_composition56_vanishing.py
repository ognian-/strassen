import unittest
from itertools import product

from composition.fiftyfour.common import past
from composition.fiftysix.vanishing import poles


class TestVanishing(unittest.TestCase):
    def test_denominator(self):
        # If d e^2 divides a quintic, only u^0,u^1,u^2 remain possible.
        self.assertEqual(poles(), [])
        for b, p, v, q in product(range(3), range(5), range(2), range(2)):
            if p + v == b:
                self.assertLess(p + q + 2 * b, 8)

    def test_mixed(self):
        for u, n, d, r in product(range(1, 4), repeat=4):
            h = u**3 * n
            for w in [u * r, d * r, n * r]:
                # Central signs plus interpolation in y^2 for the mixed term.
                def test(y, u=u, h=h, d=d, w=w):
                    return sum(
                        e
                        * z
                        * (u * u + z * z)
                        * (h + 4 * d * u * u * e + e * z * w) ** 2
                        for z in [y, -y]
                        for e in [1, -1]
                    ) // (4 * y**2)

                self.assertEqual(4 * test(1) - test(2), 6 * u**5 * n * w)

    def test_budget(self):
        row = past(56, "vanishing")
        self.assertEqual(row["bounds"], [[4, 1, 2], [3, 1, 2]])
        self.assertEqual(
            [x[-2:] for x in row["mixed"]],
            [[True, True], [False, True], [False, False]],
        )
