import unittest
from itertools import combinations

from sympy import Matrix

from composition.fiftyfour._reserve import TABLE
from composition.fiftysix.sparebits import (
    TRI,
    H,
    O,
    U,
    actual,
    allowed,
    cover,
    profiles,
    program,
    third,
)


class TwoSignals(unittest.TestCase):
    def test_orders(self):
        for first in ((5,), (9,), (0,), (7, 9), (0, 5, 7), (0, 5, 7, 9), U):
            rows = cover(first)
            for x in first:
                for y in U:
                    if x != y:
                        self.assertTrue(any(x in t and y in t for t in rows))
        self.assertEqual(len(cover(U)), 37)
        self.assertEqual(program(U, U)[:2], (9, 45))
        self.assertEqual(sum(allowed(t) for t in TRI), 80)

    def test_matrices(self):
        label, F = actual()[0]
        for x in [(*H, 9), (*H, 0), tuple(O[:3])]:
            t = tuple(sorted(x))
            A = [[R[label[i]] for i in U if i not in t] for R in TABLE["systems"]]
            self.assertEqual(F[TRI.index(t)], [Matrix(m).det() for m in A])

    def test_trade(self):
        V = profiles(0, False)
        self.assertEqual(min(m for (k, m, *_), p in V["front"] if k == 2), 27)
        self.assertEqual(min(m for (k, m, *_), p in V["front"] if k == 4), 16)
        self.assertEqual(profiles(0, True)["front"][0][0][:2], (1, 29))

    def test_continuation(self):
        p = third()
        self.assertEqual(p["letters"], 2)
        self.assertEqual(sum(p["completions"]), 240)
        self.assertEqual(p["robust"], 16)
        self.assertEqual(
            sum(len(s) for t, s in p["pairs"]), len(list(combinations(U, 2)))
        )
