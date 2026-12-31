"""Independent checks for the finite Jacobi and signed-loop experiments."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftynine._jacobiplanes import add, neg, omega, planes
from composition.fiftynine.jacobi import area


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/jacobi.json").read_text()
        )

    def test_corner(self):
        D = self.data["planes"]
        self.assertEqual(sum(v for k, v in D["scalars"]), 64000)
        self.assertEqual(sum(t[2] for t in D["generators"]), 608)
        self.assertEqual([81] * 4, [k for _, k in D["flags"]["cases"]])
        P = planes()
        for sign, (i, j, k, h) in D["all_transverse"]:
            terms = [0, 0, 0]
            for a, b, c in product(P[i], P[j], P[k]):
                if add(a, b) == neg(c):
                    terms[2 * omega(a, b) % 3] += 1
            self.assertEqual(h, terms)
            self.assertEqual(terms[0] - terms[1], -3 * sign)

    def test_braid(self):
        Q = self.data["quartet"]
        A = Q["readings"]
        self.assertEqual([j * pow(i, -1, 13) % 13 for i, j in A], [8, 7, 12, 10])
        seen = set()
        for j, s in product(range(4), range(1, 13)):
            u = tuple(s * a % 13 for a in A[j])
            self.assertNotIn(u, seen)
            seen.add(u)
        self.assertEqual(Q["cost"]["fresh"], None)

    def test_physical(self):
        D = self.data["eight"]
        self.assertEqual(
            [[x[k][0] for k in ("known", "shared", "fresh")] for x in D["panels"]],
            [[1, 1, 1], [1, 3, 8], [1, 3, 8]],
        )
        for i, (P, singular, regular) in enumerate(D["controls"]):
            self.assertEqual(singular[1], (25, 5)[i])
            self.assertEqual(regular[1], 1)
            for k, v in enumerate(D["marks"]):
                self.assertEqual(area(P, v, 17), D["cuts"][i][0][k])

    def test_feedback(self):
        for s, e, n in self.data["signed"]["game"]:
            self.assertEqual(n, 3 * e + 2 + s)
