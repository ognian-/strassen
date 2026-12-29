"""Independent branch points, Frobenius orbits, component and lattice calculations."""

import unittest
from collections import Counter
from itertools import product

from sympy import ZZ, Matrix, Poly, discriminant, symbols
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import smoothing as sm
from test_composition57_gln_descent import U, V, plus, power, scalar, times


class SmoothingTests(unittest.TestCase):
    def test_sheets(self):
        # Normalize the cover in the field of the four conjugate constants.
        # (None denotes infinity on any of the three coordinate lines.)
        def proj(b, n):
            if b is None:
                return None if n > 0 else scalar(0)
            if b == scalar(0) and n < 0:
                return None
            return power(b, n)

        def ratio(s, z):
            if s is None:
                return scalar(1)
            den = plus(s, z)
            if den == scalar(0):
                return None
            return times(plus(s, z, -1), power(den, -1))

        def F(v):
            s, u, w = v
            return proj(s, 17), proj(w, -17), proj(u, 17)

        A = [
            (scalar(0),),
            (None,),
            (U, V, plus(scalar(0), U, -1), plus(scalar(0), V, -1)),
            (scalar(6), scalar(11)),
            ((0, 0, 1, 0), (0, 0, 16, 0)),
        ]
        target = {ratio(s, z): [] for c in A for s in c for z in (U, V)}
        for w in product(range(17), repeat=4):
            h = power(w, 4)
            if h in target:
                target[h].append(w)
        target[None] = [None]
        answer = []
        for c in A:
            pts = {
                (s, u, v)
                for s in c
                for u in target[ratio(s, U)]
                for v in target[ratio(s, V)]
            }
            self.assertEqual({F(x) for x in pts}, pts)
            counts = Counter()
            for a in pts:
                b = F(a)
                cnt = 1
                while b != a:
                    cnt += 1
                    b = F(b)
                    self.assertLessEqual(cnt, 4)
                counts[cnt] += 1
            answer.append([k for k in sorted(counts) for _ in range(counts[k] // k)])
        self.assertEqual(answer, sm.orbits())

    def test_discriminant(self):
        w, s, e = symbols("w s e")
        self.assertEqual(discriminant(w**4 - s * w + e, w), 256 * e**3 - 27 * s**4)
        T = symbols("T")
        P = T * (T * T - 3) * (T - 2) * (T - 3)
        B = (T - 4) ** 2
        for a, z in sm.geometry()["specializations_by_eps4"].items():
            f = Poly(256 * a**3 * B**12 - 27 * P**4, T, modulus=17)
            self.assertEqual(z["disc_gcd_deg"] == 0, f.is_sqf)
            points = sum((x**4 - x * y + a) % 17 == 0 for y in [0] for x in range(17))
            for t in range(17):
                n = t**5 - 5 * t**4 + 3 * t**3 + 15 * t**2 - 18 * t
                points += sum(
                    (x**4 - x * n + a * (t - 4) ** 8) % 17 == 0 for x in range(17)
                )
            self.assertEqual(points, z["F17_points"])

    def test_lattices(self):
        # Compute component factors from the cycle Gram, not the presentation.
        for widths in ([4] * 6, [1] * 16 + [2] * 32 + [4] * 64, [2, 4, 8], [1, 1, 1]):
            A = Matrix.diag(*widths[:-1]) + widths[-1] * Matrix.ones(len(widths) - 1)
            v = [abs(int(x)) for x in smith_normal_form(A, domain=ZZ).diagonal()]
            self.assertEqual(v[:-1], sorted(widths)[:-2])
            self.assertEqual(v[-1], sum(widths[-2] * widths[-1] // x for x in widths))
            if max(widths) <= 4:
                self.assertEqual(
                    Counter(x for x in v if x > 1),
                    sm.graph([(x, 1) for x in widths])["nonunit"],
                )
        res = sm.fixed_groups()
        self.assertEqual([res[f"F{d}"]["orbits"] for d in (1, 2, 4)], [34, 62, 112])

    def test_push_pull(self):
        for fixed in (True, False):
            # Kernel of the dual map on coinvariants.
            counts = [1, 1, 2, 1, 1] if fixed else [1] * 6
            widths = [2, 2, 1, 4, 4] if fixed else [2, 2, 1, 1, 4, 4]
            n = len(widths)
            cover = Matrix(
                [[8 * x * y for x, y in zip(widths, counts, strict=True)]]
                + [
                    [widths[j] * ((i == j) - (j == 0)) for j in range(n)]
                    for i in range(1, n)
                ]
            )
            base = Matrix(
                [counts]
                + [[4 * ((i == j) - (j == 0)) for j in range(n)] for i in range(1, n)]
            )
            push = Matrix.diag(*(4 // x for x in widths))
            order = 16 if fixed else 8
            z = Matrix(
                [
                    [
                        w * k // (2 if fixed else 1)
                        for w, k in zip(widths, counts, strict=True)
                    ]
                ]
            )
            self.assertTrue(all(x.is_Integer for x in cover * push * base.inv()))
            self.assertTrue(all(x.is_Integer for x in z * push * base.inv()))
            self.assertEqual(
                next(
                    i
                    for i in range(1, 17)
                    if all(x.is_Integer for x in i * z * cover.inv())
                ),
                order,
            )
            self.assertEqual(
                abs(cover.det()) * (8 if fixed else 16), abs(base.det()) * order
            )
