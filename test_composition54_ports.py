"""Independent order scans, labelled terminal products and physical peak controls."""

from itertools import pairwise, permutations, product
from unittest import TestCase

from composition.fiftyfour._cubics import Table, adj
from composition.fiftyfour._vertex import local
from composition.fiftyfour.common import past
from composition.fiftythree.lineage import build


def heights(masks):
    past_bits = 0
    future = [0]
    for m in reversed(masks):
        future.append(future[-1] | m)
    for m in masks:
        past_bits |= m
        future.pop()
        yield (future[-1] & past_bits).bit_count()


def brute_pricing(E):
    # Direct inspection of all 2^n n! choices. Work with sets of incidences,
    # ignoring the decision procedure's state packing and pruning.
    L, R = adj(E)
    n = len(L)

    def cost(past_vertices, current=None, r=None):
        k = 0
        for j, (z, x, y) in enumerate(R):
            S = past_vertices | {current} if j == r else past_vertices
            if (x in S) != (y in S):
                k += 2
            elif (x in S) != (z in S):
                k += 1
        return k

    P = [set(t[1:]) for t in R]
    opt = [1000, 1000]
    for order in permutations(range(n)):
        all_done = set()
        events = []
        for u in order:
            start = cost(all_done)
            first, a, b = [cost(all_done, u, r) for r in L[u]]
            events.append((start, *[18 + v + min(0, first - start) for v in [a, b]]))
            all_done.add(u)
        for q in product([1, 2], repeat=n):
            h = max(x[q[u]] for u, x in zip(order, events))
            actual = h
            for i, (u, v) in enumerate(pairwise(order)):
                for r in range(n):
                    if {u, v} == P[r] and L[u][q[u]] != r and L[v][3 - q[v]] != r:
                        actual = max(actual, 16 + events[i + 1][0])
            assert actual <= h + 1
            opt = [min(a, b) for a, b in zip(opt, (h, actual))]
    return opt


class Ports(TestCase):
    def test_orders(self):
        D = past(54, "cubics")
        for r in [D["gap"], D["torus"][0], *D["cube"][1], *D["complete"][1]]:
            E = [tuple(e) for e in r["edges"]]
            expected = brute_pricing(E)
            self.assertEqual(expected, [r["bound"][0], r["exact"][0]])
            t = Table(*adj(E))
            for i, h in enumerate(expected):
                self.assertIsNone(t.decide(h - 1, i)[1])
                self.assertIsNotNone(t.decide(h, i)[1])
            T, *_ = build(E)
            P = r["schedule"]["order"]
            self.assertEqual(sorted(P), list(range(len(T))))
            self.assertEqual(
                [0, *heights([T[i][2] for i in P])], r["schedule"]["loads"]
            )
            self.assertEqual(max(r["schedule"]["loads"]), expected[1])

    def test_private_symmetry(self):
        for s in (0, 1):
            B, M = local(s, 3)

            def perm(t):
                return (t & 4095) | ((t >> 12 & 4095) << 24) | ((t >> 24) << 12)

            self.assertEqual(sorted(B), sorted(map(perm, B)))
            self.assertEqual(tuple(map(perm, M)), (M[0], M[2], M[1]))
        D = past(54, "rightgaps")
        for p, (k, q) in enumerate(D["orders"]):
            U = 0
            V = 0
            for i, m in enumerate(M):
                if p >> i & 1:
                    U |= m
                else:
                    V |= m
            self.assertEqual(sorted(q), list(range(len(B))))
            self.assertEqual(k, max(heights([U, *[B[i] for i in q], V])))

    def test_individual_survival_and_labels(self):
        S = past(54, "thirdport")
        self.assertEqual(len(S["orders"]), 13)
        self.assertEqual(sum(r[2] == 42 for r in S["orders"]), 3)
        for J, U, V, states, paths in S["edge"]:
            self.assertEqual(len(U), 5)
            self.assertEqual(len(V), 5)
            self.assertTrue(all(x > 0 for t in U + V for x in t))
            if set(J) >= {0, 1}:
                self.assertEqual((len(states), len(paths)), (7, 4))
                for path, goal in paths:
                    W = {1 << i: t for i, t in enumerate(V)}
                    for a, b, k in path:
                        t, z = W.pop(a)[:], W.pop(b)
                        self.assertEqual([i for i in range(3) if t[i] != z[i]], [k])
                        t[k] ^= z[k]
                        W[a | b] = t
                    self.assertEqual(W, {m: t for t, m in goal})
                    self.assertEqual(set(W), {15, 16})
        self.assertEqual(
            [(a, b, len(t[0])) for a, b, c, t in S["trigger"][-1]],
            [
                ([], 30, 18),
                ([11, 18], 29, 19),
                ([32, 33], 29, 18),
                ([11, 18, 32, 33], 28, 19),
            ],
        )
