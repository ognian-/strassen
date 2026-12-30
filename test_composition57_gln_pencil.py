import unittest

import numpy as np

from composition.lvii_pilot.gln import pencil as t


class PencilTest(unittest.TestCase):
    def test_packet(self):
        for p in (2, 3, 5):
            d = t.pencil(p)
            self.assertTrue(d["local_powers"])
            self.assertFalse(d["feasible"])
            self.assertEqual(d["mass"], p + 1)
            self.assertEqual(t.pencil(p, variable=True)["mass"], 1)
        self.assertEqual(t.parallel(3)["ranks"], [1, 2, 2])
        self.assertEqual(t.parallel(5, True)["ranks"], [4, 4, 4, 4])

    def test_invalid_claims(self):
        d = t.pencil(2)
        G = t.Grid(2, 2)
        A, Y, S = map(np.array, (d["shifts"], d["profiles"], d["packets"]))
        with self.assertRaises(AssertionError):
            G.verify(A, Y, np.roll(S, 1, axis=0))
        with self.assertRaises(AssertionError):
            G.verify(A, Y, np.roll(S, 1, axis=1))
        A[0] = A[1]
        with self.assertRaises(AssertionError):
            G.verify(A, Y, S)

    def test_arity(self):
        self.assertTrue(t.honest(3, 3, 2)["feasible"])
        self.assertEqual(t.axes(3, 2, 2)["mass"], 5)
        self.assertFalse(t.axes(3, 3, 2)["local_powers"])
