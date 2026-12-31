"""One bit on the last exposure and the cost of making every request fixed."""

from collections import Counter
from itertools import combinations, pairwise
from unittest import TestCase

import numpy as np

from composition.fiftyseven.movement import read
from composition.sixty.movement_clashes import best, load
from composition.sixty.movement_fifteen import W, allrows
from composition.sixty.movement_phase import DIRS, RIVALS, area, quartet


class Fixed(TestCase):
    @classmethod
    def setUpClass(cls):
        M = quartet()
        cls.Q = [[area(m, p, 13) for m in M] for p in DIRS]
        cls.C = [[r[i] * pow(r[j], -1, 13) % 13 for i, j in RIVALS] for r in cls.Q]

    def test_constant(self):
        D = read("movement_clashes", 60)
        self.assertEqual(len(D["classes"][0]), 7)
        for j, G in enumerate(D["classes"]):
            self.assertEqual(sorted(x for s in G for x in s), list(range(14)))
            self.assertLessEqual(max(map(len, G)), 2)
            for s in G:
                self.assertEqual(len({self.C[x][j] for x in s}), 1)
        for t in range(100):
            n = D["constant_through_99"][t]
            self.assertEqual(n, best(t))
            self.assertGreaterEqual(load(n - t - 1), n)
            self.assertTrue(all(load(m - t - 1) < m for m in range(t + 1, n)))

    def test_thirteen(self):
        D = read("movement_clashes", 60)
        win, a, b = D["trials"]
        self.assertEqual([sum(v["visits"]) for v in [a, b]], [36075, 4933])
        self.assertEqual([a["word"], b["word"]], [[], []])
        for j in range(6):
            row = [self.C[p][j] for p in win["word"]]
            for P in combinations(row, 5):
                self.assertGreaterEqual(sum(u != v for u, v in pairwise(P)), 3)

    def test_final(self):
        d = read("movement_fifteen", 60)
        self.assertEqual(len(d["intervals"]), 6)
        self.assertEqual(d["word"], [*W, 2])
        # Regenerate normalized dangerous prefixes. Verify with a different
        # recurrence that optimizes the number of lies at each fixed gain.
        data = sorted(set(allrows(self.C, self.Q, Counter())))
        self.assertEqual(len(data), 8816)
        Y = np.asarray(data, dtype=np.int16)
        G = np.arange(1, 13, dtype=np.int16)
        answers = np.zeros((4, len(data), 12), dtype=bool)
        for i in range(4):
            penalty = np.zeros((3, len(data), 12), dtype=np.int8)
            for k, p in enumerate(W):
                delta = Y[:, k, None] != (G * self.Q[p][i] % 13)
                penalty[1:] = np.minimum(
                    penalty[1:], penalty[:2].min(axis=2, keepdims=True)
                )
                penalty += delta[None, :, :]
            answers[i] = (
                (penalty[-1] <= 4)
                | (penalty[-1].min(axis=1, keepdims=True) <= 3)
                | (penalty[-2].min(axis=1, keepdims=True) <= 4)
            )
        for p, n, w in d["last"]:
            target = np.zeros((len(data), 12), dtype=np.uint8)
            for i in range(4):
                target[:, G * self.Q[p][i] % 13 - 1] += answers[i]
            rows = np.flatnonzero((target > 1).any(axis=1))
            self.assertEqual(len(rows), n)
            self.assertEqual(list(data[rows[0]]) if n else None, w)
        self.assertEqual([p for p, n, _ in d["last"] if not n], [9, 10])

    def test_elementary_and_pure(self):
        from composition.fiftynine.closures import matrix

        self.assertEqual(matrix("aba"), matrix("bab"))
        self.assertEqual(matrix("aabbaa"), (-3, -4, -2, -3))
        self.assertEqual(matrix("bbaabb"), (-3, 2, 4, -3))
