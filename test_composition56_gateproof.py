"""Check the transfer obstruction on calendars without the native solver."""

import unittest
from itertools import combinations

from composition.fiftyfour._borrow import Routes
from composition.fiftyfour._dates import read
from composition.fiftysix.gateproof import bits
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class Gate(unittest.TestCase):
    def test_calendar_charges(self):
        P, L = sources()
        for B, data in zip(
            (Routes(P, F) for F in L), past(56, "gateproof"), strict=True
        ):
            for trace in data["gate"]["traces"]:
                Q = P[:]
                for h, v, b, f, t in trace:
                    self.assertNotIn(v, Q)
                    Q[h] = v
                    G = {}
                    for j, w in enumerate(Q):
                        for x in range(224):
                            if B.H[w] >> x & 1:
                                G.setdefault(x, j)
                    self.assertEqual(len(G), 178)
                    self.assertEqual(len(G) - len(set(G.values())), b)
                    self.assertEqual(G[73], t)
                    self.assertEqual(max(x for x, d in G.items() if d == t) == 73, f)
                    self.assertTrue(
                        all(list(G.values()).count(d) <= 83 - d for d in [81, 82])
                    )

    def test_shortest_requires_three(self):
        P, L = sources()
        for F in L:
            B = Routes(P, F)
            for x in B.unused[bits(149)]:
                Q = P[:]
                Q[12] = x
                self.assertIsNone(read(Q, B.H, B.initial))
                Q = P[:]
                Q[65] = P[12]
                self.assertIsNone(read(Q, B.H, B.initial))
                Q[12] = x
                self.assertEqual(read(Q, B.H, B.initial)[:2], (95, False))

    def test_three_forced_replacement_addresses(self):
        P, L = sources()
        for F in L:
            B = Routes(P, F)
            U = {m for m in B.H.values() if not m & ~B.initial}
            M = {x: {m for m in U if m >> x & 1} for x in [89, 157, 184]}
            for i, j in combinations(M, 2):
                self.assertFalse((M[i] & M[j]) - {B.H[P[32]]})
            self.assertEqual(M[184], {bits(184), B.H[P[32]]})
            self.assertEqual(M[89], {bits(89), B.H[P[31]]})
            arrivals = U - {B.H[P[31]], B.H[P[32]]}
            for group in M.values():
                self.assertFalse(any(m & 1 for m in group & arrivals))

    def test_two_indistinguishable_prefixes(self):
        P, L = sources()
        B = Routes(P, L[0])
        _, long, short = past(56, "gateproof")[0]["gate"]["traces"]
        for route, t, answer in [(long, 8, False), (short, 3, True)]:
            Q = P[:]
            for h, v, *_ in route[:t]:
                Q[h] = v
            self.assertEqual(read(Q, B.H, B.initial), (95, False, 71))
            Q[65] = P[12]
            self.assertEqual(read(Q, B.H, B.initial), (95, answer, 65))
