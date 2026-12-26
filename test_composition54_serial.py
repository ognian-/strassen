"""Independent optimal-contact and order checks."""

from itertools import combinations, permutations, product
from unittest import TestCase

from composition.fiftyfour._cubics import Table, adj
from composition.fiftyfour._serialports import tariffs
from composition.fiftyfour.common import past
from composition.fiftyfour.portmoves import choose


def witness(E, paid, P):
    # Rows of a literal incidence matrix, evaluated against the current
    # cut of each oriented word. No subset recursion or register table.
    L, R = adj(E)
    gone = set()
    maximum = 0
    for u, a, e in P:
        gone.add((u, L[u][a]))
        if e:
            gone.add((u, L[u][0]))
        value = 0
        for r, Y in enumerate(R):
            A = {(v, r) for v in Y if (v, r) not in paid}
            value += bool(A & gone and A - gone)
        maximum = max(maximum, value)
        gone.update((u, v) for v in L[u])
    return maximum


class Purchases(TestCase):
    def test_orders(self):
        E = list(product(range(3), repeat=2))
        G = Table(*adj(E))
        paths = [
            [(u, p % 2 + 1, p // 2) for u, p in zip(order, flags)]
            for order in permutations(range(3))
            for flags in product(range(4), repeat=3)
        ]
        for I in [(), (2,), (0, 1), (3, 5, 7), (0, 3, 4, 8)]:
            P = {E[i] for i in I}
            z = min(witness(E, P, y) for y in paths)
            W = tariffs(G, {x: int(x not in P) for x in E})
            self.assertEqual(W.optimum()[0][0], 18 + z)

    def test_zero(self):
        T = past(54, "gapprices")["graphs"][0]
        M = list(map(tuple, T["edges"]))
        target = set(T["small"][0])
        for I in combinations(range(12), 4):
            q = choose(M, I)
            self.assertEqual(q is not None, sum(1 << j for j in I) in target)
            if q:
                self.assertEqual(witness(M, {M[i] for i in I}, q[0]), 0)

    def test_tariffs(self):
        T = past(54, "gapprices")["graphs"]
        for U, B in zip(T, [[4, 2, 1, 0], [16, 5, 3, 2, 1, 0]]):
            E = list(map(tuple, U["edges"]))
            for b, X in zip(B, U["routes"], strict=True):
                z = witness(E, {E[i] for i in X["paid"]}, X["path"])
                V = X["replay"]
                self.assertEqual(
                    V["prices"][:3], [18 + z, 57 * len(E) + b, 58 * len(E)]
                )
                self.assertEqual(len(V["calls"]), 58 * len(E))
                self.assertEqual(
                    18 + z, max(map(sum, zip(V["partial"], V["held"], strict=True)))
                )
                self.assertEqual(V["held"][-1], 0)
        q = past(54, "portmoves")
        self.assertEqual([x[0] for x in q["cross"]], [36, 34, 32])
        self.assertEqual([len(x) for x in q["subsets"]["changes"][1]], [4] * 3)
        self.assertEqual([max(v for u, v in X) for X in q["internal"]], [24, 28])
        self.assertEqual(sum(len(x["rows"]) for x in past(54, "oneport").values()), 180)
