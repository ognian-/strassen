"""Reconstruct service branches and independent interval tests."""

import json
import unittest
from fractions import Fraction as Q
from itertools import pairwise, product

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.releasebill import loss, policies


class Release(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = json.loads((ARCHIVE / "releasebill.json").read_text())

    def test_rows(self):
        for req, S, a, b, back, keys in self.s["cases"]:
            if back is not None:
                continue
            actual = [self.s["can_split"][i] for i in keys[2::3]]
            self.assertEqual(
                actual,
                [S == [0, 2] or (req == 3 and S == [0, 1]), True, a + b >= 3, b >= 2],
            )
            for i, k in enumerate(keys):
                if i % 3 != 2:
                    self.assertFalse(self.s["can_split"][k])

    def test_move(self):
        for req, kind, S, a, b, f, mode, tr in self.s["branches"]:
            for p, R, (q, r, t, z), bills, I in tr:
                self.assertEqual(Q(R), 5 + Q(p) + Q(f))
                for u, names in ((q, S), (r, [3 - sum(S)]), (z, S)):
                    for j in names:
                        self.assertEqual(len({(v, i == j) for i, v in enumerate(u)}), 3)
                A = {i for i in range(3) if q[i] != r[i]}
                U = {i for i in range(3) if q[i] != t[i]}
                V = {i for i in range(3) if t[i] != z[i]}
                self.assertLessEqual(len(A), a)
                self.assertLessEqual(len(V), b)
                self.assertTrue(U <= A)
                if kind in ("busy", "first"):
                    self.assertFalse(U & V)
                for path, goal in zip(([q], [q, r], [q, t, z]), bills, strict=True):
                    arms = set().union(*path)
                    use = int(4 in arms)
                    if mode != "once":
                        use = int(4 in q)
                        for x, y in pairwise(path):
                            use += (
                                int(4 in y and 4 not in x)
                                if mode == "arm"
                                else sum(j == 4 and i != 4 for i, j in zip(x, y))
                            )
                    mis = sum(i != j for i, j in zip(path[-1], (2, 3, req)))
                    self.assertEqual(
                        Q(goal), sum(arms - {4}) + 1 + use * Q(p) + mis * Q(f)
                    )
                self.assertEqual(
                    I, [i for i, x in enumerate(bills) if Q(x) == max(map(Q, bills))]
                )

    def test_symbolic(self):
        P = policies(2, (0, 1), "drain", 1, None, "job", 1)
        for p, f, w, h, g in product([Q(0), Q(1, 4), Q(7, 4), Q(3)], repeat=5):
            V = min(max(loss(r, p, f, w, h, g) for r in rows) for rows in P)
            self.assertEqual(V, min(3 + 2 * p + 2 * f, 6 + f) + h + g + 2 * w)
