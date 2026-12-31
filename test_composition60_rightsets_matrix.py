"""Reissue paid block moves and fit late bits to the exact marginals."""

import unittest
from collections import Counter
from itertools import combinations, product

from composition.fiftyseven.rightsets import read
from composition.fiftysix.toruslocks import Board, switch


class Matrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        D = read("rightsets_matrix", 60)
        cls.X = D["swaps"]
        cls.M = D["clients"]

    def test_orders(self):
        rows = self.X["extension"]
        self.assertEqual(len(rows), 92)
        hits = 0
        b = Board()
        base = b.order
        for i, j, L, U, visits, item in rows:
            self.assertLess(L, U)
            self.assertEqual(
                [x[:2] for x in visits],
                [[t, q] for t in range(L, U) for q in range(3)][: len(visits)],
            )
            if not item:
                self.assertEqual(visits[-1][:2], [U - 1, 2])
                continue
            k, h, w, T = item
            self.assertEqual(visits[-1][:2], [h, k])
            hits += int(h == L)
            P = base
            peak = 0
            area = 0
            self.assertGreaterEqual(len(w), 2 * (j - i) - 1)
            for p, event in zip(w, T, strict=True):
                x, y = P[p : p + 2]
                z, a, d, rest, u, v, S, R, D = event[1:]
                self.assertEqual([p, x, y], [event[0], z, a])
                self.assertEqual(S, sum(1 << s for s in P[:p] if s < 16))
                self.assertEqual(R, sum(1 << (s - 16) for s in P[:p] if s >= 16))
                self.assertEqual(b.cut(P[:p]) ^ b.moves[x][u] ^ b.moves[y][v], D)
                self.assertEqual(d, 32 + 2 * ((x < 16) + (y < 16)) + D.bit_count())
                self.assertEqual(
                    rest,
                    24 + max(b.cut(P[:p]).bit_count(), b.cut(P[: p + 2]).bit_count()),
                )
                peak = max(d, rest, peak)
                P = switch(P, p)
                self.assertLessEqual(b.endpoint(P), h)
                ids = [base.index(q) for q in P if q not in (base[i], base[j])]
                area = max(area, sum(u > v for u, v in combinations(ids, 2)))
            self.assertEqual([peak, area], [h, k])
            self.assertEqual(
                P, base[:i] + (base[j],) + base[i + 1 : j] + (base[i],) + base[j + 1 :]
            )
        self.assertEqual(hits, 56)
        self.assertEqual(
            Counter(row[-1][0] for row in rows if row[-1]), {0: 1, 1: 48, 2: 7}
        )
        A = self.X["sync"]
        self.assertEqual(len(A), 37)
        self.assertEqual(
            [a[1:4] for a in A[28:31]], [[27, 8, 42], [15, 8, 44], [15, 27, 44]]
        )
        self.assertEqual(A[29][8], A[30][8])

    def test_payment(self):
        R = self.M["marginals"]
        Q = list(product(range(4), range(2), range(2), range(2)))

        def check(P):
            self.assertTrue(all(v > 0 for _, v in P))
            for j, X in enumerate(R):
                S = Counter()
                for q, v in P:
                    S[Q[q][j]] += v
                self.assertEqual([S[a] for a in range(len(X))], X)
            return sum(1 << q for q, v in P)

        M = self.M["masks"]
        self.assertEqual([sum(x) for x in R], [51768] * 4)
        self.assertEqual(
            max(check(p).bit_count() for _, _, s, p in self.M["losing"]), 28
        )
        for i, j, s, p in self.M["losing"]:
            self.assertEqual(s, check(p))
            self.assertEqual(s, M[i] | M[j])
        for P, w in self.M["examples"]:
            X = check(P)
            self.assertEqual(X.bit_count(), 7)
            families = set()
            for u, v in combinations(M, 2):
                if X & ~(u | v):
                    continue
                for t in range(128):
                    A = sum(1 << q for j, (q, f) in enumerate(P) if t >> j & 1)
                    if not (A & ~u or X & ~A & ~v):
                        families.add(min(A, X ^ A))
            self.assertEqual(len(families) == 1, not w)

    def test_hitting(self):
        losing = [s for _, _, s, _ in self.M["losing"]]
        H = []
        for k in range(1, 5):
            for A in combinations(range(32), k):
                p = sum(1 << x for x in A)
                if all(p & ~s for s in losing) and all(
                    any((p ^ (1 << x)) & ~s == 0 for s in losing) for x in A
                ):
                    H.append(list(A))
        self.assertEqual(self.M["hitting"], H)
        self.assertEqual(Counter(map(len, H)), {2: 6, 3: 138, 4: 96})
        self.assertIn([5, 12], H)
        self.assertTrue(all(x > 0 for a, b, x in self.M["normals"]))
