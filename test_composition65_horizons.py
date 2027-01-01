"""LXV. Paid schedules and literal certificates independent of search order."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.sixtyfive import horizons_exact as exact
from composition.sixtyfive.horizons_hidden import hidden
from composition.sixtyfour.horizons_flags import population


def read(key):
    return json.loads(
        (
            Path(__file__).parent / f"artifacts/campaign65/horizons_{key}.json"
        ).read_text()
    )


class TestHorizons(TestCase):
    def test_graph(self):
        D = read("veto")
        for graph in D["graphs"]:
            for a, b in graph.values():
                self.assertNotEqual(a[1], b[1])
            for start in ["S", "D", "C", "hard", "price", "H", "G", "mix"]:
                opened = set()
                waiting = [(start + "0", start + "1")]
                while waiting:
                    pair = waiting.pop()
                    if pair in opened:
                        continue
                    opened.add(pair)
                    self.assertLessEqual(len(pair), 2)
                    for bit in (0, 1):
                        waiting.append(
                            tuple(
                                y
                                for x in pair
                                for b, y, _ in graph.get(x, [])
                                if b == bit
                            )
                        )
        for g, x, _, row, _ in D["states"]:
            self.assertEqual(row["C"], 1 if g == int(x > 0) else 2)
            self.assertEqual(row["S"], 1)
            self.assertEqual(row["mix"], 0)

    def test_quota(self):
        D = read("quota")
        for hist, moves in D["detours"]:
            self.assertEqual(len(hist), len(moves) + 1)
            for i, (a, b) in enumerate(moves):
                h = [x.copy() for x in hist[i]]
                h[a][1], h[b][1] = h[b][1], h[a][1]
                self.assertEqual(hist[i + 1], h)
                self.assertLessEqual(sum(x == y for x, y in h), 1)
        self.assertEqual(len(D["cycles"]), 4038)
        for n, S, duo, g in D["cycles"]:
            self.assertEqual(g, n - len(S))
            self.assertLessEqual(duo, g)

    def test_agenda(self):
        D = read("agenda")
        self.assertEqual(D["three"], [[1, 2], [1, 4], [1, 10]])
        self.assertEqual(len(D["after"]), 6)
        for lost, plans in D["after"]:
            for d, plan in zip(D["demand"], plans, strict=True):
                m = plan["menu"]
                self.assertNotIn(lost, m)
                self.assertTrue(all(any(x in m for x in row) for row in d))
                for (j, key, i, t), (a, b, c) in plan["first"]:
                    self.assertIn(key, m)
                    self.assertLessEqual(t, 3)
                    x, y, z = [plan["common"][q] for q in (a, b, c)]
                    self.assertTrue(x & ~y and y & ~x and z & ~(x | y))
                self.assertEqual(len(plan["neutral"]), 7)
                for j, key, i, t in plan["neutral"]:
                    self.assertIn(key, m)
                    self.assertLessEqual(t, 3)

    def test_clock(self):
        D = read("clock")
        self.assertEqual(
            [[r[2] and r[2]["price"] for r in i] for i in D],
            [[4, 3, 3, 3, None, None], *[6 * [None]] * 2],
        )
        for _, _, c, _ in D[0][:4]:
            self.assertEqual(c["price"], sum(p[4] for p in c["plans"]))
            for p in c["plans"]:
                t, w = p[-1]
                for _, u, k in w:
                    self.assertGreater(u, min(t, 63))
                    self.assertTrue(all(s > min(u, 63) for _, s in k))
        self.assertEqual(
            read("shared")["partitions"][:2], [[2, 13, [1, 14]], [2, 13, [9, 6]]]
        )

    def test_ledger(self):
        D = read("meta")
        X = read("exact")
        win = {tuple(e["ledger"]): e for e in X}
        self.assertEqual(len(win), 14)
        self.assertEqual(
            Counter((s["tests"][4], "pair" in s) for s in D["studies"]),
            {(0, False): 6, (1, False): 9, (1, True): 27},
        )
        for d, c in zip(D["studies"], D["counts"], strict=True):
            tag = tuple(d["old"][:2])
            if tag not in win:
                continue
            R = win[tag]
            self.assertTrue(R["mutual"])
            charge = d["goal"]
            bill = Counter([d["old"][2], d["old"][6]])
            for lab, _, i, j, q, n, group in R["slots"]:
                bill[lab] += 1
                charge ^= exact.trace(lab, i, j, q)
                if (lab & 9).bit_count() % 2:
                    self.assertTrue(n)
                    for u, v in R["fixed"]:
                        a, b = group[0]
                        self.assertEqual(
                            (a & v).bit_count() % 2 + (u & b).bit_count() % 2, 0
                        )
            self.assertEqual(charge, 0)
            self.assertEqual([bill[z] for z in range(1, 16)], c[2:17])

    def test_policies(self):
        D = read("flags")
        table, rejected = population()
        for start, a, b, tree in D["upper"]:
            x = Fraction(start)
            self.assertGreaterEqual(a - b * x, max(i - j * x for i, j in D["old"]))
            if tree is None:
                continue
            c, t, k, L, R = tree
            saved = used = 0
            for w, m in table.items():
                s = L if k >> (4 * w[c - 1] + w[t - 1]) & 1 else R
                depth = 0
                while isinstance(s, list):
                    i, q, l, r = s
                    s = l if q >> w[i - 1] & 1 else r
                    used += m
                    depth += 1
                self.assertLessEqual(depth, 4)
                if s == "stop":
                    self.assertNotIn(w, rejected)
                    saved += m
            self.assertEqual((saved, used), (a, b))
        self.assertEqual(D["upper"][-1][:3], ["304/4523", 10289, 0])

    def test_mixed(self):
        D = read("polar")
        self.assertEqual(sum(m == 8 for _, m, _ in D["images"]), 168)
        for a, b, c in D["planes"]:
            self.assertTrue(b)
            self.assertEqual(bool(c), a.bit_count() % 2 == 0)
        for _, rest, deleted, lift in D["replacements"]:
            self.assertTrue(all(rest))
            self.assertEqual(len(rest), 56)
            self.assertEqual(deleted, [2] * 4)
            self.assertEqual(lift, 1)
        for b in read("stocks"):
            self.assertEqual(b["five"], [comb(len(b["spares"]) - 2, 3), None])
            for u, w in b["single"]:
                self.assertEqual(len(set(w)), 5)
                self.assertLessEqual(u.bit_length(), len(b["spares"]))

    def test_pivots(self):
        for t, _, _, U, _, result in read("caps"):
            k = result["size"]
            self.assertEqual(k, 14 if t == 4 else 82)
            self.assertEqual(len(result["repairs"]), 2 * comb(k + t + 1, 2))
            pool = {tuple(x) for x in U}
            for a, b in combinations(U, 2):
                self.assertNotIn(
                    tuple(-(i + j) % 3 for i, j in zip(a, b, strict=True)), pool
                )
            X = [y + [(1 - sum(y)) % 3] for y in result["basis"]]
            for E, s, M, B, c in result["repairs"]:
                self.assertTrue({i for i in E if i < k} <= set(M))
                self.assertFalse(any(i + k in E for i in B))
                self.assertIn(c, [0, 1, 2])
                rows = {
                    tuple(
                        sum(X[i][w] * v for v, w in zip(A, B, strict=True)) % 3
                        for i in M
                    )
                    for A in product(range(3), repeat=len(B))
                }
                for i in M:
                    if i % 2 == s:
                        self.assertIn(tuple(int(i == j) for j in M), rows)
        for _, _, t in read("heat"):
            for old, drift, adverse, f in t:
                self.assertTrue(adverse < drift < 0)
                self.assertAlmostEqual((old[2] + drift * f) / old[2], 0)

    def test_travel(self):
        pop = list(permutations(range(6)))
        for key in ("six", "route"):
            arms = read(key)
            if key == "route":
                arms = [
                    ([q[0] for q in seq], path)
                    for _, t in arms["plates"]
                    for seq, _, _, path in t[0][2]
                ]
            self.assertEqual(
                [len(x[1]) for _, x in arms],
                [12, 12, 11, 9] if key == "six" else [17, 26, 26],
            )
            for Q, (start, path) in arms:
                W = list(pop[start])
                seen = set()
                for j in [-1, *path]:
                    if j >= 0:
                        W[j], W[j + 1] = W[j + 1], W[j]
                    for r in range(1, 5):
                        u = sum(1 << i for i in W[:r])
                        seen.add(u)
                        if key == "six":
                            seen.add(63 - u)
                self.assertTrue(set(Q) <= seen)
                for i, j in combinations(range(6), 2):
                    self.assertGreaterEqual(sum((x >> i ^ x >> j) & 1 for x in Q), 3)
        self.assertEqual(
            read("forced")["deletions"],
            [[3, 0, 48], [4, 0, 1368], [5, 0, 6228], [5, 1, 144]],
        )

    def test_words(self):
        D = read("hidden")
        self.assertEqual(D["closed"], [32, 104, 88, 230, 26])
        self.assertIn(["00", "01", "01", "00", 1, 0], D["marker"])
        for x, y in product(("0010", "0001", "1010", "0100", "1110"), repeat=2):
            self.assertEqual(
                hidden(x, y),
                min(
                    sum(
                        a != b
                        for a, b in zip(
                            x[:i] + x[i + 1 :], y[:j] + y[j + 1 :], strict=True
                        )
                    )
                    for i, j in product(range(4), repeat=2)
                ),
            )
        W = read("five")
        self.assertEqual(W["residual"][-1], [168, 281])
        for (g, d, n, s, *_), _, _, prefix, suffix in W["middle"]:
            self.assertEqual((len(prefix), len(suffix)), (n, s))
            for i, j in combinations(range(4 * g), 2):
                self.assertGreaterEqual(
                    sum(
                        (x >> i ^ x >> j) & 1
                        for x in prefix + (suffix if i // 4 == j // 4 else [])
                    ),
                    d,
                )
        for _, _, _, V, A in read("lags")["gaps"]:
            self.assertTrue(any(V) and any(A))
