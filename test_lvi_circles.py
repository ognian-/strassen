"""Cross-check radial lengths via real coefficient elimination and the LV orbit basis."""

import unittest
from math import gcd

from sympy import Matrix, eye

from composition.fiftyfive import oddmotion, ulamodd
from composition.lvi_pilot import circles as c


def inside(p):
    """Eliminate by reversal. Strict dominance certifies each unit-circle step."""
    total = 0
    while len(p) > 1:
        if p[-1] == 0:
            p.pop()
            continue
        u, v = p[0], p[-1]
        if abs(u) == abs(v):
            raise ArithmeticError("indeterminate reciprocal step")
        if abs(u) > abs(v):
            p = [u * a - v * b for a, b in zip(p, p[::-1], strict=True)][:-1]
        else:
            p = [v * a - u * b for a, b in zip(p, p[::-1], strict=True)][1:]
            total += 1
        g = gcd(*p)
        p = [i // g for i in p]
    assert p[0]
    return total


class CircleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = c.run()

    def test_interior(self):
        subsets, _ = ulamodd.incidence(5)
        _, _, h = ulamodd.orbit_matrix(5, subsets)
        columns = h * ulamodd.basis(5)
        for (a, b), row in zip(c.ANNULI, self.record["slopes"], strict=True):
            counts = []
            for s in subsets:
                readings = []
                for t in (a, b):
                    p = [0] * (s[-1] - s[0] + 1)
                    for i, j in enumerate(s):
                        p[j - s[0]] = (
                            3 ** (4 - i) * (2 * t) ** (j - s[0]) * c.B ** (s[-1] - j)
                        )
                    self.assertEqual(gcd(*p), 1)
                    readings.append(inside(p))
                self.assertEqual(*readings)
                counts.append(readings[0])
            self.assertEqual(Matrix([counts]) * columns, Matrix([row]))
        self.assertEqual(
            Matrix(self.record["inverse"]) * Matrix(self.record["slopes"]), eye(4)
        )

    def test_ordinary_determinants(self):
        d = [0, *self.record["cyclic_determinants"]]
        self.assertEqual(d[:6], [0, 3, 15, 27, 15, 3])
        for i in range(1, 13):
            f = c.calibration.gain(i)
            for j in range(i):
                self.assertEqual(
                    (
                        f[1 << j] * (d[i] - 2 * d[i - 1])
                        - (d[i - j] - 2 * d[i - j - 1]) * 2**j
                    )
                    % (1 << i),
                    0,
                )

    def test_positive_representatives(self):
        offsets = ulamodd.offset_map(5)
        signed = c.from_words()
        moments = [0] * 5
        for s, b in offsets.items():
            self.assertEqual(b, sum(c.polynomial(s)) << s[0])
            for i in range(5):
                moments[i] += signed[ulamodd.mask(s)] * b**i
        self.assertEqual(moments, self.record["signed_offset_moments"])
        self.assertEqual(moments, [0, 0, 0, 0, -91729428480])

    def test_twelve_sites(self):
        sites, k, _, _ = oddmotion.rows(6)
        tests = []
        for s in sites:

            def lag(r, s=s):
                return min((3 + j for j in s if j - r in s), default=11)

            p = c.polynomial(s)
            h = len(p) - 1
            q = [v * 9**j * 5 ** (h - j) for j, v in enumerate(p)]
            tests.append(
                [
                    inside(q),
                    int((lag(1), lag(3)) == (6, 9)),
                    int((lag(2), lag(4)) == (8, 10)),
                ]
            )
        self.assertEqual(
            Matrix(tests).T * Matrix(k), Matrix(self.record["exchange"]["twelve_sites"])
        )

    def test_invalid_certificates(self):
        self.assertRaises(AssertionError, c.certify, [1, 1], [(0, 0)])
        self.assertRaises(AssertionError, c.certify, [1, 2, 1], [(-c.D, 0)] * 2)
        self.assertRaises(AssertionError, c.slope, [(c.D - 1, c.D + 1)], 638, 640)
        self.assertEqual(self.record["roots"], 1008)
        self.assertEqual(self.record["gap_1e8"], [129320137, 129320138])
