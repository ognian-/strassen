"""Independent arithmetic checks of LXV triangle readout."""

import json
import unittest
from itertools import combinations
from math import prod
from pathlib import Path

import sympy as sp

from composition.sixtyfive.ruler import Q

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign65/ruler.json").read_text()
)


def returns(values):
    A = [x * (x - sum(values)) for x in values]
    V = [
        sp.Matrix([1, x, x * x]) / prod(x - y for y in values if x != y) for x in values
    ]
    assert sum(V, sp.zeros(3, 1)) == sp.zeros(3, 1)
    M = sum((a * v for a, v in zip(A, V, strict=True)), sp.zeros(3, 1))
    assert M == sp.Matrix([0, 1, 0])
    return {
        (i, j): M + (A[j] - A[i]) * (V[i] - V[j]) for i, j in combinations(range(4), 2)
    }


class TestTriangles(unittest.TestCase):
    def test_graph(self):
        for k, (roots, _, T) in enumerate(DATA["frames"]):
            U = sp.Matrix.hstack(*(sp.Matrix(list(map(sp.sympify, z))) for z in T))
            if k < 4:
                W = returns(list(map(sp.Rational, roots)))
                self.assertEqual(U, sp.Matrix.hstack(W[1, 2], W[0, 2], W[0, 1]))
            self.assertEqual(U.rank(), [3, 3, 2, 2, 2, 1][k])
            if not k:
                m = U.inv() * sp.Matrix([0, 1, 0])
                self.assertEqual(sum(m), 1)
                self.assertEqual(sum(1 / x for x in m), 0)
                self.assertEqual(Q(3 * U * sp.ones(3, 1)), 0)
            if k == 3:
                self.assertEqual(U * sp.ones(3, 1), sp.zeros(3, 1))

    def test_opposite_signs(self):
        u, v, w = sp.symbols("u v w")
        A = (u**2 * v - 2 * u**2 + v) / (u**2 - 2 * v + 1)
        B = A.xreplace({u: v, v: u})
        P = (B + 1) * (A - u) * (A + 1) + (1 - u) * (A - B) * (A - 1)
        self.assertEqual(sp.cancel(P - sp.sympify(DATA["secants"][0])), 0)
        self.assertEqual(
            sp.rem(
                (u**2 * v - 2 * u**2 + v + v * (u**2 - 2 * v + 1)).subs(v, u**2),
                u**2 + u + 1,
                u,
            ),
            0,
        )
        D, E = 3, 1
        self.assertEqual(sp.Rational(E**2 + D**2, E**2 - D**2), -sp.Rational(5, 4))
        q = (3 * w + 1) / (3 + w)
        self.assertEqual(
            sp.rem(
                sp.together(q + 1 / q - 4).as_numer_denom()[0], w * w + 14 * w + 1, w
            ),
            0,
        )

    def test_balanced_exception(self):
        # Work in the quotient by z^2+3. Use degree-two rational
        # expressions directly and compare every projective swap.
        z = sp.Symbol("z")

        def zero(f):
            a, b = sp.cancel(f).as_numer_denom()
            self.assertNotEqual(sp.rem(b, z * z + 3, z), 0)
            return sp.rem(a, z * z + 3, z) == 0

        def deck(sign):
            x = sign * z
            b = sp.cancel(8 / (x + 1) ** 2)
            v = (x * b, -b / x, b, -b)
            R = [sp.Matrix([1, t, t * t]) / prod(t - s for s in v if s != t) for t in v]
            A = [t * (t - sum(v)) for t in v]
            return [
                (sp.Matrix([0, 1, 0]) + (A[j] - A[i]) * (R[i] - R[j])).applyfunc(
                    sp.cancel
                )
                for i, j in combinations(range(4), 2)
            ]

        hits = [
            all(zero(q) for q in a.cross(b))
            for a, b in zip(deck(1), deck(-1), strict=True)
        ]
        self.assertEqual(hits, [True, True, False, True, False, True])


if __name__ == "__main__":
    unittest.main()
