from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from unittest import TestCase

import numpy as np

from composition.fiftyfive.polechoice import (
    adapt,
    code,
    cut,
    fixed,
    readout,
    scan,
    tables,
)


class ExactPrefix(TestCase):
    def test_literal_trees(self):
        W = list(product(range(4), repeat=2))
        R = np.array(W, dtype=np.int64).T << 50
        T = tables(R, 4)
        for rows in [
            (x > y for x, y in W),
            (x != y for x, y in W),
            (x == 0 for x, y in W),
        ]:
            b = np.array(list(rows), dtype=bool)
            X, Y = code(~b), code(b)
            A, _ = adapt(X, Y, T, 4)
            for x, y, z, g in A:
                self.assertEqual(len(g), z)
                self.assertEqual(sum(m for i, d, m in scan(g, T, X, Y)), 16)

            def brute(h, U, l, r, cap, b=b):
                if all(b[i] == b[U[0]] for i in U):
                    return 2
                if cap == 0:
                    return 10**7
                best = 10**7
                for j, k in enumerate([l, r]):
                    if k == 2:
                        continue
                    worst = 7 + sum(
                        brute(
                            h,
                            [i for i in U if (W[i][j] >> (1 - k)) & 1 == v],
                            l + (j == 0),
                            r + (j == 1),
                            cap - 1,
                        )
                        for v in [0, 1]
                    )
                    best = min(best, worst)
                return best

            self.assertEqual(
                min(z for x, y, z, g in A), brute(0, list(range(16)), 0, 0, 4)
            )
            price = [
                path
                for d in range(1, 5)
                for path in combinations_with_replacement(range(2), d)
                if all(
                    any(
                        (W[i][j] >> max(0, 2 - path.count(j)))
                        != (W[k][j] >> max(0, 2 - path.count(j)))
                        for j in range(2)
                    )
                    for i, k in product(range(16), repeat=2)
                    if b[i] != b[k]
                )
            ]
            self.assertEqual(fixed(X, Y, T, 4)[0][0][0], len(price[0]))
            for j, d in enumerate(readout(R, b)):
                if d is not None:
                    self.assertLessEqual(d, 2)
                    self.assertTrue(
                        all(
                            (R[j, i] >> (52 - d)) != (R[j, k] >> (52 - d))
                            for i, k in product(range(16), repeat=2)
                            if b[i] != b[k]
                        )
                    )

    def test_price(self):
        a, b = ((62, 25419, 56), (72, 25396, 47))
        q = Q(cut([a, b], 22, 12354)[0])

        def val(s, t, n):
            x, y, z = s
            return n * ((1 - t) * x / 22 + t * y / 12354) + z

        self.assertEqual(val(a, q, 1) - val(b, q, 1), 9)
        self.assertLess(val(a, Q(1, 2), 100), val(b, Q(1, 2), 100))
        self.assertGreater(val(a, Q(1, 2), 20), val(b, Q(1, 2), 20))
        self.assertGreater(Q(12354, 12376), q)
