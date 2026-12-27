import json
import unittest
from pathlib import Path

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfive import rayjoins as R
from composition.liv_pilot.branches import image


class RayJoins(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/rayjoins.json").read_text()
        )

    def test_literal_masks(self):
        for trial in self.data["adjacent"]:
            h = trial["minimal"]
            good = []
            for mask in range(1024):
                value = sum(z for s, z in trial["failure"] if s & mask == s)
                self.assertEqual(value, int(any(s & mask == s for s in h)))
                good.append(1 - value)
            self.assertEqual(sum(good), trial["feasible"])
            self.assertEqual(
                sum(x * y for x, y in zip(good, good[::-1])), trial["partitions"][1]
            )
            # Independent integral Hermite check on the minimal failures and
            # maximal successful sets, enough by restriction.
            for mask in range(1, 1024):
                if mask not in h and not (
                    good[mask]
                    and not any(
                        good[mask | (1 << i)] for i in range(10) if not (mask >> i) & 1
                    )
                ):
                    continue
                x = [a for i, a in enumerate(trial["nodes"]) if mask >> i & 1]
                y = [b for i, b in enumerate(trial["values"]) if mask >> i & 1]
                a = Matrix([[t**j for j in range(len(x))] for t in x]).row_join(
                    625 * eye(len(x))
                )
                self.assertEqual(
                    hermite_normal_form(a)
                    == hermite_normal_form(a.row_join(Matrix(y))),
                    bool(good[mask]),
                )

    def test_coincident_germs(self):
        for cut in range(5):
            germ = self.data["germs"][5 + cut]
            n = 5
            labels = []
            for h in range(2):
                for i, x in enumerate(R.SLOPES):
                    b = x + 8 * (i < cut)
                    labels.append(
                        (1 + 4 * h * h + h * b) % 5 + 5 * ((8 * h + b) % 5) + 25 * 4
                    )
            self.assertEqual(
                10 * n - len(image(5, n, tuple(labels))),
                n * (10 - germ["distinct"]) + germ["loss"],
            )

    def test_independent_prices(self):
        for data in self.data["adjacent"]:
            x = data["nodes"]

            def length(nodes):
                a = Matrix([[t**j for j in range(len(nodes))] for t in nodes]).row_join(
                    625 * eye(len(nodes))
                )
                return 4 * len(nodes) - R.valuation(int(hermite_normal_form(a).det()))

            self.assertEqual(length(x), data["length"])
            self.assertEqual(
                [
                    4 - data["length"] + length(x[:i] + x[i + 1 :])
                    for i in range(len(x))
                ],
                data["conductor"],
            )
