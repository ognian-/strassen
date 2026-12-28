"""Reissue every published branch, including an unseen symbol and bad side keys."""

import functools
import operator
import unittest
from itertools import combinations

from composition.fortyseven.common import past


class Exchange(unittest.TestCase):
    def test_exact(self):
        for lane, rev, need, k, addr, mismatch, fixed, signs, side, trials in past(
            56, "sidebanks"
        )["orders"]:
            self.assertEqual(need, ((2713, 2809), (10041, 10073))[lane][rev])
            self.assertEqual(fixed, ["reject" if rev else "ok"] * 28)
            for test, h in enumerate(trials):
                X = h["keys"]
                order = functools.reduce(operator.iadd, h["fixed"][0], [])
                width, depth = h["minimum"]
                self.assertEqual(width, len(set(order)))
                self.assertEqual(
                    (width, depth), (9, 5) if not test and not lane else (6, 4)
                )
                for i, j in combinations(range(28), 2):
                    distance = sum(a != b for a, b in zip(X[i], X[j], strict=True))
                    self.assertTrue(signs[i] == signs[j] or distance >= 3)
                    self.assertTrue(side[i] == side[j] or distance == width)
                table = {(c, s, u): j for c, s, u, j in h["program"]}
                answers = []

                def visit(
                    path, X=X, depth=depth, signs=signs, table=table, answers=answers
                ):
                    distances = [sum(row[k] != v for k, v in path) for row in X]
                    clean = sum(1 << i for i, d in enumerate(distances) if not d)
                    spent = sum(1 << i for i, d in enumerate(distances) if d == 1)
                    if not (clean | spent):
                        return
                    key = (clean, spent, sum(1 << j for j, v in path))
                    possible = {signs[i] for i, d in enumerate(distances) if d <= 1}
                    if len(possible) == 1:
                        self.assertNotIn(key, table)
                        answers.append(
                            (len(path), clean.bit_count(), spent.bit_count())
                        )
                        return
                    j = table[key]
                    self.assertNotIn(j, [k for k, _ in path])
                    self.assertLess(len(path), depth)
                    for x in {-1, *[row[j] for row in X]}:
                        visit([*path, (j, x)])

                visit([])
                self.assertEqual(max(t[0] for t in answers), depth)
                self.assertEqual(sum(t[1] for t in answers), 28)
                self.assertEqual(
                    sum(t[2] for t in answers),
                    sum(n for _, err, n in h["branches"] if err),
                )

    def test_cold(self):
        for lane, rev, need, fees in past(56, "sidebill")["orders"]:
            for rows, trials in fees:
                for (online, archive, survey), pair in trials:
                    for col, (gain, common, edge, first, allin) in enumerate(pair):
                        self.assertEqual(sum(max(0, r[col]) for r in rows), gain)
                        self.assertEqual(max(0, sum(r[col] for r in rows)), common)
                        self.assertEqual(edge, gain - common - len(rows) * online)
                        self.assertTrue((first - 1) * edge <= archive < first * edge)
                        self.assertTrue(
                            (allin - 1) * edge <= archive + survey < allin * edge
                        )

    def test_capacity(self):
        for _, n, lanes in past(56, "tripleclock"):
            for count, observed, use, lo, hi, tapes in lanes:
                self.assertEqual(tapes[1], tapes[5])
                self.assertEqual(use, int(observed <= 128))
                for cap, allocated, rows in zip(
                    (262144, 1048576), (lo, hi), tapes[3:5], strict=True
                ):
                    self.assertLessEqual(8 * allocated + 2058 + 5 * count, cap)
                    self.assertEqual(len(rows), n - 22)
                    written = 0
                    for a, b, c in zip(rows, tapes[0], tapes[2], strict=True):
                        self.assertEqual(a[4], written)
                        self.assertEqual(a[-2:], b[-2:])
                        self.assertEqual(a[0] + a[4], c[0])
                        written += a[3]
                    self.assertLessEqual(written, allocated)
