"""Literal population and outer traversal checks, independent of proposal selection."""

import json
import unittest
from itertools import combinations, pairwise

from composition.sixty.glue import population, rank
from composition.sixty.people import ARCHIVE, parity, representative


def read(name):
    return json.loads((ARCHIVE / f"{name}.json").read_bytes())


class Pictures(unittest.TestCase):
    def test_population(self):
        data = read("people")
        self.assertEqual([x["tested"] for x in data["results"]], [15, 1590])
        for plan in data["panels"].values():
            bits = len(plan["paths"]) - 1
            t = sum(1 << j for j in plan["labels"])
            for index in (1, 9, 29, (1 << bits) - 1):
                x = sum(
                    ((c & index).bit_count() % 2) << j
                    for j, c in enumerate(plan["columns"])
                )
                group = [x, x ^ t, t]
                for row in data["faces"]:
                    if set(row).isdisjoint(plan["deleted"]):
                        values = [representative(y, row) for y in group]
                        self.assertEqual(
                            [values.count(a) % 2 for a in range(4)], [1, 0, 0, 0]
                        )
                sig = [
                    sum(parity(path, y) for y in group) % 2 for path in plan["paths"]
                ]
                self.assertEqual(sum(sig) % 2, 0)
                self.assertEqual(sum(bit << k for k, bit in enumerate(sig[:-1])), index)

    def test_universal(self):
        a, e, f, tri, _, _ = population(2)
        slots = {p: i for i, p in enumerate(e)}

        def encode(w):
            q = 0
            self.assertGreaterEqual(min(w), 15)
            for x, y in pairwise(w + w[:1]):
                q ^= 1 << slots[min(x, y), max(x, y)]
            return q

        data = read("ports")
        self.assertEqual(len(data["shortest"]), 28)
        target = data["recombined"]
        self.assertEqual(sum(target["steps"]), 1022)
        walks = [encode(w) for w in target["walks"]]
        for x, y in combinations(range(15), 2):
            present = [
                q
                for face, q in zip(f, tri, strict=True)
                if x not in face and y not in face
            ]
            size = len(present) + (14 if x in a[y] else 16)
            self.assertEqual(rank(walks + present), size)
        for bank in [target, data["first"], read("sphere")]:
            vectors = [encode(w) for w in bank["walks"]]
            self.assertEqual(len(vectors), 17)
            for i in range(17):
                self.assertEqual(rank(vectors[:i] + vectors[i + 1 :]), 16)
            self.assertEqual(rank(vectors), 16)
