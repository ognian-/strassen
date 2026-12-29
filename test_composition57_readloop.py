import unittest
from itertools import combinations

import numpy as np
from sympy import Matrix

from composition.fiftyseven import readloop
from composition.fiftysix.twostars import menus
from composition.fortyseven.common import past


class ReadLoop(unittest.TestCase):
    def test_exact_fibres(self):
        for d in (3, 4, 5):
            for t in (1 - d, 2 - d, 1, 3):
                B = readloop.paired(d, t)
                self.assertEqual(abs(int(Matrix(B).det())), abs(t + d - 1))
        C = past(57, "readloop")[0]
        M, X = (np.array(q, dtype=int) for q in C["example"])
        data = [0, 1, 2, 3, 5, 6, 7, 8]
        self.assertTrue(np.array_equal(M[data] @ X, np.eye(8)))
        self.assertTrue(np.all(M[[4, 9]] @ X == 0))
        for t in range(10):
            Z = np.delete(X, t, 0)
            for i, j in enumerate(data):
                row = M[j].copy()
                if row[t]:
                    row -= M[4 if i < 4 else 9]
                self.assertEqual(row[t], 0)
                self.assertEqual(np.count_nonzero(row), 3)
                self.assertTrue(np.array_equal(np.delete(row, t) @ Z, np.eye(8)[i]))
        self.assertEqual(C["ternary"], {"6": 2, "9": 2})

    def test_persistence(self):
        D = past(57, "readprivate")
        T = menus()[1]
        data = set(T)
        windows = [tuple(range(i, i + 16)) for i in [7, *range(9, 17)]]
        for t in windows:
            self.assertIn(t, data)
        self.assertIn(tuple(D["enter"]), data)
        self.assertEqual(len(D["at_seven"]), 34)
        for A in D["at_seven"]:
            self.assertEqual(sorted(x for G in A for x in G), list(range(7, 32)))
            for t in windows:
                self.assertTrue(all(len(set(t) & set(G)) == 4 for G in A))
            self.assertGreaterEqual(
                sum(len(set(D["enter"]) & set(G)) >= 3 for G in A), 3
            )
        self.assertIn(tuple(D["last_list"]), data)
        self.assertEqual(D["blocked"]["smaller"], [[4, 9, 11]])

    def test_last_bank_direct(self):
        # Exhaust the last seven symbols by assigning a balanced tree,
        # then extending its restrictions. Use no other bank information.
        W = past(57, "readprivate")["blocked"]
        X = []
        E = [u for u in range(1, 32) if u.bit_count() % 2 == 0]
        for S in combinations(E, 4):
            H = [
                u
                for u in range(1, 32)
                if u.bit_count() == 2 and sum((u & v).bit_count() % 2 for v in S) == 1
            ]
            if len(H) != 4 or {
                next(j for j, v in enumerate(S) if (u & v).bit_count() % 2) for u in H
            } != set(range(4)):
                continue
            R = Matrix([[(u >> i) & 1 for i in range(5)] for u in [*H, 31]])
            if abs(R.det()) == 1:
                X.append(S)
        self.assertEqual(len(X), 120)
        candidates = {}
        for vals in X:
            for n in range(4):
                for part in combinations(vals, n):
                    candidates.setdefault(frozenset(part), set()).update(
                        set(vals) - set(part)
                    )
        order = W["bases"][0] + [v for v in W["bank"] if v not in W["bases"][0]]
        order = order[:4] + [9, 25, 27]
        self.assertEqual(sorted(order), W["bank"])
        f = {}

        def extend(i):
            if i == len(order):
                self.assertTrue(
                    len({f[t] for t in (4, 9, 11)}) < 3 or f[4] ^ f[9] ^ f[11] == 0
                )
                return 1
            v = order[i]
            z = set(E)
            for row in W["bases"]:
                if v in row:
                    z.intersection_update(
                        candidates.get(frozenset(f[j] for j in row if j in f), ())
                    )
            h = 0
            for b in sorted(z):
                f[v] = b
                h += extend(i + 1)
                del f[v]
            return h

        self.assertGreater(extend(0), 0)
