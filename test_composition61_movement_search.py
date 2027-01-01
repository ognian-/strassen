"""Recompute small line spectra and physically follow all damaged-row witnesses."""

import unittest
from itertools import combinations
from math import gcd

from composition.fiftyseven.movement import read
from composition.sixtyone import movement_classes as c
from composition.sixtyone import movement_three as s


class Search(unittest.TestCase):
    def test_lines(self):
        a = read("movement_classes", 61)
        prior = read("movement_parallel", 60)["populations"]
        self.assertEqual(sum(r[2] for r in prior), 48)
        self.assertEqual(sum(r[3] for r in prior), 106)
        self.assertEqual(
            a["census"][:15], [row + [0] for row in read("movement_lines", 60)["sizes"]]
        )
        self.assertEqual(a["census"][-1][0], 57)
        for n in range(3, 12):
            for m in c.prior.models(n):
                if not c.prior.contracts(*m):
                    continue
                data = c.histogram(*m)
                self.assertEqual(c.recover(data), c.key(*m))
                self.assertEqual(
                    tuple(sorted(sum(r) // 2 for r in data)), c.prior.profile(*m)
                )
        p, q = a["probes"][:2]
        self.assertEqual(p[1], q[1])
        self.assertNotEqual(p[2], q[2])

    def test_signed(self):
        a = read("movement_three", 61)
        controls = read("movement_advice", 60)
        self.assertEqual(
            a["opposite"], [1, [4, 18], [4, 24], [4, [[0, 1, 0, 1], [0, 1, 0, 1]]]]
        )
        self.assertEqual(len(a["menu"]), 7)
        self.assertEqual(len(a["disjoint"]), 7)
        self.assertEqual(list(map(len, a["retain"])), [4, 4])
        S, _ = s.setup()
        for rec, root, orig in zip(
            a["rows"], read("erased", 57)["ends"], controls["orders"], strict=True
        ):
            self.assertEqual(len(rec["open"]), 6)
            self.assertEqual(len(rec["disjoint"]), 6)
            for i, j in combinations(rec["disjoint"], 2):
                self.assertFalse(
                    any((mask >> i) & (mask >> j) & 1 for _, mask in rec["available"])
                )
            for i, path in enumerate(rec["paths"]):
                self.assertEqual(len(path), len(orig["paths"][i]))
                j = next(j for j, m in enumerate(a["menu"]) if m >> i & 1)
                self.assertEqual(rec["starts"][j][: len(path)], path[:3])
                pos, h = tuple(root["order"]), root["height"]
                data = []
                for move in path:
                    _, pos, h, q = next(z for z in S.children(pos, h) if z[0] == move)
                    self.assertLessEqual(h, 13)
                    data.append([q.values[k] for k in a["cases"][i]])
                if len(a["cases"][i]) == 1:
                    self.assertEqual(gcd(*(x[0] for x in data)), 1)
                else:
                    self.assertEqual(
                        gcd(
                            *(
                                x[0] * y[1] - x[1] * y[0]
                                for x, y in combinations(data, 2)
                            )
                        ),
                        2,
                    )
        for i, j in combinations(a["disjoint"], 2):
            self.assertTrue(
                any(
                    not any((m >> i) & (m >> j) & 1 for p, m in rec["available"])
                    for rec in a["rows"]
                )
            )
