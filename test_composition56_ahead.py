"""Re-expand the signed rectangle trade and verify actual common centres."""

import unittest
from collections import Counter
from itertools import combinations, product

from composition.fiftyfive import turnboard as lv
from composition.fiftysix import ahead
from composition.fortyseven.common import past


class Delay(unittest.TestCase):
    def test_cells(self):
        D = lv.certificates()
        U = D["joint_sites"]
        T, _ = lv.board()
        R = past(56, "ahead")["delay"]
        A = R["lift"]
        C = [J for J, n in D["cover"]] + [J for x, y, J in ahead.EXTRA]
        tally = Counter()
        for i, j in product(range(len(C)), repeat=2):
            t = sum(A[k][i] * A[(2 * k + 3) % 5][j] for k in range(5))
            for x, y in product(C[i], C[j]):
                tally[x, y] += t
        self.assertEqual(+tally, Counter({tuple(p): 100 for p in R["pairs"]}))
        self.assertFalse(-tally)
        centres = [{i for i, t in enumerate(T) if u in t} for u in U]
        for (x, y), (a, b) in combinations(R["pairs"], 2):
            self.assertFalse(centres[x] & centres[a] and centres[y] & centres[b])
        (x, y), (a, b) = R["deadline"]
        self.assertNotEqual(x, a)
        self.assertTrue(centres[x] & centres[a])
        n, d = R["price"]
        self.assertEqual(189**2 * d - 25 * n, 100)

    def test_blocker(self):
        # A deliberately duplicated obligation and a site invalid as its own cost.
        self.assertEqual(ahead.blocker([3, 5, 3], [0, 0, 0], 0), [6])
        self.assertFalse(ahead.assign([(1, 2), (1, 3)]))
        self.assertTrue(ahead.assign([(1, 2), (3, 2), (2, 3)]))

    def test_joint(self):
        _, G = lv.board()
        K = lv.certificates()
        W = dict(zip(K["joint_sites"], K["dual"], strict=True))
        for I in [(251, 309, 383), (372, 564, 247)]:
            self.assertEqual(sum(W.get(x, 0) for x in I), 5)
            self.assertFalse(any(G[i] >> j & 1 for i, j in combinations(I, 2)))
        q = past(56, "ahead")["larger"]["seven"]
        self.assertEqual(sum(t for k, t in q["unions"]), 11256)
        self.assertEqual(q["paired"], [[251, 59], [372, 1]])
