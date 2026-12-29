import unittest

from composition.lvii_pilot.gln import clock as c


class Clock(unittest.TestCase):
    def test_orders(self):
        z = c.run()["jets"]
        self.assertEqual(
            [
                z[k]["predicted"]
                for k in (
                    "difference",
                    "ratio",
                    "equal_difference",
                    "equal_ratio",
                    "archived_pair",
                    "square_scales",
                    "constant",
                )
            ],
            [8, 7, 6, 5, 11, 9, 0],
        )

    def test_scale(self):
        z = c.trial([2, 4, 7], {(1, 1, 1): 1, (1, 1, 2): 2}, {(1, 1, 2): 2})
        self.assertEqual(z["predicted"], 3)

    def test_jets(self):
        z = c.sensitivity([1], {(1,): 1}, {(0,): 1}, 3, 1009)
        self.assertEqual(z[:2], [(11, 0, 0), (44, 11, 0)])
        self.assertEqual(z[-1][2], 11 * pow(2, -1, 1009) % 1009)
