"""Independent recurrence, peak witnesses, and replay for two successive cuts."""

from collections import Counter
from functools import cache
from itertools import product
from unittest import TestCase

from composition.fiftyfour._dear import contest, light, plateau
from composition.fiftyfour._tariff import case
from composition.fiftyfour._trinity import Triple
from composition.fiftyfour.common import past
from composition.fiftythree._serial import compose, graph


def table(q, e, z, U):
    @cache
    def solve(a, b):
        if b < 0:
            return -9 * a * U
        if a < 0:
            return 0
        A, B = solve(a, b - 1), solve(a - 1, b)
        return min(max(q + e + A, B, 0), max(q + A, q + B, z))

    return solve


class MarkFees(TestCase):
    def test_long_duels(self):
        self.assertEqual(contest(2, 0, 39, 10, 1), 21)
        for U in (1, 9):
            for q in (7 * U + 1, 10 * U, 15 * U + 4):
                for e in (1, 2 * U, 9 * U, 10 * U + 1, 5 * q, 10 * q + 1):
                    for z in (0, q - 1, q, q + 1, q + 4 * U):
                        f = table(q, e, z, U)
                        r = min(e, max(0, z - q))
                        L = plateau(e, q, r, U)
                        self.assertEqual(
                            L,
                            max(
                                min(k * q + r, e - 9 * k * U)
                                for k in range(e // (9 * U) + 2)
                            ),
                        )
                        for a, b in product(range(13), repeat=2):
                            self.assertEqual(
                                f(a, b), (b + 1) * q + min(a * q + r, b * e + L)
                            )
                            if not z:
                                self.assertEqual(f(a, b), contest(a, b, q + e, q, U))

    def test_peak_and_controls(self):
        for i in [*range(1, 10), 20, 50, 100, 1000, 10000]:
            U = 3 * i + 1
            P = (16 * U + 1, 10 * U + 2, 12 * U)
            key, price = case(i, P, 3, U)
            self.assertEqual(key, "core")
            self.assertEqual(price, [(62 + 25 * i) * U + j for j in (2, 3)])
            if i <= 4:
                _, S, H, _ = compose(graph(i, True), graph(0, True), P, 3, unit=U)
                self.assertEqual([S[-1], H[-1]], price)
        D = past(54, "thirdcone")
        self.assertEqual(D["peak"], ["3/10", "1/10"])
        self.assertEqual(D["base"], 137)
        for i, size, n, R, peaks in past(54, "feereplay"):
            self.assertEqual(sum(r[1] for r in R), n)
            self.assertGreater(size, 1)
            for key, _, (row, S, H, values) in R:
                p, u, v, d, U = row
                k, T = case(i, (p, u, v), d, U)
                self.assertEqual([k, len(values), int(H > S)], key)
                self.assertEqual(H, min(values))
                if T is not None:
                    self.assertEqual(T, [S, H])
            for row, S, H in peaks:
                self.assertEqual((H - S) * (3 * i + 1), row[-1])

    def test_early_columns(self):
        self.assertEqual(
            [max(v) for _, v in light(4, 1013, 420, 54, 60)], [445, 445, 442, 449, 456]
        )
        _, S, H, _ = compose(
            graph(4, True), graph(0, True), (1013, 0, 1193), 54, unit=60
        )
        self.assertEqual(S[-1], H[-1])
        self.assertEqual(H[-1] - 113 * 60 - 3 * 1013, 442)
        groups = past(54, "columnbets")
        self.assertEqual([r[0] for r in groups], list(range(1, 7)))
        self.assertGreater(groups[3][3], 0)
        for i, n, L, better, sample in groups:
            self.assertEqual(n, sum(r[1] for r in L))
            for (key, first, multiple), _, (row, S, winners) in L:
                p, u, v, d, U = row
                self.assertEqual((key, [S, S]), case(i, (p, u, v), d, U))
                self.assertEqual((first, multiple), (winners[0], int(len(winners) > 1)))

    def test_frontiers(self):
        logs = past(54, "markpairs")
        self.assertEqual(
            [r[3][0][2] for r in logs], [[622, 622, 622, 621], [1116, 1109, 1109, 1109]]
        )
        for P, d, U, R in logs:
            for code, reset, T, logs_at_cut in R:
                self.assertEqual(T, [min(l[0] for l in L) for L in logs_at_cut])
                self.assertEqual(Triple(P, d, U, True).solve(code, reset), T)
                if reset or code[0] == 0:
                    self.assertEqual(len(set(T)), 1)
        C = Counter()
        for P, d, U, anon, L, R in past(54, "threegames"):
            self.assertEqual(len(R), 27)
            for code, B, A in R:
                for h, r, l, s in (B, A):
                    self.assertGreaterEqual(h, max(l, r))
                    self.assertLessEqual(s, min(l, r))
                    if not d:
                        self.assertEqual(h, s)
                if anon and d:
                    h, r, l, s = B
                    C[(l + r > h + s) - (l + r < h + s)] += 1
        self.assertEqual(C, {-1: 17, 0: 274, 1: 6})
