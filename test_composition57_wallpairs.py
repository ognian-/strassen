"""Replay the three-block controls independently at the supplied fixed walls."""

import unittest
from itertools import combinations

from sympy import Matrix

from composition.fiftyseven import _hills as H
from composition.fortyseven.common import past


class TestFamily(unittest.TestCase):
    def test_calendar(self):
        for rec in past(57, "wallpairs")["physical"]:
            m = rec["m"]
            R = rec["R"]
            columns = [tuple(x) for x in rec["keys"]]
            self.assertEqual(len(columns), round((m - 6) ** 2 / 12))
            self.assertEqual(rec["gates"], list(range(2, m - 1)))
            matrix = []
            for _, _, invert, mask, entries, w in rec["events"]:
                p = list(range(2 * m))
                height = 0
                reads = []
                for date, i in enumerate(w + w[::-1], 1):
                    self.assertTrue(2 <= i % m <= m - 2)
                    height += 1 if p[i] < p[i + 1] else -1
                    p[i], p[i + 1] = p[i + 1], p[i]
                    if height < R:
                        continue
                    current = (p + p)[i + 1 : i + 1 + m]
                    if date == len(w):
                        self.assertEqual(height, R + 1 + int(invert is not None))
                        self.assertEqual(
                            sum(1 << ((m - x) % (2 * m)) for x in current), mask
                        )
                        v = {tuple(k): a for k, a in entries}
                        matrix.append([v.get(x, 0) for x in columns])
                    if m <= 16:
                        row = H.true_row(m, sum(1 << j for j in current))
                        if H.signed(row):
                            reads.append(date)
                    elif date != len(w):
                        blocked = sum(
                            p[j] > p[j + 1] and (i - j) % m != 0
                            for j in range(len(p) - 1)
                        )
                        self.assertLess(height - blocked, R)
                self.assertEqual(height, 0)
                self.assertEqual(p, sorted(p))
                if m <= 16:
                    self.assertEqual(reads, [len(w)])
            self.assertTrue(all(sum(row) % 2 == 0 for row in matrix))
            self.assertEqual(abs(Matrix(matrix).det(method="domain-ge")), 2)

    def test_zero_sum(self):
        for m in (10, 12, 16, 24):
            for i, j in combinations(range(m), 2):
                counts = {}
                for k in range(m):
                    a, x = H.entry(m, i, j, k)
                    counts[a] = counts.get(a, 0) + x
                self.assertFalse(any(counts.values()))

    def test_classes(self):
        data = past(57, "wallpairs")
        for r in data["near"]:
            types = r["types"]
            self.assertEqual(sum(size * n for size, _, n in types), r["rank"])
            self.assertLessEqual(max(size for size, _, n in types), 4)
            self.assertEqual(bool(r["example"]), r["m"] >= 18)
        for m, d, _, edges in data["growing"]:
            self.assertEqual(len(edges), d)
            self.assertEqual(d, len(H.keys(m)))
            signs = {}
            for x, y, i, j, t in edges:
                x, y = tuple(x), tuple(y)
                _, u = H.panel(m, i, j)
                _, v = H.panel(m, i, j, t)
                self.assertEqual(sum(u.values()) % 2, 0)
                self.assertEqual(sum(v.values()) % 2, 0)
                u.update(v)
                self.assertEqual(H.signed(u), ((x, 1), (y, 1)))
                signs[x, y] = 1
            g = (0, 3, m - 9)
            a, b = (0, 4, m - 10), (1, 3, m - 10)
            self.assertTrue(all(k in signs for k in ((g, a), (g, b), (a, b))))
