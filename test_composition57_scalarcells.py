from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven._plane import build, meet, x, y
from composition.fiftyseven._singlecell import Exceptions, c, layouts, scalar, socket
from composition.fiftyseven._starback import inherited
from composition.fortyseven.common import past


def H(i, j):
    return (-1) ** ((i & j).bit_count() % 2)


def response(edges, p, k):
    return sum(a * H(t, k) for t, a in zip(edges, p, strict=True))


class Marked(TestCase):
    def test_cells(self):
        for m, n in ((2, 792), (3, 5472)):
            self.assertEqual(sum(layouts(m).values()), n)
            for A in layouts(m):
                for a, b in ((2, 7), (1, 2), (-2, 1)):
                    T, _u, V, F, f = socket(A, a, b)
                    for i, (l, r) in enumerate(A):
                        W = (T[r], -T[l])
                        self.assertEqual(T[l] * 2, b - response((1, 2), (a, b - a), l))
                        for k in range(16):
                            self.assertEqual(
                                sum(W) - response((l, r), W, k), 2 * V[i][k]
                            )
                            self.assertEqual(response((l, r), (T[l], T[r]), k), F[i][k])
                    for g in f:
                        self.assertEqual(g[1] * (b - a), g[2] * a)

    def test_reverse(self):
        A = ((1, 2), (5, 10))
        z = Q(3, 4)
        V = socket(A, z)
        T, u, _, F, _ = V
        for Y in ((4, 8), (5, 10)):
            vals, forms = inherited(V, z, Y, (z, 1 - z))
            f = forms[0]
            for i, (l, r) in enumerate(A):
                self.assertEqual(T[l] * f[l] + T[r] * f[r], 0)
                for g in vals:
                    self.assertEqual(g[l] * T[r], g[r] * T[l])
                self.assertEqual(F[i][Y[0]] * (1 - z) - F[i][Y[1]] * z, u[i])

    def test_weights(self):
        self.assertIsNone(scalar([(1, 1, 1)], [], bool))
        self.assertIsNone(scalar([(0, 2, 0)], [], bool))
        self.assertEqual(scalar([(1, 0, -1), (0, 1, -1)], [], bool), (1, 1, 1))
        self.assertEqual(scalar([(1, 0, -1)], [], bool), ())
        self.assertIsNone(scalar([(1, 0, -1)], [(1, 0, 1)], bool))
        E = Exceptions()
        self.assertTrue(E((c - 3) * (2 * c + 7) * (c * c - 2)))
        self.assertEqual(E.special, {Q(-7, 2), Q(3)})

    def test_plane(self):
        self.assertEqual(meet(x + y - 1, 2 * x - y), {(Q(1, 3), Q(2, 3))})
        self.assertEqual(meet(x - 1, y - 2), {(1, 2)})
        self.assertEqual(meet(x * y + 1, y - 3), {(Q(-1, 3), Q(3))})
        for i, j in product((0, 1), repeat=2):
            v = build(i, j)[0]
            if i + j == 0:
                self.assertFalse(v)
            elif (i, j) == (0, 1):
                self.assertEqual(v, -2 * (y * y + y - 1) * (2 * x - 1))
            elif i * j:
                self.assertEqual(
                    v, -2 * (2 * x * x * y * y + x * x * y - x * x + x * y * y - y * y)
                )

    def test_census(self):
        r = past(57, "scalarcells")
        self.assertEqual(r["44"]["cells"], 1936)
        self.assertEqual(r["44"]["perturbed"], 4)
        self.assertEqual([len(g) for g in r["layouts"]], [9, 38])
        for a in r["layouts"][1]:
            self.assertFalse(a["generic"])
            self.assertTrue(all(not y for t, y in a["exceptions"]))
        self.assertEqual([len(v[-1]) for v in r["plane"]], [2, 0, 0, 0])
