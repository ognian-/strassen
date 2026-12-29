import itertools
import unittest
from collections import Counter
from math import log, pi, sqrt

from composition.fiftyseven import twotip
from composition.fortyseven.common import past


class TreeBounds(unittest.TestCase):
    def test_two_points(self):
        D = past(57, "twotip")
        for q in D["seams"]:
            self.assertEqual(
                [[k, l] for k, _, _, _, l, _, _ in q["contacts"][1:]],
                [[k, q["tips"][0] + 1] for k in (1, 2, 5, 11)],
            )
            self.assertEqual(len({u[5] for u in q["contacts"][1:]}), 1)
        for q in D["twice"]:
            self.assertEqual(len({u[2] for u in q["data"]}), 1)
        Y = twotip.outside((0, 0), 5)
        self.assertEqual(len(Y), 18)
        self.assertEqual(twotip.forest(Y, [(0, 0), (0, 1)]), 1)
        # Repeated directed cycle plus a second unit in parallel at each vertex.
        Z = Counter({e: 3 for e in Y})
        self.assertEqual(twotip.forest(Z, [(0, 0)]), 3**17)
        self.assertEqual(twotip.forest(Z, [(0, 0), (0, 1)]), 3**16)

    def test_moments(self):
        I, d2, d3, mass, u, s = past(57, "profilegain")["constants"][-1]
        A = past(57, "radialmoments")
        self.assertAlmostEqual(float(A[0][1]), mass, 9)
        self.assertAlmostEqual(float(A[0][2]), u, 9)
        self.assertAlmostEqual(float(A[0][3]), s, 9)
        self.assertTrue(
            all(float(a[3]) < float(b[3]) for a, b in itertools.pairwise(A))
        )
        self.assertTrue(0 < d2 - float(A[-1][3]) < 0.00005)
        self.assertLess(abs(d3 - float(A[-1][4])), 0.00003)
        self.assertAlmostEqual((0.5 - mass) ** 2 / (4 * pi * sqrt(3) * mass), s, 9)
        self.assertAlmostEqual(I, -1.15110, 5)

    def test_integer_experiments(self):
        rows = past(57, "profilegain")["diagnostics"]
        for k, r in enumerate(rows):
            leading, widened = map(str, r["spans"])
            a, b, c, d = [
                r["cases"][name]
                for name in [leading + "=", widened + "=", widened + "+", widened + "-"]
            ]
            self.assertEqual(c[4] < b[4], k >= 3)
            self.assertEqual(b[4] < a[4], k >= 1)
            self.assertGreater(d[4], max(b[4], c[4]))
            L = r["n"] * 3
            q = sqrt(L / log(L))
            self.assertLess(abs((c[2] + c[3]) / q - c[4]), 1e-6)

    def test_variation(self):
        from composition.fiftyseven.profilegain import base, patch
        from composition.fiftysix.ellipseloss import marked, totals

        for sign in (-1, 0, 1):
            E = patch(480, 4, 0.3 * sign)
            D = totals(E)
            p = max(D, key=D.get)
            T, M, D, B = marked(E, p)
            r = base.prices(E, True)
            self.assertEqual(int(r["trees"]), T)
            self.assertEqual(int(r["based"]), B)
            self.assertEqual(B * D, M * T)
