"""Decode the shared commands on every weighted client, then check every tariff."""

import unittest
from fractions import Fraction
from itertools import pairwise

from composition.fiftyfour._writecost import bases, costs, junction, legs, placement
from composition.fiftyfour.common import past
from composition.fiftysix.earlysplit import labels, total


def direct(c, h, Q, groups, sorted_rule, paths, alone=False):
    charges = 0
    for (s, U, V), entries, word, target in zip(legs(c), groups, paths, Q, strict=True):
        n = U.shape[-1]
        catalogue = bases(n)[0]
        for j, count in entries:
            state = list(catalogue[j])
            for action in word:
                a, b = junction(n)[0][action]
                z = sorted(state)
                j = catalogue.index(tuple(z))
                writes = int(
                    U[h, j, :, z.index(state[b])].sum()
                    + V[h, j, z.index(state[a])].sum()
                )
                charges += writes * count
                state[a] ^= state[b]
                if sorted_rule:
                    state.sort()
            j = catalogue.index(tuple(sorted(state)))
            if alone:
                assert j == target
            charges += int(costs(c)[s][0][h, j, target]) * count
    return charges


class Dates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = [r for r in past(54, "splitduals")["cases"] if r["dual"]]
        cls.data = past(56, "earlysplit")

    def test_physical(self):
        for row, R in zip(self.old, self.data, strict=True):
            c = tuple(map(int, row["corners"]))
            s = row["dual"]["groups"]
            goals = placement(c)
            for info in R["prices"]:
                h = info["frame"]
                for key in ("sorted", "fixed"):
                    A = info[key]
                    for d, (price, i, words) in enumerate(A["dated"]):
                        self.assertEqual(d, sum(map(len, words)))
                        self.assertEqual(
                            price, direct(c, h, goals[i], s, key == "sorted", words)
                        )
                    if A["permanent"]:
                        price, n, i, words = A["permanent"]
                        self.assertEqual(n, sum(map(len, words)))
                        self.assertEqual(
                            price,
                            direct(c, h, goals[i], s, key == "sorted", words, True),
                        )
                    for r, (offset, start, i, words, (j, k, x, y)) in enumerate(
                        A["rays"]
                    ):
                        self.assertEqual(start % 2, r)
                        for copies in (0, 1, 7):
                            P = words.copy()
                            P[j] = P[j][:k] + [x, y] * copies + P[j][k:]
                            price = offset + A["slope"] * (start + 2 * copies)
                            self.assertEqual(
                                price, direct(c, h, goals[i], s, key == "sorted", P)
                            )

    def test_hulls(self):
        for R in self.data:
            for info in R["prices"]:
                for key in ("sorted", "fixed"):
                    A = info[key]
                    F = [v for v, i, p in A["dated"]]
                    for d, table in enumerate(A["dates"] + [A["tariff"]]):
                        points = sorted(
                            {Fraction(0)}
                            | {
                                Fraction(F[j] - F[k], j - k)
                                for j in range(1, d + 1)
                                for k in range(j)
                            }
                        )
                        for rate in [
                            *points,
                            points[-1] + 1,
                            *[(a + b) / 2 for a, b in pairwise(points)],
                        ]:
                            fees = [
                                v + (d - j) * rate for j, v in enumerate(F[: d + 1])
                            ]
                            valid = [
                                j
                                for j, a, b in table
                                if Fraction(a) <= rate
                                and (b is None or rate <= Fraction(b))
                            ]
                            self.assertEqual(
                                valid, [i for i, t in enumerate(fees) if t == min(fees)]
                            )

    def test_later_dates(self):
        L, G, h = labels(self.old[-1], 1)
        self.assertEqual(h, 4)
        prices = total(L, G, 19)
        self.assertEqual(
            [x[0] for x in prices[6:]], [496 + 36 * d for d in range(6, 20)]
        )
