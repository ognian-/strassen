"""Audit group decisions and the blackouts on the original receipts."""

import unittest
from itertools import combinations
from math import prod

from composition.fiftyseven.rightsets import read


class PaidGuards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = read("paidguards", 59)

    def test_questions(self):
        D = self.report["temporal"]
        h = tuple(D["sizes"])
        self.assertEqual(sum(prod(c) for c in combinations(h, 6)), D["count"])
        self.assertEqual(D["bits"], 28)
        self.assertTrue(28 <= D["adaptive"] <= D["atomic"])
        tree = {(tuple(t), k, b): action for (t, k, b), action in D["tree"]}
        seen = set()

        def visit(t, k, b):
            self.assertGreaterEqual(b, 0)
            if k == 0 or k == len(t):
                self.assertTrue(k == 0 or sum((x - 1).bit_length() for x in t) <= b)
                return
            if (t, k, b) in seen:
                return
            seen.add((t, k, b))
            i, m = tree[t, k, b]
            self.assertTrue(1 <= m <= t[i])
            r = list(t)
            v = r.pop(i) - m
            visit(tuple(r), k - 1, b - 1 - (m - 1).bit_length())
            if v:
                r.append(v)
            visit(tuple(sorted(r)), k, b - 1)

        visit(h, 6, D["adaptive"])
        self.assertEqual(set(tree), seen)
        self.assertEqual(D["trained"], [6, 0, 2])

    def test_one_unknown(self):
        from functools import cache

        @cache
        def exact(a, b):
            if not min(a, b):
                return (max(a, b) - 1).bit_length()
            return 1 + min(
                max((j - 1).bit_length(), exact(x - j, y))
                for x, y in ((a, b), (b, a))
                for j in range(1, x + 1)
            )

        for m in range(2, 6):
            a, b = 2**m + 1, 2**m - 1
            self.assertEqual(exact(a, b), m + 1)
            fixed = min(
                (x + (1 << (y - 1).bit_length()) - 1).bit_length()
                for x, y in ((a, b), (b, a))
            )
            self.assertEqual(fixed, m + 2)

        def fits(s, b):
            s = list(s)
            for i in reversed(range(b)):
                s.sort()
                s[-1] = max(0, s[-1] - (1 << i))
            return sum(s) <= 1

        sizes = self.report["temporal"]["sizes"]
        for h, depth in ((sizes, 13), (sizes[:6], 8)):
            self.assertFalse(fits(h, depth - 1))
            self.assertTrue(fits(h, depth))

    def test_lag(self):
        for group, kind, cap, values, public, profiles, flags, liquid in self.report[
            "display"
        ]:
            q = [p[0] for p in values]
            self.assertEqual(q, sorted(q))
            self.assertEqual(min(profiles[0][1]), q[-1])
            self.assertEqual(len(public), 9)
            self.assertGreaterEqual(q[1], max(public))
            self.assertEqual(flags, [p <= 5201 * 2000000 for p in q])
            self.assertEqual(liquid, [p[1] <= 600 * 2000000 for p in values])
            self.assertFalse(flags[-1])
        self.assertEqual(self.report["display"][0][3][2][0], 18013968228)


if __name__ == "__main__":
    unittest.main()
