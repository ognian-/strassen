"""Physical support, arity and price checks without recompiling the searches."""

import unittest
from collections import Counter
from itertools import product

from composition.fiftyseven.rightsets import read
from composition.sixtyone.rightsets_programs import expand, native, responses
from composition.sixtyone.rightsets_windows import P, T, graph, trace


class Readings(unittest.TestCase):
    def test_orders(self):
        D = read("rightsets_programs", 61)
        hist = Counter()
        for count, r in D["profiles"]:
            p, n = r["p"], r["n"]
            hist[p, n] += count
            gates, main = expand(r["program"])
            R, V, G = responses(gates)
            self.assertEqual([V[j] for j in main], r["values"])
            self.assertEqual(r["response"], G[-1])
            self.assertTrue(all(v % p for v in V[:-1] + G[-1]))
            self.assertEqual(V[-1], p)
            for i, t in enumerate(G[-1]):
                a = (-2 * p * pow(t, -1, p * p)) % (p * p)
                U = [x + a * g[i] for x, g in zip(V, G, strict=True)]
                self.assertEqual(U[-1] % (p * p), p * p - p)
                self.assertTrue(all(v % p for v in U[:-1]))
                self.assertEqual(
                    [sum(x * y for x, y in zip(row, U, strict=True)) for row in R],
                    [a * (j == i) for j in range(n)],
                )
            for signed in (True, False):
                W = r["cycle" if signed else "add_cycle"]
                self.assertEqual(sorted(W), list(range(n)))
                E = {(i, j) for i, j, d in native(R) if signed or d == 1}
                miss = [
                    tuple(sorted((i, j))) not in E
                    for i, j in zip(W, W[1:] + W[:1], strict=True)
                ]
                self.assertEqual(
                    [sum(miss[::2]), sum(miss)], r["costs" if signed else "add_costs"]
                )
        self.assertEqual(sum(hist.values()), 209)
        self.assertEqual([hist[571, n] for n in (18, 19, 20)], [2, 2, 0])
        self.assertEqual([hist[577, n] for n in (18, 19, 20)], [34, 70, 12])
        self.assertEqual([hist[641, n] for n in (18, 19, 20)], [7, 22, 12])
        for r in D["exchange"]:
            a, b, c = [e[0] for e in r["charges"]]
            self.assertEqual(a, b)
            self.assertEqual([a[0] + 1, a[1] + 2], c)

    def test_projection(self):
        D = read("rightsets_programs", 61)
        self.assertEqual(D["swaps"][0]["orders"], [5, 4])
        projected = Counter()
        direct = Counter()
        units = [x for x in range(25) if x % 5]
        for w, y in product(units, repeat=2):
            projected[(w - 2) % 25, (y - 2 - w + 5 - y - 1) % 25] += 1
            direct[(w - 2 - 1) % 25, (5 - 2 - w) % 25] += 1
        self.assertEqual(
            sum(abs(projected[x] - direct[x]) for x in projected.keys() | direct.keys())
            * 4,
            2 * len(units) ** 2,
        )

    def test_removal(self):
        D = read("rightsets_windows", 61)
        self.assertEqual([len(s["short"][2]) for s in D["starts"]], [0, 2, 0])
        for s, bounds in zip(D["starts"], ((9, 8), (8, 7), (9, 8)), strict=True):
            i = s["start"]
            for t, (Q, records) in enumerate(s["declared"]):
                self.assertEqual(len(Q) + 1, bounds[t])
                self.assertEqual({p for p, _ in records}, {-1, *(P[j] for j in Q)})
                for p, X in records:
                    if t:
                        self.assertEqual(X[0][0], X[1][0])
                    for x in range(16):
                        w = trace(i, Q, X, x, p)
                        self.assertLessEqual(len(w), 4 + t)
                        self.assertNotIn(p, [P[k] for k in w])

    def test_pair_capacity(self):
        D = read("rightsets_windows", 61)["pairs"]
        A = graph()

        def split(j):
            return (T[j] >> 1 ^ T[j] >> 9) & 1

        self.assertEqual(sum(map(len, A)), 413 * 6)
        self.assertFalse(any(split(i) for i in (51, 78, 79)))
        for j in range(len(T)):
            if split(j):
                self.assertTrue(all(A[j][k] == b for b, k in A[j].items()))
                self.assertLessEqual(len(A[j]), 2)
        self.assertEqual(
            [1 + len(v["E"]) + len(v["Q"]) for v in D["one"]], [12, 12, 15, 13]
        )
        for v in D["one"]:
            i, E, Q = v["i"], v["E"], v["Q"]
            self.assertEqual(set(Q), {j for a, b, _ in E for j in (a, b)})
            self.assertEqual(
                len({P[i], *(P[j] for j in Q), *(P[k] for _, _, k in E)}),
                1 + len(Q) + len(E),
            )
            for a, b, k in E:
                self.assertEqual(A[a][b], k)
            for x in range(16):
                self.assertEqual(len(trace(i, Q, v["X"], x)), 4)
