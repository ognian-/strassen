"""Independent tests for the reflection sector and motion bounds."""

import unittest
from collections import Counter, deque
from itertools import combinations

from sympy import Matrix

from composition.fiftyfive import oddmotion as o


class Orientation(unittest.TestCase):
    def test_reverse_scan(self):
        for m in range(3, 8):
            for M in o.diagrams(m):
                for c in range(2 * m):
                    v = o.nearest(M, c)
                    q = deque()
                    pairs = []
                    for d in range(m + 1):
                        for sign in [1, -1] if 0 < d < m else [1]:
                            x = (c + d * sign) % (2 * m)
                            if x in v:
                                (q.append if sign == 1 else q.appendleft)(x)
                            else:
                                y = q.pop() if sign == 1 else q.popleft()
                                pairs.append(tuple(sorted((x, y))))
                    self.assertFalse(q)
                    self.assertEqual(M, tuple(sorted(pairs)))

    def test_median_charge(self):
        for m in range(3, 7):
            n = m * 2
            for t in combinations(range(n), m):
                cost = (
                    min(sum(min((i - c) % n, (c - i) % n) for i in t) for c in range(n))
                    - m * m // 4
                )
                self.assertEqual(
                    cost,
                    min(
                        len(o.arrange(tuple(sorted((i + s) % n for i in t)))[2])
                        for s in range(n)
                    ),
                )

    def test_chart(self):
        for m in range(3, 7):
            coords, C, _, s = o.rows(m)
            g = Matrix(
                [[o.expand(M).get(o.mask(t), 0) for t in coords] for M in o.diagrams(m)]
            )
            self.assertEqual(s, o.smith(g * Matrix(C)))
            if m == 4:
                continue
            for i, t in enumerate(coords):
                j = coords.index(tuple(sorted((1 + x) % (2 * m) for x in t)))
                k = coords.index(tuple(2 * m - 1 - x for x in t[::-1]))
                self.assertTrue((C[i] == C[j]).all() and (C[i] == -C[k]).all())
            self.assertEqual(len(o.ROUTES[m]), {3: 1, 5: 5, 6: 3}[m])

    def test_one_prime_pair(self):
        k, t, sign, beta, start, steps = o.witness()
        self.assertEqual((k, t, sign, beta), (4, (0, 2, 3, 5, 7), -1, -256))
        p = list(range(10))
        for x in steps:
            p[x : x + 2] = reversed(p[x : x + 2])
        self.assertEqual(sorted(p[start : start + 5]), list(t))
        self.assertEqual(Counter(x for x, t in o.geometric(5)), Counter([1, 2, 3, 4]))
