"""Literal small graphs as independent controls for serial reconfiguration."""

from itertools import product
from unittest import TestCase

from composition.fiftyfour._excess import Near, corridor
from composition.fiftyfour._serialbatch import Pairs, batch
from composition.fiftyfour.common import past
from composition.fiftyfour.cutmasks import words
from composition.fiftythree._cut import check, preprocess, table


def one(X, Y):
    steps = [(k, x & ~y, y & ~x) for k, (x, y) in enumerate(zip(X, Y)) if x != y]
    if not steps:
        return False
    i, a, b = steps[0]
    return a.bit_count() == b.bit_count() == 1 and steps == [
        (j, a, b) for j in range(i, i + len(steps))
    ]


def brute(X, Y, Q):
    # Literal descent toward Y. Changed cells must be an unused portion
    # of the total disagreement.
    level = {tuple(X)}
    steps = 0
    while level:
        if tuple(Y) in level:
            return steps
        level = {
            tuple(z)
            for r in level
            for z in Q
            if one(r, z) and all((a ^ b) & (b ^ c) == 0 for a, b, c in zip(r, z, Y))
        }
        steps += 1
    return None


def singleton(M, X):
    a = 1
    for m in reversed(X):
        a = M.record(((m, a),))
    M.front = [a]
    return a


class PaidCuts(TestCase):
    def test_all_words(self):
        S = [(1, {1, 2, 4}), (2, {1, 2, 4}), (1, {1, 2}), (1, {1, 4}), (0, set())]
        p = {1: 2, 2: 4, 4: 3}
        T = table(S, 0)
        data = preprocess(T)
        Q = {w: check(S, 0, p, w) for w in product(*T)}
        base = min(Q.values())
        for h in range(5):
            M = Near(corridor(data, p, h))
            L = Near(corridor(data, p, h))
            U = {x for x, v in Q.items() if v <= base + h}
            self.assertEqual(set(words(M)), U)
            for x in U:
                singleton(L, x)
                q = M.conv(L)
                self.assertEqual(M.sizes[M.image(q)], 1 + sum(one(x, y) for y in U))
                if Q[x] != base:
                    continue
                for y in U:
                    singleton(M, y)
                    R = Pairs(M, L, M)
                    v, end = batch(R, None)
                    self.assertEqual((len(v) - 1 if end else None), brute(x, y, U))
                    if end:
                        self.assertEqual(R.trace(end)[0], x)

    def test_certificates(self):
        examples = 0
        for L in past(54, "cutmasks"):
            for z, l, dist, cuts, lifts in L:
                for a, b, h, (K, A, B, n, U) in lifts:
                    examples += 1
                    self.assertIn(len(K), (2, 3))
                    self.assertLessEqual(len(U), n)
                    for x in A:
                        for y in B:
                            self.assertIsNone(brute(x, y, U))
                for a, b, K, m, t, V in cuts:
                    self.assertIn(2, (a, b))
                    self.assertEqual(m, list(range(1, len(K) + 1)))
                    self.assertEqual(
                        m[-1], next(d for i, j, d, *_ in dist if (i, j) == (a, b))
                    )
        self.assertEqual(examples, 6)

    def test_totals(self):
        def reach(name, h, w=None):
            def at(x, j):
                return x[min(j, len(x) - 1)]

            values = [at(q["reachable"], h) for r in past(54, name) for q in r["cases"]]
            return sum(at(z, w - 1) for z in values) if w else sum(values)

        self.assertEqual(
            [reach("serialcuts", h) for h in range(4)],
            [410165328194544, 585223956683664, 585238909701264, 585239433262224],
        )
        self.assertEqual(reach("serialcuts", 1) - reach("paidcuts", 1, 15), 261120)
        self.assertEqual(reach("paidcuts", 3, 6) - reach("paidcuts", 3, 5), 523560960)
        self.assertEqual(reach("paidcuts", 4, 5), reach("serialcuts", 3))
        self.assertEqual(
            sum(sum(n for _, n in r["checks"]) for r in past(54, "signedcuts")), 7839
        )
        for t in past(54, "paidends"):
            self.assertGreater(t["spheres"][1][1], 0)

    def test_components(self):
        from composition.fiftyfour._serialbatch import Project
        from composition.fiftyfour.endprice import components

        S = [(1, {1, 2, 4}), (2, {1, 2, 4}), (1, {1, 2}), (1, {1, 4}), (0, set())]
        data = preprocess(table(S, 0))
        for h in range(7):
            M = Near(corridor(data, {1: 2, 2: 4, 4: 3}, h))
            left = set(words(M))
            groups = set()
            while left:
                U = {left.pop()}
                while G := {x for x in left if any(one(x, y) for y in U)}:
                    left -= G
                    U |= G
                groups.add(frozenset(U))
            self.assertEqual(
                groups,
                {frozenset(words(Project(M, q, range(len(S))))) for q in components(M)},
            )
        self.assertEqual(
            [[r[1] for r in v] for v in past(54, "endprice")],
            [[661824, 661824, 864120], [330912, 413640, 413640, 673578]],
        )
