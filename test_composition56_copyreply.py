"""Independent controls for the branch simulation and cut obstruction."""

import unittest
from fractions import Fraction
from functools import cache
from itertools import combinations

from composition.fiftysix import copyreply as c


class CopyReply(unittest.TestCase):
    def test_scans_optimal(self):
        for m in range(2, 10):
            for s in range(m // 2 + 1):
                wanted = (1 << s) - 1

                @cache
                def optimum(mask, wanted=wanted):
                    if (mask & wanted) in (0, mask):
                        return 0
                    return mask.bit_count() + min(
                        optimum(mask ^ (1 << j))
                        for j in range(mask.bit_length())
                        if mask >> j & 1
                    )

                self.assertEqual(optimum((1 << m) - 1), c.inspections(m, s))

    def test_breakpoints(self):
        for row in c.run({}, {})["proof"]:
            H, n = row["pools"], row["n"]
            T = row["worst"]
            S = row["installation"]
            N = len(list(combinations(range(n), 2)))
            self.assertLess(S + T * H, H * N)
            self.assertEqual(Fraction(row["common"]) * (N - T) * H, S)
            self.assertEqual(Fraction(row["fixed"]) * T * H + S, N * H)
            self.assertLessEqual(S, (N - T) * row["enough"])
            self.assertGreater(S, (N - T) * (row["enough"] - 1))

    def test_global_restrictions(self):
        def cuts(labels):
            B = sorted(labels)
            full = sum(1 << j for j in B)
            return {
                min(D, full ^ D)
                for k in range(1, len(B))
                for U in combinations(B, k)
                if (D := sum(1 << j for j in U))
            }

        for n in range(3, 8):
            for circle in (False, True):
                pairs = 0
                blocked = 0
                for i in range(n):
                    labels = {False: set(), True: set()}
                    for a, b in combinations(range(n), 2):
                        d = b - a
                        labels[i in (a, b)].add(min(d, n - d) if circle else d)
                    masks = [sum(1 << j for j in labels[h]) for h in (False, True)]
                    extensions = {
                        tuple(min(k & m, (~k) & m) for m in masks)
                        for k in cuts(labels[True] | labels[False])
                    }
                    for a in cuts(labels[False]):
                        for b in cuts(labels[True]):
                            pairs += 1
                            blocked += (a, b) not in extensions
                self.assertEqual([pairs, blocked], c.questions(n, circle)[:2])
