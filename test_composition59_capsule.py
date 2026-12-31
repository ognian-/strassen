import json
import unittest
from pathlib import Path

from composition.fiftynine import capsule as c


class Capsule(unittest.TestCase):
    def test_loss(self):
        a, b = c.taps()["messages"]
        self.assertEqual((a, b), (5, [1, 2, 4, 8, 16]))
        self.assertEqual(
            c.damaged()["first_difference"],
            [(i, 2 * 3 ** (5 - i)) for i in range(6)] + [(6, 1)],
        )

    def test_incidence(self):
        self.assertEqual(
            c.incidence()["control"], [[6, 7, False], [7, 10, True], [6, 6, True]]
        )
        for i, j, z in c.axes():
            self.assertEqual(z[0][0], min(i, j))

    def test_stock(self):
        S = json.loads(
            (Path(__file__).parent / "artifacts/campaign59/capsule.json").read_text()
        )
        for u, n in zip(S["stock"], (853, 928)):
            self.assertEqual(sum(u["target"]), n)
            self.assertEqual(len(u["classes"]), 63)
            self.assertEqual(min(k for _, k in u["survivors"]), n)
            self.assertGreaterEqual(min(u["margins"].values()), 0)
        # Exact rectangle bound on a short synthetic instance.
        for b in range(36, 68):
            floor = [12, 10, 14]
            r = [10, 4, 1]
            cap = c.envelope(floor, r, b)
            for x in c.product(*[range(k - 42, 65, 21) for k in r]):
                if sum(max(t, abs(y)) for t, y in zip(floor, x)) <= b:
                    self.assertLessEqual(sum(map(abs, x)), cap)

    def test_schur(self):
        from fractions import Fraction as F

        a, b, r = F(1, 2), F(2, 5), F(3, 5)
        self.assertEqual(
            (r - a * b) ** 2 - (1 - a * a) * (r * r - b * b), (b - a * r) ** 2
        )
        self.assertEqual(
            [len(s) for s in c.prior(57, "observations")["rdic"]["forest"]["swap"]],
            [2, 0, 8],
        )
