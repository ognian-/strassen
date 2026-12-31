import json
import unittest
from pathlib import Path

from composition.fiftynine import coded as panel


class Prices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        home = Path(__file__).parent / "artifacts"
        cls.data = json.loads((home / "campaign59/coded.json").read_text())
        cls.previous = json.loads((home / "campaign58/movement_pilot.json").read_text())

    def test_complements(self):
        # The second address asks the same question with the opposite polarity.
        V = [(0, 2, 1), (1, 5, 1)]
        self.assertEqual(panel.spend(V, [2, 3, 7], True)[0], 6)
        c, _n, b = panel.spend(V, [2, 3, 7], False)
        self.assertEqual(c, 12)
        self.assertEqual(panel.old.bt.replay(V, b)[0], [0, 1, 2])
        self.assertIsNone(panel.spend([(0, 2, 1), (1, 1, 1)], [2, 3], False)[2])

    def test_old_pool(self):
        stock = self.previous["stock"]
        self.assertEqual(len(stock["possible"]), 603)
        self.assertEqual(stock["allowance"], 1269)
        self.assertEqual(stock["trials"], 49455)
        fixed, margin, n, m, w, c, dual = stock["conditional"]
        self.assertEqual(fixed, [629, 1419, 652])
        self.assertEqual((margin, n, m, w, c), (179, 153, 162, 81, 6))
        self.assertEqual(sum(r * d for r, d, k in dual), w)
        self.assertEqual(
            max(sum(r for r, d, k in dual if int(k, 16) >> j & 1) for j in range(1669)),
            c,
        )
        self.assertGreater(w, (18 - 2 - len(fixed)) * c)

    def test_hard_receipt(self):
        _T, tbl, arcs, _ids = panel.old.tables()
        V = panel.old.bt.options(4294983684, tbl)
        self.assertEqual(len(V), 52)
        self.check_relaxation(arcs,V)
        q = self.data["feedback"]
        keys, hist, payment = q["witness"]
        self.assertEqual(q["limit"], 3573)
        self.assertEqual(q["limit"] - 2304, self.previous["stock"]["allowance"])
        self.assertLessEqual(q["reuse"][0], q["distinct"][0])
        self.assertEqual(
            q["witness"][:2],
            json.loads(json.dumps(panel.old.bt.replay(V, q["distinct"][2]))),
        )
        fees = dict(q["charges"])
        self.assertEqual(sum(fees.values()), payment)
        self.assertEqual(sorted(fees), keys)

        def charge(t):
            if isinstance(t, int):
                return 0
            i, l, r = t
            return fees[i] + max(charge(l), charge(r))

        self.assertEqual(charge(q["distinct"][2]), q["distinct"][0])
        self.assertLessEqual(q["distinct"][0], payment)
        self.assertLessEqual(hist[-1][0], 5)
        self.assertEqual((q["reuse"][0], q["distinct"][0]), (1428, 2273))

        # Recompute the dual charge at every leaf. This different policy
        # remains optimal even after charging all overlaps on each path.
        positions = (
            None,
            1341,
            1425,
            1425,
            296,
            224,
            1046,
            294,
            1061,
            310,
            -1,
            296,
            212,
            1424,
            -1,
            1061,
            -1,
            1065,
            -1,
            -1,
            0,
            0,
            -1,
            576,
            -1,
            239,
            1418,
            -1,
            0,
            0,
            296,
            1423,
        )
        rows = panel.lv.read("batchtriples")["batch"]["rows"]
        debit = []
        marks = {}

        def verify(truth, word, left, i, used):
            if i >= 32 or positions[i] < 0:
                self.assertEqual(marks.setdefault(i, truth), truth)
                crew = used | {1341, 1425}
                bit = sum(1 << j for j in crew)
                needed = sum(
                    w * max(0, d - (bit & int(m, 16)).bit_count()) for w, d, m in rows
                )
                debit.append(3573 - 2304 * (18 - len(crew)) + needed)
                return
            k = positions[i]
            self.assertNotIn(k, used)
            a = (word >> k) & 1
            verify(truth, word, left, 2 * i + a, used | {k})
            if left:
                verify(truth, word, 0, 2 * i + 1 - a, used | {k})

        for label, sig, clean in V:
            verify(label, sig, clean, 1, set())
        self.assertEqual(max(debit), 2273)

    def check_relaxation(self, arcs,V):
        fixed = {1046, 1341, 1418, 1423, 1424, 1425}
        load = dict.fromkeys(fixed, 325)
        load.update(
            {
                460: 133,
                487: 145,
                488: 17,
                494: 15,
                495: 15,
                496: 15,
                498: 15,
                499: 40,
                576: 75,
                662: 95,
                666: 50,
                756: 245,
                769: 325,
                777: 65,
                806: 13,
                812: 260,
                875: 13,
                894: 80,
                924: 234,
                1056: 325,
                1061: 325,
                1071: 39,
                1182: 217,
                1209: 30,
                1223: 125,
                1242: 91,
                1251: 70,
                1353: 312,
                1584: 55,
                1609: 125,
                1633: 299,
            }
        )
        self.assertEqual(sum(load.values()), 5813)
        self.assertLess(5813, 18 * 325)
        self.assertTrue(all(0 <= n <= 325 for n in load.values()))
        self.assertTrue(
            all(
                sum(w for j, w in load.items() if m >> j & 1) >= 325 * d
                for m, d in arcs.items()
            )
        )

        # The same fractions dominate a convex combination of four
        # complete stocks for the hard receipt. Check each whole tree.
        budgets=load.copy()
        common=fixed|{1061}
        mixture=(
           (234, {756,924,1056,1353}),
           (65, {460,769,777,1182,1223,1353,1633}),
           (13, {769,875,1071,1223,1353,1633}),
           (13, {666,806,894,1056,1071}),
        )
        self.assertEqual(sum(m for m,_ in mixture),325)
        def replay(J):
            T,_=panel.old.bt.adaptive(V,sorted(J),5)
            self.assertIsNotNone(T)
            used,hist=panel.old.bt.replay(V,T)
            self.assertTrue(set(used)<=J)
            self.assertLessEqual(hist[-1][0],5)
        for weight,extra in mixture:
            J=common|extra
            replay(J)
            for j in J:
                budgets[j]-=weight
        self.assertGreaterEqual(min(budgets.values()),0)

        trial=common|{460,487,662,756,769,777,806,924,1056,1223,1353,1633}
        self.assertEqual(len(trial),19)
        self.assertTrue(trial<=load.keys())
        replay(trial)
        mask=sum(1<<j for j in trial)
        self.assertTrue(all((m&mask).bit_count()>=d for m,d in arcs.items()))

    def test_tape(self):
        rows = self.data["tape"]["service"]
        self.assertEqual([u[:2] for u in rows], [[0, 0], [1, 1], [0, 2]])
        self.assertEqual([r[2]["dated"] for r in rows[:2]], [925236, 595131])
        self.assertEqual([r[2]["tied"] for r in rows[:2]], [276739, 356183])
        for _, _, x in rows:
            self.assertEqual(x["full"], 12502350)
            self.assertEqual(x["rebuild"], 119070)
            self.assertLessEqual(x["tied"], x["dated"])
            self.assertLessEqual(x["dated"], x["blind"])
            self.assertLessEqual(x["grouped_writes"], x["changed_buckets"])
            self.assertLessEqual(x["grouped_writes"], x["grouped"])
            self.assertLessEqual(x["change"], x["responses"])

    def test_aliases(self):
        q = self.data["eml"]
        self.assertEqual(q["remaining"], {"inconsistent": 23, "need3": 176})
        self.assertEqual(q["conditioned"], 13985)
        self.assertEqual(q["restricted"], 14051)
        self.assertFalse(q["anchored"])
        self.assertEqual((q["cheaper"], q["subset"]), (0, 3))
        tests = q["offcalendar"]
        self.assertEqual([row[1] for row in tests], [14027, 14035, 14035])
        self.assertEqual([row[2][2] for row in tests], [114, 51, 79])
        self.assertFalse(any(row[2][-2] for row in tests))
        self.assertEqual(
            [row[3][:3] for row in tests[1:]], [["failed", 10, 42], ["failed", 24, 26]]
        )

    def test_union_debit(self):
        rows = panel.lv.read("batchtriples")["batch"]["rows"]
        F = self.data["feedback"]["witness"][0]
        self.assertEqual(len(F), 15)
        u = sum(1 << j for j in F)
        need = sum(w * max(0, d - (u & int(m, 16)).bit_count()) for w, d, m in rows)
        self.assertEqual(need, 13387)
        self.assertGreater(need, 5 * 2304)
