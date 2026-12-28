import unittest
from math import acos, cos

from sympy import ZZ, Matrix, factorial
from sympy.matrices.normalforms import smith_normal_form

from composition.fiftysix.gainlaw import (
    MARKS,
    chart,
    interaction,
    path,
    phase,
    tower,
    val,
)
from composition.lvi_pilot.calibration import chart as pilot


class TestGain(unittest.TestCase):
    def test_path(self):
        for a, b in MARKS:
            t = acos(a / (2 * b))
            for shift in (0, 1):
                g = path(a, b, 5, shift)
                for x in range(32):
                    y = sum(
                        2 * (cos((j + shift) * t) - cos((j + shift + 1) * t))
                        for j in range(5)
                        if x >> (4 - j) & 1
                    )
                    self.assertAlmostEqual(g(x) / b ** (5 + shift), y, places=11)
        for n in range(1, 9):
            beta = phase(1, 2, n)
            self.assertEqual([chart(x, beta, 1 << n) for x in range(1 << n)], pilot(n))

    def test_first_carry(self):
        for t in range(1, 7):
            m = (1 << t) + 1
            r = interaction(-(3 * m + 2), 2 * m)
            self.assertEqual(r["predicted"], [2, 3, t + 4])

    def test_direct_evaluation(self):
        for a, b in ((1, 2), (-3, 2), (17, 10)):
            q = 1 << 40
            beta = phase(a, b, 40)
            for k in (2, 3):
                g = tower(k, beta, cap=40)
                X = Matrix(
                    [
                        [
                            x**i * chart(x, beta, q) ** j
                            for i in range(k)
                            for j in range(k)
                        ]
                        for x in range(64)
                    ]
                )
                S = smith_normal_form(X, domain=ZZ)
                self.assertEqual([val(int(x), 40) for x in S.diagonal()], g["orders"])
            self.assertEqual(
                tower(4, None)["orders"], [val(int(factorial(i)), 99) for i in range(7)]
            )
