"""Independent counts and order checks for the LX Kummer comparisons."""

from collections import Counter
from itertools import product
from math import lcm
from unittest import TestCase

from composition.sixty import node as m


class TestImages(TestCase):
    def test_orders(self):
        for x in m.P:
            cyc = tuple(int(i) for i in m.typ(x))
            r = cyc.count(1)
            f = 1 + r * (r - 1) // 2 + cyc.count(2)
            self.assertEqual(m.label(x), f + (0 if 4 % lcm(*cyc) == 0 else 20))
        self.assertEqual(m.sylow(), {"0": 8, "2": 8, "4": 24, "6": 24})

    def test_quotients(self):
        groups = list(m.profiles())
        self.assertEqual(len(groups), 13)
        crossing = []
        for _, n, k, minority, weighted, hist, types, classes in groups:
            self.assertLess(8 * minority, n)
            self.assertLessEqual(minority, weighted)
            self.assertEqual(sum(multiplicity for _, multiplicity in types), n)
            self.assertEqual(sorted(row[-1] for row in classes), hist)
            self.assertEqual(
                sum(
                    k - max(Counter(2 if x == 4 else x for x in row).values())
                    for row in hist
                ),
                minority,
            )
            if not any(order != 4 and 2 in values for order, _, values in classes):
                continue
            crossing.append((n, k))
            involutions = [
                values for order, center, values in classes if not center and order == 2
            ]
            self.assertEqual(2 * len(involutions), len(classes))
            for cell in involutions:
                self.assertEqual(cell, [2] * (k // 2) + [4] * (k // 2))
        self.assertEqual(sorted(crossing), [(24, 4)] * 3 + [(48, 4), (48, 8)])

    def test_bill(self):
        kernels = {1: [16], 2: [16, 4], 4: [16, 4, 4, 4], 8: [16, 4, 4, 4, 4, 8, 8, 8]}
        for k, l in product((4, 8), kernels):
            n = 6 * k * l
            self.assertGreaterEqual(32 * (k + l - 2), n)
            total = sum(x != y for x, y in product(kernels[k], kernels[l]))
            self.assertGreaterEqual(16 * total, n)
            self.assertEqual(16 * total == n, k == l == 4)
        counts = m.axis()
        for name, group in counts.items():
            n = group["size"]
            r = group["loss"]
            self.assertEqual(n, 16 * r["old_joint"])
            self.assertEqual(5 * n, 16 * r["new_joint"])
            self.assertEqual(r["new_joint"], r["old_and_square"])
            self.assertEqual(r["singular"], r["opposite"])
            self.assertEqual(
                n, 32 * r["smooth"] if name == "free" else 16 * r["smooth"]
            )
            self.assertEqual(r["base_and_square"] - r["smooth"], n // 4)

    def test_hidden_choice(self):
        rows = m.mask_pairs()
        self.assertEqual(sum(bool(x["must"]) for x in rows), 4)
        for i in range(4):
            self.assertEqual(sum(i in x["must"] for x in rows), 1)
            self.assertEqual(sum(i in x["flagged"] for x in rows), 2)
        for x in rows:
            self.assertTrue(set(x["must"]) <= set(x["flagged"]))
        self.assertEqual(
            m.schedules(2)["purchases_and_signs"], ((3, 30), (4, 24), (8, 16), (16, 0))
        )

    def test_one_retained_bit(self):
        rows = m.mask_pairs()
        checked = 0
        for i, t, u in product(range(4), rows, rows):
            if i not in t["flagged"]:
                continue
            memory = t["signs"][1] ^ int(i not in t["must"])
            need = i in u["flagged"] and memory == u["signs"][1]
            self.assertEqual(need, i in u["must"])
            checked += 1
        self.assertEqual(checked, 64)

    def test_holdout(self):
        rows = m.rational()
        self.assertEqual([x["count"] for x in rows], [29] * 4)
        self.assertEqual(rows[2]["active"], [11, 19, 43, 67, 107])
        self.assertEqual(rows[3]["active"], [3, 43, 59, 107])
        for row in rows[2:]:
            self.assertGreater(row["endpoint10"], 0)
            for p, x, y in row["new_data"]:
                f, g = (
                    1 + v[-1].count(1) * (v[-1].count(1) - 1) // 2 + v[-1].count(2)
                    for v in (x, y)
                )
                self.assertEqual(x[1] - y[1], p * (g - f))
                self.assertEqual(abs(x[1] - y[1]), 4 * p * int(p in row["active"]))
