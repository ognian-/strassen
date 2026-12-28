"""Independent checks for group equality, deleted edges and movable probes."""

import json
import unittest
from itertools import permutations, product

from composition.campaign56 import ARCHIVE
from composition.fiftyfive import toward
from composition.fiftysix import adaptivecells, cancellation


class Cuts(unittest.TestCase):
    def test_missing_corner(self):
        for split in (False, True):
            example = cancellation.board(split, ["CW"])
            self.assertEqual(
                [x[-1] for x in example["corners"]], [True, True, False, True]
            )
            self.assertEqual(example["group_classes"], 4)
            self.assertEqual(example["collisions"], 0)
            for x, y in product("AC", "WZ"):
                self.assertEqual(cancellation.board(split, [x + y])["group_classes"], 4)

    def test_noncommuting_transfers(self):
        # Exhaust the labels on the first three halves, then force the fourth.
        P = list(permutations(range(3)))

        def mul(x, y):
            return tuple(y[j] for j in x)

        def inv(x):
            return tuple(x.index(j) for j in range(len(x)))

        for a, b, c, u in product(P, repeat=4):
            left = mul(inv(b), a)
            d = mul(c, inv(left))
            v = mul(left, u)
            self.assertEqual(mul(a, u), mul(b, v))
            self.assertEqual(mul(c, u), mul(d, v))

    def test_squares_and_intervals(self):
        data = json.loads((ARCHIVE / "cancellation.json").read_text())
        self.assertEqual(data["lift"]["intervals"], 1000)
        self.assertEqual(data["lift"]["collisions"], 0)
        self.assertEqual(len(data["lift"]["components"]), 22)
        self.assertEqual(data["Y"]["components"], [1, 67])
        self.assertEqual(data["chords"]["components"], [2, 5, 20])
        for family in ("barred", "deleted"):
            self.assertEqual(
                [len(x["components"]) - x["group_classes"] for x in data[family]],
                [int(i.bit_count() == 1) for i in range(16)],
            )

    def test_protected(self):
        d = json.loads((ARCHIVE / "adaptivecells.json").read_text())
        for s in d["census"]:
            self.assertTrue(all(x == y for n, x, y, z, c in s["counts"]))
            if s["size"] == [2, 2]:
                self.assertEqual([list(z) for z in toward.strips(2, 2)[-1]], s["fixed"])
        info = adaptivecells.names(3, 3, 170)
        self.assertEqual(info, d["cross"])
        self.assertEqual([j for j, t, v in info["one"] if t == 3], [4])
        self.assertEqual(info["prices"][-1][-1], [2, 1, 1, 0, 0])

    def test_independent_answers(self):
        # Two unrelated binary observations need two probes even adaptively.
        price = adaptivecells.price
        self.assertEqual(price(15, (3, 5), ((3, 5),)), 2)
        self.assertEqual(price(15, (3, 5), ((3,), (5,)), 1), 1)
        self.assertEqual(price(15, (3, 5), ((3,), (5,)), 2), 0)
