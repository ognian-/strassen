"""LXI–LXVI literal observation and damage regressions."""

import unittest
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb

from composition.fiftynine.addressjets import old
from composition.sixtyfive import horizons_exact as P


class Physical(unittest.TestCase):
    def test_seed(self):
        demand = old(65, "horizons_agenda")["demand"]
        for (cases, _), rules in zip(old(66, "horizons_agenda"), demand, strict=True):
            self.assertEqual(rules[3], [[1, j] for j in (2, 4, 5, 6, 7, 8)])
            for g, _, plan in cases:
                self.assertEqual(g == 3, plan is None)
                if plan:
                    d, u, z, r, s = plan
                    self.assertLessEqual(u, 3)
                    self.assertEqual([d, r[0][1], s[0][1]], [0, z, z])
                    self.assertIn([1, r[0][2]], rules[g])
                    self.assertIn([9, s[0][2]], rules[g])

    def test_prices(self):
        data = old(66, "horizons_clock")
        costs = {}
        for I, total, count, _, plans in data:
            ordinary = {}
            cells = set()
            for i, b, y, z, mass, _, U in plans:
                self.assertLessEqual(mass, len(U))
                for u in U:
                    self.assertNotIn((i, b, u), cells)
                    cells.add((i, b, u))
                    self.assertEqual(ordinary.setdefault((b, u), y), y)
            self.assertEqual(len(cells), 256 * len(I))
            self.assertEqual(total, sum(p[4] for p in plans))
            self.assertEqual(count, sum(bool(p[4]) for p in plans))
            costs[sum(1 << j for j in I)] = total
        self.assertEqual(
            [costs[i] + costs[i ^ 15] for i in [1, 9, 3, 11]], [556, 559, 567, 570]
        )
        self.assertEqual(sum(costs[1 << i] for i in range(4)), 556)

    def test_all_ledgers(self):
        stock = {tuple(e["old"][:2]): e for e in old(65, "horizons_meta")["studies"]}
        checks = set()
        for row in old(66, "horizons_meta"):
            ledger = tuple(row["ledger"])
            checks.add(ledger)
            source = stock[ledger]
            self.assertEqual(len(row["first"]), 2)
            self.assertTrue(all(bad is None for _, bad in row["first"]))
            m = {s: k for s, k, _ in source["stock"]}
            packed = {s: t for s, _, t in source["stock"]}
            f = Counter()
            v = source["goal"]
            for s, k, i, j, z, n, V in row["slots"]:
                self.assertEqual(tuple(P.unpack(packed[s], k)), (i, j, z))
                f[s] += 1
                v ^= P.trace(s, i, j, z)
                if n:
                    self.assertTrue(all(P.orth(V[0], x) for x in row["fixed"]))
            self.assertEqual(f, Counter(m))
            self.assertEqual(v, 0)
        self.assertEqual(len(checks), 27)
        contact = old(66, "horizons_contacts")
        cuts = {(b, g): z for b, g, _, z in contact["rows"] if z}
        self.assertEqual(Counter(map(len, cuts.values())), {2: 6, 3: 3})
        self.assertEqual(cuts[8, 57], [4, 6, 2])

    def test_flag_bounds(self):
        early = old(66, "horizons_fee")
        deep = old(66, "horizons_deepfee")
        self.assertEqual(sum(r[2] for r in deep), 852)
        for q, p in zip(early, deep, strict=True):
            self.assertEqual(q[:3], p[:3])
            self.assertEqual(p[3:], [([6, 1, 0] if p[2] else [0]), []])

    def test_plane_and_cap(self):
        bank = old(66, "horizons_bank")
        for s, T in bank["omissions"][1]:
            self.assertEqual(len(set(s)), 16)
            self.assertFalse(any((a ^ b) in s for a, b in combinations(s, 2)))
            self.assertEqual(T, [2] * 12)
        cap, n = bank["caps"]
        sums = {
            tuple((u + v) % 3 for u, v in zip(a, b, strict=True))
            for a, b in combinations_with_replacement(cap, 2)
        }
        self.assertEqual((len(sums), n), (378, 378))

    def test_small_stock(self):
        sites, counts = old(66, "horizons_six")
        first = old(65, "horizons_stocks")[0]
        mask = sum(1 << j for j in old(66, "horizons_bank")["purchases"][0][-1])
        self.assertEqual(len(set(sites)), 6)
        for v in first["double"]:
            self.assertGreaterEqual((mask & v).bit_count(), 2)
        for v, _ in first["single"]:
            self.assertTrue(mask & v)
        for p, r, n, L, m, collision in counts:
            self.assertEqual(n - r, 132)
            self.assertEqual(L, 1 + n + comb(n, 2) * (p - 1))
            self.assertEqual(m, comb(n, 3) * (p - 1) ** 2)
            self.assertIsNone(collision)

    def test_grouped(self):
        panel = old(66, "horizons_axis")
        self.assertEqual(sum(m.bit_count() for _, m in panel["groups"]), 8)
        self.assertEqual(panel["all"], [720] * comb(8, 2))
        self.assertEqual(min(panel["split"]), 702)
        self.assertEqual(list(map(len, panel["choices"])), [1, 1, 1, 2, 1])

    def test_deletion(self):
        panel = old(66, "horizons_delay")
        for i, (_, V, T, A) in enumerate(panel["blocks"]):
            d = 54 + 4 * i
            self.assertEqual(A, [5, d, len(V), len(T), d, d])
            for a, b in combinations(range(20), 2):
                use = V if a // 4 != b // 4 else V + T
                self.assertGreaterEqual(sum(((x >> a) ^ (x >> b)) & 1 for x in use), d)
        self.assertEqual(panel["remaining"][-1], [107, 204])
        for m, e, n, s, u, v in panel["loss"]:
            self.assertGreaterEqual(min(u, v), 2 * m + e - 1)
            if not e:
                self.assertEqual((n, s), (3 * m + 1, 2 * m + 4))
