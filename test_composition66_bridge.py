"""Independent arithmetic and damaged-reader checks for LXVI."""

import json
import subprocess
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import sympy as sp

from composition.sixtysix import attenuation

BASE = Path(__file__).parent / "artifacts/campaign66"


def read(name):
    return json.loads((BASE / f"{name}.json").read_text())


def rank(rows, p):
    reduced = {}
    for row in rows:
        a = [int(t) % p for t in row]
        for j in range(len(a)):
            if not a[j]:
                continue
            if j not in reduced:
                reduced[j] = [t * pow(a[j], -1, p) % p for t in a]
                break
            a = [(t - a[j] * u) % p for t, u in zip(a, reduced[j], strict=True)]
    return len(reduced)


class TestInverse(TestCase):
    def test_action(self):
        for f in read("inverse")["fields"]:
            M = sp.Matrix(f["operator"])
            G = sp.Matrix(f["gram"])
            self.assertEqual(M * G, G * M.T)
            d = f["degree"]
            m = 21 // d
            self.assertEqual(G.det(), f["p"] ** (d - 1))
            self.assertEqual(M.charpoly().all_coeffs(), f["poly"])
            self.assertTrue(M.charpoly().as_poly().is_irreducible)
            self.assertEqual(
                21 * m * (M * M).trace() - (m * M.trace()) ** 2, {7: 1566, 3: 686}[d]
            )
            self.assertEqual(16 + f["rank"], {7: 53, 3: 49}[d])
        Q = read("twice")
        self.assertEqual(Q["gram"], [[0, 0, 0], [0, 0, 0], [0, 0, 2]])
        for x, y, u, v in Q["restrictions"]:
            self.assertEqual(y - 2 * x, u + v)
            self.assertEqual(
                y * y + (u + v) ** 2 + 4 * x * (x - y) - 8 * u * v, 2 * (u - v) ** 2
            )

    def test_weighted_cuts(self):
        panel = read("fiftyfour")
        p = 457
        sixth = [pow(x, 6, p) for x in range(p)]
        z = [
            (x, y, pow(x, 5, p), pow(y, 5, p))
            for x in range(1, p)
            if pow(x, 24, p) == 1
            for y in range(p)
            if (1 + sixth[x] + sixth[y]) % p == 0 and (y == 0 or pow(y, 24, p) == p - 4)
        ]
        self.assertEqual(len(z), 78)
        self.assertEqual(panel["slope_numerator"], -1)
        for i, (a, b, c, d) in enumerate(z):
            self.assertEqual((1 + a * c + b * d) % p, 0)
            self.assertEqual(
                (4 * (a**2 + a**4 + c**2 + c**4) - d**6) % p, panel["germ"][i]
            )
        exps = panel["primitive"]
        for case in panel["cases"]:
            wt = case["weight"]
            self.assertEqual(wt.count(0), 24)
            for x, y in [(0, 1), (2, 3)]:
                for j in range(13):
                    for k in range(13 - j):
                        self.assertEqual(
                            sum(
                                w * u[x] ** j * u[y] ** k
                                for u, w in zip(z, wt, strict=True)
                            )
                            % p,
                            0,
                        )
            M = [
                [
                    sum(
                        w * a ** (j + 5 * r) * b ** (k + 5 * s)
                        for (a, b, _, _), w in zip(z, wt, strict=True)
                    )
                    % p
                    for _, r, s in exps
                ]
                for _, j, k in exps
            ]
            self.assertEqual(rank(M, p), 16)
            self.assertEqual(
                [[i, j, M[i][j]] for i, j in product(range(19), repeat=2) if M[i][j]],
                case["mixed_entries"],
            )
        self.assertEqual(rank([case["weight"] for case in panel["cases"]], p), 2)

    def test_two_branches(self):
        a = read("germ")
        labels = set(a["rows"] + [a["dropped"]])
        self.assertEqual(len(labels), 45)
        self.assertEqual(len({t for pair in a["pairs"] for t in pair} & labels), 40)
        A, B, C = a["nodes"][a["dropped"]]["quadratic"]
        for b in a["branches"]:
            r = b["t"]
            self.assertEqual((A + B * r + C * r * r) % 457, 0)
            self.assertNotEqual((B + 2 * C * r) % 457, 0)
            self.assertEqual(
                [
                    i
                    for i, f in enumerate(b["orders"])
                    if not any(f[:3]) and i not in labels
                ],
                a["forced"],
            )
        self.assertEqual(
            set(read("tangent")["delayed"]) - set(a["forced"]), {35, 36, 71, 76}
        )


class TestReaders(TestCase):
    def test_nine_addresses(self):
        a = read("marks")
        M = a["matrix"]
        self.assertEqual(
            [sum(v[k] * i for i, k in enumerate(a["order"], 1)) for v in M], a["cost"]
        )
        self.assertEqual((sum(a["cost"]), max(a["cost"])), (96, 17))
        h = Counter()
        for x, y in combinations_with_replacement(combinations(M, 7), 2):
            D = [
                [u - v for u, v in zip(b, c, strict=True)]
                for b, c in zip(x, y, strict=True)
            ]
            k = rank([b + d for b, d in zip(x, D, strict=True)], 65537)
            self.assertEqual(k, 4 + min(3, sum(any(t) for t in D)))
            h[k] += 1
        self.assertEqual(h, {4: 36, 5: 63, 6: 102, 7: 465})

    def test_specialization(self):
        a, b = read("attenuation")
        self.assertEqual([len(x["factors"]) for x in (a, b)], [1, 14])
        self.assertEqual(attenuation.reduce_poly((0, 0, 1), (-1, 1, 1)), (1, -1))
        self.assertEqual(attenuation.second((0, 1), (1, 1), (-1, 1, 1)), (1, 0))
        # The old successful affine order, using a nonconstant second
        # coordinate in a real quadratic field. The census exits on a hit.
        v = [
            (a, 0, b)
            for a, b in sorted([(1, 1), (4, 0), (0, 0), (2, 1), (0, 0), (3, 0), (0, 1)])
        ]
        labels = [v.index(i) for i in v]
        row = attenuation.entry(v, (-1, 1, 1), labels)
        with TemporaryDirectory() as name:
            path = Path(name) / "pass"
            subprocess.run(
                [
                    "g++",
                    "-std=c++17",
                    str(attenuation.HERE / "vertical.cpp"),
                    "-o",
                    str(path),
                ],
                check=True,
            )
            a = subprocess.run(
                [path],
                text=True,
                input=attenuation.lines([row]),
                capture_output=True,
                check=False,
            )
            self.assertEqual(a.returncode, 1)
            self.assertEqual(sorted(map(int, a.stderr.split())), labels)

    def test_mode_denominator(self):
        for h, d, c in read("stride")["coefficients"]:
            A = sp.zeros(h + 1)
            A[0, 0] = sp.Rational(1, 6)
            for i in range(h):
                A[i, i + 1] = A[i + 1, i] = 1
            r = sum(Fraction(k, 36**i) for i, k in enumerate(c))
            self.assertEqual((A ** (2 * d)).trace(), r)
            self.assertEqual(r.denominator, 36**d)
