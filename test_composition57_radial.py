"""Independent finite rights and a direct check of the public-radius allowance."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven import enlarged, postponed, rights
from composition.fortyseven.common import past
from composition.lv_pilot.radius import path, word


def backwards(line, B, initial, closed):
    unions = [(-B, B)]
    for k in range(len(line) - 2, -1, -1):
        a, b = line[k : k + 2]
        bound = B if k else initial
        options = []
        for u, v in unions:
            for d in range(-4, 5):
                if (d + 3 * a - 2 * b) % 4:
                    continue
                x, y = max(-bound, 2 * (u - d) / 3), min(bound, 2 * (v - d) / 3)
                if x < y or (closed and x == y):
                    options.append((x, y))
        unions = options
    return bool(unions)


class Radius(TestCase):
    def test_rounding(self):
        record = rights.census([(4, 3, 3), (5, 3, 3)])
        for k in (4, 5):
            B = Q(k, 4)
            bank = defaultdict(set)
            for w in product(range(4), repeat=6):
                if backwards(w, B, B, False):
                    bank[w[:3]].add(w[3:])
            self.assertEqual(len(bank), record[str(k)][2][1])
            for i in range(1, 4):
                family = {frozenset(x[:i] for x in t) for t in bank.values()}
                self.assertEqual(len(family), record[str(k)][2][i + 3])

    def test_first_gate(self):
        for B, closed in product((Q(1), Q(5, 4)), (True, False)):
            for line in product(range(4), repeat=4):
                self.assertEqual(
                    bool(enlarged.steps(line, B, closed)[-1]),
                    backwards(line, B, Q(1), closed),
                )

    def test_contact(self):
        old = past(56, "radialjoins")["assignment"]
        level, t = enlarged.optimum(old)
        self.assertEqual(level, Q(6994, 6817))
        self.assertEqual(t["sharp"], [38, 46])
        row = t["symbols"]
        x = tuple(map(Q, t["error"]))
        self.assertTrue(all(v is None or v == y for v, y in zip(old, row, strict=True)))
        self.assertLess(abs(x[0]), 1)
        for j in range(len(x) - 1):
            self.assertLessEqual(abs(x[j + 1]), level)
            self.assertEqual(
                (2 * x[j + 1] - 3 * x[j] - 4 * row[j + 1] + 6 * row[j]) % 8,
                0,
            )
        # All choices from the earlier question, now enforcing the true initial cell.
        self.assertFalse(enlarged.steps(old, level - Q(1, 10**30), True)[-1])

    def test_clock(self):
        for k in range(1, 4):
            w = (0,) * 4 + (0, 1) * k
            _, _, entries = postponed.records(w)
            self.assertEqual(entries, postponed.records(w, True)[2])
            for _, n in entries:
                self.assertEqual(word(n, len(w)), w)
                x = list(path(n, len(w)))
                y = list(path(n, len(w) + k, True))
                self.assertEqual(y[:5] + y[7::3], x[:5] + x[6::2])
