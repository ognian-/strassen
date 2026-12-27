"""Independent checks for the integer spiral restriction assessment."""

import json
from itertools import combinations, product
from math import factorial
from pathlib import Path
from unittest import TestCase

import sympy as sp

from composition.lv_pilot import rays


def walk(rings):
    """Generate an outward walk by turn counts alone."""
    x = y = 0
    yield x, y
    u, v = 1, 0
    for i in range(1, 2 * rings + 2):
        for _ in range(2):
            for _ in range(i):
                x += u
                y += v
                yield x, y
            u, v = -v, u


class RayAssessment(TestCase):
    def test_artifact(self):
        path = Path(__file__).parent / "artifacts/campaign55_pilot/rays.json"
        self.assertEqual(json.loads(path.read_text()), rays.run())

    def test_turns_and_seam(self):
        labels = {p: n for n, p in enumerate(walk(20), 1)}
        for r in range(1, 21):
            for s in range(4):
                for t in range(1, 2 * r + 1):
                    p, n = rays.chart(r, s, t)
                    self.assertEqual(labels[p], n)
                q, m = rays.chart(r, (s + 1) % 4, 0)
                self.assertEqual(q, p)
                self.assertEqual(n - m, 8 * r if s == 3 else 0)
            for sign in (-1, 1):
                D = rays.shear_boundary(r, sign)
                self.assertEqual(D.rank(), 7)
                y = D * sp.Matrix([0, 1] * 4)
                self.assertEqual(list(y), [0] * 6 + [-8 * r * sign, 0])

    def test_spaced(self):
        # Direct monomial matrices with both origins.
        for d, h in ((1, 1), (1, 3), (2, 2)):
            labels, diag = rays.newton(d, h)
            n = 8 * d
            self.assertEqual(diag, [factorial(i) * h**i for i in range(n)])
            for delta in (0, 1):
                V = sp.Matrix([[(x + delta) ** k for k in range(n)] for x in labels])
                self.assertEqual(rays.smith(V), diag)

    def test_missing_direction(self):
        # Generate the subgroup by ordinary powers in the original label.
        labels = (86, 96, 106, 116)
        image = {(0, 0, 0, 0)}
        for k in range(4):
            basis = tuple(pow(x, k, 125) for x in labels)
            old = image
            image = set()
            y = (0, 0, 0, 0)
            while not image or y not in old:
                image.update(tuple((a + b) % 125 for a, b in zip(z, y)) for z in old)
                y = tuple((a + b) % 125 for a, b in zip(y, basis))
        self.assertEqual(len(image), 15625)
        witness = (25, 0, 25, 0)
        self.assertNotIn(witness, image)
        projections = [
            {tuple(row[i] for i in I) for row in image}
            for I in combinations(range(4), 3)
        ]
        for I, T in zip(combinations(range(4), 3), projections, strict=True):
            self.assertIn(tuple(witness[i] for i in I), T)
        # Within the pure second-order slice all triples are unrestricted.
        self.assertTrue(
            all(
                len({t for t in T if all(x % 25 == 0 for x in t)}) == 125
                for T in projections
            )
        )
        for a, b, c, d in product(range(5), repeat=4):
            self.assertEqual(
                (25 * a, 25 * b, 25 * c, 25 * d) in image,
                (-a + 3 * b - 3 * c + d) % 5 == 0,
            )

    def test_corner(self):
        # Solve in the original power basis independently of the Newton test.
        n, h, _ = rays.corner(1)
        nodes, _ = rays.newton(1, h)
        for missing in range(-1, n):
            xs = [x for i, x in enumerate(nodes) if i != missing]
            V = sp.Matrix([[a**j for j in range(len(xs))] for a in xs])
            y = sp.Matrix(
                [factorial(n - 1) * h ** (n - 2) if a == nodes[1] else 0 for a in xs]
            )
            self.assertEqual(all(c.is_integer for c in V.inv() * y), missing >= 0)

    def test_readers(self):
        allowed = {
            w
            for w in product(range(5), repeat=4)
            if any(w)
            and all(
                sum(a * x**k for a, x in zip(w, (-3, -1, 1, 3))) % 5 == 0
                for k in range(3)
            )
        }
        self.assertEqual(len(allowed), 4)
        self.assertTrue(all(all(w) for w in allowed))
        for k in range(4):
            A, B = rays.bases(k)
            self.assertEqual(A.row_join(B).rank(), 4 if k else 1)
