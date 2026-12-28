"""Check integer price intervals and chronology with a direct tape evaluator."""

import unittest

from composition.fiftyfour.common import past
from composition.fiftysix.groupfee import MODE, charge, combine, envelope, tally


class Threshold(unittest.TestCase):
    def test_synthetic(self):
        def event(g, n, z):
            return g, n, z, z % 2, z % 2, ((z % 2, 2), (4, 1))

        lines = [event(2, 2, 0), event(4, 4, 0), event(4, 4, 2), event(3, 3, 1)]
        for t in (None, 1, 3):
            p = []
            for h in (1, 2, 3, 4, 7):
                row = tally([lines], h, t)
                p.append([q[0] for q in row])
                self.assertEqual(row[1], charge(lines, 2, 0, t, h))
                self.assertEqual(row[4], charge(lines, 4, 1, t, h))
                self.assertEqual(row[3], row[5])
                self.assertEqual(row[7][0], h * 17)
                paid = combine([row, row])
                self.assertEqual(paid[0][0], 2 * 13 * h)
                self.assertEqual(paid[7][0], 2 * 17 * h + 7)
                self.assertEqual(
                    p[h - 1] if h < 5 else p[4],
                    [
                        a + (h - 1) * (b - a)
                        for a, b in zip(p[0], p[min(1, len(p) - 1)], strict=True)
                    ],
                )

    def test_archive(self):
        data = past(56, "groupfee")
        self.assertEqual([tuple(x) for x in data["modes"]], MODE)
        for row in data["fees"]:
            for P, H in zip(row["prices"], row["optima"], strict=True):
                self.assertEqual(envelope(P), H)
                for x, y, i in H:
                    for h in (x, y or x + 10**10):
                        self.assertEqual(
                            min((a + h * b, j) for j, (a, b) in enumerate(P))[1], i
                        )
            for h, m, n, A, B, C, d, g in row["samples"]:
                V = [[a + h * b for a, b in P] for P in row["prices"]]
                self.assertEqual([min(P) for P in V], [A[0], C[0]])
                self.assertEqual([P[m] for P in V], [A[0], B[0]])
                self.assertEqual(V[1][n], C[0])
                self.assertEqual(d, B[0] - C[0])
                self.assertTrue(0 <= g <= 12)

    def test_population_regret(self):
        from fractions import Fraction as Q

        a, b, c = past(56, "groupfee")["fees"]
        for i in [0, 1]:
            self.assertEqual(
                [j for j in range(len(MODE)) if a["prices"][i][j] != c["prices"][i][j]],
                list(range(11, 65)),
            )
        worst = []
        for row in (a, b, c):
            for h in range(1, 12):
                losses = []
                for P in row["prices"]:
                    prices = [u + v * h for u, v in P]
                    losses.append([x - min(prices) for x in prices])
                offers = set(zip(*losses, strict=True))
                efficient = {
                    (u, v)
                    for u, v in offers
                    if not any(
                        (x, y) != (u, v) and x <= u and y <= v for x, y in offers
                    )
                }
                if row["ttl"] == 1 and 6 <= h <= 10:
                    x, y = 1856 + 6588 * (h - 6), 16551 - 4089 * (h - 6)
                elif row["ttl"] != 1 and h == 3:
                    x, y = 39, 15
                else:
                    self.assertEqual(efficient, {(0, 0)})
                    continue
                self.assertEqual(efficient, {(x, 0), (0, y)})
                worst.append((min(x, y), Q(x * y, x + y)))
        self.assertEqual(max(t[0] for t in worst), 8444)
        self.assertEqual(max(t[1] for t in worst), Q(125862936, 23405))
