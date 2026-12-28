"""Independent event and optimality checks on the two worst actual schedules."""

import json
from itertools import permutations
from pathlib import Path
from unittest import TestCase

from composition.fiftysix import onecell as C

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/onecell.json").read_text()
)


def peak(fee, width):
    p = max(0, max(fee) - width)
    while True:
        backlog = 0
        for f in fee:
            if backlog > p:
                break
            backlog = max(0, backlog + f - p)
            if backlog > width:
                break
        else:
            if not backlog:
                return p
        p += 1


class TestCell(TestCase):
    def test_orders(self):
        for latest, part in enumerate(R["orders"]):
            self.assertEqual(len(part["rows"]), 24)
            for (perm, log, bills), p in zip(
                part["rows"], permutations(range(4)), strict=True
            ):
                self.assertEqual(tuple(perm), p)
                for w, b in enumerate(bills):
                    self.assertEqual(peak([x[2] for x in log], w), b[0])
            self.assertEqual([x[2] for x in part["rows"][0][1]], [0, 0, 4 * latest, 0])

    def test_duals(self):
        clock, age, sizes = C.population()
        self.assertEqual(sizes, R["need"])
        for x, dates in clock.items():
            n = 6 * x + 3
            a = b = 146
            for i in range(146):
                if n == 1:
                    a = min(a, i)
                if n == 5:
                    b = min(b, i)
                n = (3 * n + 1) if n & 1 else n // 2
            self.assertEqual((a, b), dates)
        for latest, part in enumerate(R["orders"]):
            perm, log = part["worst"]
            orders = [
                sorted(clock, key=lambda x, j=j: (clock[x][j], x), reverse=bool(latest))
                for j in range(2)
            ]
            old = dict.fromkeys(clock, 8)
            for d, lost in zip(perm, log, strict=True):
                after, row, moves = C.advance(orders, old, age, sizes, d)
                self.assertEqual([list(m) for m in moves], lost)
                if row[2]:
                    dual = row[-1]
                    for x, k in after.items():
                        g = old[x]
                        self.assertTrue(k == 8 or age[x][k % 2] <= k // 2)
                        for j in range(9):
                            if j == 8 or age[x][j % 2] <= j // 2:
                                delta = (g < 8 and g != j) - (g < 8 and g != k)
                                self.assertLessEqual(dual[j] - dual[k], delta)
                old = after
