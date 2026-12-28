import json
import unittest
from pathlib import Path

import numpy as np
from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.fiftysix._oriented import board
from composition.fiftysix.witnessbasis import kernel
from test_composition56_physicalodd import label


class TestBasis(unittest.TestCase):
    def test_saturated(self):
        D = np.array([[4, 6, 8], [6, 9, 12], [0, 0, 0]])
        K = kernel(D)
        self.assertEqual(K.rows, 2)
        self.assertEqual(Matrix(D) * K.T, Matrix.zeros(3, 2))
        self.assertEqual(abs(smith_normal_form(K, domain=ZZ)[:, :2].det()), 1)

    def test_addressed(self):
        old = json.loads(Path("artifacts/campaign56/physicalodd.json").read_text())[
            "14"
        ]["bands"]
        _, C, O, reps, _ = board(7)
        for key, row in json.loads(
            Path("artifacts/campaign56/witnessbasis.json").read_text()
        ).items():
            band, c, mark = key.split("/")
            X = Matrix(row["basis"])
            self.assertEqual(X.rows, old[band]["table"][c + "/" + mark]["support"][1])
            self.assertEqual(abs(smith_normal_form(X, domain=ZZ)[:, : X.rows].det()), 1)
            g = C @ np.array(X.tolist(), dtype=np.int64).T
            np.testing.assert_array_equal(
                abs(g[reps]).sum(axis=0), 2 * np.array(row["sizes"])
            )
            required = {x: max(abs(g[x])) for x in reps if any(g[x])}
            self.assertEqual(required, {x: len(v) for x, v in row["labels"]})
            used = set()
            for x, v in row["labels"]:
                for r, j, w in v:
                    self.assertEqual(O[w], x)
                    self.assertEqual(w, label(r, j, 7, int(c), mark))
                    self.assertNotIn((r, j), used)
                    used.add((r, j))
