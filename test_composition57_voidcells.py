from itertools import combinations, product
from unittest import TestCase

from composition.fiftyseven._magnitudes import cells, equations, signed_graph
from composition.fiftyseven._singlecell import R, c, sign
from composition.fiftyseven.voidcells import matchings
from composition.fortyseven.common import past


def actual(i, j, p, q):
    return sum(
        sign(x, y) * z * t
        for x, z in zip(divmod(i, 16), p, strict=True)
        for y, t in zip(divmod(j, 16), q, strict=True)
    )


def contrast(p):
    return p[1], -p[0]


class Unmarked(TestCase):
    def test_identity(self):
        for (x, z), (y, u) in product(combinations(range(16), 2), repeat=2):
            a = 16 * x + z
            b = 16 * y + u
            h, i, j, t = cells(1, (a, b))[1][0, 1]
            p = (3, -2)
            q = (-4, 7)
            g = actual(a, b, p, q)
            f = actual(a, b, contrast(p), contrast(q))
            if t:
                self.assertEqual(f, (-1) ** (1 + i + j) * g)
            else:
                self.assertEqual(
                    g, (-1) ** h * (p[0] + (-1) ** i * p[1]) * (q[0] + (-1) ** j * q[1])
                )
                self.assertEqual(
                    f * g,
                    (-1) ** (i + j) * (p[0] ** 2 - p[1] ** 2) * (q[0] ** 2 - q[1] ** 2),
                )

    def test_lift(self):
        # A true pair-level solution after adjoining a quadratic irrational,
        # and a one-parameter family over the rational base itself.
        for n, w, f in [
            (5, [1, 35, 72, 92, 106, 2, 31, 87], c * c + 4 * c - 1),
            (4, [1, 35, 72, 106, 2, 31, 74, 87], c - 3),
        ]:
            eq, bad, _, P, s, _ = equations(n, w, R, [c])
            self.assertTrue(all(not v % f for v in eq))
            self.assertTrue(all(v % f for v in bad))
            V = {}
            for i, j in product(range(n), range(n, 8)):
                self.assertFalse((actual(w[i], w[j], P[i], P[j]) - 4 * s) % f)
                V[i, j] = actual(w[i], w[j], contrast(P[i]), contrast(P[j]))
            self.assertTrue(V[0, n] % f)
            for (i, j), coeff in V.items():
                self.assertFalse((coeff * V[0, n] - V[i, n] * V[0, j]) % f)

    def test_board(self):
        x, y, z = past(57, "voidcells")
        self.assertEqual([x["orbits"], y["orbits"], z["orbits"]], [6, 57, 22])
        self.assertEqual([matchings(i) for i in [3, 4, 5]], [120120, 1351350, 7567560])
        for r in [x, y, z]:
            self.assertEqual(
                sum(v[0] for _, v, _ in r["stages"]),
                matchings(r["n"]) * matchings(r["m"]),
            )
        self.assertEqual(y["stages"][0][1], [261428160, 0, 0, 0])
        self.assertEqual(z["stages"][1][1][-2:], [0, 0])
        self.assertEqual(x["stages"][0][1][-1], 1397760)
        self.assertEqual(len(y["cases"]) + len(z["cases"]), 148)
        for group in [y, z]:
            for k, w, h, u, _, name, *extra in group["cases"]:
                _, U, dim = signed_graph(group["n"], w)
                self.assertEqual((u, h), (len(U), dim))
                if not k:
                    self.assertEqual(name, "family")
                    self.assertEqual(extra[0]["generic"], [[], []])
                    self.assertEqual(len(extra[0]["exceptions"]), 12)
                    self.assertTrue(
                        all(t == [[], []] for _, t in extra[0]["exceptions"])
                    )
                else:
                    self.assertIn(name, ("empty", "quadratic"))
