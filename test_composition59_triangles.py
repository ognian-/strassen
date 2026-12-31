"""Independent request-level and local incidence checks for the LIX triangles."""

import json
import unittest
from itertools import combinations, product

from composition.campaign59 import ARCHIVE
from test_composition58_first import faces, plans


class Triangle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        u = frozenset("abcdef")
        L = list(map(frozenset, ("abc", "ade", "bdf")))
        cls.replies = {}
        req = [plans(u, L, c) for i in range(7) for c in faces(u, i)]
        for t in faces(u, 3):
            cls.replies["".join(sorted(t))] = [
                i for i, x in enumerate(req) if any(f.isdisjoint(t) for f in x)
            ]
        cls.planes = json.loads((ARCHIVE / "planes.json").read_text())

    def test_paths(self):
        for key in ("triangles", "triangle_reverse"):
            for record in json.loads((ARCHIVE / (key + ".json")).read_text()):
                self.replay(record)
        for record in self.planes["planes"] + self.planes["odd"]:
            if record["copies"] <= 3:
                self.replay(record)

    def replay(self, r):
        assert len(r["paths"]) == r["leaves"]
        self.assertEqual(len({tuple(p) for p, q in r["paths"]}), r["parents"])
        # Fix every first request and recursively intersect the eligible history masks.
        masks = [[0] * 64 for a in r["paths"][0][0]]
        for j, (p, q) in enumerate(r["paths"]):
            for i, (a, b) in enumerate(zip(p, q, strict=True)):
                self.assertTrue(len(set(a)) == 2 and set(a) < set(b))
                for u in self.replies[b]:
                    masks[i][u] |= 1 << j

        def visit(i, m):
            if not m:
                raise AssertionError
            if i == len(masks):
                return 1
            return sum(visit(i + 1, m & v) for v in masks[i])

        self.assertEqual(visit(0, (1 << r["leaves"]) - 1), 64 ** len(masks))

    def test_local(self):
        r, c = map(set, self.planes["partitions"])
        for t in r | c:
            self.assertEqual(
                sum(len(set(t) & set(s)) >= 2 for s in (c if t in r else r)), 2
            )
        self.assertEqual(sum(row[-1] for row in self.planes["exceptional"]), 68)
        # A disjoint pair of edges, one between regular letters, one including a defect.
        self.assertEqual(len(set("acd") & set("adf")), 2)
        self.assertEqual(len(set("abe") & set("bce")), 2)
        self.assertNotIn("bce", c | r)

    def test_active(self):
        for group in [self.planes["planes"], self.planes["odd"]]:
            for row in group:
                n = row["copies"]
                self.assertEqual(row["leaves"], 3**n + 1)
                self.assertEqual(row["parents"], row["leaves"] - row["assigned_pairs"])
        self.assertAlmostEqual(self.planes["excess_base"], 2.9567915434)

    def test_pure_private(self):
        # Minimum boxes on the A-exclusive ternary letters by direct transversal failure
        # and a five-word witness search fixing the first omitted vertex.
        raw = list(product(range(3), repeat=3))
        masks = [
            sum(
                1 << j
                for j, y in enumerate(raw)
                if all(u != v for u, v in zip(x, y, strict=True))
            )
            for x in raw
        ]

        def cover(c):
            z = 0
            for i in c:
                z |= masks[i]
            return z == (1 << 27) - 1

        self.assertFalse(any(cover((0,) + s) for s in combinations(range(1, 27), 3)))
        self.assertTrue(any(cover((0,) + s) for s in combinations(range(1, 27), 4)))

    def test_strips(self):
        v = json.loads((ARCHIVE / "interior.json").read_text())
        for bank in v["controllers"]:
            self.replay(bank)
        self.assertEqual(v["crossed"], [[3, 23, 29], [5, 235, 245], [7, 2171, 2189]])
        for i, floor, low, high, t in v["bounds"]:
            self.assertLessEqual(low, high)
            self.assertLessEqual(t, i)
            bound = max(27, 54 - 5 * i // 3, 69 - 10 * i // 3)
            self.assertEqual(bound, floor)
            c = next(b for b in v["controllers"] if b["parents"] == t)
            self.assertEqual(c["leaves"], high)
        self.assertEqual(
            [x[0] for x in v["bounds"] if x[2] == x[3]], [8, 23, 24, 25, 26, 27]
        )

    def test_weighted(self):
        from functools import cache

        from composition.fiftynine.nine import TARIFF

        v = json.loads((ARCHIVE / "nine.json").read_text())
        self.assertEqual(sum(r[1] for r in v["promoted"]), 6288)
        d = v["difficult"]
        self.assertEqual(sum(c for t, c in d["bounds"]), 3**9)
        self.assertEqual(sum(c for _, __, c in d["refused"]), 569)
        self.assertEqual(len(v["other"]), 189)
        self.assertEqual(sum(m for _, m in v["optional"]), 1833)
        self.assertEqual(v["lower"], 49)
        w = d["parents"]
        lines = list(
            map(set, ["cd", "be", "af", "ce", "cf", "ef", "abc", "ade", "bdf"])
        )

        def sites(x):
            return {k for j, k in enumerate("abcdef") if x >> j & 1}

        def masks(p):
            sets = [[k for k, L in enumerate(lines) if len(L - u) >= 2] for u in p]
            return {i * 81 + j * 9 + k for i, j, k in product(*sets)}

        old = [masks(list(map(sites, p))) for p in w]
        rate = {i: k for k, indices in TARIFF.items() for i in indices}
        self.assertEqual(sum(rate.values()), 549)
        self.assertTrue(all(sum(i in o for o in old) > 1 for i in rate))

        def offer(i, p):
            private = old[i].difference(*[r for j, r in enumerate(old) if j != i])
            bits = {j: 1 << k for k, j in enumerate(sorted(private))}
            options = []
            for x in product(
                *[[t | {u} for u in set("abcdef") - t] for t in map(sites, p)]
            ):
                covered = masks(x)
                left = 88 - sum(rate.get(j, 0) for j in covered)
                self.assertGreaterEqual(left, 0)
                options.append((sum(bits.get(j, 0) for j in covered), left))

            @cache
            def price(m):
                if not m:
                    return 0
                t = 1 << (m.bit_length() - 1)
                return min(w + price(m & ~u) for u, w in options if t & u)

            return price((1 << len(bits)) - 1)

        self.assertEqual([offer(i, p) for i, p in enumerate(w)], d["scaled"])
        self.assertEqual((sum(d["scaled"]) + 549 + 87) // 88, 46)
