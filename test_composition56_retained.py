import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftyfour.common import past
from composition.fiftysix import retained as r


class Turnover(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = json.loads(Path("artifacts/campaign56/retained.json").read_text())

    def test_turnover(self):
        # For singleton and two-hit visibility one may union the raw masks
        # only after dropping the clauses redundant on each marked alphabet.
        data = past(54, "priorityclauses")
        masks = [r.expand(p, len(data["marks"])) for p in data["parts"]]
        for mode in r.MODES:
            _, W = r.letters(mode, data, masks)
            for x, y in product((19, 24), repeat=2):
                roles = (
                    [(17, 2, 1)] * 2
                    + [(18, 2, 1)] * 2
                    + [(x, 2, 1), (y, 2, 1)]
                    + [(26, 2, 1)] * 2
                    + [(20, 2, 9)] * 2
                    + [(20, 6, 1), (20, 4, 1)]
                )
                A = [W[t] for t in roles]
                self.assertEqual(len(r.hits(A, 2)), 12)
                for pre in (A, [*A[:10], A[11], A[11]]):
                    J = pre[1:]
                    live = [i + 1 for i, t in enumerate(r.private(J)) if t]
                    self.assertEqual(live, [1, 10] if pre == A else [1])
                    T = [W[6, 2, 9], *J]
                    self.assertEqual(
                        [i for i, t in enumerate(r.private(T)) if t], [0, 1]
                    )

    def test_placements(self):
        raw, sig, active, arrivals = r.alphabets()
        last = 0
        for j, (i, o, m, s, path, c) in enumerate(self.archive["path"]):
            self.assertIn((s, m), arrivals)
            p = list(active[j % 9])
            for u in path:
                p[u], p[u + 1] = p[u + 1], p[u]
            self.assertEqual(tuple(p), raw[i])
            self.assertEqual(sig[i], o)
            self.assertEqual(c - last, len(path))
            last = c
        self.assertEqual(last, 50)

    def test_count(self):
        for m, n, distinct in [("recent", 12500, 152), ("first", 11500, 50)]:
            k = self.archive[m][0]
            self.assertEqual(k[:3], [n, distinct, 32])
            self.assertEqual(len(k[-1]), 74)
            self.assertEqual(sum(r[4] for r in k[-1]), 81180)
