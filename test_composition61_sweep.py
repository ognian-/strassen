"""Check actual invariant factors, torus schedules and a minimal mod-two failure."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.sixtyone.sweep import basis


class Insertion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign61/sweep.json").read_text()
        )

    def test_smith(self):
        for p in self.data["panels"]:
            if not p.get("insertion"):
                continue
            n, k = p["n"], p["k"]
            actual = smith_normal_form(Matrix(p["insertion"]), domain=ZZ)
            self.assertEqual(
                list(map(abs, actual.diagonal())),
                [2 ** (len(s) - k) for s, i in basis(n, k)],
            )
            self.assertEqual(abs(actual.det()), 2 ** p["index_exponents"][1])

    def test_clocks(self):
        for n, b in self.data["clocks"].items():
            self.assertTrue(3 ** (len(b[0]) - 1) < int(n) <= 3 ** len(b[0]))
            for r, t in combinations(b, 2):
                self.assertTrue(
                    any(
                        abs(x * v - y * u) == 1
                        for (x, y), (u, v) in zip(r, t, strict=True)
                    )
                )

    def test_triangle(self):
        self.assertEqual(self.data["face_smith"]["012345"], [1] * 9 + [2])
        self.assertTrue(
            all(set(v) == {1} for k, v in self.data["face_smith"].items() if len(k) < 6)
        )
