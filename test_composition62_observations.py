"""Small independent checks on the LXII observations."""

import json
from fractions import Fraction as Q
from math import comb
from unittest import TestCase

from composition.fiftyseven.choicesbase import past
from composition.sixtyone.observations_digits import claim, purchase
from composition.sixtytwo import observations_boards as board
from composition.sixtytwo import observations_dates as dates
from composition.sixtytwo import observations_joint as joint
from composition.sixtytwo import observations_sensors as sensors
from composition.sixtytwo import observations_tables as tables


def saved(name):
    return past(62, "observations_" + name)


def asdata(v):
    return json.loads(json.dumps(v))


class Observations(TestCase):
    def test_dip(self):
        v = saved("dates")
        self.assertEqual(len(v["prices"][1][-1]), 4)
        for n, k, f, s, D, rows in v["prices"]:
            self.assertEqual(k, 48 * n)
            self.assertEqual(s, 1 + 4 * n // 7)
            for j, p, x, gap, new, _ in rows:
                self.assertEqual(Q(x) + Q(gap), 5 + f + Q(D) + s * Q(p))
                self.assertEqual(Q(gap) > 0, Q(p) == Q(f - 6, j) - 2)
                self.assertEqual(Q(gap) > 0, Q(new) > 0)
        self.assertEqual(v["tails"][3], dates.tails(Q(3, 2)))
        self.assertTrue(dates.dual(2, 2, 5, True))
        self.assertFalse(dates.dual(2, 2, 5, False))
        self.assertEqual(v["channels"]["calendar"][-1], [[1, 1], 73])

    def test_pins(self):
        d = saved("boards")
        self.assertEqual(d["size"], 210)
        self.assertEqual(d["cost"]["board"], asdata(list(next(board.cases()).items())))
        self.assertEqual(d["cost"]["impossible"], 128)
        for plate in d["plates"]:
            n, h = plate["n"], plate["h"]
            self.assertEqual(h, max(0, 8 * n - 9 - comb(n - 2, 2) - 2))
            self.assertEqual(plate, asdata(board.plate(n, h)))

    def test_glue(self):
        Q = saved("joint")
        self.assertEqual(Q["planes"], asdata(joint.half()))
        self.assertEqual(len(Q["assignments"]["receipts"]), 34)
        self.assertEqual(len(Q["loss"]), 8)
        receipts = Q["assignments"]["receipts"]
        self.assertEqual(sum(r[1] for r in receipts), 96)
        self.assertTrue(all(r[1] == r[2] for r in receipts))
        rows = saved("routes")
        self.assertEqual([x[0] for x in rows], [r[0] for r in receipts if r[2] == 1])
        self.assertEqual(len(rows), 15)
        self.assertTrue(all(x[5] is False and not x[6] for x in rows))
        for q, w, _, _, cases in Q["finite"]:
            for n, _l, u, v, x, y in cases:
                self.assertGreater(u, v)
                self.assertEqual(y, n // 2 * (q + w) + q)
                self.assertEqual(x < y, q == 24)

    def test_taps(self):
        T = saved("tables")
        self.assertEqual(T["amended"], asdata(tables.signs()))
        self.assertEqual(len(T["amended"]["before_after"]), 336)
        self.assertEqual(len(T["lookup"]["logs"]), 13)
        self.assertEqual(
            [T["lookup"][k][0] for k in ["universal", "conditional"]], [118, 75]
        )
        self.assertEqual(len(T["lookup"]["preserve"]), 112)

    def test_ledger(self):
        T = saved("digits")
        self.assertEqual(T["factor"]["distinct"], 192)
        self.assertEqual(
            T["factor"]["deeper"], asdata(purchase([226, 116], [2, 1], (101, 141)))
        )
        self.assertEqual([len(s[2]) for s in T["tail"]], [1, 5, 2, 0, 0, 0, 0, 0])
        for w, *_ in past(61, "observations_digits")["tails"]:
            self.assertEqual(claim(w, (111, 263, 1633), True)[-1][-1], 0)
        for fail, row, pairs in T["tail"]:
            self.assertEqual(len(fail), 20)
            self.assertTrue(all(fail))
            self.assertEqual(sum(m for _, m in row), 190)
            self.assertEqual(len(pairs), dict(row).get(0, 0))

    def test_trigger(self):
        v = saved("sensors")
        self.assertEqual(v["physical"], asdata(sensors.live()))
        self.assertEqual(
            [[t[-1] for t in s[2]] for s in v["physical"]],
            [[0, 0, 10, 10, 80], [0, 0, 72, 12, 96]],
        )
        g = v["forest"]
        self.assertEqual((g["raw"], g["actual"], len(g["unresolved"])), (42, 30, 30))

        def contains(clique):
            for i in range(6):
                for sign in (-1, 1):
                    perm = [(i + sign * j) % 6 for j in range(6)]

                    def read(v, perm=perm):
                        a, idx = v
                        return [a[t] for t in perm], perm.index(idx)

                    readings = list(map(read, clique))
                    if not any(
                        k == 4 and len(set(a[:4])) == 1 and a[4] == a[5] != a[0]
                        for a, k in readings
                    ):
                        continue
                    if any(
                        k == 5 and all(a.count(a[j]) == 1 for j in [0, 4, 5])
                        for a, k in readings
                    ):
                        return True
            return False

        for group in g["unresolved"]:
            self.assertEqual(len(group), 3)
            self.assertTrue(contains(group))
