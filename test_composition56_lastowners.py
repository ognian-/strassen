"""Small exhaustive controls on temporal component and transfer inequalities."""

import unittest
from itertools import permutations

from composition.fiftyfour._borrow import Routes
from composition.fiftyfour._dates import read
from composition.fiftysix.gateproof import bits
from composition.fiftysix.lastowners import component_dates
from composition.fiftysix.transfercuts import INF, Discounts, Obstacles, contact, tree
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class LastDates(unittest.TestCase):
    def test_components_under_every_edit(self):
        requests = [1, 2, 3, 4, 8, 12, 16, 5 | 32]

        def good(seq):
            seen = 0
            for m in seq:
                if not m & ~seen:
                    return False
                seen |= m
            return seen == 31

        legal = {
            p: component_dates(requests, p)[1]
            for p in permutations(requests, 4)
            if good(p)
        }
        pairs = 0
        for seq, t in legal.items():
            for i, _x in enumerate(seq):
                for v in set(requests) - set(seq):
                    alt = (*seq[:i], v, *seq[i + 1 :])
                    if alt in legal:
                        self.assertEqual(t, legal[alt])
                        pairs += 1
        self.assertGreater(pairs, 0)
        self.assertGreater(len({tuple(z.values()) for z in legal.values()}), 1)

    def test_shortest_toll_counts_union_once(self):
        masks = [{0, 1}, {1, 2, 3}, {2, 3, 4}, {0, 4}, {3, 5}, {1, 4, 5}]
        graph = {x: {y for m in masks if x in m for y in m if y != x} for x in range(7)}
        for charged in range(1 << len(masks)):
            labels = [
                sum(1 << i for i, m in enumerate(masks) if charged >> i & 1 and x in m)
                for x in graph
            ]
            best = tree(graph, labels, {0, 1})
            ds = Discounts(graph, labels, {0, 1})
            for t in range(7):
                reach = []

                def visit(path, q, t=t, labels=labels, reach=reach):
                    h = path[-1]
                    q |= labels[h]
                    if t == h:
                        reach.append(len(path) - 1 + 2 * q.bit_count())
                        return
                    for y in graph[h] - set(path):
                        visit([*path, y], q)

                for seed in range(2):
                    visit([seed], 0)
                self.assertEqual(contact(best, {t}, labels)[0], min(reach, default=INF))

            for i in range(len(masks)):
                discounted = [x & ~(1 << i) for x in labels]
                rerun = tree(graph, discounted, {0, 1})
                for t in range(7):
                    self.assertEqual(
                        ds.contact({t}, i)[0], contact(rerun, {t}, discounted)[0]
                    )

    def test_restoring_the_public_obligation(self):
        P, L = sources()
        B = Routes(P, L[0])
        score = []
        for guard in (False, True):
            barrier = Obstacles(B, guard)
            z, proof = barrier.estimate(12, 65, B.H[P[12]])
            score.append(z)
            self.assertTrue(any(y for x, y in proof if x != INF))
        self.assertEqual(score, [2, 8])
        self.assertEqual(
            Obstacles(Routes(P, L[1]), False).estimate(12, 65, bits(149, 164))[0], 8
        )

    def test_endpoints(self):
        P, L = sources()
        for g, record in enumerate(past(56, "lastowners")):
            B = Routes(P, L[g])
            for (_k, c, d), (i, j, a, b, m) in record["examples"]:
                Q = P[:]
                Q[i], Q[j] = B.final(i, j, (a, b))
                self.assertEqual(read(Q, B.H, B.initial)[0], 95)
                change = False
                for t, _places, ids in record["groups"]:
                    late = max(h for h, x in enumerate(Q) if B.H[x] & bits(*ids))
                    change |= t != late
                self.assertEqual(bool(c or d), change)
