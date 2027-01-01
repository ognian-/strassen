"""Independent controls on the LXV paid tests and order-sensitive measurements."""

import unittest
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb, gcd

from composition.fiftyseven.movement import read
from composition.sixtyfive import movement_six as s
from composition.sixtyfour import movement_strip as u


def get(key, y=65):
    return read("movement_" + key, y)


class Movement(unittest.TestCase):
    def test_return(self):
        z = get("bridge")
        for proof, supplies, count, trial in z["trace"]:
            self.assertEqual([x[1] for x in proof], [[157], [0], [211], [78]])
            self.assertEqual(count, 8)
            self.assertEqual(
                [min(v for k, _, v in trial if k == n) for n in (1, 2)], [2, 1]
            )
            self.assertEqual(
                set(map(tuple, supplies["211"])), {(211,), (0, 211), (78, 84, 211)}
            )
        self.assertEqual(sum(r[-1] for r in z["choices"]), 6102)
        for f, a, v, w, x, n, t, b, k, m in z["choices"]:
            self.assertEqual(v, w)
            self.assertEqual(v, x)
            self.assertEqual([n, t, k[:2]], [0, 0, [0, 0]])
            if f == 7 and a == 7:
                self.assertEqual(x, [84, 84, 0, 82, 82, [2, 7]])

    def test_linear(self):
        x = get("line")
        self.assertEqual(x["installed"], get("unpaired", 64))
        self.assertEqual(sum(v["large"] for n, v in x["terms"]), 90430)
        self.assertEqual(sum(v.get("high-0", 0) for n, v in x["terms"]), 0)
        self.assertEqual(sum(v.get("high-1", 0) for n, v in x["terms"]), 1801)
        self.assertEqual(x["both"], [])

    def test_roots(self):
        x = get("last")
        self.assertEqual(sum(z["record"][5] for z in x["roots"]), 174439)
        self.assertEqual(sum(z["record"][6] for z in x["roots"]), 77198869)
        for z in x["roots"]:
            self.assertFalse(z["lifts"])
            self.assertEqual(z["record"][3], z["earlier"] + z["record"][5])
        self.assertEqual(x["controls"], get("physical", 60))

    def test_turn(self):
        x = get("turn")
        self.assertEqual([n for t, q, n, *_ in x["cases"]], [2, 2, 2, 3, 4, 8, 16])
        self.assertGreater(x["geometry"]["slope"][2] + x["geometry"]["ridge"][4], 0)
        # Work with indexed candidates, allowing the same order-reversing
        # operation on every explanation. Recompute the final test by search.
        for t, q, n, tries, tree in x["cases"]:
            script = {(a, b, cc): k for a, b, cc, k in tree}

            def validate(n=n, script=script, t=t):
                @cache
                def post(c, s, d):
                    top = c | s
                    if top.bit_count() <= 1:
                        return True
                    if not d:
                        return False
                    return any(
                        all(post(c & r, s & r | c & ~r, d - 1) for r in (v, ~v))
                        for k in range(1, n)
                        for v in [(1 << k) - 1]
                    )

                def rev(mask):
                    return int(f"{mask:0{n}b}"[::-1], 2)

                def walk(c, s, d):
                    if not c | s:
                        return
                    if d:
                        l = (1 << script[c, s, d]) - 1
                        for mask in l, ~l:
                            walk(c & mask, (s & mask) | (c & ~mask), d - 1)
                    else:
                        self.assertTrue(post(c | rev(c), s | rev(s), 3))

                walk((1 << n) - 1, 0, t - 3)

            validate()

    def test_wave_clocks(self):
        w = read("waves_order", 65)
        x = w["clock"]
        self.assertEqual(x["found"], [[8892, 52, 171, 28, 63, 12, 36]])
        n, a, b, u, v, r, t = x["found"][0]
        self.assertEqual(
            [sum(gcd(k, j) > 1 for j in range(1, k + 1)) for k in (a, b)], [u, v]
        )
        self.assertEqual(r * v + t * u, u * v)

        def h(j):
            return Q(2, (2 * j + 2) * (2 * j + 3) * (2 * j + 4))

        self.assertEqual(Q(x["records"][0][6]), h(a) * h(b + 1) - h(b) * h(a + 1))
        self.assertEqual(n, a * b)
        self.assertEqual(
            [
                sum(row[6] > 0 for row in w["physical"]["holds"] if row[3] == e)
                for e in (0, 1)
            ],
            [30, 11],
        )
        self.assertEqual(sum(r[3] > 0 for r in w["physical"]["single"]), 42)
        archive = read("waves_labels", 64)
        self.assertEqual(sum(b["certified"] for b in w["two"]), 21)
        for j, row in enumerate(w["two"]):
            self.assertEqual(
                [v[:2] for v in row["positions"]],
                [b[0][1] for b in archive["selections"][8 * j : 8 * j + 8]],
            )
            factor, i, k, det, err = row["largest"]
            _, _, a, b = row["positions"][i]
            _, _, c, d = row["positions"][k]
            self.assertAlmostEqual(a * d - b * c, det, delta=1e-22)
            self.assertAlmostEqual(abs(det) / err, factor, delta=1e-8)

    def test_twenty_three(self):
        data = get("six")
        self.assertEqual(data["stats"][1:], [35526652, 6517816, 6450646])
        self.assertEqual(data["guard"], [0] * 6)
        for side, number, total in zip(
            data["sides"], [11664, 32], [6450646, 25488 * 144]
        ):
            self.assertEqual(len(side["failed"]), number)
            self.assertEqual(sum(n for _, n in side["fixed"]) + number, total)
        # Independent shortest-cost scan for the ordinary 24-probe upper
        # construction and every reference count through eight.
        self.assertEqual(s.p.Q[4], [3, 5, 11, 8])
        for h in range(9):
            n = (24 if not h else 23 if h < 5 else 22) - h
            for j in range(6):
                V = {(0, None): 0}
                for i in range(n):
                    t = s.p.C[(0, 1, 2, 4, 11)[i % 5]][j]
                    U = {}
                    for (l, k), m in V.items():
                        for a, b, c in [
                            (l + 1, k, m),
                            (l, t, m + int(k is not None and k != t)),
                        ]:
                            U[a, b] = min(c, U.get((a, b), 100))
                    V = U
                self.assertGreater(min(t for (l, k), t in V.items() if l <= 8 - h), 12)

    def test_paid_guards(self):
        data = get("six")

        # A report-by-report recursion stores least lies at each gain and
        # exact number of changes, rather than a lower set of two resources.
        def channels(word, y, a):
            D = {(g, 0): 0 for g in range(1, 13)}
            for q, v in zip(word, y, strict=True):
                U = {}
                for (g, i), e in D.items():
                    for h in range(1, 13):
                        k = i + (h != g)
                        l = e + (s.p.Q[q][a] * h % 13 != v)
                        if k <= 6 and l <= 4:
                            U[h, k] = min(U.get((h, k), 99), l)
                D = U
            return D

        for word, z in zip((s.base.A, s.base.B), data["sides"]):
            for value in (z["failed"][0], z["failed"][-1]):
                y = [int(value, 16) >> (4 * i) & 15 for i in range(16)]
                H = [channels(word, y, a) for a in range(4)]
                pressure = []
                for j, (a, b) in enumerate(s.p.RIVALS):
                    for (g, uu), m in H[a].items():
                        for (h, v), k in H[b].items():
                            self.assertGreaterEqual(uu + v + m + k, 14)
                            if uu + v + m + k == 14:
                                pressure.append((j, h * pow(g, -1, 13) % 13, m + k < 8))
                first = next(
                    (
                        i
                        for i in range(14)
                        if not any(s.p.C[i][j] == r for j, r, e in pressure)
                    ),
                    None,
                )
                self.assertIsNotNone(first)
        z = get("double")
        for node in z["nodes"]:
            self.assertEqual(len(node["h"]) % 2, 0)
            self.assertEqual(
                sum(m[1] for m in node["actions"]) + node["unsafe"], node["n"]
            )
            for pair, count, users, missed, live in node["actions"]:
                self.assertEqual(users, count * 12 ** len(pair))
                self.assertTrue(live)

    def test_dispatch(self):
        p = get("delivery")
        self.assertEqual(p["pauses"]["ledger"]["cross"], 91078984)
        self.assertEqual(p["pauses"]["ledger"]["pay"], 460800)
        x, y = p["dispatch"]["labels"]
        A = p["dispatch"]["gates"]
        self.assertEqual(len(A), 11)
        self.assertEqual([x[t - 50] for t in A], [y[t - 50] for t in A])
        self.assertTrue(all(x[j] != y[j] for j in range(len(x)) if j + 50 not in A))
        self.assertEqual(len(p["dispatch"]["orders"]), 109)
        self.assertEqual(p["tickets"]["stable"] + len(p["tickets"]["hard"]), 650)
        self.assertEqual(p["tickets"]["vulnerable"], [1418, 1420, 1428, 1429])
        fees = read("movement_receipts", 62)["fees"][:5:2]
        for h, w, a, b, z, common in p["bins"]["bad"]:
            self.assertLessEqual(a, z)
            self.assertLessEqual(z, b)
            self.assertEqual(b - a, w)
            for i in common:
                x, y = fees[i]
                self.assertEqual((x - z) // (2000000 * h), (y - a) // (2000000 * h))

    def test_deadlines(self):
        z = get("delivery")["tickets"]
        self.assertEqual(z["calendar"], [[1, 1, 1, 1], [1, 2, 1], [1, 3], [2, 2]])
        self.assertEqual(
            z["hard"][0], [4294983684, [[1341]] + [[None, [1419, 1341]]] * 3]
        )
        self.assertTrue(all(x[0] for _, xs in z["hard"][1:] for x in xs))
        prev = get("outage", 61)
        need, b, cap = prev["absent"]["charges"][0]
        self.assertEqual(need + 3 * b + 2 * 126 - 19 * cap, 34)
        first = prev["first"]
        costs = {i: (w, d, int(h, 16)) for i, w, d, h in first["rows"]}
        B, D = costs[4], costs[1045]
        self.assertEqual(B[1], 2)
        self.assertEqual(D[1], 3)
        self.assertEqual(B[2].bit_count(), 8)
        self.assertEqual(B[2] & ~D[2], 1 << 1421)
        self.assertEqual(3 * B[0] + 2 * D[0] - first["slack"] - 2 * first["unit"], 380)

    def test_partial(self):
        costs = []
        p = get("prefix")
        for (i, b, n, x, l, _), (j, c, m, _, ss) in zip(
            p, get("delivery")["dispatch"]["public"], strict=True
        ):
            self.assertEqual((i, b, n), (j, c, m))
            self.assertEqual(x[0], l)
            self.assertTrue(not ss[0] or all(v != 0 for v in ss[0][2:]))
            costs.append(116820 + l + (ss[0][0] if ss[0] else 0))
        self.assertEqual(
            costs, [330702, 263091, 303795, 194571, 243333, 243333, 233640, 126513]
        )

    def test_channels(self):
        z = get("codes")

        def charge(lengths):
            return (sum(1 << k for k in lengths) - 1).bit_length()

        self.assertEqual(z["bits"][0], 9)
        self.assertEqual([x[0] for x in z["sides"]], [8, 5])
        self.assertEqual(
            [x[0] for x in z["shorter"]["wait"] if x[3] == 0], list(range(11, 15))
        )
        data = get("dictionary")
        self.assertEqual(data["price"], [7, 5, 8])
        self.assertEqual(
            data["price"][0], charge([0] * 61 + [b for h, b in data["sub"]])
        )
        for w, n, t in data["cover"]:
            self.assertEqual(t[-1][-1], 0)
            self.assertTrue(all(0 <= a[-1] < n for a in t))
        children = {tuple(r["h"]): r["actions"] for r in get("double")["nodes"]}

        def cost(w, n):
            return charge(
                [0] * n
                + [cost(w + tuple(v), len(f)) for v, _, _, _, f in children.get(w, [])]
            )

        a, b = get("six")["sides"]
        A, B = cost((2, 11), 1 + len(a["fixed"])), cost((10, 11), len(b["fixed"]))
        self.assertEqual([A, B, charge([A, B])], [8, 6, 9])

    def test_heights(self):
        y = get("height")
        q = get("seven")
        self.assertEqual(y["boundary"]["remove"], [[]] * 6)
        self.assertEqual(
            [v for v in y["boundary"]["sweep"] if v[1]],
            [[h, 33, 33, 47] for h in (17900, 17957, 17958)],
        )
        self.assertEqual([x[-1] for x in q["entries"]], [1, 86])
        self.assertEqual([len(x[1]) for x in q["entries"]], [4, 2])
        self.assertEqual(
            [t[:2] for t in q["entries"][1][1]],
            [[15, "011101111111101"], [15, "011101111111011"]],
        )
        w = q["witness"]
        u0 = "011111111111011"
        level = Q(w["point"])
        self.assertEqual(w["bits"], [37, 149, 161, 181, 277, 309, 485])
        self.assertEqual([len(x) for x in w["answers"]], [45] * 7)
        self.assertEqual(len(set().union(*w["answers"])), 315)
        self.assertTrue(
            all((4096 * d) % (1 << j) == 0 for j, d, h in u.z.rivals(level, level, u0))
        )
        self.assertEqual(len(y["forced"]["early"]), comb(8, 2))
        self.assertEqual(len({t[-1] for t in y["forced"]["early"]}), 1)
        self.assertEqual(
            [[k, t[0], r[0]] for k, t, r in q["histories"]],
            [[1, 7, 7], [2, 2, 2]] + [[k, 1, 1] for k in range(3, 10)],
        )
        # Independent check on the three most recent sweeps, stepping backwards.
        tapes = read("observations_digits", 61)["tails"]
        groups = [{} for _ in range(3)]
        for v in range(512):
            for tx in tapes:
                seq = []
                a = v
                for d in groups:
                    seq.append(
                        sum((1 << j) * p for j, p in enumerate(tx[0]) if a >> j & 1)
                        % 1024
                    )
                    d.setdefault(tuple(sorted(seq)), set()).add(v)
                    a = (729 * a + 91) % 512
        self.assertEqual([len(t) for t in groups], [963, 3818, 3968])
        self.assertEqual([max(map(len, t.values())) for t in groups], [7, 2, 1])
        self.assertTrue(
            all(
                not u.offsets(u0, level, level, x) & u.offsets(u0, level, level, v)
                for x, v in combinations([281, 313], 2)
            )
        )
