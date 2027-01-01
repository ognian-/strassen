"""LXI through LXIV. Check public words and literal actions independently."""

import json
from fractions import Fraction
from itertools import combinations, pairwise, product
from math import comb
from pathlib import Path
from unittest import TestCase


def read(name, k=64):
    return json.loads(
        (
            Path(__file__).parent / f"artifacts/campaign{k}/horizons_{name}.json"
        ).read_text()
    )


class TestFrontier(TestCase):
    def test_hot(self):
        for x, g, T in read("veto")["prefix"]:
            good = bool(x) == bool(g)
            self.assertEqual(T["D"][0], int(good))
            self.assertEqual(T["T"][0], 1 if good else 3)
            self.assertEqual(T["G"][0], 1)
            self.assertEqual(T["C"][0], 1 if good else 2)
            self.assertEqual(T["guess"], [1, "keep" if good else "dropzero"])
        for q in read("veto")["lanes"]:
            self.assertEqual(q["delayed"], q["scale"] + 1)
            self.assertEqual(sum(m[2] for m in q["gates"]), 1)
        for walk in read("checks")["detours"]:
            for u, v in pairwise(walk):
                self.assertEqual([x for x, y in u], [x for x, y in v])
                self.assertEqual(sorted(y for x, y in u), sorted(y for x, y in v))
                self.assertEqual(sum(a != b for a, b in zip(u, v, strict=True)), 2)
                self.assertLessEqual(sum(x == y for x, y in v), 1)
            self.assertEqual(walk[-1][-1], walk[0][-1])
            self.assertCountEqual(walk[-1][:3], [[y, x] for x, y in walk[0][:3]])
        for t in (1, 2):
            for x, y, s in product(range(4), repeat=3):
                if x == y or s in (x, y) or t == s:
                    continue
                if x == t:
                    self.assertNotEqual(t, y)
                if y == t:
                    self.assertNotEqual(t, x)

    def test_agenda(self):
        from composition.sixtyone import horizons_roster as R

        L = read("agenda")
        self.assertEqual(len(L["sources"]), 7)
        self.assertEqual(len(L["origins"]), 8)
        raw, _, _, arr = R.pur.alphabets()
        for row in L["tests"]:
            if row["seed"] == 9:
                self.assertFalse(row["demand"][3])
                continue
            self.assertFalse(set.intersection(*map(set, row["demand"])))
            T = row["winner"]
            self.assertEqual(T["menu"], [2 if row["first"] == 450 else 4, 10])
            for i, f, x in zip(L["sources"], T["neutral"], T["later"], strict=True):
                for _, j, r, d in [f, *x]:
                    self.assertIn((1, j), arr)
                    self.assertIn(j, T["menu"])
                    self.assertEqual(len(R.pur.swaps(raw[i], raw[r])), d)
                    self.assertLessEqual(d, 3)
            for (g, i), ((_, m, r, d), plan) in zip(
                L["origins"], T["first"], strict=True
            ):
                self.assertIn(m, row["demand"][g])
                self.assertEqual(len(R.pur.swaps(raw[i], raw[r])), d)
                x, y, z = [T["common"][a] for a in plan]
                self.assertTrue(x & ~y and y & ~x and z & ~(x | y))

    def test_modulus(self):
        from composition.sixtyfour.horizons_clock import board

        D = read("clock")
        menus, blocks = board()
        for fail, good in D["shared"]:
            self.assertEqual(fail["m"], 2)
            self.assertNotIn("runs", fail)
            self.assertEqual(good["m"], 3)
            bits = good["names"]
            for i, O, S, sched in good["runs"]:
                vals, edges = blocks[i]
                for b, x, q, early in edges:
                    if (b * 128 + x in O) == (b * 128 + q in O):
                        self.assertFalse(early)
                        self.assertNotEqual(vals[b][x] in S, vals[b][q] in S)
                used = set()
                for b, y, z, m, (a, reply) in sched:
                    start = len(used)
                    for x, (dates, r) in enumerate(menus[b]):
                        if y != (b * 128 + x in O) or z != (vals[b][x] in S):
                            continue
                        key = bits[r % 3]
                        _, c, f = next(w for w in reply if w[0] == key // 2)
                        d = dict(f)[key % 2]
                        self.assertTrue({a, c, d} <= dates)
                        self.assertTrue(a < c or a == c == 64)
                        self.assertTrue(c < d or c == d == 64)
                        used.add((b, x))
                    self.assertEqual(len(used) - start, m)
                self.assertEqual(len(used), 256)

    def test_purchase_lower(self):
        for item, old, upper in zip(
            read("stocks"),
            read("stocks", 62)["stocks"],
            read("stocks", 63),
            strict=True,
        ):
            z = item["spares"]
            self.assertEqual(len(item["double"]), len(old["ties"]))
            self.assertFalse(upper["collision"])
            self.assertEqual(item["old"] + len(z), upper["start"] + len(upper["new"]))
            self.assertEqual(
                upper["triples"], sum(comb(len(g), 3) for g in upper["cuts"])
            )
            for mask, word in item["single"]:
                self.assertEqual(len(set(word)), 5)
                self.assertLess(max(word), item["old"])
                self.assertGreater(mask, 0)
                self.assertLessEqual(mask.bit_length(), len(z))
            for k, trial, count in item["trials"]:
                self.assertEqual(count, comb(len(z), k - 2))
                self.assertIsNone(trial)
            # Independent four-set test via pairs of union masks and
            # inverted incidence. Split costs 2+2 at the middle address.
            requirements = item["double"] + [s for s, _ in item["single"]]
            n = len(item["double"])
            support = [
                sum((q >> j & 1) << i for i, q in enumerate(requirements))
                for j in range(len(z))
            ]
            done = (1 << len(requirements)) - 1
            doubles = (1 << n) - 1
            if len(z) < 90:
                for a, b, c, d in combinations(support, 4):
                    if a | b | c | d != done:
                        continue
                    self.assertNotEqual(
                        ((a & b) | (c & d) | ((a | b) & (c | d))) & doubles, doubles
                    )
        self.assertEqual(read("stocks", 63)[-1]["triples"], 112995125)

    def test_polar(self):
        P = read("polar")
        self.assertEqual(P["nonlinear"][2:4], [8, 0])
        self.assertEqual(P["prices"], [1, 2])
        self.assertEqual(P["signed"], [8, [7]])
        self.assertEqual(P["together"], [56, [3]])
        self.assertEqual({q[-1] for q in P["examples"]}, {1, 2, 4})
        for rows, I, allmaps, linear, lines, index in P["examples"]:
            self.assertEqual(bool(allmaps), index == 1)
            if I:
                self.assertEqual(bool(allmaps), bool(linear))
            if not allmaps:
                self.assertEqual(lines == 0, index == 4)
            self.assertGreaterEqual(allmaps, linear)
            self.assertEqual(allmaps & (allmaps - 1), 0)
            for g in rows:
                if not g:
                    continue
                D = {i ^ j for i, j in combinations(g, 2)}
                if len(D) < 6:
                    self.assertTrue(set(I) <= D)
        from composition.sixtyfour.horizons_polar import solve

        for g in combinations(range(8), 4):
            self.assertEqual(bool(solve([g] + [()] * 6)[1]), 0 not in g)

    def test_cap(self):
        X = read("bank")
        self.assertEqual([q[1] for q in X["caps"]], [12, 74, 314])
        from composition.sixtyfour.horizons_bank import CAP

        B = set(CAP)
        for a, b in combinations(B, 2):
            self.assertNotIn(tuple((-i - j) % 3 for i, j in zip(a, b, strict=True)), B)
        S = X["small"]
        H = [q + [(1 - sum(q)) % 3] for q in S["Y"]]
        for E, s, M, V, c in S["rows"]:
            self.assertTrue({j for j in E if j < 12} <= set(M))
            self.assertFalse({12 + j for j in V} & set(E))
            self.assertEqual(len(V), len(M) - 1)
            outside = (
                set(range(17))
                - set(E)
                - (set(range(12)) - set(M))
                - {12 + j for j in V}
            )
            self.assertEqual(sum(not S["side"][j] for j in outside) - c, 1)
            self.assertTrue(0 <= c <= 2)
            for x in product(range(3), repeat=len(M)):
                if any(
                    sum(H[i][j] * y for i, y in zip(M, x, strict=True)) % 3 for j in V
                ):
                    continue
                self.assertFalse(
                    any(y for i, y in zip(M, x, strict=True) if i % 2 == s)
                )
        self.assertEqual(len(S["rows"]), 272)
        for d, l, a, b in X["heat"]:
            for G in (a, b):
                self.assertTrue(all(x < 0 for x in G[1:]))

    def test_menu(self):
        U = read("delay")
        for q in [U["three"], U["five"], *U["even"]]:
            g, d, n, s, _, _ = q["receipt"]
            self.assertEqual(sum(y for x, y in q["prefix"]), n)
            for i, j in combinations(range(g * 4), 2):
                size = sum(y for x, y in q["prefix"] if (x >> i ^ x >> j) & 1)
                if i // 4 == j // 4:
                    size += sum((x >> i ^ x >> j) & 1 for x in q["tail"])
                self.assertGreaterEqual(size, d)
        for u in (U["exception"], U["star"]):
            (g, d, n, s, _, _), prefix, suffix = u
            self.assertEqual((len(prefix), len(suffix)), (n, s))
            for i, j in combinations(range(g * 4), 2):
                D = sum(
                    (x >> i ^ x >> j) & 1
                    for x in prefix + (suffix if i // 4 == j // 4 else [])
                )
                if g == 5:
                    self.assertEqual(D, d)
                self.assertGreaterEqual(D, d)
        self.assertEqual(U["exception"][0][:4], [3, 9, 17, 1])
        for d, n, s, x, y in read("checks")["loss"]["one"]:
            self.assertEqual(n, (3 * (d + 1) + 1) // 2 + (d % 2))
            if d % 2 == 0:
                self.assertEqual(s, 3 * d // 2 + 3)
        self.assertIn([10, 2, 17, 4, 2], read("checks")["loss"]["previous"])

    def test_scope_and_travel(self):
        g = read("checks")["incidence"]
        self.assertEqual(g["squares"], [6, 4])
        self.assertEqual(g["unpriced"], [461, 463, 467, 491, 499])
        for x in g["triple"]:
            if x[-2] >= 461:
                self.assertGreater(x[2], 0)
        self.assertIn(281, [x[0] for x in read("axes", 63)["older"][0]])
        self.assertTrue(
            all(
                x % int(p)
                for p, path in read("axes", 63)["small"]["programs"].items()
                for x in path[:-1]
            )
        )
        D = read("travel")
        self.assertEqual(D["classes"], 432)
        self.assertEqual(D["cuts"], [[7, 6], [8, 121]])
        self.assertEqual(read("travel", 63)["routes"], 138)
        from composition.sixtyfour.horizons_travel import cuts

        for mark in ("False", "blind"):
            for q, r in D["arms"][mark].values():
                if mark == "False":
                    self.assertEqual(sum(z[-1].get("trans", 0) for z in r), 0)
                else:
                    self.assertEqual(q[0], 7)
        U = read("eight")["plans"]
        self.assertEqual(len(U["2"]), 127)
        self.assertTrue(all(v[1] is None for v in U["2"]))
        for w, r in [U["3"][-1][:2], D["arms"]["blind"]["2"][0][1:]]:
            M = cuts(w)
            s = [M[t, j] for t, k in r for j in range(4) if k >> j & 1]
            for a, b in combinations(range(6), 2):
                self.assertGreaterEqual(sum((q >> a ^ q >> b) & 1 for q in s), 3)

    def test_flags(self):
        from composition.sixtyfour.horizons_flags import population

        groups, red = population()
        a, b, m, t = read("flags")["openings"][0]

        def eval_tree(v, u):
            used = 0
            while isinstance(u, list):
                j, k, p, q = u
                u = p if k >> v[j - 1] & 1 else q
                used += 1
            self.assertEqual(u == "last", v in red)
            self.assertLessEqual(used, 4)
            return used

        total = 0
        for v, w in groups.items():
            k = (m >> (4 * v[a - 1] + v[b - 1])) & 1
            total += w * eval_tree(v, t[1 - k][1])
        self.assertEqual(total, 522075)
        self.assertEqual(sum(w for v, w in groups.items() if v not in red), 25249)
        self.assertGreater(Fraction(25249 - 22105, 522075 - 375745), Fraction(72, 3701))

    def test_positions(self):
        ext = []
        for u in (0, 1, 2, 3, 9):
            r = 0 if not u else 2 if u == 9 else 1
            for v, w in product(range(1 << (2 * r)), (0, 1, 2, 3, 9)):
                if r + (0 if not w else 2 if w == 9 else 1) <= 3:
                    ext.append((u, v | (w << (2 * r))))

        def gram(x, y):
            return (x & y).bit_count() % 2

        def centre(c, l, r):
            u, v = 0, 0
            for j in (0, 3):
                i = c // (5**j) % 5
                q, t = ((0, 0), (1, 0), (0, 1), (1, 1), (1, 2))[i]
                k = int(j == r and l != r)
                u |= q << k
                v |= t << k
            return u, v

        def transport(row):
            u, v = row
            for a, b, c in product(range(1, 8), repeat=3):
                if a == b or c in (a, b, a ^ b):
                    continue
                axes = [a, b, c]
                other = [
                    next(
                        i
                        for i in range(1, 8)
                        if sum(gram(i, x) << j for j, x in enumerate(axes)) == 1 << k
                    )
                    for k in range(3)
                ]

                def change(U, M):
                    w = 0
                    for j, e in enumerate(M):
                        for k in range(3):
                            if e >> k & 1:
                                w ^= (U >> (2 * j) & 3) << (2 * k)
                    return w

                yield change(u, axes), change(v, other)

        def local(i):
            return ((i & 15) ^ ((i & 1) << 2), i >> 4)

        R = read("meta")
        self.assertEqual(sum(r[11] for r in R["pairs"]), 24)
        for t, Q in zip(R["pairs"], R["counts"], strict=True):
            _i, _j, s, a, b, c, _h, _size, _pre, n, p, ok, _rank, *proof = t
            self.assertTrue(0 <= ok <= p <= n <= 16)
            self.assertEqual([s, a, b, c], Q[-4:])
            if not ok:
                continue
            u, v, z, x, y, e, f, _final = proof
            self.assertIn((x, y), set(transport(ext[v])))
            l, r = Q[:2]
            if l != r or l not in (0, 3):
                self.assertEqual((e, f), centre(z, l, r))
            X = (local(a), ext[b], centre(c, l, r))
            Y = (local(u), (x, y), (e, f))
            for L, M, d in [(X, X, 1), (X, Y, 0), (Y, X, 0), (Y, Y, 1)]:
                self.assertEqual(
                    sum(gram(o, q) for (o, t), (p, q) in zip(L, M, strict=True)) % 2, d
                )
        self.assertEqual(
            [v for s, v in read("slots", 62)["direct"]["0"][-1]], [120, 114, 114]
        )
