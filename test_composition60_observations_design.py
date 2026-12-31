"""Actual prefix purchases, full request coverage and support functions."""

import unittest
from itertools import combinations, product
from math import exp2, log2

from composition.fiftyseven.choicesbase import past
from composition.sixty import observations_design_pappus as p
from composition.sixty import observations_design_regular as r
from composition.sixty import observations_design_reverse as rev
from composition.sixty import observations_design_triangle as t
from test_composition58_first import faces, plans


class Design(unittest.TestCase):
    def test_triangles(self):
        panel = past(60, "observations_design_triangle")
        bank = panel["controller"]
        self.assertEqual(t.fixed(), bank)
        u = frozenset("abcdef")
        L = list(map(frozenset, ("abc", "ade", "bdf")))
        requests = [plans(u, L, c) for i in range(7) for c in faces(u, i)]
        masks = [[0] * 64 for _ in range(3)]
        core = set()
        for j, (early, late) in enumerate(bank["paths"]):
            if "".join(early) != "adbdaf":
                core.add(tuple(sum(1 << (ord(a) - 97) for a in b) for b in early))
            for i, b in enumerate(late):
                self.assertLess(set(early[i]), set(b))
                for k, options in enumerate(requests):
                    if any(m.isdisjoint(b) for m in options):
                        masks[i][k] |= 1 << j
        self.assertEqual(core, set(list(t.configs())[1]))
        self.assertTrue(all(a & b & c for a, b, c in product(*masks)))
        self.assertEqual([t.due(i, m) for i, m in enumerate(t.FULL)], [8, 8, 6, 5])
        self.assertEqual(panel["optional"], [[47, 51, 26], [47, 52, 8]])
        self.assertEqual(sum(r for a, b, r in panel["grants"]), 4510)
        self.assertEqual(t.slice_types(), panel["columns"])
        self.assertTrue(
            all(
                y + x <= 1 or [x, y, z] in ([1, 1, 1], [0, 3, 0])
                for (x, y, z), k in panel["columns"]
            )
        )

    def test_regular(self):
        D = past(60, "observations_design_regular")
        self.assertEqual([q[2][0] for q in D["triples"]], [12, 16, 16, 15])
        self.assertEqual(D["five"], 237)
        self.assertEqual(len(D["unused"]), 2)
        for ctrl, num in (
            (D["paths"], 25),
            (
                next(
                    c for c in past(59, "interior")["controllers"] if c["parents"] == 23
                ),
                23,
            ),
        ):
            data = ctrl["paths"]
            self.assertEqual(len(data), 29)
            self.assertEqual(len({tuple(w) for w, q in data}), num)
            masks = 0
            for w, q in data:
                self.assertTrue(all(set(x) < set(y) for x, y in zip(w, q, strict=True)))
                masks |= r.box(tuple(map(r.decode, q)))
            self.assertEqual(masks.bit_count(), 729)
        labels = {13, 19, 22, 41}
        self.assertEqual(t.ANS[13] | t.ANS[19] | t.ANS[22] | t.ANS[41], 511)
        self.assertEqual(len(labels - set(sum(rev.partitions(), ()))), 1)
        self.assertEqual(min((13 & 41).bit_count(), (19 & 22).bit_count()), 2)
        # Enlargement and common request under every physical prefix.
        for pair in t.LETTERS:
            triples = [w for w in rev.M if pair & w == pair]
            self.assertTrue(
                all(t.ANS[a] & t.ANS[b] for a, b in combinations(triples, 2))
            )
            for w in t.WORDS:
                if pair & w == pair:
                    self.assertTrue(
                        any(t.ANS[u] & t.ANS[w] == t.ANS[w] for u in triples)
                    )

    def test_reverse(self):
        D = past(60, "observations_design_reverse")
        self.assertEqual(D["patterns"], rev.special())
        self.assertEqual(D["admissible"], 0)
        self.assertEqual(D["tilings"], 28)
        self.assertEqual(D["parts"], 8930)
        self.assertEqual(len(D["orbits"]), 140)
        self.assertEqual(D["checked"], 369365)
        costs = [0] * 10
        for mask, k, a, b, v, w, z, total, visited in D["orbits"]:
            self.assertEqual(int(mask).bit_count(), 9 * k)
            self.assertEqual(total, a * b * v * w + z * b * b)
            costs[k] += total
        self.assertEqual(costs, [0, 0, 0, 172252, 197093, 0, 20, 0, 0, 0])

    def test_pappus(self):
        record = past(60, "observations_design_pappus")
        self.assertEqual(record["symmetry"], 108)
        self.assertEqual(sum(n for labels, n in record["installation"]), 84 * 20)
        self.assertEqual(p.certificate(), record["prices"])
        self.assertGreater(
            p.PRICE["s"] * p.PRICE["F"] ** 6, p.PRICE["b"] * p.PRICE["f"] ** 6
        )
        for P in p.PARENTS:
            self.assertLessEqual(sum(p.PRICE[k] for k in p.price(P).values()), 10**6)
        weights = record["witness"]
        self.assertEqual(sum(weights["counts"]), 251 * 18)
        for setting in list(product(*weights["six"])) + weights["seven"]:
            self.assertEqual(
                sorted(t for P, O, T, v in setting for t in T), sorted(p.ASKS)
            )
            for P, O, T, v in setting:
                self.assertLess(set(O), set(P))
                self.assertTrue(all(len(set(t) & set(O)) >= 2 for t in T))
                self.assertEqual(sorted(v), sorted(p.price(P)[t] for t in T))

    def test_parent_support(self):
        # Direct literal coverages before merging stars.
        bank = past(59, "calendar")["menus"]["3"]
        labels = "abcdefuv"
        self.assertEqual(
            "".join(dict(bank["forward"])[j] for j in (3, 6, 10, 11, 15, 28, 9, 22)),
            labels,
        )
        P = {}
        for i, k in enumerate("XYZW"):
            selected = {w: y for w, y in bank["words"].items() if w[0] == k}
            P[k] = "".join(w[1].replace("*", "uv") for w in selected)
            for w, (path, mask) in selected.items():
                self.assertEqual(path[:2], [[4, 5], [4, 12], [11, 12], [11, 6]][i])
                for j, y in bank["forward"]:
                    if y in w[1].replace("*", "uv"):
                        self.assertTrue(mask >> (j + 1) & 1)
        self.assertEqual(P, {"X": "abcu", "Y": "bcdeu", "Z": "cdefv", "W": "uv"})
        base = 1.0
        for k in range(1, 151):
            q = k / 500
            h = 1 / (1 + q)
            A = (1 + 2**h) ** (1 / h)
            D = 2 ** (1 / h)
            G = A + D + 1
            r = min(D / (D + G), 2 ** (-1 / (1 - h)))
            v = G**h * (1 - r) ** (1 - h) + 2 * r ** (1 - h)
            base = max(base, exp2((log2(v) / h - log2(7)) / q))
        self.assertGreater(base, 2.4506)
        self.assertLess(base, 2.4507)
        for q in (1 / 20, 1 / 8, 1, 3):
            h = 1 / (1 + q)
            w = 1 - h
            A = (1 + 2**h) ** (1 / h)
            D = 2 ** (1 / h)
            G = A + D + 1
            x = 1 / (1 + 2**h)
            s = 1 / (1 + G**h)
            pi = [(1 - s) * f for f in (x, 0.5 - x, 0.5)] + [s]
            N = [
                sum(z for (k, v), z in zip(P.items(), pi, strict=True) if i in v)
                for i in labels[:6]
            ] + [s]
            self.assertAlmostEqual(sum(c ** (-q) for c in N), (1 + G**h) ** (1 / h))
            r = min(D / (D + G), 2 ** (-1 / w))
            weights = [((1 - r) * b / G) ** w for b in (A, D, 1, A / 2, A / 2, D)] + [
                r**w
            ] * 2
            y = dict(zip(labels, weights, strict=True))
            for v in list(P.values())[:3]:
                self.assertAlmostEqual(sum(y[i] ** (1 / w) for i in v), 1)
            self.assertLessEqual(y["u"] + y["v"], 1 + 1e-14)
            self.assertAlmostEqual(sum(weights), G**h * (1 - r) ** w + 2 * r**w)
            self.assertLessEqual(sum(weights), (1 + G**h) + 1e-14)
