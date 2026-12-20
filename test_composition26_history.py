"""Independent finite checks for the eight Campaign XXVI history panels."""

import unittest
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import factorial, gcd

from composition.campaign26 import ARCHIVE
from composition.twentysix import (
    chiral,
    jets,
    marks,
    packing,
    pascal,
    stock,
    witness,
)
from composition.twentysix.common import get


@cache
def record(name):
    return get(name, ARCHIVE)


class History26(unittest.TestCase):
    def test_jets_exact_dilation_and_signed_lifts(self):
        for j, p in ((3, 2), (11, 2), (23, 2), (41, 2), (9, 3), (81, 3)):
            for a, b in ((0, 1), (2, 6), (-3, -8), (7, 5), (12, -9), (23, -23)):
                for k, u, v in ((1, 1, 1), (1, -1, 4), (2, 6, -3), (7, -23, 18)):
                    q = p**k
                    changes = []
                    for scale in (1, p, p * p):
                        x = jets.old.old.inverse(scale * a, scale * b, j)
                        z = jets.old.old.inverse(scale * (a + q * u), scale * (b + q * v), j)
                        t = jets.old.old.profile(x, p)[-1]
                        self.assertEqual(t, jets.old.old.profile(z, p)[-1])
                        changes.append(
                            (
                                t,
                                [
                                    Fraction((y - h) * p**t, 6 ** (2 * j + i))
                                    for i, (h, y) in enumerate(zip(x, z))
                                ],
                            )
                        )
                    first, Y = changes[0]
                    digit = jets.predicted(a, b, j, p, k, u, v)
                    for i, y in enumerate(Y):
                        self.assertEqual(y.denominator % p != 0, True)
                        self.assertEqual(
                            y.numerator * pow(y.denominator, -1, q) % q, digit[i] * (q // p)
                        )
                        for r, (e, v1) in enumerate(changes[1:], 1):
                            self.assertEqual(e, 2 * j)
                            self.assertEqual(v1[i], y * Fraction(p ** (e + r * i), p**first))
        data = record("jets")["records"]
        self.assertEqual(
            sum(v for r in data if r["p"] == 3 for b, v in r["same"] if b == [True, True, False]),
            2808,
        )

    def test_witness_signed_amplitudes_and_nonunit_content(self):
        for a, b, j in (
            (-48, -32, 3),
            (2, 4, 9),
            (-18, 10, 9),
            (11, -5, 9),
            (19, -1, 27),
            (3, 3, 27),
        ):
            L, R = witness.old.prior.tangent(a, b, j)
            d = gcd(*L, *R)
            D = (
                2 ** jets.old.old.theorem(a, b, j, 2)[-1]
                * 3 ** jets.old.old.theorem(a, b, j, 3)[-1]
            )
            for k in (1, 2, 4):
                q = 6**k
                trials = []
                for u, v in product((-15, -5, -3, 0, 1, 3, 10), repeat=2):
                    observed = tuple(((x * u + y * v) // d) % q for x, y in zip(L, R))
                    target = tuple(
                        (s * D // (6 ** (2 * j + i))) % q
                        for i, s in enumerate(jets.old.old.inverse(a + q * u, b + q * v, j))
                        if i
                    )
                    trials.append((observed, target, (L[0] // d) * u % q, u == v))
                for h, same in product((1, 2, j), (True, False)):
                    M = {}
                    both = {}
                    bad = False
                    for observed, target, extra, equal in trials:
                        if same and not equal:
                            continue
                        key = observed[:h]
                        hval = target[:h]
                        self.assertEqual(both.setdefault((key, extra), hval), hval)
                        bad |= M.setdefault(key, hval) != hval
                    self.assertEqual(bad, witness.criterion(a, b, k, h))
        self.assertEqual(
            [sum(n for (k, x, y), n in w["hist"] if x[0]) for w in record("witness")["runs"]],
            [21] * 4,
        )

    def test_pascal_prefix_counts_and_bivariate_determinant(self):
        table = record("pascal")
        cells = table["cells"]
        self.assertEqual(Counter(g for g, k in cells), {i: 4 for i in range(6)})
        for (i, u), (j, v) in table["epochs"]:
            self.assertEqual(set((*pascal.PAIRS[i], *pascal.PAIRS[j])), set(range(4)))
        for cert in table["certificates"]:
            a = cert["small"]
            T = cert["newton"]
            self.assertEqual(sum(map(len, T)), 1225)
            self.assertNotEqual(T[0][0], 0)
            self.assertTrue(all(x * T[0][0] >= 0 for row in T for x in row))
            for m, h in ((1, 1), (67, 109)):
                mu = pascal.content(a, m, h)
                P = pascal.reduced(mu)
                V = pascal.chiral.determinant([P[i][v] for i, v in cells])
                self.assertEqual(V, pascal.polynomial(T, m, h))
                if m > 1:
                    continue
                score = Counter()
                for word in pascal.old.old.words(mu):
                    k = pascal.ORDERS.index(tuple(dict.fromkeys(word)))
                    for i, (p, q) in enumerate(pascal.PAIRS):
                        score[i, 4 * word[p] + word[q], k] += 1
                self.assertEqual(
                    len(
                        pascal.old.old.reduction(
                            [[score[i, v, k] for k in range(24)] for i, v in cells]
                        )
                    ),
                    24,
                )
        self.assertEqual(sum(t["rank"] == 24 and len(t["bits"]) == 38 for t in table["checks"]), 13)

    def test_pascal_unified_certificate(self):
        table = record("pascal")
        u = table["unified"]
        self.assertEqual(u["order"], [1, 2, 0, 3])
        self.assertEqual(u["counts"], [[0, 1166], [1, 269559]])
        self.assertEqual(sum(w[0] for w in u["profile"]), 270725)
        self.assertTrue(all(w[1] >= 0 for w in u["profile"]))
        self.assertTrue(all(x > 0 for x in u["minimum"]))
        q = pascal.quad(table["cells"], u["order"], cap=5, native=False)
        self.assertEqual(q["profile"], u["profile"][:6])
        self.assertEqual(q["minimum"], u["minimum"])
        for mu in ((2, 3, 1, 7), (2, 3, 2, 9), (1, 7, 1, 7)):
            self.assertEqual(pascal.audit(table["cells"], mu, [])["rank"], 24)

    def test_chiral_moved_marker_and_jones(self):
        D = chiral.old.D
        for m in (1, 2, 5, 10):
            t = chiral.actual(D, m, 2)
            v = sum(x * s for x, s in zip(t, pascal.old.old.SIGNS))
            self.assertEqual(v * m * factorial(m - 1) ** 4, -2 * (7 * m - 8) * factorial(4 * m - 4))
            if m <= 2:
                self.assertEqual(chiral.totals(D, m - 1, m), chiral.literal(D, m - 1, m))
        Y = record("chiral")
        self.assertEqual([t["readings"][1] for t in Y["braid"][5:]], [2, 0, 0, 0, 0])
        for r in Y["orders"]:
            self.assertEqual((len(r["tests"]), r["exact"], r["phase"]), (240, 4, 12))
            self.assertEqual([s[0] for s in r["panel"]], [15, 17])
            self.assertEqual(len({v + x for v in r["best"][4] for x in chiral.old.OBS}), 12)
            for k, z in r["outcome"].items():
                self.assertEqual(z[2][0] - z[0][0] - z[1][0], z[-1])
                self.assertEqual(bool(z[-1]), k.endswith("/1"))

    def test_packing_witnesses_and_root_optimum(self):
        p = record("packing")
        self.assertEqual([w["optimum"].get("wrong") for w in p["pilot"]], [None, [101, 5, 426]])
        self.assertTrue(
            all((577 ^ y).bit_count() <= 1 for y in p["pilot"][0]["blocked"]["wrong"][1])
        )
        self.assertEqual(len(p["rows"]), 485)
        first = p["rows"][0]
        prior = get("packing")
        values = prior["tables"][0]["cases"][0][1][0]["values"]
        keys = [v for i, v in enumerate(prior["keys"]) if i not in first["triple"]]
        tests = packing.physical(keys)

        @cache
        def fee(S, r):
            if packing.meet(x for i, x in enumerate(values) if S >> i & 1):
                return 0
            if r < 0:
                return 10000
            out = 10000
            for t in tests:
                for h in (t, ~t):
                    X = S & h
                    if X and X != S:
                        price = (
                            X.bit_count()
                            + 3 * len({a for i, (a, b) in enumerate(keys) if X >> i & 1})
                            + 1
                        )
                        out = min(out, price + max(fee(X, r - 1), fee(S ^ X, r)))
            return out

        for r, answer in zip((0, 1, 11), first["tasks"][0]["answers"]):
            self.assertEqual(fee((1 << 44) - 1, r), answer[0][0])
        # Every pair can be served and all three may produce transcript 2.
        obs = first["tasks"][0]["failed"][1]
        self.assertEqual(obs, [2, [15, 16, 17]])
        V = [values[i] for i in obs[1]]
        self.assertTrue(all(x & y for x, y in combinations(V, 2)))
        self.assertEqual(packing.meet(V), 0)
        self.assertTrue(all((packing.encode(tests, i) ^ obs[0]).bit_count() <= 1 for i in obs[1]))
        for joint, both, loss, price in (
            (True, False, 11, 4904),
            (True, True, 156, 11272),
            (False, False, 0, 3154),
            (False, True, 170, 10332),
        ):
            vals = [s["tasks"][2 * both]["answers"] for s in p["rows"] if s["joint"] == joint]
            self.assertEqual(sum(v[0] is None for v in vals), loss)
            self.assertEqual(sum(v[2][0][0] for v in vals), price)

    def test_marks_all_decoders_and_reuse_obstruction(self):
        data = record("marks")
        self.assertEqual(
            (len(data["failed"]), len(data["history"]), len(data["reports"]), data["events"]),
            (24, 1042, 221, 2201),
        )
        for game in data["reports"]:
            for r, plans in enumerate(game["results"]):
                for i, (scores, tree) in enumerate(plans):
                    z, leaves = marks.replay(
                        (game["states"], game["digit"], game["ends"], None), tree
                    )
                    self.assertEqual(list(z), scores)
                    self.assertLessEqual(z[1], r)
                    if i != 1:
                        self.assertEqual(z[3], 1)
                    self.assertEqual(sum(leaves), (1 << len(game["states"])) - 1)
        # Exhaust the two-count, one-use menu on one strict obstruction.
        g = data["reports"][47]
        self.assertEqual([v[0][0] for v in g["results"][2]], [3, 2, 3])
        bit = g["digit"]
        self.assertEqual((bit, len(g["states"])), (128, 42))

        @cache
        def cells(mask):
            out = Counter()
            for i, t in enumerate(g["states"]):
                out[(t & mask).bit_count()] |= 1 << i
            return tuple(out.values())

        @cache
        def valid(S):
            return any(not S & ~E for E in g["ends"])

        @cache
        def one(S, limit):
            return any(all(valid(X & S) for X in cells(y)) for y in range(limit))

        self.assertFalse(
            any(all(one(s, bit if x & bit else 2 * bit) for s in cells(x)) for x in range(2 * bit))
        )
        self.assertEqual(
            [sum(v for (h, a, b, c), v in data["hist"] if r == h and b < c) for r in range(3)],
            [0, 59, 77],
        )
        for h in data["history"]:
            a, b, j, x, y = h["jet"]
            self.assertEqual(x[0], y[0])
            self.assertEqual(x[1] % 2, h["bit"])
            self.assertNotEqual(x[1] % 2, y[1] % 2)

    def test_stock_unrepeated_relations_and_origins(self):
        panel = record("stock")
        self.assertEqual(panel["result"]["success"], [[[1, 2, 3, 0], 4]])
        self.assertEqual(panel["control"]["legal"], 80)
        for t in panel["result"]["samples"]["Q"]:
            words = t["steps"]

            def product(row):
                return stock.signed(tuple(tuple(v) for v in row["factors"]))

            def vector(rows):
                c = Counter()
                for row in rows:
                    for j, v in row["entries"]:
                        c[j] += v
                return {k: x for k, x in c.items() if x}

            rules = []
            spent = set()
            for i, (w, (sources, n)) in enumerate(zip(words, t["uses"], strict=True)):
                u, v = w["required_terms"], w["produced_terms"]
                self.assertEqual(vector(u), vector(v))
                rules.append(stock.rule((tuple(map(product, u)), tuple(map(product, v)))))
                for z, (s, h) in zip(u, sources, strict=True):
                    self.assertNotIn((s, h), spent)
                    spent.add((s, h))
                    self.assertLess(s, i)
                    if s >= 0:
                        self.assertEqual(words[s]["produced_terms"][h], z)
                self.assertEqual(n, t["heights"][i])
                self.assertLessEqual(n, 32)
            self.assertEqual(len(set(rules)), len(words) - 1)
            self.assertEqual(rules[6], rules[7])
            self.assertNotIn((9, 0), spent)
            self.assertNotIn((8, 1), spent)
            self.assertIn((8, 0), spent)
            P = product(words[6]["produced_terms"][0])
            Y, Q = map(product, words[7]["produced_terms"])
            A, G = map(product, words[8]["produced_terms"])
            Z = next(
                product(row)
                for row in words[10]["produced_terms"]
                if row["term_sha256"].startswith("476dcea0")
            )
            costs = lambda x, y: min(stock.old.distance(x, v) for v in stock.old.orient(y))
            self.assertEqual([costs(v, Z) for v in (P, Y, Q, A)], [4, 3, 3, 2])
            self.assertEqual([costs(A, v) for v in (P, Y, Q)], [2, 1, 3])
            self.assertTrue(all(not list(stock.prior.join(v, Z)) for v in (P, Y, Q)))

    def test_eml_full_block_and_stream_schedules(self):
        data = record("eml")
        self.assertEqual(len(data["edits"]), 260)
        self.assertEqual([x["batches"] for x in data["policies"]], [60, 60, 20])
        for row in data["edits"]:
            self.assertEqual(
                row["phases"][0]["gates"] - row["phases"][-1]["gates"], 3 * len(row["edit"])
            )
            self.assertEqual([row["phases"][i]["peak"] for i in (1, 3)], [38, 37])
            for cap, alias, cuts in row["plans"]:
                limit = (cap - 36 + alias) // 2
                if limit:
                    self.assertEqual(len(cuts), (len(row["edit"]) + limit - 1) // limit)
                    self.assertLessEqual(max(y - x for x, y in zip([0] + cuts, cuts)), limit)
                else:
                    self.assertIsNone(cuts)
        for key, z in data["samples"].items():
            alias = int(key == "True")
            graph = z["g"]
            fresh = set(range(25, 33))
            last = {v: -1 for v in range(len(graph))}
            first = {}
            for t, (op, *args) in enumerate(graph):
                if op == "load":
                    continue
                for a in args:
                    self.assertLess(a, t)
                    last[a] = t
                    first.setdefault(a, t)
            for i in [*fresh, *z["roots"]]:
                last[i] = len(graph)
            for one, b, x, g in z["cuts"]:
                self.assertEqual(graph[x], ["E", b, one])
                self.assertEqual(graph[g][-1], x)
                self.assertEqual(graph[g][1] == b, bool(alias))
            spans = [
                (first[i], max(z["indices"][33 + 17 * (i - 25) : 49 + 17 * (i - 25)]))
                for i in sorted(fresh)
            ]

            def peak(k):
                owners = [(spans[i - i % k][0], b) for i, (a, b) in enumerate(spans)]
                live = set(range(25))
                value = 0
                for t in range(len(graph)):
                    if t >= 33:
                        live.add(t)
                    live.update(25 + i for i, (x, y) in enumerate(owners) if x == t)
                    if t >= 33:
                        self.assertTrue(set(graph[t][1:]) <= live)
                    value = max(value, len(live) + 8 + sum(x <= t <= y for x, y in owners))
                    live = {v for v in live if last[v] > t}
                self.assertEqual(live, set(z["roots"]) | fresh)
                return value

            self.assertEqual(
                [peak(k) for k in (1, 2, 4, 8)], [38 - alias, 40 - alias, 44 - alias, 52 - alias]
            )
