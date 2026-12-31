import json
import unittest
from collections import Counter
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
        _T, tbl, arcs, ids = panel.old.tables()
        V = panel.old.bt.options(4294983684, tbl)
        self.assertEqual(len(V), 52)
        self.check_relaxation(arcs, V)
        self.assertEqual(self.check_disjunctions(arcs, V), (5059, 41, 287, 85, 1053))
        # Two complete global stocks and the almost-complete control.
        use = {
            460,
            487,
            662,
            756,
            769,
            812,
            924,
            1046,
            1056,
            1061,
            1182,
            1341,
            1353,
            1418,
            1423,
            1424,
            1425,
            1584,
            1633,
        }
        near = (use - {812, 1182, 1584}) | {777, 806, 1223}
        self.assertEqual(len(ids), 650)
        for stock, fail in (
            (panel.old.STOCK, []),
            (sorted(use), []),
            (sorted(near), [36, 2147483684]),
        ):
            self.assertEqual(len(set(stock)), 19)
            failures = []
            for ticket in ids:
                options = panel.old.bt.options(ticket, tbl)
                tree, _ = panel.old.bt.adaptive(options, stock, 5)
                if tree is None:
                    failures.append(ticket)
                    continue
                chosen, depths = panel.old.bt.replay(options, tree)
                self.assertTrue(set(chosen) <= set(stock))
                self.assertLessEqual(depths[-1][0], 5)
            self.assertEqual(failures, fail)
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

    def check_relaxation(self, arcs, V):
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
        budgets = load.copy()
        common = fixed | {1061}
        mixture = (
            (234, {756, 924, 1056, 1353}),
            (65, {460, 769, 777, 1182, 1223, 1353, 1633}),
            (13, {769, 875, 1071, 1223, 1353, 1633}),
            (13, {666, 806, 894, 1056, 1071}),
        )
        self.assertEqual(sum(m for m, _ in mixture), 325)

        def replay(J):
            T, _ = panel.old.bt.adaptive(V, sorted(J), 5)
            self.assertIsNotNone(T)
            used, hist = panel.old.bt.replay(V, T)
            self.assertTrue(set(used) <= J)
            self.assertLessEqual(hist[-1][0], 5)

        for weight, extra in mixture:
            J = common | extra
            replay(J)
            for j in J:
                budgets[j] -= weight
        self.assertGreaterEqual(min(budgets.values()), 0)

        trial = common | {
            460,
            487,
            662,
            756,
            769,
            777,
            806,
            924,
            1056,
            1223,
            1353,
            1633,
        }
        self.assertEqual(len(trial), 19)
        self.assertTrue(trial <= load.keys())
        replay(trial)
        mask = sum(1 << j for j in trial)
        self.assertTrue(all((m & mask).bit_count() >= d for m, d in arcs.items()))
        weights = [
            (0, 1666),
            (2, 1844),
            (3, 1666),
            (6, 1028),
            (20, 744),
            (127, 22),
            (128, 178),
            (147, 1666),
            (208, 922),
            (221, 142),
            (245, 284),
            (289, 284),
            (321, 106),
            (350, 106),
            (375, 319),
            (376, 106),
            (596, 125),
            (597, 100),
            (626, 100),
            (701, 1028),
            (715, 372),
            (742, 25),
            (792, 100),
            (815, 100),
            (894, 25),
            (1058, 347),
            (1059, 3),
            (1288, 142),
            (1976, 78),
            (2318, 25),
            (2325, 25),
            (2629, 25),
            (2709, 25),
        ]
        self.assertEqual(
            self.check_cover(arcs, fixed, weights, 1950), (23178, 222, 275, 100, 2364)
        )
        pair_weights = [
            (0, 272),
            (3, 204),
            (4, 340),
            (34, 170),
            (42, 14),
            (53, 204),
            (64, 102),
            (77, 68),
            (281, 68),
            (309, 272),
            (414, 170),
            (440, 34),
            (492, 68),
            (575, 68),
            (870, 57),
            (1000, 13),
            (1001, 11),
            (1034, 13),
            (1084, 50),
            (1106, 19),
            (1120, 170),
            (1166, 19),
            (1237, 13),
            (1265, 13),
            (1898, 34),
            (2570, 31),
            (3365, 17),
            (3389, 17),
            (3836, 17),
            (3933, 17),
        ]
        self.assertEqual(
            self.check_cover(arcs, fixed - {1423, 1424}, pair_weights, 340),
            (4719, 41, 269, 85, 1057),
        )

    def check_disjunctions(self, arcs, V):
        extra = dict(arcs)
        first = {281, 462, 629, 1046, 1171, 1184, 1198, 1212, 1226, 1240, 1254, 1268}
        second = {1418, 1419, 1420, 1421, 1426, 1427, 1428, 1429}
        U = (1 << len(V)) - 1
        for forbidden in (first, second):
            B = []
            counts = Counter()
            for i in range(1669):
                if i in forbidden:
                    continue
                q = sum(1 << j for j, (a, x, v) in enumerate(V) if x >> i & 1)
                q = min(q, q ^ U)
                if not q or counts[q] >= 3:
                    continue
                counts[q] += 1
                B.append(i)
            decision, _ = panel.old.bt.adaptive(V, B, 5)
            self.assertIsNone(decision)
            m = sum(1 << i for i in forbidden)
            self.assertNotIn(m, arcs)
            extra[m] = 1
        prices = [
            (0, 272),
            (3, 272),
            (4, 170),
            (5, 340),
            (14, 340),
            (36, 170),
            (44, 14),
            (55, 272),
            (66, 102),
            (334, 68),
            (366, 272),
            (484, 170),
            (513, 34),
            (569, 68),
            (684, 68),
            (1061, 57),
            (1213, 13),
            (1214, 11),
            (1255, 13),
            (1314, 50),
            (1344, 19),
            (1374, 170),
            (1426, 19),
            (1538, 13),
            (1579, 13),
            (2454, 34),
            (3376, 31),
            (4435, 17),
            (4481, 17),
            (5126, 17),
            (5257, 17),
        ]
        return self.check_cover(extra, {1341, 1425}, prices, 340, pin=1423)

    def check_cover(self, arcs, fixed, weights, cap, pin=None):
        fixed_mask = sum(1 << j for j in fixed)
        R = sorted(
            {
                (m & ~fixed_mask, d - (m & fixed_mask).bit_count())
                for m, d in arcs.items()
                if d > (m & fixed_mask).bit_count()
            },
            key=lambda z: (z[0].bit_count(), -z[1], z[0]),
        )
        rows = [R[i] for i, w in weights]
        prices = [w for i, w in weights]
        wants = [d for m, d in rows]
        payment = sum(d * w for d, w in zip(wants, prices, strict=True))
        stock = 18 - len(fixed)
        if pin is not None:
            self.assertGreater(payment, stock * cap)
            for i, (m, _) in enumerate(rows):
                if m >> pin & 1:
                    wants[i] -= 1
                    payment -= prices[i]
            stock -= 1
            fixed = fixed | {pin}
        cash = stock * cap - payment
        columns = Counter()
        for j in range(1669):
            if j in fixed:
                continue
            cover = tuple(i for i, (m, d) in enumerate(rows) if m >> j & 1)
            price = cap - sum(prices[i] for i in cover)
            self.assertGreaterEqual(price, 0)
            if price <= cash:
                columns[cover] += 1
        masks = list(columns)
        cost = [cap - sum(prices[i] for i in m) for m in masks]
        calls = 0

        def branch(avail, wants, k, left):
            nonlocal calls
            calls += 1
            if not k:
                return not any(wants)
            free = [[] for i in wants]
            remaining = 0
            for h, num in enumerate(avail):
                if not num:
                    continue
                pay = cost[h] + sum(prices[i] for i in masks[h] if not wants[i])
                if pay > left:
                    continue
                remaining += num
                for i in masks[h]:
                    free[i].append((h, pay))
            if remaining < k:
                return False
            choices = []
            for i, t in enumerate(wants):
                if t:
                    if sum(avail[h] for h, c in free[i]) < t:
                        return False
                    choices.append(free[i])
            if not choices:
                return True
            rem = avail[:]
            for h, pay in min(choices, key=len):
                rem[h] -= 1
                W = wants[:]
                for i in masks[h]:
                    if W[i]:
                        W[i] -= 1
                if branch(rem, W, k - 1, left - pay):
                    return True
                rem[h] = 0
            return False

        self.assertFalse(branch(list(columns.values()), wants, stock, cash))
        return payment, cash, sum(columns.values()), len(columns), calls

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

    def test_physical(self):
        from collections import defaultdict

        from composition.fiftyfive import fourthlight as lv
        from composition.fiftynine._coded_witness import TRIPLE, TRIPLE_PINS
        from composition.fiftyseven.rightsets import read
        from composition.fiftyseven.rightsets_eml import close

        g = lv.extend()
        legacy = read("cycleprice")["proof"]["codes"]
        at = [{lv.name(g, t) for t in R} for R in g.dates]
        old = set.union(*at[:-1])
        new = sorted(at[-1] - old)
        self.assertEqual((len(old), len(new)), (63, 63))
        places = sorted(g.nodes)

        def replay(offer, pins, goal):
            codes = {w: legacy[w] for w in old} | dict(zip(new, offer, strict=True))
            self.assertEqual(len(codes), 126)
            groups = defaultdict(list)
            for W, R in zip(at, g.dates, strict=True):
                self.assertEqual(len({codes[w] for w in W}), len(W))
                for t in R:
                    groups[codes[lv.name(g, t)]].append(t)
            for i, c in pins:
                groups[c].append(places[i])
            root, _ = close(g.next, list(groups.values()))
            forced = {root(Q[0]): c for c, Q in groups.items()}
            self.assertEqual(len(forced), len(groups))
            sink = min(set(range(128)) - set(groups))
            real = {x: forced.get(root(x), sink) for x in g.nodes}
            self.assertTrue(all(0 <= c < 128 for c in real.values()))
            for c, Q in groups.items():
                self.assertTrue(all(real[t] == c for t in Q))
            table = {}
            for x, k, y in g.edges:
                self.assertEqual(table.setdefault((real[x], k), real[y]), real[y])
            result = g.buy([0, 0], 7, lambda c, j: table[c, j], 4)
            self.assertEqual(result["graph"], [4129, 17679, [(1, 4129)]])
            self.assertEqual(result["price"], 19)
            self.assertEqual(sum(r[0] for r in result["dates"]), 3740)
            self.assertEqual(sum(r[5][0] for r in result["dates"]), goal)
            return len(table), [
                (x, y) for x in new for y in sorted(old) if codes[x] == codes[y]
            ]

        self.assertEqual(
            replay(TRIPLE, TRIPLE_PINS, 14035),
            (1224, [("adg", "dg"), ("aeil", "bj"), ("bhj", "bk")]),
        )

        # Enumerate all remaining patterns of identifications at cheaper
        # price, independently of the order in which the graph is completed.
        from composition.fiftynine._coded_eml import alias

        plans = alias(candidate=g)
        self.assertEqual(
            Counter(plans.values()), {14027: 3, 14029: 1, 14031: 1, 14033: 7}
        )
        shared = set.intersection(*(set(M) for M in plans))
        self.assertEqual(shared, {("aeil", "bj"), ("bjk", "")})
        best = [set(M) for M, p in plans.items() if p == 14027]
        base = shared | {("adg", "dg"), ("bhj", "bk")}
        self.assertCountEqual(
            best, [base, base | {("bdel", "ek")}, base | {("behl", "ek")}]
        )
