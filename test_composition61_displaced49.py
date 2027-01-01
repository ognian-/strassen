"""Independent Cartesian-coordinate checks for erasures on the recursive 49."""

from fractions import Fraction
from math import gcd, lcm
from unittest import TestCase

import numpy as np

from composition.fiftyeight.exterior import installed
from composition.sixtyone.calibrations import old


def signcols():
    return [
        tuple(
            np.array(
                [f.get((1 + i // 2, 1 + i % 2), 0) for i in range(4)], dtype=np.int64
            )
            for f in h
        )
        for h in installed()
    ]


def shifts(t):
    L = [
        [(0, 0), (1, 1), (5, 1)],
        [(0, 0), (0, 1), (1, 1)],
        [(0, 0), (0, 1), (5, 1)],
        [(0, 1, 3), (1, 1), (5, 1)],
        [(0, -1, 3), (2, 1), (5, 1)],
        [(0, 1), (0, 2), (1, -2)],
    ]
    V = signcols()
    out = [np.outer(a, b) for a, b, w in V]
    for s, x, *y in L[t]:
        a, b, _ = V[s]
        z = y[0] if y else 1
        a = x * a + z * np.array([a[1], -a[0], a[3], -a[2]])
        b = x * b + z * np.array([-b[2], -b[3], b[0], b[1]])
        out.append(np.outer(a, b))
    return out


class Recursive(TestCase):
    def test_receipts(self):
        D = old(61, "displaced49")
        for t, (mark, Z, protect, main, plain) in enumerate(
            D["fixed"] + [D["variable"]]
        ):
            H = shifts(t)
            raw = [np.kron(np.outer(a, b), h) for a, b, _ in signcols() for h in H]
            self.assertTrue(all(not np.dot(mark, z) for z in Z))
            self.assertNotEqual(np.dot(mark, main["witness"][-1]), 0)
            for menu in (protect, main, plain):
                bought = [np.outer(a, b) for a, b in menu["terms"]]
                self.assertTrue(all(menu["parity"]))
                self.assertFalse(
                    np.any(np.einsum("i,ijk->jk", menu["parity"], raw + bought))
                )
                self.assertEqual(len(menu["prices"]), 70 + len(bought))
                self.assertEqual(
                    str(max(Fraction(x[0]) for x in menu["prices"])), menu["peak"]
                )
                self.assertEqual(
                    lcm(*(x[2] for x in menu["prices"])), menu["multiplier"]
                )
            self.assertEqual(len(protect["terms"]), 4 if t < 5 else 2)
            for left, right in main["terms"][-4:]:
                for f in (left, right):
                    self.assertEqual(
                        np.linalg.matrix_rank(np.array(f).reshape(4, 4)), 2
                    )
            self.assertTrue(
                all(
                    np.array_equal(x, y)
                    for x, y in zip(main["terms"][:2], plain["terms"][:2], strict=True)
                )
            )
            self.assertLess(int(main["peak"]), int(plain["peak"]))
            self.assertGreater(main["multiplier"], plain["multiplier"])

    def test_bills(self):
        D = old(61, "displaced49")
        for t, (_, Z, _, menu, plain) in enumerate(D["fixed"]):
            alpha = menu["parity"]
            # The ordinary outputs already test all 49 old losses.
            costs = menu["prices"]
            slots = np.array([v[2] for v in signcols()])
            for i in range(49):
                j = (i // 7) * 10 + i % 7
                d = alpha[j]
                for x in slots.T:
                    for y in slots.T:
                        row = np.kron(x, np.pad(y, (0, 3))).tolist() + [0] * 6
                        v = [
                            d * a - row[j] * b for a, b in zip(row, alpha, strict=True)
                        ]
                        self.assertLessEqual(
                            Fraction(sum(map(abs, v)), abs(d)), Fraction(costs[j][0])
                        )
                        self.assertEqual(costs[j][2] % (abs(d) // gcd(*v, d)), 0)
            self.assertEqual(int(menu["peak"]), [290, 294, 320, 3126, 2988][t])

    def test_replacement(self):
        oldH = shifts(1)
        newH = shifts(5)
        self.assertEqual(
            np.linalg.matrix_rank(np.array(oldH + newH).reshape(20, 16)), 10
        )
        C = np.array([3, -3, 3, 4, -4, 1, 1, 2, -1, 1])
        self.assertEqual(np.linalg.matrix_rank(np.einsum("i,ijk->jk", C, newH)), 1)
