import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import product

import numpy as np

from composition.fiftyfive.polechoice import BITS, code, tables
from composition.fiftyfour.polecuts import SENSORS, labels, lists
from composition.fiftysix.poleprices import evaluator, fit, native, replacements


def all_trees(X, b, S, paid, h):
    if not S or len({b[i] for i in S}) == 1:
        return [(0, 0, 2, None)]
    if h == 0:
        return []
    out = []
    for j in range(len(X)):
        A = tuple(i for i in S if X[j][i] & (1 << (BITS - 1 - paid[j])))
        B = tuple(i for i in S if i not in A)
        q = paid.copy()
        q[j] += 1
        L, R = [all_trees(X, b, T, q, h - 1) for T in (A, B)]
        for (u, v, z, _), (a, d, k, _) in product(L, R):
            out.append(
                (
                    u + a + sum(not b[i] for i in S),
                    v + d + sum(b[i] for i in S),
                    z + k + 7,
                    j,
                )
            )
    return out


class GatePrices(unittest.TestCase):
    def test_reverse_three_digit_erasure(self):
        X = lists(6)
        p = labels(X, 2, 2, 3)[0]
        h = labels(X, 0, 2, 3)[0]
        v = labels(X, 0, 3, 4)[0]
        self.assertEqual(
            [x > y for x, y in zip(h, p, strict=True)], [False] + [True] * 12375
        )
        self.assertEqual(sum(4 - k.bit_length() for k in h[1:]), 12749)
        self.assertEqual([bool(x) for x in h], [bool(x) for x in v])
        Y = [(1,) * (6 - k) + (2,) * k for k in range(7)] + [(12,) * 6]
        for j, k in SENSORS:
            w, _, _ = labels(Y, j, k, 6)
            self.assertEqual(w[0], 0)
            if j:
                self.assertEqual(w[1], 0)
            elif k != 2:
                self.assertLessEqual(w[1], 4)
                self.assertLessEqual(w[1].bit_count(), 1)
            for i in range(1, 4):
                q = w[1 << (3 - i)]
                if (j, k) == (0, 2):
                    self.assertEqual(q, 1 << (6 - i))
                else:
                    self.assertEqual(q >> (6 - i), 0)

    def test_native(self):
        X = np.array(
            [[0, 1, 1, 2, 4, 5], [1, 2, 4, 5, 7, 7], [7, 6, 6, 5, 3, 2]], dtype=np.int64
        ) << (BITS - 3)
        tasks = [
            (h, np.array([i == j for i in range(6)]))
            for j, h in product(range(6), range(1, 4))
        ]
        with evaluator() as exe:
            results = native(exe, X, tasks, 3)
        for (h, b), (_, rows) in zip(tasks, results, strict=True):
            raw = all_trees(X, b, range(6), [0] * 3, h)
            n = Counter((x, y, z) for x, y, z, j in raw)
            expected = {
                k: v
                for k, v in n.items()
                if not any(
                    (a < k[0] or d < k[1]) and a <= k[0] and d <= k[1] and c <= k[2]
                    for a, d, c in n
                )
            }
            self.assertEqual(
                expected, {(x, y, z): count for x, y, z, label, count, s in rows}
            )
            for x, y, z, label, count, s in rows:
                self.assertEqual(
                    set(label), {j for a, d, c, j in raw if (x, y, z) == (a, d, c)}
                )
                self.assertEqual(len(s), z)

    def test_prior(self):
        A = [[62, 25419, 56, [0], 1, "a"], [72, 25396, 47, [11], 2, "b"]]
        _, _, ties, checks = fit(A, 22, 12354, 0, Q(1, 2))
        self.assertEqual(ties[0][0], "61770/62023")
        self.assertEqual(ties[0][1][-1], 3)
        self.assertEqual(checks[0][1], [1])
        self.assertEqual(fit(A, 22, 12354, 20, Q(1, 2))[-1][1][1], [1])
        self.assertEqual(fit(A, 22, 12354, 100, Q(1, 2))[-1][1][1], [0])

    def test_single_address(self):
        R = np.array([[0, 2, 1, 3], [2, 1, 3, 0]], dtype=np.int64) << (BITS - 2)
        A = code([1, 0, 1, 0])
        B = code([0, 1, 0, 1])
        self.assertEqual(
            replacements("10000000001", tables(R, 2), A, B), [[0, 1, 4, [[1, 1]]]]
        )
