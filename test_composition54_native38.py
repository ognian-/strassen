from collections import Counter
from unittest import TestCase

from composition.fiftyfour.common import past


class TestLaterCohort(TestCase):
    def test_native(self):
        T = past(54, "native38")
        self.assertEqual((T["keys"], T["seeds"]), (1320, 440))
        self.assertEqual(sum(r[3] for r in T["checks"]), 33)
        self.assertEqual(len({t[2] for t in T["checks"]}), 40)
        A = T["rows"]
        for value, h, k, bills, R in T["payments"]:
            costs = []
            for (name, *_, t), r in zip(A, R, strict=True):
                x = t[0]
                self.assertEqual([x[1], x[5], x[-1][0], x[-1][1]], [2, 1, 1, x[3] - 2])
                p = 2 * value - x[3] - 1
                accept = int(x[3] - 2 <= h)
                self.assertEqual(
                    r[:6],
                    [name, p, accept, accept, p * accept - 1, p * accept - 1 - accept],
                )
                costs.append(r[1:])
            self.assertEqual([sum(v) for v in zip(*costs)], bills)

    def test_prices(self):
        T = past(54, "native38")
        old = past(54, "founders")
        for A, sets in zip(
            [*[t["rows"] for t in old["cohorts"]], T["rows"]], T["uses"], strict=True
        ):
            for R, (n, h, base, exact, methods, best) in zip(
                (A, A[:32], A[32:]), sets, strict=True
            ):
                Z = Counter(x[-1][0][3] + 1 for x in R)
                self.assertEqual(n, len(R))
                self.assertEqual(h, sum(v for x, v in Z.items() if x >= 18))
                gain = sum((18 - x) * v for x, v in Z.items() if x <= 17)
                common = sum(
                    max(sum((r - x) * v for x, v in Z.items()), 0)
                    for r in (12, 18, 20, 24)
                )
                self.assertEqual(common, base)
                self.assertEqual(
                    exact,
                    gain + sum((max(20 - x, 0) + 24 - x) * v for x, v in Z.items()),
                )
                self.assertTrue(best)
                for name, p, r, b, k in methods:
                    if k:
                        self.assertGreater((p - base) * k, r + b)
                        self.assertLessEqual((p - base) * (k - 1), r + b)
        n, h, base, exact, M, B = T["uses"][-1][0]
        self.assertEqual([n, h, base, exact, B[0][0]], [40, 9, 401, 434, 8])
        self.assertEqual([r[-1] for r in M], [3, 4, 3, 3])
