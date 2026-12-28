"""Cross-check the structural test by geometry and by independent rank classes."""

import unittest
from collections import Counter
from itertools import combinations

from composition.fiftyfour.common import past
from composition.fiftysix.firstfour import assignments, rule, stable


class FirstFour(unittest.TestCase):
    def test_strata(self):
        for k, expected in enumerate((850, 1109)):
            tests = Counter()
            for a in combinations(range(9), 4):
                group = {
                    tuple(i for i, t in enumerate(w) if t == 2): rule(w, k)
                    for w in assignments(a, 9)
                }
                self.assertEqual(len(group), 10)
                same = len(set(group.values())) == 1
                self.assertEqual(same, stable(a, k))
                for C, x in group.items():
                    if not same:
                        tests[
                            1
                            if all(set(C) & set(D) for D, y in group.items() if y != x)
                            else 2
                        ] += 1
                        continue
                    whole = set(range(9)) - set(C) - set(a)
                    changed = False
                    for i in a:
                        A = whole | {i}
                        z = tuple(0 if t in A else 2 if t in C else 1 for t in range(9))
                        changed |= rule(z, k) != x
                    tests[3 if changed else 0] += 1
            r = past(56, "firstfour")["9"]["strata"][k]
            self.assertEqual(tests[3], expected)
            self.assertEqual(tests[0], len(r[1]))
            self.assertEqual(tests[2], r[0][0][1])
            self.assertEqual(tests[1], r[0][1][1])

    def test_counts(self):
        from math import comb

        for p in (1, 2, 3, 6, 9, 15):
            n = 7 + 2 * p
            for k in (0, 1):
                fails = sum(not stable(t, k) for t in combinations(range(n), 4))
                self.assertEqual(fails, comb(n - 2 - k, 4))
                if p in (1, 2):
                    self.assertEqual(
                        sum(
                            m
                            for d, m in past(56, "firstfour")[str(n)]["changes"]
                            if d[k] > 1
                        ),
                        fails,
                    )

    def test_physical_exceptions(self):
        from composition.fiftyfour._equal import Library

        L = Library(past(54, "shelves"))
        for k, (_, words) in enumerate(past(56, "firstfour")["9"]["strata"]):
            for w in words:
                q = list(map(int, w))
                self.assertEqual(L.evaluate(q)[k][1], (1,))
                q[0], q[2] = q[2], q[0]
                self.assertNotEqual(L.evaluate(q)[k][1], (1,))
