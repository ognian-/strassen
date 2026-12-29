"""Compute the prices independently by Smith reduction of every surviving read matrix."""

import unittest
from itertools import combinations
from math import lcm

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import frobenius as f


def smith(A):
    B = smith_normal_form(Matrix(A), domain=ZZ)
    out = [abs(int(t)) for t in B.diagonal()]
    return out + [0] * (len(A[0]) - len(out))


def cost(A, e):
    return lcm(*(smith(list(rows))[-1] for rows in combinations(A, len(A) - e)))


class FrobeniusTests(unittest.TestCase):
    def test_single(self):
        for d in range(1, 7):
            for q in (2, 3, 6):
                for a in range(1, 4):
                    target = f.factors(q, d, start=a)
                    M = [f.profile(q ** (a + j), d) for j in range(2 * d)]
                    self.assertEqual(smith(M[:d]), target)
                    self.assertEqual(smith(M), target)
                    omega = f.polynomial(q**j for j in range(a, a + d - 1))
                    u = [f.value(omega, q ** (a + j)) for j in range(d)]
                    self.assertEqual(u, [0] * (d - 1) + [target[-1]])

    def test_intermediate_horizons(self):
        for d, q, e in [
            (2, 2, 2),
            (3, 2, 1),
            (3, 3, 2),
            (3, 4, 1),
            (4, 6, 1),
            (5, 3, 1),
        ]:
            for n in range(d + e, (e + 1) * d + 1):
                M = [f.profile(q**j, d) for j in range(1, n + 1)]
                self.assertEqual(cost(M, e), f.projector_prices(q, d, e, n))
                self.assertEqual(cost(M, e) == f.cheapest(q, d, e), n == (e + 1) * d)

    def test_joint(self):
        for L, q, d, e in [
            (2, 2, 2, 2),
            (2, 3, 3, 1),
            (3, 2, 2, 1),
            (4, 2, 2, 1),
            (6, 2, 2, 1),
        ]:
            terms = f.cycles(L)
            for h in range(d + e, (e + 1) * d + 1):
                N = L * h
                A = [
                    [
                        f.ramanujan(t, r, terms) * q ** (r * i)
                        for t in f.divisors(L)
                        for i in range(d)
                    ]
                    for r in range(1, N + 1)
                ]
                target = L * f.projector_prices(q**L, d, e, h)
                self.assertEqual(cost(A, e), target)
            A = A[: L * (d + e) - 1]
            E = [r * L - 1 for r in range(d, d + e)]
            self.assertEqual(smith([s for i, s in enumerate(A) if i not in E])[-1], 0)

    def test_primitive_clock(self):
        for n in (3, 6, 8, 12, 16, 36, 60, 70):
            E = f.cycles(n)
            for d in f.divisors(n):
                for r in range(1, 2 * n + 1):
                    self.assertEqual(
                        sum(f.ramanujan(b, r, E) for b in f.divisors(d)),
                        d * int(not r % d),
                    )
        self.assertEqual(f.projective(2), {"projective": 24, "full_rank": 168})
        self.assertEqual(f.projective(3), {"projective": 432, "full_rank": 11232})


if __name__ == "__main__":
    unittest.main()
