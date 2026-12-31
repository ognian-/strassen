"""Check the rank-nine quotient arithmetic and witnesses apart from enumeration."""

import unittest
from collections import Counter
from itertools import combinations

from composition.fiftyseven.rightsets import read
from composition.sixty.rightsets_rank import (
    FIX,
    FULL,
    compact,
    decode,
    key,
    normal,
    outer,
    price,
    restore,
    span,
    tensor,
)


class Ten(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = read("rightsets_rank", 60)

    def test_existing(self):
        D = self.D["labels"]
        W = [decode(v[1:]) for v in read("sevenlabels")["packed"]]
        W.extend(decode(v[3]) for v in read("rightsets_rank", 58)["flips"])
        self.assertEqual(len(W), 387)
        anchors = {tuple(X): k for X, s, k in D["spaces"]}
        sizes = Counter()
        T = tensor(W[0])
        hits = 0
        for L in W:
            self.assertIn(FIX, L)
            self.assertEqual(tensor(L), T)
            self.assertEqual(len(span(outer(x, y) for x, y, z in L)), 15)
            V = {outer(y, z) for x, y, z in L if (x, y, z) != FIX}
            hits += int(set(D["check"][0]) < V)
            self.assertTrue(all(restore(compact(u)) == u for u in V))
            sizes[key(span(V))] += 1
        self.assertEqual(dict(sizes), anchors)
        self.assertEqual(hits, D["check"][-1])
        self.assertGreaterEqual(hits, 20)
        R = T ^ tensor([FIX])
        Q = span((R >> (81 * i)) & FULL for i in range(9))
        # Also test the stronger exchange condition allowing any common list,
        # even one losing a previous retained column.
        G = [
            {outer(y, z) for _, y, z in A if (y, z) != (32, 6)}
            for _, _, A, _ in read("split", 52)["types"]
        ]
        U = {v: normal(Q, v) for E in G for v in E}
        Bs = {B for E in G for B in combinations(sorted(E), 4)}
        cases = {B: key(span(U[v] for v in B)) for B in Bs}
        bank = {}
        for A in set(cases.values()):
            M = span(A)
            all_in = {t for t, v in U.items() if not normal(M, v)}
            bank[A] = max(len(X & all_in) for X in G)
        self.assertEqual(len(cases), 5511)
        self.assertEqual(
            Counter((len(k), z) for k, z in bank.items() if z == 4),
            {(1, 4): 4, (2, 4): 73},
        )
        self.assertEqual(
            sorted(B for B, C in cases.items() if bank[C] == 4),
            [tuple(row[0]) for row in D["cases"]],
        )

    def test_names(self):
        D = self.D["labels"]
        self.assertEqual(Counter(q[1] for q in D["cases"]), {32: 4, 64: 107})
        self.assertEqual(sum(q[3] for q in D["cases"]), 65393)
        for B, m, s, t, w, A, n, h in D["cases"] + [D["check"]]:
            self.assertEqual(A[0], t)
            self.assertGreaterEqual(A[-1], n)
            self.assertGreaterEqual(h, n)

    def test_audit_dates(self):
        S = self.D["payment"]
        self.assertEqual(S["checks"], price()["checks"])
        self.assertEqual(S["control"], [45, 41, 44])
        lengths = [len(x) for x in S["blocks"]]
        A = {h: set(range(h + 7, h + 15)) for h, _ in S["shifts"]}
        self.assertEqual(len(A), 25)
        for h, U in S["shifts"]:
            self.assertEqual(h, sum(lengths[j] for j in U[: U.index(6)]))
            self.assertEqual(sorted(U), list(range(7)))
            self.assertTrue(set(S["checks"]) & A[h])
        for h, j in combinations(S["disjoint"], 2):
            self.assertFalse(A[h] & A[j])
