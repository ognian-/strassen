"""Check both inequalities from the actual words, including forced bytes."""

import json
from fractions import Fraction
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftyfour import _lagproof as liv
from composition.fiftynine.publicgaps import transitions
from composition.fiftyseven._runio import grammar


class TestKnown(TestCase):
    def test_potentials(self):
        positive = (2, 3, 5, 7, 11, 13, 17, 19, 23, 19, 17, 13, 11, 7, 5, 3)
        S, A = grammar(liv.L)
        lower, upper = json.loads((ARCHIVE / "gaplimit.json").read_text())
        for s, R in [(1, lower), (-1, upper)]:
            E = transitions(positive, (0, 3) if s == 1 else (0, 1, 3), False)
            self.assertEqual((R["rise"], R["period"]), (215, 61))
            V, Q = R["potential"]
            self.assertEqual(len(E), len(V))
            strict = 0
            for i, (_, dest, x, charge) in enumerate(E):
                for a, (_, q) in enumerate(S):
                    choices = []
                    hold = []
                    for j, (src, _, y, _) in enumerate(E):
                        if dest != src:
                            continue
                        options = []
                        for k, b in enumerate(A[a]):
                            price = 61 * len(liv.word(q, True, (x,), k))
                            options.append(price + V[j][b])
                            if s == 1 or not x:
                                cost = 61 * len(liv.word(q, True, (x, y), k))
                                options.append(cost + Q[j][b])
                        choices.append(min(options))
                        hold.append(V[j][a])
                    for values, old in [(choices, V), (hold, Q)]:
                        slack = max(values) - 61 * charge - 215 - old[i][a]
                        self.assertGreaterEqual(slack * s, 0)
                        strict += int(slack != 0)
            self.assertEqual(strict, R["strict"])

    def test_bounds(self):
        D = json.loads((ARCHIVE / "publicgaps.json").read_text())
        self.assertEqual(len(D), 35)
        n = changed = 0
        for mode, orbit, gaps, logs in D:
            rates = []
            for r in logs:
                if r[0] == "cap":
                    self.assertEqual((mode, gaps[-1], gaps[0]), (1, 3, 0))
                    n += 1
                    rates.append(Fraction(215, 61))
                    continue
                a, b, c, value = r
                self.assertEqual(Fraction(value), Fraction(c, b - a))
                rates.append(Fraction(value))
            x, y, z, t, u = rates
            self.assertEqual(y, z)
            self.assertEqual(y, u)
            self.assertLessEqual(t, x)
            changed += int(t < x)
            if mode == 1:
                self.assertLessEqual(x, Fraction(457, 64))
                self.assertLessEqual(y, Fraction(215, 61))
            else:
                self.assertLessEqual(x, Fraction(29, 4))
                self.assertLessEqual(y, Fraction(18, 5))
        self.assertEqual((n, changed), (6, 2))
