import json
import unittest
from pathlib import Path

import numpy as np
import sympy as sp

from composition.fiftyfive import wirecheck as w

DATA = Path(__file__).parent / "artifacts"


class Recheck(unittest.TestCase):
    def test_archive(self):
        def read(name):
            return json.loads((DATA / "campaign54" / (name + ".json")).read_text())

        x = json.loads((DATA / "campaign55/wirecheck.json").read_text())
        self.assertEqual(x["plane"], read("cosets")["pairs"])
        self.assertEqual(x["obstruction"], {"4": len(read("cosets")["triples"])})
        self.assertEqual(x["lines"], read("marksix")["killed"])
        self.assertEqual(x["halves"], len(read("halves")["profiles"]))
        self.assertEqual(x["unequal"][1][1], read("contrasts")["extensions"]["pairs"])
        for r in (6, 9):
            self.assertEqual(
                sorted(json.loads(json.dumps(w.profiles(r)))),
                sorted(read("marksix")["profiles"][str(r)]),
            )
        for old, (a, link, n, co) in zip(
            sorted(read("crossing")), x["equal"], strict=True
        ):
            self.assertEqual([old[0][1], old[1], old[2]], [a, link, n])
            if n:
                self.assertEqual(old[4]["zero"], 7 * n - sum(co.values()))
                self.assertEqual(
                    old[4].get("irrational", 0),
                    sum(v for k, v in co.items() if k != "0"),
                )
        self.assertEqual(w.positive(), x["positive"])

    def test_equations(self):
        X = w.walsh()
        A = w.aff(0, 1, w.t)
        B = w.aff(2, 4, w.s)
        C = w.bridge(3, 8, 11, w.w)
        T, _ = w.match(A, B)
        for i, j in T:
            x, y, z = T[i, j]
            self.assertEqual(
                sp.expand(
                    sp.Matrix([[F[i], F[j], 1] for F in (A, B, C)]).det()
                    + x * C[i]
                    + y * C[j]
                    + z
                ),
                0,
            )
        np.testing.assert_array_equal(X @ X, 16 * np.eye(16))
        self.assertTrue(w.fit([[1, 1, 1], [1, 1, 1]], [1, 1]))
        self.assertFalse(w.fit([[1, 1, 1], [1, 1, 2]], [1, 1]))

    def test_lift(self):
        for d in (-4, 4):
            self.assertEqual(w.cert(((1, -d, -1),), (1, w.t, w.t * w.t), w.t), d)
        for i in range(-5, 6):
            row = (1, i, i * i)
            v = w.add((), row)
            if i:
                self.assertEqual(w.add(v, w.norm((2, 2 * i, 2 * i * i))), v)
                self.assertEqual(w.add(v, (2, 2 * i, 0)), None)
