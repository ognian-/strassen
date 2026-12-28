"""Independent prefixes and service perturbations for the physical quote study."""

import unittest
from itertools import product

from composition.fiftysix._menuprofiles import MS, spread, stopcost
from composition.fiftysix.menuclock import CALLS, offer
from composition.fortyseven.common import past


class MenuBills(unittest.TestCase):
    def test_best_common_interval(self):
        for a, b in product([800, 1640, 1940, 2100], repeat=2):
            u, v = spread([a * MS, b * MS], 36)
            self.assertTrue(1619 * MS <= u <= 1979 * MS)
            self.assertEqual(
                v,
                min(
                    max(a - x, b - x, 0) - min(a - x, b - x, 0)
                    for x in range(1619, 1980)
                )
                * MS,
            )
            for s, t in [(1010, 658), (523, 1820), (4300, 5000)]:
                raw = [0, (a - s) * MS, (b - t) * MS]
                ref = [0, u - s * MS, u - t * MS]
                for x, y in zip(raw, ref):
                    self.assertLessEqual(max(raw) - x, max(ref) - y + v)

    def test_expired_pending_bought_even_at_earlier_stop(self):
        program = next(g for g in past(56, "menugame")["modes"]["joint"] if g[0] == 600)
        runs = []
        for i, n in enumerate(CALLS):
            pair = [[n * 100 * MS, n * 50 * MS, MS, 0]] * 2
            runs.append([n, pair, 0, 0 if i == 0 else 35 * MS, 100 * MS])
        exact, early = stopcost(runs, program, False)
        self.assertEqual([x[-1] for x in early], [False] * 9)
        for series, plan in [(exact, program[4]), (early, program[7])]:
            for j, row in enumerate(series, 1):
                advance = (
                    (35 + 40 * plan[j][0].bit_count()) if j < 9 and plan[j][1] else 0
                )
                self.assertEqual(
                    (sum(r[6] for r in plan[:j]) + advance) * MS, row[3] + row[1]
                )
                self.assertEqual(row[3], row[2])
        self.assertTrue(program[4][7][1])
        self.assertNotEqual(offer(7), offer(7, True))
        runs[7][3] += 300 * MS
        exp, _ = stopcost(runs, program, True)
        self.assertFalse(any(z[6] for z in exp[:6]))
        self.assertTrue(all(z[6] for z in exp[6:]))
        self.assertEqual(exp[6][2] - exact[6][2], 300 * MS)

    def test_common_baseline_can_change_the_recommendation(self):
        # Like-for-like trials have different Python costs. A fast
        # native call paired with a slow Python loop can look better.
        s, t = offer(0)
        costs = [[7000, 1000, 1], [5100, 600, 1]]

        def best(values):
            return max(range(3), key=lambda j: values[j])

        paired = [0, *[p - c - l - v for (p, c, l), v in zip(costs, (s, t))]]
        common = [0, *[6050 - c - l - v for (_, c, l), v in zip(costs, (s, t))]]
        self.assertEqual((best(paired), best(common)), (1, 2))
