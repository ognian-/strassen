"""Small independent width calculations and complete replay of the archived local walks."""

import json
import unittest
from itertools import permutations, product

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import serialprice
from composition.fiftyfour._cubics import recipe
from composition.fiftyfour._serialports import orientation
from composition.fiftyfour._vertex import local
from composition.fiftyfour.common import past
from composition.fiftythree.barriers import loads


class SerialPrice(unittest.TestCase):
    def test_width(self):
        for V in [(3, 5, 6, 7), (15, 7, 3, 7, 14), (0, 1, 1, 2), (31, 31, 16, 24, 7)]:
            true = min(max(loads(P)) for P in permutations(V))
            for h in range(6):
                self.assertEqual(serialprice.under(V, h)[1] is not None, h >= true)

    def test_scripts(self):
        D = json.loads((ARCHIVE / "serialprice.json").read_text())
        L = [recipe(orientation(a, b)) for a, b in product([1, 2], range(2))]
        B, M = local(1, 3)
        R = tuple(B[j] for j in past(54, "rightgaps")["orders"][0][1]) + M
        self.assertEqual(serialprice.left_walk(L), D["left"])
        self.assertEqual(json.loads(json.dumps(serialprice.right_walk(R))), D["right"])
        # Directly enumerate the grid with all three bridging calls.
        A, C = D["right"]["cross"]
        self.assertEqual(
            max(
                max(loads([R[i] for i in C[:k] + A + C[k:]])) for k in range(len(C) + 1)
            ),
            21,
        )

    def test_edges(self):
        D = json.loads((ARCHIVE / "serialprice.json").read_text())
        self.assertEqual(len(D["oneedge"]["lower"]), 96)
        F = {(i, k): x for i, k, a, x, _ in D["oneedge"]["lower"]}
        self.assertEqual({i for i in range(48) if F[i, 0] == 23}, {23, 29, 41, 47})
        for i, k, prices, W in D["oneedge"]["strict"]:
            self.assertEqual(prices[:3], [F[i, k], 2737 - k, 2737])
            self.assertEqual([x for op, x, _ in W if op == "split"], [i])
        E = past(54, "cubics")["torus"][1]["edges"]
        covered = set()
        for row in D["tolls"]["cycles"]:
            nodes = [(i % 2, E[j][i % 2]) for i, j in enumerate(row)]
            self.assertEqual(len(nodes), len(set(nodes)))
            self.assertFalse(covered.intersection(nodes))
            covered.update(nodes)
            for i, j in enumerate(row):
                self.assertEqual(E[j][1 - i % 2], nodes[(i + 1) % len(row)][1])
