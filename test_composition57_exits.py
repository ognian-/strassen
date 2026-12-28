import json
import unittest
from collections import Counter

from composition.fiftyseven import exits as e
from composition.fiftyseven import twinloss as t
from composition.fortyseven.common import past


class Exterior(unittest.TestCase):
    def test_graph(self):
        self.assertEqual(e.summary([(0, 7), (0, 8)])["bits"], 1)
        self.assertEqual(e.summary([(0, 7), (0, 8), (7, 8)])["bits"], 2)
        d = past(57, "exits")
        self.assertEqual([len(d["singles"]), *d["fringe"]], [65, 93, 320])
        self.assertEqual(d["last_one"], 32)
        self.assertEqual(d["closed"]["triangles"], [d["triangle"]])
        self.assertEqual(d["triangle"], [0, 2164243, 3163667])
        self.assertEqual([s for s, _ in d["clock"]], [33, 30, 33])
        self.assertEqual(d["progress"]["bits"], 1)

    def test_repay(self):
        P, _, S, _ = e.params()
        W = json.loads((e.pen.HERE / "_paid538.json").read_text())
        data = past(57, "exits")["service"]
        self.assertEqual(data["deadlines"], [[1, 75], [2, 78], [3, 136]])
        self.assertEqual(data["prefix_prices"], [66] * 76 + [67] * 3 + [68] * 54)
        for k, extra in data["latest"]:
            x, y, z = e.s.label(*extra[0][1:])
            q = e.pair((x, y, z), S)
            self.assertEqual(k, max(data["slots"][data["requested"].index(list(q))]))
            valid = []
            for j in range(1, len(W)):
                w = W[:j] + [[W[j][0], *r[1:]] for r in extra] + W[j:]
                try:
                    e.s.history(*P, w, closed={j: j + 2})
                except AssertionError:
                    continue
                valid.append(j)
            self.assertEqual(valid, data["slots"][data["requested"].index(list(q))])

    def test_projection(self):
        out = past(57, "twinloss")["ends"]
        self.assertEqual(
            Counter(tuple(len(w) for h, w in d["private"]) for d in out),
            {(2, 2, 2): 12, (2, 2, 3): 2},
        )
        for d in out:
            self.assertEqual(
                [len(x) for x in d["common"]], [1, int(len(d["private"][2][1]) == 3)]
            )
            a, b, c = d["public"]["two"]
            self.assertEqual(a[1], [0, 0])
            self.assertEqual(abs(t.det(b[1], c[1])), 1)
        w = out[0]["public"]["Q"]
        self.assertEqual(abs(t.det(w[1][1], w[2][1])), 2)
