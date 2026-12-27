"""Re-evaluate the optimal prefix words on their actual basis multisets."""

import json
import unittest

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.blindwrites import Fixed, Label
from composition.fiftyfour._writecost import charges, costs, legs, placement
from composition.fiftyfour.common import past


class BlindWrites(unittest.TestCase):
    def test_paths(self):
        old = {r["corners"]: r["dual"] for r in past(54, "splitduals")["cases"]}
        for row in json.loads((ARCHIVE / "blindwrites.json").read_text()):
            c = tuple(map(int, row["corners"]))
            t = old[row["corners"]]
            Z = placement(c)
            for k, x in enumerate(row["frames"]):
                labels = [
                    Label(charges(len(c), U, V)[0][x], costs(c)[s][0][x], S)
                    for (s, U, V), S in zip(legs(c), t["groups"], strict=True)
                ]
                for rule in ("paths", "fixed"):
                    R = row[rule][k]
                    for item in ("last", "first", "blind"):
                        if R[item] is None:
                            continue
                        cost, b, W = R[item]
                        bill = 0
                        for L, j, word in zip(labels, Z[b], W, strict=True):
                            a = L if rule == "paths" else Fixed(L)
                            p = a.start
                            for q in word:
                                p, d = a.edges(p)[q]
                                bill += d
                            more = a.remainder(p, j)
                            if item == "blind":
                                self.assertEqual(more, 0)
                            bill += more
                        self.assertEqual(cost, bill)
                        if item != "blind":
                            self.assertEqual(
                                sum(map(len, W)), R["free"] + int(item == "first")
                            )
