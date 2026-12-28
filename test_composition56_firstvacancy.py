"""Reconstruct the owner graph and verify each proposed support set."""

import unittest
from itertools import pairwise

from composition.fiftyfour._borrow import Routes
from composition.fiftysix.firstvacancy import independent
from composition.fiftysix.gateproof import names
from composition.fiftysix.latepacking import MARKED
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


class FirstSupport(unittest.TestCase):
    def test_paid_and_free_contacts(self):
        path = [0, 1, 2]
        self.assertTrue(independent({1}, path, [{0, 1}]))
        self.assertFalse(independent({1}, path, [{0, 1}], ordered=False))
        self.assertFalse(independent({1}, path, [{1, 2}]))
        self.assertFalse(independent({3}, path, [{0, 3}, {3, 1}]))
        self.assertFalse(independent({3, 4}, path, [{3, 4}]))

    def test_path_sets_and_separation(self):
        P, L = sources()
        for g, R in enumerate(past(56, "firstvacancy")):
            B = Routes(P, L[g])
            original = [set(names(B.H[x])) for x in P]
            U = set.union(*original)
            fresh = [
                set(names(m))
                for p, m in B.H.items()
                if p not in P and m & ~B.initial == 0 and m.bit_count() > 1
            ]
            affordable = original + fresh
            adjacent = {
                x: set().union(*(m for m in affordable if x in m)) - {x} for x in U
            }
            start = original[59]
            end = set.union(*original[78:])
            expect = set()
            stack = [(x,) for x in start]
            while stack:
                path = stack.pop()
                if path[-1] in end:
                    expect.add(path)
                    continue
                for y in adjacent[path[-1]] - set(path) - start:
                    if not adjacent[y].intersection(path[:-1]):
                        stack.append((*path, y))
            self.assertEqual(expect, {tuple(z[0]) for z in R["rows"]})
            self.assertEqual(len(expect), 8)
            self.assertEqual(R["minimum"], [101, 106, 108])
            for chain, earlier, baseline, scores, choices in R["rows"]:
                charged = {
                    i for i in range(78) if i != 59 and original[i].intersection(chain)
                }
                self.assertEqual(charged, set(earlier))
                self.assertEqual(baseline, 1 + len(chain) + 2 * len(charged))
                for ordered, C in enumerate(choices):
                    for c in C:
                        positions = {i for i, S in enumerate(original) if c in S}
                        self.assertEqual(len(positions), 1)
                        self.assertTrue(positions <= charged | {59, 78})
                    self.assertFalse(set(C) & {69, 114, 87, 112})
                    self.assertFalse(set(C).intersection(chain, end))
                    edges = [m for m in fresh if m.intersection(C)]
                    self.assertTrue(all(len(m.intersection(C)) == 1 for m in edges))
                    for r, (x, y) in enumerate(pairwise(chain)):
                        # Remove supports first transferred by the end
                        # of this section or earlier in physical time.
                        blocked = set(chain[r + 1 :]) & set(C) if ordered else set()
                        root = {j: j for j in U}
                        for m in edges:
                            if not blocked.isdisjoint(m):
                                continue
                            merge = {root[q] for q in m}
                            if len(merge) > 1:
                                for j in U:
                                    if root[j] in merge:
                                        root[j] = min(merge)
                        self.assertNotEqual(root[x], root[y])
                    self.assertEqual(
                        scores[ordered], len(chain) + len(earlier) + len(C) + 4
                    )

    def test_displaced_late_demand(self):
        P, L = sources()
        for F in L:
            B = Routes(P, F)
            X = set(MARKED)
            self.assertTrue(all(set(names(B.H[p])) <= X for p in P[78:81]))
            self.assertFalse(X.intersection(names(B.H[P[59]])))
            fresh = {
                tuple(names(m))
                for p, m in B.H.items()
                if p not in P and not m & ~B.initial
            }
            self.assertEqual(
                {q for q in fresh if 114 in q and 208 not in q}, {(114,), (69, 114)}
            )
            for h, c in [(79, 87), (80, 112)]:
                self.assertEqual({q for q in fresh if c in q}, {(c,)})
                self.assertEqual(
                    [i for i, p in enumerate(P) if c in names(B.H[p])], [h]
                )
