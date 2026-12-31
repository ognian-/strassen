"""Decode all signed question trees and substitute general real frames."""

import json
from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine.multiply import signed
from composition.lvi_pilot.transport import mul


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


class TestChoices(TestCase):
    def test_trees(self):
        T = signed()

        def visit(p, S, bill):
            if len(S) == 1:
                self.assertEqual(p, S)
                return
            a, b, *after = p
            self.assertEqual(sum(v * v for v in a + b), bill[0])
            z = np.einsum("i,j,nijk->nk", a, b, T[S])
            groups = {}
            for i, t in zip(S, z, strict=True):
                groups.setdefault(tuple(t), []).append(i)
            if not after:
                self.assertEqual(len(bill), 1)
                self.assertEqual(len(groups), len(S))
                return
            node = {p[0]: p for p in groups.values()}
            self.assertEqual(sorted(node), sorted(i for i, _ in after[0]))
            for i, t in after[0]:
                visit(t, node[i], bill[1:])

        x = data("askplane")
        good = set()
        for bill, yes, *root in x["menus"]:
            if yes:
                good.add(tuple(bill))
                visit(root[0], list(range(480)), bill)
        self.assertEqual(good, {(2, 5), (2, 2, 3), (2, 3, 2)})
        self.assertEqual([x[1] for x in x["under_seven"]], x["queries"][:3])

    def test_planar_signs(self):
        # Obtain actual triples directly, compare shortest Hamming balls
        # and verify the four-read procedure for every possible answer.
        X = signed() @ np.arange(1, 8)
        out = set()
        for t in X:
            i = abs(int(t[0, 1])) - 1
            q = next(j for j in range(2, 7) if j != i)
            out.add(tuple(t[u, v] for u, v in [(0, 1), (0, q), (1, q), (i, q)]))
        self.assertEqual(len(out), 480)
        sizes = data("askplane")["signs"]
        self.assertEqual(sum(v for _, v in sizes["planes"]), 435)
        self.assertEqual(max(t for t, _ in sizes["planes"]), 3)
        self.assertTrue(all(lo > budget for k, lo, hi, budget in sizes["repeat"]))

    def test_gap(self):
        T = signed()
        U = T[T[:, 0, 1, 2] == 1]
        self.assertEqual(len(U), 48)
        d = data("angularlaw")
        for y, n, prices in d["finite"]:
            p = np.einsum("njk,j->nk", U[:, 2, 4:], y)
            q = np.einsum("njk,j->nk", U[:, 3, 4:], y)
            i, j = np.triu_indices(48, 1)
            a, b = p[i] - p[j], q[i] - q[j]
            self.assertFalse((a * b).any())
            self.assertEqual(n, 40 if 0 in y else 48)
            for s, t, k, l, _bins, _scale in prices:
                from fractions import Fraction

                v = Fraction(s)
                g = (v.denominator - v.numerator) * (a * a).sum(
                    axis=1
                ) + v.numerator * (b * b).sum(axis=1)
                self.assertEqual((k, l), (int(i[g.argmin()]), int(j[g.argmin()])))
                self.assertEqual(
                    Fraction(t),
                    Fraction(int(min(g)), v.denominator * sum(a * a for a in y)),
                )
        self.assertEqual(d["finite"][0][2][0][1], "4/9")
        self.assertEqual(d["finite"][2][2][2][1], "4/9")


class TestPolar(TestCase):
    def test_analytic_projection(self):
        # Use full Cayley multiplication in the original frame and a
        # rotated 3-frame of each orientation on the complement.
        rng = np.random.default_rng(591)
        for c, d in combinations((0.2, 0.3, 0.7, 0.9, 1.0), 2):
            a, b = (1 - c * c) ** 0.5, (1 - d * d) ** 0.5
            A, B = a * d, b * c
            U = np.linalg.qr(rng.normal(size=(3, 3)))[0]
            V = np.linalg.qr(rng.normal(size=(3, 3)))[0]
            for R in (U, -U):
                y = V[:, 0]
                h = R @ y
                x = (0, a, 0, 0, c, 0, 0, 0)
                z = (0, 0, b, 0, 0, *(d * h))
                out = np.array(mul(x, z))
                outside = R.T @ out[5:]
                rho = np.linalg.norm(outside - y * (y @ outside))
                self.assertAlmostEqual(
                    rho**2, (A * h[2] - B) ** 2 + (A * A - B * B) * h[1] ** 2
                )
                self.assertAlmostEqual(np.linalg.norm(out), 1.0)
                t = outside + B * h[1] * y
                self.assertTrue(
                    np.allclose(
                        R @ t,
                        A * np.cross(h, (1, 0, 0)) - B * (np.eye(3)[1] - h * h[1]),
                    )
                )
                x = (0, *h, -1, 0, 0, 0)
                z = (0, 0, 0, 0, 0, *(R @ V[:, 1]))
                raw = mul(x, z)
                self.assertAlmostEqual(
                    (R @ V[:, 2]) @ raw[5:], -np.linalg.det(R) * np.linalg.det(V)
                )

    def test_speeds(self):
        for c, d in ((0.15, 0.8), (2**-0.5, 1.0), (0.85, 0.87)):
            a, b = (1 - c * c) ** 0.5, (1 - d * d) ** 0.5
            A, B = a * d, b * c
            s = (d * d - c * c) ** 0.5
            for sign in (-1, 1):
                r = np.array([sign * s / A, 0, B / A])
                for dir_ in (np.array([r[2], 0, -r[0]]), np.array([0, 1, 0])):
                    self.assertAlmostEqual(
                        np.linalg.norm(dir_ * np.array([d, c, c * d])), c
                    )
                    z = A * np.cross(dir_, [1, 0, 0]) + B * dir_[1] * r
                    self.assertAlmostEqual(np.linalg.norm(z), s)
            self.assertGreaterEqual(2 * (c**-2 + s**-2), 8.0 - 1e-12)
