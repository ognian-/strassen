"""Independent four-site witness and coefficient checks for the equal halves."""

import itertools
import json
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase

import sympy as sp

from composition.fiftysix import twohalves as a

ARCHIVE = Path(__file__).parent / "artifacts/campaign56/twohalves.json"


def literal(H, P, Q):
    # Four ungrouped maps, then explicit contraction by Kronecker.
    def local(g):
        A = sp.zeros(len(g), 16)
        B = sp.zeros(len(g), 16)
        for i, row in enumerate(g):
            for x, w in row.items():
                A[i, x] = w
                B[i, x] = 1
        return [A[:, x] * B[:, x].T for x in range(16)]

    X, Y = map(local, (P, Q))
    return sum(
        (
            H[i, j] * sp.kronecker_product(X[i], Y[j])
            for i, j in itertools.product(range(16), repeat=2)
            if X[i] != sp.zeros(len(P)) and Y[j] != sp.zeros(len(Q))
        ),
        sp.zeros(len(P) * len(Q)),
    )


def triple(i, j, k, w):
    return {i: 1, j: w, k: -w}


class Halves(TestCase):
    def test_four_site_partial(self):
        H = sp.Matrix(16, 16, lambda i, j: (-1) ** ((int(i) & int(j)).bit_count()))
        for t in (Q(1, 3), Q(1, 2)):
            row = [{0: 1}, {1: 1}, {2: t, 4: 1 - t}, triple(3, 8, 10, 1)]
            col = [{0: 1}, {8: 1}, {2: 1 / (1 - t), 6: -t / (1 - t)}]
            if t == Q(1, 3):
                col += [
                    triple(4, 1, 15, 1 - t),
                    triple(10, 3, 5, t / (1 - 2 * t)),
                    triple(12, 11, 13, (1 - t) / (1 - 2 * t)),
                ]
            else:
                col += [
                    triple(4, 1, 5, 1),
                    triple(10, 3, 15, t / (1 - t)),
                    triple(12, 9, 11, (1 - t) / t),
                ]
            self.assertEqual(literal(H, row, col), sp.eye(24))
            col[-1][12] += 1
            self.assertNotEqual(literal(H, row, col), sp.eye(24))
        self.assertEqual(
            sum(
                ((-1) ** ((x & 11).bit_count()) - (-1) ** ((x & 13).bit_count())) * w
                for x, w in row[2].items()
            ),
            0,
        )
        self.assertNotEqual(
            sum((-1) ** ((x & 12).bit_count()) * w for x, w in row[2].items()), 1
        )

    def test_lift_vs_scalar(self):
        # Both homogeneous equations in (1,t,z) have a generic solution
        # away from all three prohibited values. On z=t*t the second root is 1.
        for n in (2, 3):
            R = a.update((), (1, -1 - n, n))
            forbidden = frozenset({Q(0), Q(1), Q(1, 2)})
            self.assertTrue(a.geom(R, forbidden))
            self.assertEqual(a.scalar(R, forbidden), n == 3)
        p = json.loads(ARCHIVE.read_text())
        self.assertEqual(sum(r["splits"] for r in p["distinct"]), 16)

    def test_unscaled_equations(self):
        H = [[(-1) ** ((i & j).bit_count()) for j in range(16)] for i in range(16)]
        for k in range(3):
            _, _, x, y = a.layouts(k)
            for u, v in itertools.product(x[::5], y[::7]):
                c = a.polynomial(u, v, k)
                ratios = set()
                for s, t in [(3, 3), (4, 4), (5, 5), (3, 4), (4, 5)]:
                    if k and s != t:
                        continue

                    def primitive(q, g):
                        A, B = g[3:5]
                        return [B[0] + q * B[1], A[0] + q * A[1], -A[0] - q * A[1]]

                    diff = sum(
                        (H[i][j] - 1) * r * w
                        for i, r in zip(u[:3], primitive(t, u), strict=True)
                        for j, w in zip(v[:3], primitive(s, v), strict=True)
                    )
                    expected = sum(
                        f * g
                        for f, g in zip(c, [1, s, t, s * t] if not k else [1, t, t * t])
                    )
                    if not expected:
                        self.assertFalse(diff)
                    else:
                        ratios.add(Q(diff, expected))
                self.assertEqual(len(ratios), int(bool(c)))
                self.assertNotIn(Q(0), ratios)

    def test_repeated_roots(self):
        x, y = sp.symbols("x y")
        p = json.loads(ARCHIVE.read_text())["repeated"]
        for rows, _, solutions in p["nonempty"]:
            polys = [a + b * x + c * y + d * x * y for a, b, c, d in rows]
            roots = sp.solve_poly_system(polys, x, y)
            self.assertEqual(
                {(str(a), str(b)) for a, b in roots}, {tuple(w[:2]) for w in solutions}
            )
            self.assertTrue(all({a, b} & {0, 1, sp.Rational(1, 2)} for a, b in roots))
