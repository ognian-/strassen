"""Independent short history prices for the sequential flag panel."""

from itertools import pairwise, product
from unittest import TestCase

from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationsflags import S, statistics, train


class Flags(TestCase):
    def test_histories(self):
        for e, N, masked in product((1, 3), (6, 7), (False, True)):
            weights = {}
            for n in range(1, N + 1):
                for w0 in product(range(2), repeat=n):
                    w = tuple(int(c != d) for c, d in pairwise(w0)) if masked else w0
                    L = weights.setdefault(w, [0, 0])
                    for j, r in enumerate((0, e)):
                        M = (5 << e) ** N // 5 * (2, 3)[w0[0]]
                        for i, c in enumerate(w0[1:]):
                            d = (3, 2)[w0[i]] << (e - r)
                            M = M // (5 << e) * (d if c != w0[i] else (5 << e) - d)
                        L[j] += M
            M = [(25 * S, 41 * S), (47 * S, 109 * S)]

            def best(w, late, free, M=M, W=weights):
                a, b = W[w]
                end = max(0, *(b * x - a * y for x, y in M))
                if not late:
                    return b * 47 * S if free else end
                return max(
                    end,
                    best((*w, 0), late - 1, free)
                    + best((*w, 1), late - 1, free)
                    - S * (a + b),
                )

            H, D = statistics(2, 3, e, N)
            answers = []
            for granted in (False, True):
                if masked:
                    z = best((), N - 1, granted)
                else:
                    z = sum(best((x,), N - 1, granted) for x in (0, 1))
                answers.append(max(0, z - 2 * S * D))
            self.assertEqual(
                train(H, D, M, masked)[:2],
                [answers[0] // (2 * D) - S - 1, -((-answers[1]) // (2 * D)) - S],
            )

    def test_training(self):
        records = old(61, "calibrationsflags")
        A = [x for r in records for x in r["first"]]
        self.assertEqual(len(A), 72)
        for t, n in enumerate((25, 17)):
            self.assertEqual(sum(r[-1][t][0] > 0 for r in A), n)
            self.assertEqual(sum(r[-1][t][1] < 0 for r in A), 72 - n)
        self.assertTrue(all(r[-1][0][:2] == r[-2][0][:2] for r in A))
        D = {h: z for i, h, t, z in records[0]["dates"]}
        self.assertEqual(
            [min(k for k in D if D[k][i][0] > 0) for i in [0, 1]], [1879, 1884]
        )
        self.assertGreater(D[2235][0][0], 9 * S)
        self.assertGreater(D[2235][1][0], 6 * S)
