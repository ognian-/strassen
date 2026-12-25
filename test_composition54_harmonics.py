from functools import cache
from itertools import combinations, permutations, product
from unittest import TestCase

import numpy as np

from composition.fiftyfour.common import past
from composition.fiftyfour.graywords import double, graph, parity, spectrum
from composition.fiftyfour.updatebasis import transform


class Physical(TestCase):
    def test_graphs(self):
        d = past(54, "siteprices")
        self.assertEqual(len(d["index"]), 105)
        self.assertEqual(d["types"][0], [0, 55])
        self.assertEqual(len(set(map(tuple, d["roots"]))), 6)
        for j, p in enumerate(d["prices"]):
            self.assertEqual(max(max(r[0]) for r in p), 13 + (j != 0))
            self.assertTrue(all(max(t) == 14 for r in p for t in r[1:]))

    def test_responses(self):
        # Exhaust the uncompressed two-bit books with arbitrary repetitions.
        rows = {(k, b): (a, m, p) for k, b, a, m, p, _ in past(54, "outage")["rows"]}
        self.assertEqual(
            [k for k in ("public", "early", "late") if rows[k, 4][0]],
            ["public", "late"],
        )
        for kind, n in (("public", 3), ("early", 3), ("late", 6)):
            r = min(
                max(
                    sum((x & bit) == v for x in word)
                    for bit in (1, 2)
                    for v in (0, bit)
                )
                for word in product(range(4), repeat=n)
            )
            if kind == "early":
                r *= 2
            self.assertEqual(rows[kind, 2], (None, r - 1, (r - 1).bit_length()))

    def test_weighted(self):
        for kind, b, a, m, p, table in past(54, "outage")["rows"]:
            if b != 2 or kind not in ("public-distinct", "early-distinct"):
                continue
            for mode, c, plans in table:
                if mode != "sites" or c not in (1, 2):
                    continue
                for h, (v, *_) in enumerate(plans):

                    def cost(hot, c=c, kind=kind):
                        d = [i % 2 + c * (i not in hot) for i in range(6)]

                        @cache
                        def go(P):
                            if len(P) == 1:
                                return d[P[0]]
                            return 1 + min(
                                max(d[j], go(tuple(x for x in P if x != j))) for j in P
                            )

                        def solve(code):
                            worst = 0
                            for bit in (1, 2):
                                for val in (0, bit):
                                    G = [
                                        (2 * i, 2 * i + 1)
                                        for i, x in enumerate(code)
                                        if x & bit == val
                                    ]
                                    if kind.startswith("public"):
                                        for lost in range(-1, 6):
                                            worst = max(
                                                worst,
                                                min(
                                                    go(P)
                                                    for P in product(*G)
                                                    if lost not in P
                                                ),
                                            )
                                    else:
                                        worst = max(worst, go(sum(G, ())))
                            return worst

                        return min(map(solve, permutations(range(4), 3)))

                    self.assertEqual(v, min(map(cost, combinations(range(6), h))))


class Geometry(TestCase):
    def test_first_drop(self):
        d = past(54, "graywords")
        self.assertEqual(d["all8"], [8064, 32, 14, 40])
        U = np.array([0, 1, 3, 7, 5, 4, 6, 2])
        for k, r, lo, hi, z, trials, sp, g in d["rows"]:
            n = 1 << k
            M = n // 2
            if k > 3:
                U = double(U)
            self.assertEqual(g, [(2 * k - 1) * n, n, 2, 1])
            self.assertLess(sp[0], M)
            self.assertEqual(trials[0][2][:2], [n * k + 4 * (k - 1), 2 * n - 2])
            if k > 9:
                continue
            signs = 1 - 2 * (parity(k) >> (k - 1))
            self.assertEqual(graph(k, U), g)
            self.assertTrue(
                all((int(U[-1]) ^ int(U[-1 ^ (1 << i)])) & M for i in range(k))
            )
            direct = []
            for j in range(M):
                v = np.arange(n)
                v[j], v[j + M] = j + M, j
                direct.append(M - spectrum(v, signs)[0])
            self.assertEqual([lo, hi, z], [min(direct), max(direct), direct.count(0)])

    def test_basis(self):
        for k, base, p, q in past(54, "updatebasis"):
            C = parity(k)
            top = (C & (1 << (k - 1))) | (np.arange(1 << k) % (1 << (k - 1)))
            for T, B in ((C, p), (top, q)):
                for _, f, s, x, y, L in B:
                    self.assertEqual([f, s, x, y], graph(k, transform(T, L)))
                if k != 4:
                    continue
                all_cost = []
                for A in combinations(range(1, 16), k):
                    v = transform(T, A)
                    if len(set(v.tolist())) == 16:
                        all_cost.append(graph(k, v)[:2])
                for i in range(24):
                    self.assertEqual(
                        min(f + i * s for f, s in all_cost),
                        min(f + i * s for _, f, s, *_ in B),
                    )
