"""Independent feasibility and response partitions for the support menu."""

import unittest
from fractions import Fraction
from itertools import combinations

from composition.fiftyfive._grades import ledger, options, windows
from composition.fiftyfive.gradebook import bind
from composition.fortyseven.common import past


class TestRotationPrices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = past(55, "gradechanges")
        cls.fresh = windows(ledger(bind(past(55, "gradebook"))))

    def test_signatures(self):
        for cap, a in self.z["grades"]:
            if cap > 91:
                continue
            menu = a["menu"]
            expected = []
            for Z in self.fresh:
                N = Z.max(1)[:, None] - Z
                D = N.max(1).clip(min=1)
                admitted = 0
                for j, u in enumerate(menu):
                    loss = N[:, [i for i in range(15) if u >> i & 1]].sum(1)
                    self.assertTrue((loss < D * u.bit_count()).all())
                    if (loss * 100 <= cap * D * u.bit_count()).all():
                        admitted |= 1 << j
                expected.append(admitted)
            q = a["codes"]
            self.assertEqual(expected, [int(q["words"][i], 16) for i in q["classes"]])

    def test_price(self):
        u = 29486
        self.assertIn(u, options())
        v = self.fresh[2][726].tolist()
        s = sum(max(v) - a for i, a in enumerate(v) if u >> i & 1)
        self.assertEqual(
            Fraction(s, (max(v) - min(v)) * u.bit_count()), Fraction(41, 45)
        )
        for cap, row in self.z["grades"][:2]:
            seq = row["calendar"]["history"]
            self.assertEqual(sum(row["shifted"]), 0)
            self.assertEqual(seq[2][0], 5808)
            if cap == 90:
                self.assertEqual(seq[-1], [6000, 0])
                self.assertEqual(row["calendar"]["premium"], 2)
            else:
                self.assertEqual(row["calendar"]["premium"], 0)
                all_ok = [
                    u
                    for j, u in enumerate(row["menu"])
                    if all(int(s, 16) >> j & 1 for s in row["codes"]["words"])
                ]
                self.assertEqual(min((u ^ 29486).bit_count() for u in all_ok), 1)

    def test_optimal_questions(self):
        for cap, row in self.z["grades"]:
            code = row["codes"]
            n, _d, _count, h, k = code["levels"]
            cells = [int(x, 16) for x in code["words"]]
            self.assertEqual(n, len(cells))
            fixed = sum(1 << j for j in code["fixed"])
            self.assertEqual(len({x & fixed for x in cells}), n)
            full = (1 << n) - 1

            def walk(active, node, height, cells=cells, full=full):
                if not node:
                    self.assertEqual(active.bit_count(), 1)
                    return
                self.assertGreater(height, 0)
                j, left, right = node
                mask = sum(((a >> j) & 1) << i for i, a in enumerate(cells))
                on = min(mask, full ^ mask)
                walk(active & on, left, height - 1)
                walk(active & ~on, right, height - 1)

            walk(full, code["adaptive"], h)
            if cap == 90:
                columns = {tuple(x >> j & 1 for x in cells) for j in range(26)}
                for s in combinations(columns, k - 1):
                    self.assertLess(len(set(zip(*s))), n)

    def test_continuous_duals(self):
        for i in (0, 1):
            L = windows(ledger(bind(past(55, "gradebook"), bool(i))))
            _, _, fraction, _primal, basis, dual, _ = self.z["duals"][i]
            q = Fraction(*map(int, fraction))
            w = [Fraction(int(x), int(dual[1])) for x in dual[0]]
            self.assertEqual(sum(w), 1)
            rows = []
            for d, k, t in basis:
                a = L[(k - 5744) // 32][t + 512 * (d - 4)].tolist()
                rows.append([Fraction(max(a) - z, max(1, max(a) - min(a))) for z in a])
            self.assertEqual(
                q, min(sum(a * b for a, b in zip(w, v)) for v in zip(*rows))
            )
