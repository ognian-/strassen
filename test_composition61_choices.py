"""Independent short checks on actual LXI decision receipts."""

import math
import unittest
from itertools import pairwise

from composition.fiftyeight.choicesoffset import move
from composition.fortyseven.common import past
from composition.sixtyone.choicesdispatch import bound
from composition.sixtyone.choicesexpiry import formula
from composition.sixtyone.choiceswrite import interval


def panel(name):
    return past(61, "choices" + name)


class ChoiceTests(unittest.TestCase):
    def test_deadlines(self):
        D = panel("dispatch")
        self.assertEqual(len(D["graph"]), 10)
        for t in D["records"]:
            h = t["h"]
            self.assertEqual(max(t["loads"]), 26)
            self.assertEqual(t["price"], sum(t["loads"]))
            self.assertEqual((t["length"], t["price"]), bound(h, t["price"]))
            self.assertEqual(t["length"], 58 + 2 * math.ceil(max(0, h - 15) / 2))
            if h == 17:
                self.assertEqual((t["length"], t["penalty"]), (60, 28))

    def test_windows(self):
        b = panel("boxes")
        for n, r in enumerate(b["forks"], 3):
            self.assertEqual(len(r["assignments"]), math.factorial(n))
            self.assertEqual(len(r["masks"]), math.factorial(n - 1))
            self.assertEqual(len(set(r["masks"])), len(r["masks"]))
        self.assertEqual(b["forks"][1]["paths_without_map"]["closures"], 390)

    def test_rims(self):
        for r in panel("expiry")["rim"]:
            n = r["size"]
            self.assertEqual(len(r["pivots"]), n)
            for k, offers in r["nonconflicting"]:
                for prep, bill, *_ in offers:
                    self.assertEqual(formula(n, prep, k), bill)
        self.assertEqual([formula(7, x, 2) for x in range(3)], [4, 5, 4])
        self.assertEqual([formula(9, x, 3) for x in (0, 3)], [6, 5])

    def test_poles(self):
        D = panel("current")
        self.assertEqual(
            D["prices"], {"adjacent": 524, "hidden": 524, "all": 536, "late": 536}
        )
        for row in D["sizes"]:
            n = row["gaps"]
            self.assertEqual(row["orders"], math.factorial(n))
            self.assertEqual(row["trees"], math.comb(2 * n, n) // (n + 1))
            self.assertEqual(row["trial"][0][3], math.comb(2 * n - 4, n - 2) // (n - 1))
        self.assertEqual(len(D["compulsory"]), 3)

    def test_renewal(self):
        D = panel("renew")
        self.assertEqual(len(D["prices"]), 24)
        for unit, mode, j, receipts, _, r in D["prices"]:
            self.assertEqual(
                len({tuple(z[0]) for z in receipts}),
                16 if mode == "verified" else 191,
            )
            if not unit and mode != "end":
                self.assertEqual(r[0][2][0], "10/3" if mode == "verified" else "5/2")
        for n, h in D["candidate"]:
            self.assertIn(5 if n < 6 else 4, [p[0] for p in h])

    def test_prices(self):
        D = panel("quotes")
        self.assertEqual(len(D["actions"]), 9)
        self.assertEqual(
            sorted(i for row in D["panels"] for i in row[0]), list(range(1, 29))
        )
        for _, rows in D["panels"]:
            for row in rows:
                costs = {r[0]: r[1] for r in row}
                self.assertLessEqual(costs["both"], costs["staged"])
                self.assertLessEqual(costs["staged"], costs["late"])
        self.assertEqual([r[1] for r in D["backup"]], [[3, 4, 6, 7]] * 3)

    def test_writes(self):
        D = panel("write")
        self.assertEqual(D["balanced"][5][1:5], [5040, 46080, 169344, 169344])
        for m in range(1, 15):
            for z in range(2 * m, 3 * m + 1):
                a = z - m
                bill = max(
                    2**m * math.factorial(m),
                    math.perm(a + m // 2, m // 2)
                    * math.perm(a + (m - 1) // 2, (m + 1) // 2),
                )
                self.assertEqual(interval(z, m), (bill, bill))
        for m, z, n, (word, answers) in D["full"]:
            self.assertEqual(len(word), m + 2 * z + 8)
            for i, _, (d, *f) in answers:
                self.assertIn(d, (i, i + 1))
                self.assertEqual(len({i, i + 1, *f}), 5)
                for j in [i, i + 1, *f]:
                    self.assertIn(word[j], word[j + 1 :])

    def test_overlap(self):
        D = panel("repair")
        self.assertEqual([r[0] for r in D["reverse"]], list(range(129, -1, -1)))
        self.assertEqual(len(D["contacts"]), 335)
        self.assertEqual(
            [sum(c[j] for c in D["contacts"]) for j in (3, 4, 6)], [3831, 45710, 49647]
        )
        self.assertFalse(D["viable"])

    def test_grids(self):
        D = panel("cells")
        self.assertEqual([len(x[2]) for x in D["physical"]], [127] * 4)
        self.assertEqual([x[2][0] for x in D["false"]], [4, 4, 11])
        for q, K, _ in D["capacities"]:
            self.assertEqual([b - a for a, b in pairwise(K)], [1, 1, 2] * q)

    def test_contact(self):
        D = panel("contact")
        K = [3 * j // 2 for j in range(9)]
        x = [0] * 8
        q, w = D["preparation"]
        for _ in range(w):
            x = move(x, 1, K, q)
        self.assertEqual(len(D["contacts"]), 84)
        for (i, j), e, _, (a, b) in D["contacts"]:
            self.assertEqual(len(a[1]), len(b[1]))
            self.assertEqual(sum(a[1]) * b[0], sum(b[1]) * a[0])
            labels = list(range(1, 9))
            labels[i], labels[j] = labels[j], labels[i]
            for t, fees, Y, Z in [a, b]:
                y = [u * (t // q) for u in x]
                for f in fees:
                    y = move(y, f, K, t)
                self.assertEqual(y, Y)
                self.assertEqual(move(y, t // 1000, K, t), Z)
            d = [p * b[0] - r * a[0] for p, r in zip(a[2], b[2], strict=True)]
            self.assertEqual(
                [
                    k
                    for k in range(8)
                    if sum(p * z**k for p, z in zip(d, labels, strict=True))
                ],
                [e],
            )
            self.assertTrue(
                any(p * b[0] != r * a[0] for p, r in zip(a[3], b[3], strict=True))
            )

    def test_fee_ranks(self):
        D = panel("triples")
        for q, _, length, total, x, y, r, cols in D["rows"]:
            piv = {}
            for col in cols:
                self.assertEqual(sum(col), 4 * q)
                u = col
                for i in range(len(x)):
                    if u[i] % 101 == 0:
                        continue
                    if i not in piv:
                        piv[i] = u
                        break
                    u = [
                        (p * piv[i][i] - t * u[i]) % 101
                        for p, t in zip(u, piv[i], strict=True)
                    ]
            self.assertEqual(len(piv), r)
            self.assertEqual(sum(x), 4 * q * total)
            self.assertEqual(
                move(x, 1, [t + t // 3 for t in range(3 * q + 1)], D["Q"]), y
            )
            self.assertEqual(r, 3 * q - 2 * q // 3)

    def test_edit_obligations(self):
        four = panel("four")
        last = panel("last")
        self.assertEqual(last["negative"][:2], [3, 210])
        self.assertLess(last["negative"][2], last["limit"])
        self.assertEqual(last["negative"][-1], 0)
        self.assertEqual(sum(len(x[-1]) for x in four["panels"]), 10)
        for shape, t, _, (edits, n, yes, no, visits, _), cert in four["panels"]:
            self.assertEqual(edits, 4)
            self.assertEqual(t, 9 + (shape[0] == 3))
            self.assertEqual(no, 0)
            if visits > four["limit"]:
                self.assertEqual(n, last["root"])
                self.assertEqual(n, 27)
            else:
                self.assertEqual((n, yes), (28, 2**28 - 1))
            self.assertEqual(min(row[2] for row in cert), 17)
            for price, _, achieved, _, _, _, hist in cert:
                self.assertLessEqual(achieved, price)
                self.assertTrue(all(j + k <= price for (i, j, k), m in hist if m))

    def test_paid_releases(self):
        terms = panel("payments")
        roots = past(60, "choicesbound")["roots"]
        self.assertEqual(len(roots), 103)
        for *_, D, floor in roots:
            self.assertEqual(floor, (D + 8) // 2)
        self.assertEqual(sum(p[-1] > 33 for p in roots), 16)

        def final(record):
            k, a, b, c = record[-1][-1]
            return (k, a, *sorted((b, c))) if k == 1 else (k, c, *sorted((a, b)))

        costs = {}
        for d in terms["gates"]:
            lo, hi, n, m = d["cut"]
            self.assertEqual(hi, lo + 1)
            self.assertLess(n, terms["limits"][0])
            self.assertLess(m, terms["limits"][1])
            costs[d["root"][0]] = {final(u): u[1] for u in d["menus"]}
            self.assertEqual(len(costs[d["root"][0]]), len(d["menus"]))
        left, right = costs[137714], costs[132356]
        self.assertEqual(sorted(left.values()), [8])
        self.assertEqual(sorted(right.values()), [14] + [15] * 13 + [16])
        self.assertEqual([left[t] + right[t] for t in left.keys() & right.keys()], [24])
        self.assertEqual([right[t] for t in costs[119073]], [14])
        self.assertFalse(costs[63739])

    def test_trained_tapes(self):
        D = panel("angles")
        self.assertEqual(
            [D["checked"], len(D["draws"]), len(D["paired"])], [27, 10, 560]
        )
        for rows in D["targeted"]["decisions"]:
            winners = [(s[0], s[1], s[2]) for s, _ in rows]
            self.assertEqual(
                winners, [(260, [], 820), (71, [8], 174), (142, [1, 8], 298)]
            )
        oriented = panel("orient")
        for j, o, methods in oriented["reports"]:
            for k, (_, _, held) in enumerate(methods):
                self.assertEqual(
                    [len(x[1]) for x in held], [16, 16] if not j else [4, 4]
                )
                raw = D["reports"][j][o][k][0]
                self.assertEqual(sum(raw[2][2:]), sum(x[0] for x in held))
        for kind in ("historic", "prospective"):
            for *_, m, before, after in D["targeted"][kind]:
                self.assertEqual(
                    before[0] != after[0], all((m >> q) & 1 for q in (1, 2, 4, 8))
                )
                self.assertEqual(before[1] != after[1], m & 384 == 384)

    def test_charged_loss(self):
        D = panel("return")
        self.assertEqual(D["layouts"], 400)
        self.assertEqual(len(D["exceptional"]), 28)
        self.assertEqual(len(D["observations"]), 1048)
        self.assertEqual(len(D["prices"]["separate"]), 44)
        self.assertEqual(
            D["observations"][D["prices"]["separate"][0]],
            [342, 9, 102, 21358, 11, 3, 831, [1, 4], [2, 4]],
        )
        for *_, m, before, after in D["observations"]:
            singles = all((m >> q) & 1 for q in (1, 2, 4, 8))
            self.assertEqual(before[0] != after[0], singles)
            self.assertEqual(before[1] != after[1], m & 384 == 384)
            self.assertFalse(m & 384 == 384 and not singles)
        for table in D["prices"]["tariffs"]:
            for plan, cost, miss in table:
                tries = 0
                for row in D["observations"]:
                    for i in plan:
                        tries += 1
                        if not row[6] >> i & 1:
                            break
                self.assertEqual(cost, tries + 10 * len(miss))
        for i, controls in enumerate(panel("orient")["readers"]):
            for tree, _ in controls:
                used = 0
                for *_, m, before, after in D["observations"]:
                    node = tree
                    while node[1]:
                        used += 1
                        node = node[2 if m >> node[1] & 1 else 3]
                    c, h = [int(a != b) for a, b in zip(before, after, strict=True)]
                    self.assertEqual(node[2], [c, h, 2 * c + h][i])
                self.assertEqual(used, tree[0])
                self.assertEqual(used, [1440, 1440, 1562][i])
