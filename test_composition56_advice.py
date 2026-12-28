"""Independent cost intervals from monotone bounds on the second restart."""

import json
from itertools import accumulate, combinations
from pathlib import Path
from unittest import TestCase

from composition.liv_pilot.chronology import replay

R = json.loads((Path(__file__).parent / "artifacts/campaign56/advice.json").read_text())


def acceptable(P, h, k, w):
    rows = []
    for i in range(h - 1):
        a = P[k] if i >= k else 0
        v = P[i] - a
        q = P[h - 1]
        costs = [
            v + max(0 if t <= i + 1 else P[t - 1] - a, q - P[min(t, h - 1)])
            for t in range(i, h + 1)
        ]
        rows.append(costs)
    bound = max(sorted(c)[w] for c in rows)
    limits = []
    for i, c in enumerate(rows):
        good = [j + i for j, t in enumerate(c) if t <= bound]
        assert good == list(range(min(good), max(good) + 1))
        limits.append((min(good), max(good) - w))
    return bound, limits


class TestAdvice(TestCase):
    def test_plans(self):
        _, _, W, _ = replay(40960)
        for pop in R["policy"]:
            o, h, k = pop["offset"], pop["h"], pop["frozen"]
            for row in pop["actions"]:
                checks = [
                    acceptable(
                        list(accumulate(W[j : j + h], initial=0)), h, k, row["missing"]
                    )
                    for j in range(o, o + 16384, 128)
                ]
                self.assertEqual(sum(m for m, _ in checks), row["sum"])
                self.assertEqual(
                    sorted(x for group, q in row["plans"] for x in group),
                    list(range(128)),
                )
                for group, q in row["plans"]:
                    self.assertEqual(len(q), h - 1)
                    self.assertTrue(
                        all(
                            a <= x <= b
                            for j in group
                            for (a, b), x in zip(checks[j][1], q, strict=True)
                        )
                    )
                self.assertEqual(len(row["clique"]), len(row["plans"]))
                for i, j in combinations(row["clique"], 2):
                    self.assertTrue(
                        any(
                            b < c or d < a
                            for (a, b), (c, d) in zip(
                                checks[i][1], checks[j][1], strict=True
                            )
                        )
                    )

    def test_direct_witness(self):
        from math import isqrt

        for ordinary, n, target in R["join"]:
            self.assertEqual(n % 16, 0)
            radii = [(isqrt((n >> j) - 2) + 1) // 2 for j in range(5)]
            self.assertEqual([x % 4 for x in radii], target)
            self.assertEqual([target[-1], *target[:-1]], [3, 2, 1, 3, 0])
