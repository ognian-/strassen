import json
import unittest
from itertools import pairwise
from pathlib import Path

from composition.fiftysix import reserved as r


class Returns(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(Path("artifacts/campaign56/reserved.json").read_text())

    def check_path(self, path, S, kind, a, b):
        q, x, t, z, y, u, v = path
        k = 3 - sum(S)
        for before, outsider, paused, after in [(q, x, t, z), (z, y, u, v)]:
            for P in [before, after]:
                self.assertEqual(P[S[0]], P[S[1]])
                self.assertNotEqual(P[k], P[S[0]])
            self.assertNotEqual(outsider[S[0]], outsider[S[1]])
            self.assertEqual(len(set(outsider)), 2)
            self.assertLessEqual(len(r.moves(before, outsider)), a)
            self.assertLessEqual(len(r.moves(paused, after)), b)
            if kind == "joint":
                self.assertEqual(before, paused)
            elif kind in ("busy", "drain"):
                self.assertEqual(outsider, paused)
            else:
                self.assertEqual(len(r.moves(before, paused)), 1)
                self.assertTrue(
                    all(
                        i == j or j == l
                        for i, j, l in zip(before, paused, outsider, strict=True)
                    )
                )
            if kind in ("first", "busy"):
                self.assertFalse(r.moves(before, paused) & r.moves(paused, after))

    def test_reverse(self):
        for S, a, b, paths in self.rows["reverse"]:
            for kind, path in zip(r.KINDS, paths, strict=True):
                works = {"busy": a + b >= 3, "first": b >= 2}.get(kind, True)
                self.assertEqual(bool(path), works)
                if works:
                    self.check_path(path, S, kind, a, b)
                    self.assertLess(sum(set().union(*path) - {4}) + 1, 5)

    def test_receipts(self):
        for req, S, kind, mode, K in self.rows["branches"]:
            for table, path in K:
                self.check_path(path, S, kind, 1, 1)
                q, x, t, z, y, u, v = path
                ledgers = []
                for seq, h, g in [
                    ([q], 1, 0),
                    ([q, x], 1, 1),
                    ([q, t, z], 2, 1),
                    ([q, t, z, y], 2, 2),
                    ([q, t, z, u, v], 2, 2),
                ]:
                    arms = set().union(*seq)
                    amount = sum(arms - {4}) + 1
                    m = sum(i != j for i, j in zip(seq[-1], (2, 3, req), strict=True))
                    moves = [
                        j
                        for p, s in pairwise(seq)
                        for i, j in zip(p, s, strict=True)
                        if i != j
                    ]
                    starts = (4 in q) + sum(
                        4 in s and 4 not in p for p, s in pairwise(seq)
                    )
                    n = {
                        "once": int(4 in arms),
                        "arm": starts,
                        "job": int(4 in q) + moves.count(4),
                    }[mode]
                    ledgers.append((amount, n, m, len(moves), g, h))
                self.assertEqual(
                    sorted(set(map(tuple, table))), list(r.prune(*ledgers))
                )
