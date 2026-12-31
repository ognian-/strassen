"""Independent population, retirement, and late-menu checks."""

import json
import unittest
from itertools import combinations
from math import comb, gcd
from pathlib import Path

from composition.sixty import upgrade

HERE = Path(__file__).parent / "artifacts" / "campaign60"


class Upgrades(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plates = json.loads((HERE / "upgrade.json").read_text())
        cls.bills = json.loads((HERE / "warning.json").read_text())

    def test_population(self):
        def read(x, s):
            if x.startswith("o"):
                return 1 + comb(len(set(x) & s), 2) + int(set(x[1:]) == s)
            a, b, c, d = x
            return int({a, b} <= s or {a, c, d} <= s)

        for key, p in self.plates.items():
            words = [x[1:] for x in upgrade.PANELS[key][0]] + [
                "o0123",
                "o4567",
                *p["supplements"],
            ]
            self.assertEqual(len(set(words)), 78)
            self.assertEqual(sum(x.startswith("o") for x in words), 3)
            for s in combinations("01234567", 4):
                values = [read(x, set(s)) for x in words]
                for r in p["rows"]:
                    self.assertEqual(
                        sum(a * b for a, b in zip(values, r, strict=True)), 0
                    )

    def test_retirement(self):
        for name, p in self.plates.items():
            cols = list(zip(*p["rows"], strict=True))
            self.assertTrue(
                all(upgrade.index(x, y) == 1 for x, y in combinations(cols, 2))
            )
            good = [
                i
                for i, x in enumerate(cols[:72])
                if all(
                    i == j
                    or (x[1] ^ y[1]) & 1
                    or sum((a ^ b) & 1 for a, b in zip(x, y, strict=True)) >= 2
                    for j, y in enumerate(cols[:72])
                )
            ]
            self.assertEqual(good, p["signatures_allow"])
            self.assertEqual(good, [] if name == "first" else [33, 58])
        rows = self.plates["advanced"]["rows"]
        self.assertEqual(upgrade.failure(upgrade.puncture(rows, 33)), [2, 4, 3])
        self.assertFalse(upgrade.failure(upgrade.puncture(rows, 58)))

    def test_forewarning(self):
        for k, p in self.plates.items():
            s = p["reserve"]["served_masks"]
            for i in range(72):
                if i not in (0, 14, 33, 58, 71):
                    continue
                r = upgrade.puncture(p["rows"], i)
                for menu in range(64):
                    q = [
                        row for j, row in enumerate(r) if j == 0 or menu >> (j - 1) & 1
                    ]
                    self.assertEqual(
                        all(
                            gcd(*c) == 1 for c in zip(*[x[:71] for x in q], strict=True)
                        ),
                        bool(s[menu] >> i & 1),
                    )
            table = self.bills[k]["frontier"]
            for price, entry in enumerate(table, 1):
                self.assertEqual(len(entry["menus"]), price)
                total = sum(
                    min(m.bit_count() for m in entry["menus"] if s[m] >> i & 1)
                    for i in range(72)
                )
                self.assertEqual(total, entry["total"])
            self.assertEqual(table[-1]["total"], sum(p["reserve"]["by_address"]))
            self.assertEqual(
                table[1]["total"],
                432 - max(s[m].bit_count() * (6 - m.bit_count()) for m in range(64)),
            )

    def test_increasing_menus(self):
        for k, options in (
            (
                "first",
                [
                    63,
                    62,
                    31,
                    51,
                    61,
                    60,
                    23,
                    45,
                    58,
                    47,
                    54,
                    15,
                    46,
                    55,
                    57,
                    27,
                    29,
                    39,
                    53,
                ],
            ),
            (
                "advanced",
                [
                    63,
                    59,
                    31,
                    46,
                    55,
                    30,
                    15,
                    27,
                    23,
                    57,
                    62,
                    29,
                    39,
                    45,
                    47,
                    53,
                    58,
                    61,
                ],
            ),
        ):
            hits = self.plates[k]["reserve"]["served_masks"]
            levels = self.bills[k]["frontier"]
            self.assertEqual(len(options), len(levels))
            for n, row in enumerate(levels, 1):
                bill = sum(
                    min(m.bit_count() for m in options[:n] if hits[m] >> i & 1)
                    for i in range(72)
                )
                self.assertEqual(bill, row["total"])

    def test_warning_tree(self):
        fronts = json.loads((HERE / "bitbybit.json").read_text())
        for k, points in fronts.items():
            hits = self.plates[k]["reserve"]["served_masks"]
            fixed = self.bills[k]["frontier"]
            self.assertEqual(points[0][0], fixed[1]["total"])
            self.assertEqual(points[-1][1], fixed[3]["total"])
            self.assertEqual(points[0][1] - points[-1][1], 5)
            self.assertEqual(points[-1][0], 432)
            (x, y, *_), (u, v, *_), (a, b, *_) = points
            self.assertGreater((a - x) * (v - y), (u - x) * (b - y))
            for early, late, (first, left, p, q), chosen in points:
                costs = [0, 0]
                for i in range(72):
                    node, leaves = (
                        (first, (p, q)) if chosen >> i & 1 else (63, (63, left))
                    )
                    self.assertTrue(hits[node] >> i & 1)
                    costs[0] += node.bit_count()
                    costs[1] += min(m.bit_count() for m in leaves if hits[m] >> i & 1)
                self.assertEqual(costs, [early, late])
