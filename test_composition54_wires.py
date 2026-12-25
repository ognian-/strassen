import functools
import operator
from itertools import combinations
from unittest import TestCase

import sympy as sp

from composition.fiftyfour import contrasts, crossing, halves, marksix
from composition.fiftyfour.common import past


class Walsh(TestCase):
    def test_baselines(self):
        self.assertEqual(marksix.eto(), [1936, 44])
        self.assertEqual(sum(marksix.obstructions().values()), 56 * 3**5)
        self.assertEqual(len(halves.profiles()), len(past(54, "halves")["profiles"]))

    def test_signature(self):
        # Independent literal expressions at three parameter values.
        for u in ((2, 3), (2, 4)):
            for linked in (-1, 0, 1):
                V, E, _ = crossing.configs(u, linked)
                for t, s, w in ((2, 3, 7), (-5, 7, 2), (4, 2, -3)):
                    if linked:
                        s = t * linked
                    X = min(set(range(8)) - {0, 1, *u})
                    M = (
                        (1, t, s, t * s, w, w * t, w * s)
                        if not linked
                        else (1, t, t * t, 0, w, w * t, 0)
                    )

                    def val(i, t=t, s=s, w=w, u=u, X=X):
                        y = halves.Y[i]
                        h = lambda x: contrasts.H(x, y)
                        return [
                            (1 + t) + (1 - t) * h(1),
                            (1 + s) * h(u[0]) + (1 - s) * h(u[1]),
                            2 * h(X) + w * (h(8) - h(11)),
                        ]

                    for e in E:
                        i, j = e
                        a, b, g = val(i)
                        c, d, h = val(j)
                        r = crossing.data(V, e, X, 8, 11, linked)
                        self.assertEqual(
                            4 * sum(p * q for p, q in zip(M, r)),
                            (d - c) * g + (a - b) * h + b * c - a * d,
                        )

    def test_extension(self):
        for u, l, n, _, _, cases in [z for z in past(54, "crossing") if len(z) > 3]:
            for A, _, sign in cases:
                self.assertEqual(u, [2, 4])
                self.assertNotEqual(l, 0)
                G = sp.groebner(
                    crossing.poly(A, l), crossing.w, crossing.t, domain=sp.QQ
                )
                self.assertEqual(G.reduce(crossing.t**2 + sign * crossing.t - 1)[1], 0)
                self.assertEqual(sign * sign + 4, 20)

    def test_rank(self):
        r = past(54, "cosets")
        self.assertEqual(len(r["triples"]), 12)
        for a, D, o, L, t, [[v, K, M]] in r["triples"]:
            self.assertEqual(
                len(set(functools.reduce(operator.iadd, L, []) + v + K + [0, 4, 8, o])),
                16,
            )
            self.assertTrue(
                any(sp.Matrix(M)[:, q].det() for q in combinations(range(5), 4))
            )

    def test_retention(self):
        # Two zeros are admissible. Identical nonzero readings are not.
        zero = (0, 0)
        self.assertTrue(halves.combine(((zero, zero),), (), 1))
        self.assertTrue(halves.combine((((1, 1), (2, 2)),), ((1, 0, 1, 0),), 1))
        self.assertFalse(halves.combine((((1, 0), (1, 0)),), (), 1))
        self.assertEqual(contrasts.roots((0, -1, 2)), [sp.Rational(1, 2)])
