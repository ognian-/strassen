"""LX controls and independent code, host and escrow checks."""

import math
import unittest
from collections import Counter
from itertools import combinations

from composition.fiftyseven.rightsets import read


class Service(unittest.TestCase):
    def test_receipts(self):
        D = read("rightsets_cuts", 61)
        counts = Counter()
        rows = D["independent"]["runs"]
        self.assertEqual(len(rows), 990)
        for i, j, h, A, V, k, _, collisions, loads, charges in rows:
            self.assertEqual(k, sum(x != y for x, y in zip(A, V, strict=True)))
            for (s, t, r), z in zip(collisions, (18, 17), strict=True):
                self.assertIn(s, (i, j, h, z))
                self.assertLess(s, t)
                for x in s, t:
                    self.assertLessEqual((A[x - 6] ^ r).bit_count(), 1)
            U = {i, j, h, 18}
            for r in range(32):
                H = [d for d, w in enumerate(V, 6) if (r ^ w).bit_count() <= 1]
                self.assertEqual(len(H), loads[r])
                self.assertFalse(U.intersection(H[:-1]))
            s, t, u, _ = sorted(U)
            cap = 3 if s >= 9 and t >= 13 and u == 16 else max(4, (19 - t) // 2, 18 - u)
            self.assertEqual(max(loads), cap)
            self.assertEqual(charges[-1][0], cap - 1)
            self.assertEqual(sum(m for _, m in charges), 234)
            counts[cap - 1, k] += 1
        self.assertEqual(
            D["independent"]["counts"], [[*k, v] for k, v in sorted(counts.items())]
        )
        self.assertEqual([counts[2, w] for w in range(1, 7)], [0, 44, 2, 34, 6, 4])

        for h, U, q, _ in D["shared"]["placements"]:
            self.assertEqual(q, 4 if h < 8 else 3)
            for s in h, 17:
                for t in range(s + 1, 19):
                    self.assertGreater((U[s - 6] ^ U[t - 6]).bit_count(), 2)
            cap = max(
                sum(2 if x == z else int((x ^ z).bit_count() == 1) for x in U)
                for z in range(32)
            )
            self.assertEqual(cap, q + 1)

    def test_hosts(self):
        X = read("rightsets_hosts", 61)
        self.assertEqual(X["roots"], read("rightsets_service", 60)["fold"]["roots"])
        self.assertEqual(len(set(map(tuple, X["mixed"]))), 28)
        self.assertEqual(X["orbit"], math.factorial(26))
        self.assertEqual(X["bits"], [6, 9, 89, 97])

    def test_moves(self):
        X = read("rightsets_hosts", 61)
        for mode, peak in (("sorted", 26), ("dual", 1), ("two", 2)):
            L = [(n, t) for key, n, k, t in X["moves"] if key == mode]
            self.assertEqual(sum(t for _, t in L), 378 * 52)
            self.assertEqual(max(n for n, t in L), peak)
        self.assertEqual(sum(n for k, n in X["spare"]), 378 * math.comb(28, 3))
        for D, a, b in X["triangles"]:
            self.assertEqual(a + b, math.comb(26, 2))
            r = sum(x < 14 for x in D)
            self.assertEqual(b, (14 - r) * (12 + r))
        # Loop on a triple of lost alternatives, fixed fourth name.
        for i, j in combinations(range(26), 2):
            A = list(range(26))
            for u, v in ((i, 26), (j, i), (26, j)):
                A[A.index(u)] = v
            self.assertEqual([k for k, a in enumerate(A) if k != a], [i, j])

    def test_maturity(self):
        data = read("rightsets_escrow", 61)
        self.assertEqual(len(data), 14)
        for item in data:
            for v in item["prices"]:
                self.assertEqual(len(v["front"]), min(item["attainable"]))
                previous = 0
                for d, x, g, f, j, C, bad in v["front"]:
                    _k, w, s, q, b, e, p = C
                    self.assertEqual(e, b + s - q - 2 * min(w, 2))
                    self.assertGreaterEqual(b + x, 4 + (v["quote"] or q))
                    self.assertEqual(
                        f, max(0, (4 + p if p and e + x >= 4 + p else 0) - e)
                    )
                    self.assertTrue(previous <= x and 0 <= g <= f <= x)
                    self.assertTrue(0 <= bad <= item["schedules"])
                    previous = x
                self.assertTrue(all(c[-1] >= 0 for c in v["plays"]))
        reactive = data[-1]
        self.assertEqual(reactive["name"], "burst")
        self.assertEqual(
            [p["adapt"] for p in reactive["prices"]],
            [[[9, 6, [3] * 4]], [[8, 6, [3] * 4]]],
        )
        for _, checks, tail, all_late in reactive["tail"]:
            self.assertLessEqual(tail, -7)
            self.assertLess(all_late, 0)
            self.assertEqual(checks[2][-2], 1 - 2 * checks[2][1])
