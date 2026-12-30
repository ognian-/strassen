import unittest

import numpy as np

from composition.lvii_pilot.gln import socle as s


class Truncated(unittest.TestCase):
    def test_singular_then_full(self):
        z = s.order_eight(False)
        self.assertEqual(z["leading_ranks"], {1: 4, 2: 3})
        self.assertEqual(z["depths"], {1: 6, 2: 1})
        self.assertEqual(s.order_eight(True)["zero_differences_mod_t"], 0)

    def test_noncommuting(self):
        self.assertEqual(s.heisenberg()["depths"], {1: 24, 2: 2})
        self.assertEqual(s.order_nine_generator()["depths"], {12: 18, 15: 6, 36: 2})

    def test_rank_control(self):
        v = np.array([[0, 1], [0, 0]])
        self.assertEqual(s.socle({1: v}, 2, 2, 3), 1)
        self.assertEqual(s.socle({}, 2, 2, 3), 2)
        self.assertEqual(s.socle({1: v, 2: v.T}, 2, 2, 3), 0)
