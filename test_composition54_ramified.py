"""Independent geometric, local module and lifted address controls."""

from fractions import Fraction
from itertools import product
from unittest import TestCase

import numpy as np
import sympy as sp

from composition.fiftyfour.arcprices import count, height
from composition.fiftyfour.arcwords import outputs
from composition.fiftyfour.common import past


class Ramification(TestCase):
    def test_degree_price(self):
        p = past(54, "flexgluing")
        self.assertEqual(p["norm11"], 167362709161)
        self.assertEqual(sum(r["points"] for r in p["translations"]), 9)
        for n, d, e in p["flex_price"]:
            self.assertEqual(d, 14)
            cand = [
                m for m in range(1, 3 * n + 1, 2) if m % 3 == 0 and (m // 3) % n == 0
            ]
            m = min(cand)
            r = (m - 1) // 2
            self.assertEqual(e, 2 * (r * r - r * m + m * m))
            self.assertEqual(e, 2 * ((r + 1) ** 2 - (r + 1) * m + m * m))

    def test_j(self):
        # General cubic before removing the quadratic term.
        for d, j in [
            (-112, past(54, "jetobstruction")["j"]),
            (Fraction(19, 2), past(54, "flexgluing")["j_repair"]),
        ]:
            b2, b4, b6 = 36, -12 * d, 4 * d * d
            b8 = Fraction(b2 * b6 - b4 * b4, 4)
            delta = -b2 * b2 * b8 - 8 * b4**3 - 27 * b6**2 + 9 * b2 * b4 * b6
            self.assertEqual(Fraction((b2 * b2 - 24 * b4) ** 3, delta), Fraction(j))

    def test_split_values(self):
        # Evaluate the formulas at both points using numerical complex
        # coordinates, without the reduced trace polynomial.
        w = (-1 + 1j * 3**0.5) / 2
        for u in (-2, (-1 + 1j * 27**0.5) / 14, (-1 - 1j * 27**0.5) / 14):
            d = -4 * (3 * u * u - 3 * u + 1) / u**3
            beta = (w - w * w) * (u - 1)
            slope = (-6 + 18 * u + 3 * d * u * u) / (2 * beta)
            vals = []
            for z in np.roots([u, 2 * u - 1, u]):
                y = (1 + z) ** 3 * beta
                self.assertLess(
                    abs(y * y - z**6 - (d + 2) * z**3 - 1) / (1 + abs(y * y)), 1e-10
                )
                U = w * z / (1 + w * z) ** 2
                V = y / (1 + w * z) ** 3
                H = (z + w * w) / (z + w)
                vals.append(1 / ((V + beta + slope * (U - u)) * H**3))
            rho = vals[0] / vals[1]
            S = rho + 1 / rho
            if u == -2:
                self.assertLess(abs(S + 1), 1e-10)
            else:
                self.assertLess(abs(S * S + 5 * S + 7), 1e-10)
                self.assertGreater(abs(abs(rho) - 1), 0.1)

    def test_derivative(self):
        p = past(54, "jetobstruction")
        self.assertEqual(
            [sp.sympify(v["log_ratio_squared"]) for v in p["two_fibres"]],
            [-sp.Rational(1, 3)] * 2,
        )
        eta = sp.sqrt(-3)
        B = 6 * eta
        self.assertEqual(
            -((3 * B / 2 - 5 * B / 6) * eta) / (-B / 4) - 3 * eta, -eta / 3
        )
        self.assertEqual(past(54, "ramified")["twice_valuations"], [-3, -7, 0])

    def test_local_module(self):
        X, s, x, u = sp.symbols("X s x u")
        doc = past(54, "abelboundary")
        K = sp.Matrix(doc["kernel"]).applyfunc(sp.sympify)
        y = X * x
        row = sp.Matrix([[X, x - u]])
        for t in row * K - y * row:
            self.assertEqual(sp.rem(t, x * x - s * x - X, x), 0)
        v = s - u
        a = u * (u - s)
        I = sp.Matrix([[X - a, y - v * a]])
        for t in I * sp.Matrix(doc["change"]).applyfunc(sp.sympify) - (x - v) * row:
            self.assertEqual(sp.rem(t, x * x - s * x - X, x), 0)
        self.assertEqual(sp.Matrix(doc["tangent"]).applyfunc(sp.sympify).rank(), 2)


class Arcs(TestCase):
    def test_all_normalized_residues(self):
        for p, r, N in product((3, 5), (0, 1, 2, 4, 10), range(1, 7)):
            P = p**N
            w = set()
            for u in range(P):
                a = (u * u - p ** (2 * r)) % P
                if a % p == 0:
                    w.add((a, u * a % P))
            self.assertEqual(len(w), count(p, N, r, height(N, r)))
            self.assertEqual(len(w), count(p, N, r, 4 * N + 1))
            if N > 1:
                self.assertLess(len(w), count(p, N, r, height(N, r) - 1))

    def test_population(self):
        p = past(54, "arcprices")
        self.assertEqual((p["cases"], p["last_false"]), (650, 640))
        a, b = [w for w in p["sample"] if w["N"] == 8 and w["contact"] >= 3]
        self.assertEqual((a["initial"], a["arc"]), (b["initial"], b["arc"]))
        self.assertEqual((a["through_stop"][12], b["through_stop"][12]), (13011, 13015))
        self.assertEqual(
            [height(n, 100, False) for n in (3, 4, 5, 6, 7)], [5, 10, 10, 16, 16]
        )

    def test_address_table(self):
        data = past(54, "arclabels")
        self.assertEqual((data["projections"], data["different"]), (545, 144))
        d = {}
        jets = past(54, "arcjets")
        self.assertEqual((jets["checked"], jets["projected"]), (10609312, 630))
        for w in jets["panels"]:
            if w["ring"] == "series":
                for m, loss in enumerate(w["series_only"], 1):
                    d[w["q"], w["r"], m] = loss
        for w in data["tests"]:
            key = w["prime"], w["contact"], w["horizon"]
            if key in d:
                self.assertEqual(w["only_series"][-1], d[key])

    def test_reverse_fibres(self):
        a, y, f, Y, F = outputs(3, 9, 2)
        # Work with one explicit target second coordinate, then all first values.
        J = np.flatnonzero(Y == F[3])[0]
        self.assertEqual(int((F == Y[J]).sum()), 3**5)
        for value in np.unique(y):
            self.assertEqual(int((f == value).sum()) % (3**6), 0)
        self.assertEqual(int(a[3]), 9)

    def test_forward_cost(self):
        v = past(54, "arcwords")
        self.assertEqual(v["pairs"], 58661688033)
        for w in v["tests"]:
            power = max(0, w["M"] - 8) if w["prime"] == 3 and w["contact"] >= 2 else 0
            self.assertEqual(w["messages"], 3**power)
