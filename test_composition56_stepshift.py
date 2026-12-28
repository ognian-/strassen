"""Apply the transport records directly to all original two-step queries."""

import unittest
from collections import Counter

from composition.fiftyfive.turnboard import board, certificates
from composition.fiftysix import stepshift
from composition.fortyseven.common import past


class Shift(unittest.TestCase):
    def test_paths(self):
        T, G = board()
        n, _demand, Q, loss = stepshift.residual(certificates(), G, T)
        stepshift.repair(G, Q, loss)
        replies = {}
        seen = Counter()
        for i, d in enumerate(T):
            for j in d:
                for k, name in zip(
                    T[j], (t for t, V in enumerate(Q) if j in V), strict=True
                ):
                    self.assertNotIn((i, name), replies)
                    replies[i, name] = (j, k)
                    seen[i] += 1
        self.assertEqual(max(seen.values()), seen[0])
        self.assertEqual(seen[0], n)
        self.assertEqual(len(replies), past(56, "stepshift")["paths"])

    def test_no_horizon_swap(self):
        T, G = board()
        _n, demand, _Q, loss = stepshift.residual(certificates(), G, T)
        self.assertEqual(loss, Counter({16: 7, 245: 7, 283: 6, 330: 4, 349: 4}))
        self.assertTrue(any(x not in demand and G[x] for x in range(len(G))))
