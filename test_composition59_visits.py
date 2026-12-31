"""Independent reachability, incidence and price checks on 538."""

import json
import unittest
from collections import Counter

from composition.fiftynine import freecut, visits
from composition.fortyseven.common import past


class Across(unittest.TestCase):
    def test_paid(self):
        data = past(59, "freecut")
        self.assertEqual(data["radii"], [56, 7])
        self.assertEqual(data["crossings"], 0)
        self.assertEqual(data["minimum"], 33)
        for group, n in zip(data["buckets"], (7212438, 978969), strict=True):
            self.assertEqual(group[-1][0], n)
            self.assertEqual(sum(sum(row) for size, row in group), n)
        # Any crossing of a path costing at most 64 must be scanned
        # on or before the last forward and reverse layers.
        self.assertEqual(
            {(i, w) for i in range(8) for w in range(3) if i + w > 7},
            {(6, 2), (7, 1), (7, 2)},
        )
        self.assertEqual(
            max(64 - i - w for i in range(8) for w in range(3) if i + w > 7), 56
        )
        fees = {
            (a, b): z for a, b, z in json.loads(freecut.lv.FILE.read_text())["price"]
        }
        for program in visits.o.jobs()[2]:
            cost = 0
            for q in program:
                _k, m, a, b, _u = visits.o.s.normalize(q)
                cost += 1 + (1 if m == 2 else -1) * fees.get((a, b), 0)
            self.assertEqual(cost, len(program))

    def test_directed(self):
        p = past(59, "visits")
        self.assertEqual(p["graph"], [119187, 437588, 10827])
        E = {(x, y, tuple(a[:3])): a for x, y, g in p["records"] for a in g}
        self.assertEqual((len(p["records"]), len(E)), (150, 1218))
        hit = [{k for k, a in E.items() if a[i] >= 0} for i in [6, 7, 5]]
        A, B, F = hit
        self.assertEqual(tuple(map(len, hit)), (402, 413, 417))
        self.assertLessEqual(A, B)
        self.assertEqual({w[2][0] for w in F - B}, {8581, 9693, 13521, 13522})
        self.assertEqual({k[:2] for k in F} - {k[:2] for k in B}, {(3282745, 3163667)})
        self.assertEqual(
            [k[2][0] for k in E.keys() - F if k[:2] == (3282745, 3163667)], [30325]
        )
        self.assertEqual(p["delayed"], [])

    def test_switch(self):
        info = past(59, "visits")["transit"]
        entries = info["after"]
        self.assertEqual(sum(r[5] for r in entries), 73334)
        self.assertTrue(all(r[5] == r[6] + r[7] + r[9] for r in entries))
        self.assertEqual(sum(bool(r[7] + r[9]) for r in entries), 278)
        self.assertEqual(len([r for r in entries if r[9]]), 214)
        self.assertEqual(
            [sum(r[i] for r in entries) for i in range(7, 11)], [597, 595, 214, 214]
        )
        self.assertEqual(len(info["pass"]), 809)
        ok = [r for r in info["pass"] if r[8] >= 0]
        self.assertEqual(Counter(r[0] for r in ok), {r[0]: 5 for r in info["bridge"]})
        self.assertEqual(len(ok), 60)
        self.assertEqual(
            {tuple(r[1:5]) for r in ok},
            {(x, 3278777, 1183801, 3277113) for x in [34323, 214547, 772627]},
        )
        self.assertTrue(all(r[5] == r[6] == 8 and not r[9] for r in ok))
        self.assertTrue(all(r[2] == -r[-1] for r in info["bridge"]))
