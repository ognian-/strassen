"""Global packing and direct physical realizations at peak 96."""

import unittest

from composition.fiftyfour._borrow import Routes
from composition.fiftysix._carried import replay
from composition.fiftysix.gateproof import names
from composition.fiftysix.latepacking import INDEPENDENT, MARKED
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class Charged(unittest.TestCase):
    def test_graph_edge_cannot_stand_alone(self):
        P, L = sources()
        for F in L:
            B = Routes(P, F)
            I = set(INDEPENDENT)
            X = set(MARKED)
            self.assertEqual(len(I), 83)
            self.assertTrue(I.isdisjoint([22, 208]))
            crossing = []
            for q in set(B.H.values()):
                if q & ~B.initial:
                    continue
                A = set(names(q))
                if A & X and A - X:
                    crossing.append(A)
                if 22 not in A:
                    self.assertLessEqual(len(A & I), 1)
            self.assertEqual(crossing, [{22, 208}])
            self.assertTrue(set(names(B.H[P[80]])) <= X)
            self.assertTrue(set(names(B.H[P[59]])).isdisjoint(X))

    def test_each_swap_at_full_price(self):
        P, L = sources()
        for g, F in enumerate(L):
            B = Routes(P, F)
            long = past(56, "cutwitness")[g]["examples"]
            extra = past(56, "latepacking")[g]["path"]
            for i, j, trace, *_ in [*long, [59, 78, extra]]:
                Q = P[:]
                for h, v, *_ in trace:
                    self.assertNotIn(v, Q)
                    Q[h] = v
                Q[i], Q[j] = Q[j], Q[i]
                self.assertEqual(Q, P)
                self.assertEqual(
                    replay(B, [row[:2] for row in trace], True), (96, trace)
                )

    def test_transfer_sees_axis_while_packing_blocks_contact(self):
        for g in [0, 1]:
            i, j, _, v, contact = past(56, "cutwitness")[g]["examples"][0]
            self.assertEqual((i, j, v), (59, 80, 105))
            self.assertEqual(len(contact[0][1]), 38)
            self.assertTrue(all(not r[1] for r in contact[1:]))
            marked = set(MARKED)
            self.assertTrue(22 in marked and 208 not in marked)
            self.assertEqual(past(56, "latepacking")[g]["charged"][0], 101)
