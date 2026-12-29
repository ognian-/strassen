import unittest
from itertools import combinations

from composition.fiftyfive.turnboard import bits, board, certificates, mask
from composition.fiftyseven import turnglue
from composition.fortyseven.common import past


class TurnGlue(unittest.TestCase):
    def setUp(self):
        self.T, self.G = board()
        self.B, self.A = turnglue.windows(certificates(), self.G)
        self.S = self.A[0] | self.A[1] | self.A[2] | self.A[3]

    def test_return(self):
        D = past(57, "turnglue")
        self.assertEqual(D["sites"], 288)
        self.assertEqual(D["overlap"], [6, 6, 4, 7])
        violations = set()
        for row in D["forced_edges"]:
            for u, v in row:
                witnesses = [i for i, t in enumerate(self.T) if u in t and v in t]
                self.assertTrue(witnesses)
                violations.add((u, v))
        self.assertEqual(len(violations), 5)
        for i, j in enumerate([1, 2, 3]):
            u, v = turnglue.CIRCUIT[i : i + 2]
            self.assertTrue(any(w >> u & 1 and w >> v & 1 for w in self.B[j]))

    def test_quotient(self):
        # Recover components as connected components of a separate undirected graph.
        left = set(bits(self.S))
        release = {177, 206}
        neighbours = {i: set() for i in left}
        for row in self.B:
            for w in row:
                t = set(bits(w)) - release
                for x in t:
                    neighbours[x].update(t)
        V = []
        while left:
            todo = [left.pop()]
            reached = set(todo)
            while todo:
                x = todo.pop()
                new = neighbours[x] & left
                todo.extend(new)
                reached.update(new)
                left -= new
            V.append(mask(reached))
        self.assertEqual(len(V), 133)
        P = {
            x: c
            for w, c in zip(sorted(V), turnglue.PALETTE, strict=True)
            for x in bits(w)
        }
        self.assertEqual(len(set(P.values())), 39)
        for t in self.T:
            Q = [P[x] for x in t if x in P]
            self.assertEqual(len(Q), len(set(Q)))

    def test_cliques(self):
        tag = past(57, "turnglue")["lower"]
        self.assertEqual(len(tag["two"]), 12)
        self.assertEqual(sum(tag["three"].values()), 3432)
        for u, v, k in tag["two"]:
            V = turnglue.components(self.B, self.S, mask([u, v]))
            K = turnglue.obstruction(V, turnglue.neighbourhood(self.G))
            self.assertEqual(len(K), k)
            self.assertGreaterEqual(k, 39)
            for x, y in combinations(K, 2):
                self.assertTrue(any(self.G[i] & y for i in bits(x)))
