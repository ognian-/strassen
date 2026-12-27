"""Cross-check the metric and service, including the noisy channel cases."""

import json
import unittest
from collections import defaultdict
from itertools import combinations

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.stopaddress import run
from composition.fiftyfive.swapcounts import census
from composition.fiftyfive.swapmetric import minimum
from composition.fiftyfour._equal import Library, dist, graph, relations, sizes, words
from composition.fiftyfour.common import past


class SwapCounts(unittest.TestCase):
    def test_floor(self):
        for n in range(3, 9):
            V = defaultdict(list)
            for w in words(n):
                V[sizes(w)].append((w, relations(w), 0))
            for s, G in V.items():
                D = dist(graph(G), 0)
                self.assertEqual(
                    minimum(s),
                    min(
                        (
                            ((q ^ G[0][1]).bit_count(), D[i])
                            for i, (_, q, _) in enumerate(G)
                            if i
                        ),
                        default=None,
                    ),
                )

    def test_changed(self):
        L = Library(past(54, "shelves"))
        V = [(w, relations(w), L.evaluate(w)) for w in words(7) if sizes(w) == (4, 3)]
        S = census(V)
        self.assertEqual(S[1][0], [((6, 3, 3), 35)])
        self.assertEqual(S[0][0][0], ((6, 3, 3), 31))
        old = json.loads((ARCHIVE / "swapcounts.json").read_text())
        self.assertEqual(sum(r[1] for r in old), 148169)

    def test_channel(self):
        s = run({}, None)
        self.assertEqual(
            json.loads(json.dumps(s)),
            json.loads((ARCHIVE / "stopaddress.json").read_text()),
        )
        for v in s:
            for bill, field in enumerate(["separate", "combined"]):
                for b, T, menu, Q, P, test in v[field]:
                    self.assertLessEqual(len(menu), 1 << b)
                    self.assertLessEqual(test[0], T)
                    for (n, x), (m, y) in combinations(Q, 2):
                        if n == m:
                            self.assertGreaterEqual((x ^ y).bit_count(), 3)
                    for i, (n, x) in enumerate(Q):
                        for j, (m, y) in enumerate(P):
                            if i != j and n == m:
                                self.assertGreater((x ^ y).bit_count(), 1)
