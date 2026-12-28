"""Small exhaustive cover against the installed-name optimizer and physical bills."""

import unittest
from itertools import product

import numpy as np

from composition.fiftysix.stoplists import leaves, patterns, price
from composition.fortyseven.common import past


class Lists(unittest.TestCase):
    def test_decisions(self):
        self.assertEqual(len(list(patterns())), 15)
        A = np.array([[1] * 6, [0, 0, 1, 1, 0, 1], [1, 1, 0, 0, 0, 1]])
        Z = np.array([[4, 2, 1, 1, 2, 9], [1, 2, 2, 4, 0, 1], [5, 4, 0, 2, 1, 0]])
        D = np.array([(A * v) @ A.T for v in Z])
        cells = list(leaves(D, Z.sum(1)))
        Q = np.array([0, 2, 3])
        R = np.arange(18).reshape(3, 2, 3) % 5
        for paid in (True, False):
            charge = [Q, R] if paid else [None, None]
            got = price(cells, range(3), 17, *charge)
            ans = [10**9] * 4
            for i, j, k in product(range(3), repeat=3):
                values = np.where(A[i], 1 - A[j], 3 - A[k])
                for assigned in product(range(3), repeat=4):
                    v = 17 + sum(Z[assigned[leaf], t] for t, leaf in enumerate(values))
                    if paid:
                        v += Q[i] + R[i, 0, j] + R[i, 1, k]
                    for b in range(len(set(assigned)) - 1, 4):
                        ans[b] = min(ans[b], v)
            self.assertEqual(ans, [row[0] for row in got])

    def test_changed_programs(self):
        z = past(56, "stopnames")
        self.assertEqual(sum(z["patterns"]), 116820)
        self.assertEqual(len(z["changed"]), 32)
        self.assertEqual(sum(v[3] - v[-1] for v in z["changed"]), z["totals"][-1])
        self.assertTrue(all(v[-3] == v[-2] for v in z["changed"]))
        self.assertEqual(sum(v[1] < v[2] for v in z["changed"]), 7)

    def test_old_new(self):
        z = past(56, "stoplists")
        for r, goal in zip(
            z["studies"], ([484, 72, 36, 28], [452, 42, 20, 20]), strict=True
        ):
            self.assertEqual([v[0] for v in r["choices"]], list(goal))
            self.assertTrue(
                all(len(set(a[4])) <= i + 1 for i, a in enumerate(r["choices"]))
            )

    def test_service(self):
        z = past(56, "stopwork")
        self.assertEqual(len(z["names"]), 18)
        for rate, optional, solutions in z["prices"]:
            for v, m, i, j, k, names, use, fees, capacities in solutions:
                self.assertEqual(sum(fees) + rate * sum(capacities), v)
                self.assertEqual(sum(w for w, _ in use), 116820)
                self.assertEqual(
                    len({t for t, (count, _) in zip(names, use, strict=True) if count}),
                    m,
                )
                self.assertTrue(optional or all(t for w, t in use))
                self.assertEqual(
                    fees[-1],
                    116820 * bool(i)
                    + sum(w for p, (w, _) in enumerate(use) if (k if p > 1 else j)),
                )
        costs = z["prices"][1][-1]
        for fee, expected in [(48, 4), (307, 3), (6800, 2), (22500, 1)]:
            self.assertEqual(min((v + fee * m, m) for v, m, *_ in costs)[1], expected)
