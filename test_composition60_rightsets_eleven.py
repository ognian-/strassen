"""Read the literal addition gates rather than their proposed programs."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read


class Anonymous(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = read("rightsets_eleven", 60)

    def test_graph(self):
        D = self.D["diagrams"]
        self.assertEqual(len(D), 16)
        for rec in D:
            U = rec["triples"]
            m = len(U)
            points = set()
            p = rec["path"][-1]
            labels = rec["coefficients"]
            self.assertEqual(labels[0], 1)
            self.assertEqual(labels[-1], p)
            for i, (u, v, z) in enumerate(U, 1):
                self.assertEqual(len({u, v, z}), 3)
                self.assertEqual(i, max(u, v, z))
                points.update((u, v, z))
                self.assertEqual(labels[u] + (labels[v] if v >= 0 else 0), labels[z])
            self.assertEqual(len([s for s in points if s >= 0]), m + 1)
            self.assertEqual(2 * m + 1 - len(points), 10 if p <= 383 else 11)
            for j in range(m):
                x = [0]
                for h, (a, b, c) in enumerate(U):
                    t = x[b] if b >= 0 else 0
                    x.append((x[a] + t if c == h + 1 else x[c] - t) + (h == j))
                self.assertEqual(x[-1], rec["multiplicity"][j])
                self.assertTrue(0 < x[-1] < p)
            self.assertEqual(len(rec["pairs"]), m * (m - 1) // 2)
            self.assertEqual(Counter(rec["pairs"]), Counter(dict(rec["hist"])))
            for h, n, omit, total, tv in rec["lifts"]:
                self.assertEqual(total, n**m)
                self.assertEqual(n, (p - 1) * p ** (h - 1))
                self.assertEqual(omit, n * (1 if h == 1 else (p - 1) * p ** (h - 2)))
                self.assertEqual(tv, n * (1 << (m - 1)) if h > 1 else 0)

    def test_erased(self):
        for rec in self.D["small"][:2]:
            A, B, c, d, unused = rec["sign"]
            self.assertEqual((A[0], B[0]), (1, 0))
            self.assertEqual(sum(A), sum(B))
            self.assertEqual(sum(A), c)
            self.assertEqual(sum(B), d)
            self.assertTrue(unused > 0)
            for j in range(len(rec["gates"])):
                k = 1 << j
                self.assertEqual(
                    [x + A[i ^ k] for i, x in enumerate(A)],
                    [x + B[i ^ k] for i, x in enumerate(B)],
                )
        self.assertIn([5, 3, 20, 15, 190], self.D["clocks"])
        self.assertIn([3, 2, 1, 1, 0], self.D["clocks"])

    def test_mask(self):
        D = self.D["masking"]
        self.assertEqual(*D["hidden"])
        self.assertNotEqual(*D["release"])
        for c in [*D["hidden"], *D["release"]]:
            self.assertEqual(sum(c), 24**2)
        self.assertEqual([v[0] for v in D["release"]], [1, 0])

    def test_order(self):
        for A, B in self.D["direct"]:
            self.assertEqual(A["mask"], B["mask"])
            self.assertEqual(A["single"], B["single"])
            self.assertNotEqual(A["known"], B["known"])
            self.assertNotEqual(A["raw"], B["raw"])
            self.assertEqual(sum(A["mask"]), sum(map(sum, B["raw"])))
        for p, d, moves, rows in self.D["transport"]:
            self.assertEqual(sorted(moves), list(range(len(moves))))
            self.assertTrue(all(u * (p - 2) == v * (p - 1) for h, u, v in rows))

    def test_sensitivity(self):
        F = self.D["feedback"]
        self.assertEqual(F["total"], 18**3)
        for col, target in zip(
            [*zip(*F["matrix"], strict=True), F["terminal"]],
            [-3, 0, 0, 0, 2],
            strict=True,
        ):
            self.assertEqual(
                sum(a * b for a, b in zip(F["lambda"], col, strict=True)), target
            )
        for s, rows in F["panels"]:
            self.assertEqual(
                [m for m, d, *rest in rows if d], [14, 15] if s == 2 else [15]
            )
            for m, dist, common, k, l in rows:
                self.assertEqual(dist + common, 18**3)
                self.assertEqual(common == 0, m == 15)
            if s == 2:
                self.assertEqual(rows[14][2], 729)

    def test_paid_pairs(self):
        for n, S, stages in self.D["stocks"]:
            self.assertEqual(len(set(map(tuple, S))), n * (n - 1) // 2)
            degrees = [0] * n
            start = 0
            extras = []
            for e, c, top in stages:
                self.assertEqual(2 * c, e * n + e * n % 2)
                for i, j in S[start:c]:
                    self.assertTrue(0 <= i < j < n)
                    degrees[i] += 1
                    degrees[j] += 1
                self.assertEqual(degrees, [e + int(i in top) for i in range(n)])
                self.assertLess(
                    min(degrees[i] - int(i in S[c - 1]) for i in range(n)), e
                )
                extras.extend(top)
                start = c
            self.assertEqual(len(set(extras)), len(extras))
