"""Small independent checks on the LXI directed and arithmetic certificates."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

import numpy as np

from composition.fiftynine import quotalift
from composition.sixtyone import (
    horizons,
    horizons_bank,
    horizons_flags,
    horizons_hodge,
    horizons_meta,
    horizons_owners,
    horizons_polygon,
    horizons_prices,
    horizons_sections,
    horizons_spiral,
    horizons_stocks,
)


def saved(name):
    key = f"horizons_{name}" if name else "horizons"
    path = Path(__file__).parent / "artifacts" / "campaign61"
    return json.loads((path / f"{key}.json").read_text())


class HorizonControls(unittest.TestCase):
    def test_owned_veto(self):
        self.assertEqual(horizons.run(), saved(""))
        for row in saved("")["lanes"]:
            self.assertEqual([x[:2] for x in row["gates"] if x[2]], [[0, 1]])
            self.assertTrue(all(x[3] for x in row["gates"]))
            self.assertEqual(row["delayed"], row["scale"] + 1)
            self.assertEqual(row["vetoed"], [[0], [1]])

    def test_priorities(self):
        r = saved("prime")
        self.assertEqual([r[k]["common"] for k in ("advance", "reached")], [2654, 4])
        self.assertEqual(
            [r[k]["best"]["cost"] for k in ("advance", "reached")], [260, 458]
        )
        for x in r["outages"]:
            S = list(map(set, x["offers"]))
            self.assertEqual(set.intersection(*S), {31, 35})
            for a, b in combinations(S, 2):
                self.assertEqual(len(a & b), 3)
            for s, k in zip(S, x["values"], strict=True):
                self.assertEqual(set(range(31, 36)) - s, {32 + k % 3})
                self.assertIn(33 if k % 3 == 0 else 32, s)

    def test_bank(self):
        for row in saved("bank")["banks"]:
            m, a, b = (row[k] for k in ("m", "a", "b"))
            N = 2 * m + 1
            r = 2 * (m - a) + 1
            P = [tuple(z) for z in row["columns"]] + [
                tuple(int(j == i) for i in range(r)) for j in range(r)
            ]
            self.assertEqual(row["price"], m + 2 * a + b + 1)
            self.assertEqual(
                len({tuple(c * t % 3 for c in z) for z in P for t in (1, 2)}), 2 * N
            )
            self.assertEqual(row["tests"][2], 2 * N * (N - 1) * (b - a - 1))
        self.assertEqual(len(horizons_bank.columns(2, 9)), 2)
        self.assertEqual(len(horizons_bank.columns(116, 5)), 116)
        with self.assertRaises(AssertionError):
            horizons_bank.columns(12, 3)
        for r in saved("bank")["heat"]:
            self.assertTrue(1 < r["collision"] < 2)
            self.assertEqual(
                len({x / y for x, y in product(r["ratios"], r["displaced"])}), 25
            )

    def test_group_issue(self):
        data = saved("roster")
        a = data["issue"]
        self.assertEqual(
            [(k, v) for k, v, _ in a["plans"]],
            [(11, 254), (16, 368), (21, 476), (15, 340)],
        )
        for k, bill, q in a["plans"]:
            self.assertEqual(sum(r[1] for r in q), bill)
            self.assertEqual([sum(z[0] == j for z in q) for j in range(6)], [k] * 6)
            self.assertEqual({i for g, c, i in q if g == 2}, {35})
            self.assertEqual(
                max(
                    k * sum(h) + sum(v[j % 9] for j in range(6 * k))
                    for h, v in a["dual"]
                ),
                bill,
            )
        p = data["policy"]
        self.assertEqual([r[3] for r in p["tests"]["recent"]], [18, 18])
        self.assertEqual([r[3] for r in p["tests"]["first"]], [0, 0])
        self.assertEqual(p["shared"], 38)
        for tr in data["brackets"]:
            self.assertLessEqual(max(r[2] for r in tr), 6)

    def test_constrained_launch(self):
        a, b = saved("repair")
        self.assertEqual([q["launches"] for q in a["choices"]], [0, 0, 0, 17, 20, 0, 0])
        self.assertEqual([q["launches"] for q in b["choices"]], [0] * 5)
        for row in a["choices"]:
            if not row["trace"]:
                continue
            self.assertEqual(row["compulsory"], [3, None, None, None, None])
            y, *moves = row["compulsory_witnesses"][0]
            self.assertEqual((row["layout"][0], y[0]), (0, 1))
            for i, j, w in moves:
                y[i], y[j] = y[j], y[i]
                z = [
                    quotalift.layer(u, v, 5)
                    for u, v in zip(row["layout"], y, strict=True)
                ]
                self.assertEqual(w, [z.count(h) for h in range(6)])
                self.assertTrue(min(w[:5]) >= 1 and w[-1] <= 1)
            self.assertEqual(w, [2] * 5 + [0])

    def test_marks(self):
        r = saved("sections")
        self.assertEqual(r, json.loads(json.dumps(horizons_sections.run())))
        for b, entries in enumerate(r["paths"], 10):
            for p, _, q, actions in entries:
                self.assertEqual(len(actions), b)
                self.assertEqual(q[-1], p)
                self.assertTrue(all(v % p for v in q[:-1]))
                for i, (l, h, eps) in enumerate(actions, 1):
                    self.assertLess(max(l, h), i)
                    self.assertIn(eps, (-1, 1))
                    self.assertEqual(q[i], q[l] + eps * q[h])
        self.assertNotIn(277, [q[0] for q in r["paths"][0]])

    def test_moved_frame(self):
        p = saved("hodge")
        self.assertEqual(p["cubes"]["pop"], 168)
        self.assertEqual([q[-1] for q in p["cubes"]["representatives"][:2]], [2, 1])
        T = p["frames"]["witness"]
        self.assertNotEqual(T.index(7), 7)
        for i, j in product(range(8), repeat=2):
            self.assertEqual(
                horizons_hodge.octonion(T[i], T[j])[0], horizons_hodge.octonion(i, j)[0]
            )
        a, b, c = p["frames"]["examples"]
        self.assertEqual([a[3], b[3], c[3]], [7, 6, 7])
        self.assertEqual(a[-1], c[-1])
        self.assertNotEqual(a[-1], b[-1])

    def test_projective_stock(self):
        # Exhaustive small-word comparison including the two opposite signs.
        A = np.array(list(product((-1, 0, 1), repeat=3)), dtype=np.int16).T
        x = horizons_stocks.keys(A, 3)
        self.assertEqual(len(set(x)), 14)
        rows = [np.zeros(3, dtype=int), *A.T]
        for c in (1, -1):
            rows.extend((u + c * v) % 3 for u, v in combinations(A.T, 2))
        plain = [min(tuple(u % 3), tuple((-u) % 3)) for u in rows]
        self.assertEqual(len(set(zip(plain, x, strict=True))), 14)
        for group in saved("stocks"):
            i = group["pairs"] - 6
            self.assertEqual(
                [x["minimum"] for x, y in group["cases"]],
                [[20, 18], [27, 21], [34, 28]][i],
            )
            self.assertEqual(
                [y["minimum"] for x, y in group["cases"]], [None, [20, 27, 34][i]]
            )
            for p, (x, y) in zip((2, 3), group["cases"], strict=True):
                self.assertEqual(x["labels"], [134, 431, 1432][group["pairs"] - 6])
                self.assertEqual(
                    x["dates"][x["minimum"] - 1], x["labels"] - 2 + x["minimum"]
                )
                for row in (x, y):
                    n = row["labels"]
                    self.assertEqual(row["entries"], 1 + n + (p - 1) * n * (n - 1) // 2)
                    self.assertGreater(row["previous_equalities"], 0)
                    self.assertLessEqual(max(map(len, row["witness"])), 2)

    def test_menu_periods(self):
        a = saved("prices")
        self.assertEqual(horizons_prices.run(), a)
        for m, d in product((12, 16), (1, 2, 5, 6, 7, 9, 10, 31, 42)):
            words = horizons_prices.code(m, d)
            self.assertEqual(len(words), m)
            self.assertGreaterEqual(
                min((x ^ y).bit_count() for x, y in combinations(words, 2)), d
            )
            self.assertLess(max(words), 1 << horizons_prices.bound(m, d))

    def test_chart_bits_at_earliest_date(self):
        types = [[(i & v).bit_count() % 2 for i in range(4)] for v in (1, 2, 3)]
        for d in range(1, 33):
            m = d // 2
            sizes = [m, m + (d % 2), m + (d % 2)]
            n = sum(sizes)
            cuts = (
                [0, 1]
                if d % 2 and not m % 2
                else ([0, 1, 2] if not d % 2 and m % 2 else [])
            )
            p = sizes if d % 2 and m % 2 else [m - int(not d % 2 and m % 2)] * 3
            single = [u for j in range(3) for u in [types[j]] * sizes[j]]
            checks = [[col[i] for col in single] for i in range(4)]
            for u, v in combinations(checks, 2):
                self.assertGreaterEqual(
                    sum(a != b for a, b in zip(u, v, strict=True)), d
                )
            # Menu first with three groups.
            words = []
            suffix = d + int(d % 4 != 0)
            for i, h in product(range(3), range(4)):
                word = [int(k == i) for k in cuts]
                for j, q in enumerate(p):
                    word += [
                        types[2][h] ^ (k % 2) if j == i else int(i == (j + 1) % 3)
                        for k in range(q)
                    ]
                self.assertEqual(len(word), n)
                word += checks[h][: n - p[i]] + [0] * (suffix - n + p[i])
                self.assertEqual(len(word), n + suffix)
                words.append((i, word))
            for (i, u), (j, v) in combinations(words, 2):
                t = len(u) if i == j else n
                self.assertGreaterEqual(
                    sum(a != b for a, b in zip(u[:t], v[:t], strict=True)), d
                )

    def test_short_slot_trace(self):
        a = saved("meta")["0"]
        self.assertEqual(len(a["parities"]), 32)
        self.assertTrue(all(v for c, e, v in a["parities"]))
        self.assertFalse(any(row[-1][-1] for row in a["reps"]))
        for i, k in enumerate((7, 11, 13, 14)):
            self.assertEqual(a["center_trace"][str(k)], [1 << i])
            raw = (k, 0, 3, 3, 1, 3 * 5**i)
            s, m, c, v, f, g = horizons_meta.state(raw)
            self.assertEqual(v >> (80 + 4 * i) & 15, 1 << i)
            self.assertTrue(horizons_meta.complementary((s, m, c, v, f, g)))
            self.assertTrue(horizons_meta.check(3, 0, raw))
        self.assertEqual(sum(q["count"] for q in saved("edge")), 784)
        self.assertEqual(
            [sum(q["passing"][i] for q in saved("edge")) for i in range(3)],
            [233, 202, 141],
        )

    def test_menu_delay(self):
        def verify(words, n, d):
            for (i, u), (j, v) in combinations(words, 2):
                length = n if i != j else len(u)
                self.assertGreaterEqual(
                    sum(a != b for a, b in zip(u[:length], v[:length], strict=True)), d
                )

        for d, s, _, sets in saved("delay"):
            if not sets:
                continue
            n = (3 * d + 1) // 2 + 1
            words = []
            for i, (p, q) in enumerate(sets):
                for a, b in zip(p, q, strict=True):
                    words.append((i, f"{a:0{n}b}{b:0{s}b}"))
            verify(words, n, d)
        for d, g in product(range(2, 33), (3, 4)):
            m, u = d // 2, (d + 1) // 2
            n0 = m + 2 * u
            limit = m // 4 + u // 4 * (g - 2)
            for h in range(1, max(limit, 1) + 1):
                if g == 3 and d < 5:
                    continue
                n = n0 + h
                s = (
                    n0 - 4 * h
                    if g == 4
                    else n0 - m - 3 * h + int(not d % 2 and (m - h) % 2)
                )
                if d <= 6:
                    s = d if g == 4 else d - 2
                words = []
                for i, k in product(range(g), range(4)):
                    t = [(j & k).bit_count() % 2 for j in (1, 2, 3)]
                    rem = [u, u, m]
                    word = []
                    for j in range(h):
                        z = (
                            0
                            if d <= 6
                            else next(
                                z
                                for z in ([0, 2] if g == 3 else [0, 1, 2])
                                if rem[z] >= 4
                            )
                        )
                        rem[z] -= 4
                        word.extend(t[z] ^ ((w & i).bit_count() % 2) for w in range(4))
                    if d == 5 and g == 3:
                        if i == 0:
                            word = [t[0], 1 - t[0], t[1], 1 - t[1]]
                            rem = [u - 2, u - 2, m]
                        else:
                            word = [t[0], t[0], t[0] ^ (i - 1), t[0] ^ (i - 1)]
                    if g == 4:
                        for z, c in enumerate((m - h, u - h, u - h)):
                            word += [(i & (z + 1)).bit_count() % 2] * c
                    else:
                        b = m - h
                        y = (
                            2
                            if d % 2 and not b % 2
                            else 3
                            if not d % 2 and b % 2
                            else 0
                        )
                        word.extend(int(i == j) for j in range(y))
                        p = (
                            [b, b + 1, b + 1]
                            if d % 2 and b % 2
                            else [b - int(y == 3)] * 3
                        )
                        z = 0 if (d, i) == (5, 0) else 1
                        for j, r in enumerate(p):
                            word.extend(
                                t[z] ^ (a % 2) if i == j else int(i == (j + 1) % 3)
                                for a in range(r)
                            )
                        rem[z] -= p[i]
                    self.assertEqual(len(word), n)
                    for z, c in enumerate(rem):
                        word.extend([t[z]] * max(c, 0))
                    self.assertLessEqual(len(word), n + s)
                    word.extend([0] * (n + s - len(word)))
                    words.append((i, word))
                verify(words, n, d)

    def test_flag_knots(self):
        f = saved("flags")
        self.assertEqual(len(f["relaxations"]), 21)
        for b, c, a in f["ends"]:
            self.assertEqual(
                a, max(10289 * c, 15169 * c - 177200 * b, 19873 * c - 349520 * b)
            )
        self.assertEqual(
            horizons_flags.prune([(1, 4), (1, 5), (2, 3), (3, 1)]), [(1, 4), (3, 1)]
        )
        h = saved("envelope")
        self.assertEqual(h["checks"], [555633, 33, 96])
        self.assertEqual(sum(min(row[-1]) <= 0 for row in f["relaxations"]), 4)
        for arm, (sites, trials) in zip(h["arms"][:3], f["questions"], strict=True):
            self.assertEqual(sites, arm["first"])
            for (b, c, a), (margin, *_) in zip(f["ends"], trials, strict=True):
                self.assertEqual(
                    min(b * x + c * y for x, y, *_ in arm["hull"])
                    - c * arm["exposure"]
                    + a,
                    margin,
                )

    def test_chart(self):
        q = saved("spiral")
        self.assertEqual(q["necklaces"][:4], [28, 4794088, 419256, 0])
        self.assertEqual(q["hidden"]["gain_collisions"], 3)
        self.assertEqual(q["hidden"]["polar"], [15, 34])
        self.assertEqual(saved("gain")["gain_collisions"], 0)
        X, Y = horizons_spiral.samples()
        self.assertEqual(X.shape, (544, 91))
        choice = [(i - 1) * 13 + k - 1 for i, k in q["hidden"]["menu"]]
        for a, b in zip(X[:, choice], Y[:, choice], strict=True):
            self.assertIsNone(
                horizons_spiral.lx.damage(
                    tuple(zip(a.tolist(), b.tolist(), strict=True))
                )
            )
        self.assertEqual(q["anti"][0], horizons_spiral.terminal(8))
        for t in q["anti"]:
            self.assertEqual(t["remaining"], 0)

    def test_unordered_gain(self):
        from math import gcd

        x, y = horizons_spiral.samples()

        def losses(menu):
            def normal(row):
                a = sorted(int(row[j]) for j in menu)
                g = gcd(*a) or 1
                return [v // g for v in a]

            return [
                i
                for i, (u, v) in enumerate(zip(x, y, strict=True))
                if normal(u) == normal(v)
            ]

        for triple in [(0, 9, 88), (0, 17, 29), (3, 12, 80), (12, 21, 35)]:
            self.assertEqual(losses(triple), [])
        self.assertEqual(losses((0, 69, 74)), [248])

    def test_mandatory_sites(self):
        z = saved("owners")
        rows = [[[v, sum(1 << j for j in a), []] for v, a in r] for r in z["forced"]]
        self.assertEqual(horizons_owners.price(rows, 0)[0], 518)
        marks = sum(1 << i for i, v in z["steps"])
        self.assertEqual(horizons_owners.price(rows, marks)[0], z["bound"][0])
        target, roles = z["bound"]
        self.assertEqual(target, 513)
        used = [z["forced"][i][j] for i, j in enumerate(roles) if j >= 0]
        self.assertEqual(sum(v for v, r in used), 518)
        seen = [s for v, r in used for s in r]
        self.assertEqual(len(seen) - len(set(seen)), 5)
        self.assertTrue(all(seen.count(j) == 2 for j, u in z["steps"]))

    def test_travel(self):
        self.assertEqual(len(horizons_polygon.routes(6, 3)), 14)
        p = saved("polygon")
        self.assertEqual(len(p["travel"]), 9)
        self.assertEqual(
            [[r["best"][str(k)][0] for k in (2, 3)] for r in p["travel"]],
            [
                [9, 9],
                [8, 8],
                [8, 8],
                [12, 12],
                [11, 10],
                [11, 11],
                [9, 9],
                [11, 11],
                [9, 9],
            ],
        )
        for item in p["travel"]:
            for w, z in item["trials"]:
                for logs, certificate in z:
                    if certificate:
                        self.assertEqual(logs[-1], [certificate["columns"], 0])
                        self.assertEqual(
                            sum(k.bit_count() for i, k in certificate["orders"]),
                            certificate["columns"],
                        )
        self.assertEqual(p["extra"]["last"][2]["transport"][:3], [1, 15, 15])
