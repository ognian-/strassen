import unittest
from itertools import product

import sympy as sp

from composition.fiftysix import interfaces as m


class Interfaces(unittest.TestCase):
    def test_literal_suffix(self):
        for k, r in [(1, 1), (2, 10)]:
            a, b = m.header(k)
            for i in range(r + 1):
                informative = False
                for letters in product("24", repeat=i):
                    w = "".join(letters)

                    def orders(x, w=w):
                        z = m.product(x + w)
                        u = m.I
                        values = []
                        for _ in range(6):
                            u = m.multiply(u, z)
                            values.append(2 if u == m.I else int(u[0] + u[3] == 2))
                        return values

                    if orders(a) != orders(b):
                        informative = True
                        break
                self.assertEqual(informative, i == r)

    def test_return_word(self):
        for n in (3, 7, 13, 51):
            X, Y = m.header(n)
            x, y = m.normal(n)
            self.assertEqual(m.product(m.lift(x)), m.product(X))
            Z = m.lift(m.reverse(x[19:]) + "1" + m.reverse(x[:4]))
            self.assertEqual(len(Z), 10 * n - 14)
            self.assertEqual(m.phase(m.product(X + Z)), (1, 1))
            self.assertEqual(m.phase(m.product(Y + Z)), (0, 0))
            self.assertEqual(m.expense(y), 10 * n + 8)
        self.assertEqual(m.product("42424442"), m.I)
        self.assertEqual(m.product("4444"), m.I)

    def test_joint_matrix(self):
        data = m.first_join()
        for laps in (1, 5):
            p, q = [m.lap.word(w).T ** (2 * laps) - sp.eye(2) for w in m.lap.BASE]
            for mask, (count, least) in enumerate(data["all"]):
                dim = 0
                for n, v, r in data["starts"]:
                    stacked = [p] + [
                        p if r & 1 << i else q for i in range(3) if mask & 1 << i
                    ]
                    dim += 2 - sp.Matrix.vstack(*stacked).rank()
                self.assertEqual(count, dim)
        self.assertEqual(data["all"][5], [1, 32])
        self.assertEqual(data["all"][7], [0, None])
