"""Critical cores, every seven-name maximum and the first rejected split."""

from collections import Counter
from itertools import product
from unittest import TestCase

from composition.fiftyfour._anchors import graph, leaf, rooted
from composition.fiftyfour.common import past
from composition.fiftyfour.rainbow import test as colourable
from composition.fiftyfour.rainbow import vary
from composition.fiftyfour.sevennames import trees


class TestExpansion(TestCase):
    def test_graphs(self):
        for log, G, H in past(54, "cores"):
            n = log[0]
            self.assertEqual(len(H), log[-1])
            for m, a in H:
                E = graph(n, m)
                self.assertIsNone(colourable(n, E))
                if n <= 8 or m.bit_count() == max(map(int, G)):
                    for j in range(len(E)):
                        self.assertTrue(colourable(n, E[:j] + E[j + 1 :]))

    def test_winners(self):
        for n, p, C, Q, G in past(54, "sevennames")["lifts"]:
            E = [(i, j) for j in range(p, n) for i in range(j)]
            Z = [(*range(p), *X) for X in product(range(3), repeat=n - p)]
            self.assertEqual(len(G), 48 if n == 6 else 600 if p == 2 else 312)
            for x, L in G:
                K = [e for i, e in enumerate(E) if x >> i & 1]
                W = Counter()
                for z in Z:
                    conflict = [j for j, (u, v) in enumerate(K) if z[u] == z[v]]
                    self.assertTrue(conflict)
                    if len(conflict) == 1:
                        W[conflict[0]] += 1
                for j, (h, a) in enumerate(L):
                    self.assertEqual(a, W[j])
                    self.assertEqual(
                        [j], [k for k, (u, v) in enumerate(K) if Z[h][u] == Z[h][v]]
                    )

    def test_tree_product(self):
        for t in range(1, 8):
            for m in range(1, 7):
                M = (1 << m) - 1
                for opt in (0, 1):
                    self.assertEqual(rooted(t, M, M, opt, ()), leaf(t, m, opt))

    def test_star(self):
        data = past(54, "rainbow")
        A = data["graph"]
        self.assertIsNone(colourable(10, vary(A, 9, [3, 6, 7])))
        self.assertTrue(colourable(10, vary(A, 9, [3, 4, 5])))
        for t, total, target in data["orders"][:3]:
            gross = net = 0
            for T in trees(tuple(range(t))):
                cuts = []
                for e in T:
                    W = {e[0]}
                    for _ in T:
                        for f in T:
                            if e != f and W.intersection(f):
                                W.update(f)
                    cuts.append(W)
                for assignment in product(range(t), repeat=6):
                    masks = [
                        sum(1 << j for j, v in enumerate(assignment) if v in S)
                        for S in cuts
                    ]
                    if any(m in {0, 63} for m in masks):
                        continue
                    gross += 1
                    net += not any(m in {7, 56} for m in masks)
            self.assertEqual((gross, net), (total, target))

    def test_prescribed(self):
        for p, Q, G in past(54, "baretrees"):
            self.assertEqual(len(G), 25 - p)
            for e, T, b, L, K in G:
                if L:
                    self.assertEqual(e + len(K), max(h for h, q in L))
                if p == 2 and e == 2:
                    self.assertEqual(
                        0 in {a for a, _ in T} and 1 in {a for a, _ in T},
                        L == [[7, 27]],
                    )
                if p == 3 and e == 3:
                    self.assertEqual(
                        bool(L),
                        all(sum(1 for a, z in T if a == i) <= 1 for i in range(3))
                        and not any(
                            sum(v in w for w in T) == 3
                            and any([i, v] in T for i in range(3))
                            for v in range(3, 7)
                        ),
                    )
