"""Independent controls and replay for the LXII quartic comparison."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.sixtytwo import quartic as q
from composition.sixtytwo import quartic_graph as g


class Quartic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(json.dumps(q.run()))
        cls.graph = json.loads(json.dumps(g.run()))

    def test_artifacts(self):
        for name, obj in (("quartic", self.data), ("quartic_graph", self.graph)):
            file = Path(__file__).parent / "artifacts" / "campaign62" / (name + ".json")
            self.assertEqual(json.loads(file.read_text()), obj)

    def test_detector(self):
        self.assertEqual(self.data["hodge"]["full"], [0, 141, 51, 38, 21, 18, 11, 23])
        self.assertEqual(self.data["hodge"]["primitive"], [1, 266, 1107, 266, 1])
        self.assertEqual(self.data["nodal"]["nodes"], 27)
        self.assertEqual(self.data["nodal"]["squares"], 28)
        a = self.data["cones"]
        self.assertEqual((a["new"], a["pilot"], a["star"]), (1107,) * 3)
        lost = [
            v for v in q.words() if all(v[i] + v[j] != 0 for i, j, _ in q.PAIRS[:-1])
        ]
        self.assertEqual(len(lost), 2)
        self.assertEqual(a["without_last"], 1107 - len(lost))
        self.assertEqual(self.graph["sizes"][-1], 1981)
        self.assertEqual(self.graph["loss_survivors_eight"], 36)
        self.assertEqual(len(self.graph["nine"]), 6)
        for group in self.graph["nine"]:
            mult = [group.count([0, i]) for i in range(1, 8)]
            self.assertTrue(all(mult))
            self.assertLessEqual(
                len(
                    {j for i, j in group if i}
                    | {i for i, j in group if i}
                    | {i for i, n in enumerate(mult, 1) if n > 1}
                ),
                3,
            )

    def test_two_coefficients(self):
        self.assertEqual(
            self.data["equal"],
            [[128, 1], [384, 15], [480, 30], [320, 5], [120, 0], [24, 0], [2, 0]],
        )
        self.assertEqual([x[-1] for x in self.data["split"]], [6, 3, 2, 0, 1, 1])
        self.assertEqual(self.data["gram"][2], [[-64, 32], [32, -64]])
        self.assertEqual(self.data["jets"], [7, 7, 8, 121])
        rows = self.data["inverse"]
        self.assertEqual([rows[str(i)]["count"] for i in (-1, 0, 1)], [3, 9, 9])
        for a, b, c, d in product(range(3), repeat=4):
            self.assertEqual((a - c) * (b - d), (a - b) * (c - d) + (a - d) * (b - c))

    def test_third_letter(self):
        self.assertEqual(self.data["cube"]["support"], [64, 64, 16])
        self.assertEqual(
            self.data["loops"]["signatures"][-3:], [[0, 16], [20, 4], [4, 20]]
        )
        m = self.data["loops"]["full"]
        self.assertEqual(q.mul(m, m), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
        self.assertEqual([i[0] + (k == 0) for k, i in enumerate(m)], [-2, 2, 4])
        # The full twist gives the minus sign of the third geometric letter.
        a = ((1, 1), (0, 1))
        b = ((1, 0), (-1, 1))
        ab = q.mul(a, b)
        self.assertEqual(q.mul(q.mul(ab, ab), ab), ((-1, 0), (0, -1)))
        self.assertEqual(
            q.mul(q.mul(q.mul(b, b), q.mul(a, a)), ((3, 2), (-2, -1))),
            ((-1, 0), (0, -1)),
        )
