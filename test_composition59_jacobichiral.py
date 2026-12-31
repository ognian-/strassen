"""Check the gate, exact collision coefficients and terminal controls."""

import json
import unittest
from pathlib import Path

from composition.fiftythree._serial import first, graph


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/jacobichiral.json"
            ).read_text()
        )

    def test_orders(self):
        for j, d in enumerate((0, 5)):
            costs = [
                first(graph(3, True), (17, 0, 0), d, ((0, 0),) * 3, mode)[-1]
                for mode in (0, 1)
            ]
            self.assertEqual(
                costs, [min(w[k] for w in self.data["prices"][j]) for k in (0, 1)]
            )
        self.assertEqual(self.data["prices"][2][1], [160, 160])

    def test_wick(self):
        self.assertEqual([r[1] for r in self.data["wick"]], [2, 4, 10, 26, 76])
        self.assertEqual(
            self.data["jets"]["prices"],
            [[0, [2, 1], 524, 536], [1, [2, 1], 524, 536], [2, [3, 3], 536, 536]],
        )
        for _, coef in self.data["jets"]["expansions"]:
            self.assertEqual(
                {tuple(k): v for k, v in coef},
                {(-2, 2): 1, (-1, 1): 2, (0, 0): 3, (1, -1): 2, (2, -2): 1},
            )
