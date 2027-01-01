"""Concrete routes, multiplicity checks and negative cube certificates."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read
from composition.fiftysix.toruslocks import Board
from composition.sixty.rightsets_matrix import alternate, indices


class Matrix(unittest.TestCase):
    def test_replay(self):
        D = read("rightsets_routes", 61)
        self.assertEqual(sum(m for _, m in D["closed"]), 496)
        self.assertEqual(len(D["controls"]["radii"]), 56)
        self.assertEqual(len(D["controls"]["seven"]), 7)
        b = Board()
        ranks = {u: k for k, u in enumerate(b.order)}
        self.assertEqual(
            Counter(r["k"] for r in D["resolved"]),
            {3: 8, 4: 8, 5: 6, 6: 3, 7: 3, 9: 6, 11: 1, 12: 1},
        )
        for r in D["resolved"]:
            A = list(b.order)
            i, j = r["i"], r["j"]
            F = A.copy()
            F[i], F[j] = F[j], F[i]
            targets = {A[i], A[j]}
            peak = price = 0
            for l, row in zip(r["moves"], r["trace"], strict=True):
                x, y = A[l : l + 2]
                self.assertEqual([l, x, y], row[:3])
                self.assertEqual(b.cross(A, l), (row[3], *row[5:7], row[9]))
                price = max(price, row[3], row[4])
                A[l], A[l + 1] = y, x
                back = [ranks[z] for z in A if z not in targets]
                peak = max(
                    peak, sum(z < w for k, z in enumerate(back) for w in back[:k])
                )
            self.assertEqual((A, peak, price), (F, r["k"], r["h"]))
            self.assertEqual(len(r["closure"]), peak)
        self.assertEqual(
            sum(max(z[3] for z in r["isolated"]) == 0 for r in D["resolved"]), 33
        )

    def test_marginals(self):
        D = read("rightsets_allowance", 61)
        C = read("rightsets_matrix", 60)["clients"]
        M = C["masks"]
        R = C["marginals"]

        def check(pop, X):
            self.assertEqual(sum(1 << j for j, k in pop if k > 0), X)
            self.assertEqual(sum(k for j, k in pop), 51768)
            for i, s in enumerate([3, 2, 1, 0]):
                self.assertEqual(
                    [
                        sum(k for j, k in pop if (j >> s) & (3 if not i else 1) == a)
                        for a in range(len(R[i]))
                    ],
                    R[i],
                )

        for i, j, t, pop in D["outsiders"]:
            check([*pop, [t, 1]], M[i] | M[j] | 1 << t)
            self.assertIsNotNone(alternate(M[i] | M[j], M))
        for i, j, t, ok, e in D["margin_checks"]:
            U = M[i] | M[j] | 1 << t
            if ok:
                check(e, U)
                self.assertIsNotNone(alternate(M[i] | M[j], M))
            else:
                _, n, k = e

                def score(q, N=n):
                    return sum(u * (q >> (2 - i) & 1) for i, u in enumerate(N))

                h = sum(
                    v * max(score(q) for q in indices(U) if q // 8 == a)
                    for a, v in enumerate(R[0])
                )
                self.assertEqual(
                    h - sum(v * s[1] for v, s in zip(n, R[1:], strict=True)), k
                )
                self.assertLess(k, 0)
        self.assertEqual(D["examples"][1][1][2], 1)
        self.assertEqual(D["examples"][1][2][3], 7737)

    def test_minima(self):
        D = read("rightsets_allowance", 61)
        self.assertEqual(len(D["survive"]), 240)
        self.assertFalse(any(x or y for v, x, y in D["survive"]))
        self.assertEqual(
            Counter(x.bit_count() for x in D["one"]), {5: 915, 6: 888, 7: 936, 8: 36}
        )
        self.assertEqual(
            Counter(x.bit_count() for x in D["whole"]),
            {6: 1231, 7: 5954, 8: 27126, 9: 7214, 10: 1788, 11: 82},
        )
        C = read("rightsets_matrix", 60)["clients"]
        M = C["masks"]
        U = [M[i] | M[j] | 1 << t for i, j, t, _ in D["outsiders"]]
        for mode in ("one", "whole"):
            if mode == "whole":
                U.extend(
                    M[i] | M[j] | 1 << t for i, j, t, ok, _ in D["margin_checks"] if ok
                )
            for v in D[mode][::97]:
                A = [v & ~s for s in U]
                self.assertNotIn(0, A)
                self.assertTrue(all(1 << j in A for j in indices(v)))
