"""Enumerate all down-sets independently and measure the conditional switch."""

import unittest
from collections import Counter
from itertools import combinations

from composition.fiftysix import idleclocks as tt


class Weighted(unittest.TestCase):
    def test_orders(self):
        histories, fees, (levels, _edges) = tt.ideals()
        for d in range(5):
            valid = [
                "".join(z)
                for z in combinations(sorted(tt.P), d)
                if all(set(tt.P[x]) <= set(z) for x in z)
            ]
            self.assertEqual(valid, levels[d])
            if not d:
                continue
            f = Counter()
            for word in histories[d]:
                for j in range(len(word)):
                    f["".join(sorted(word[:j])), word[j]] += 1
            self.assertEqual(f, fees[d - 1])
        self.assertEqual([len(x) for x in histories], [1, 7, 45, 271, 1547])

    def test_conditional(self):
        _, fees, _ = tt.ideals()
        self.assertEqual([tt.lower(w, "e", "i") for w in fees], [6, 77, 684, 5143])
        self.assertEqual(sum(tt.lower(w, "", "") for w in fees), 6165)
        for t in (0, 1, 13, 14, 30):
            pressure = Counter({("", "e"): t, ("e", "i"): t})
            V = sum(fees, pressure)
            bills = {
                x: sum(w for (p, j), w in V.items() if j not in x)
                for x in ("hmn", "ei", "ko")
            }
            self.assertEqual(bills["hmn"] - bills["ei"], 2 * t - 27)

    def test_cube(self):
        # If both omitted symbols return, those ordinary colours cannot be
        # reassigned at either of the next two dates.
        roots = range(6)
        for d in (1, 2):
            used = {
                sum(1 << j for j in J)
                for n in (d - 1, d + 1)
                for J in combinations(roots, n)
            }
            for x in combinations(roots, d):
                v = sum(1 << j for j in x)
                possible = {j for j in range(10) if (v ^ (1 << j)) not in used}
                self.assertEqual(possible, {6, 7, 8, 9})
