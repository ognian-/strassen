"""Literal matching responses and a direct census of transitive interval relations."""

import unittest
from collections import Counter
from itertools import permutations, product
from math import factorial, prod

from composition.fiftyfour._hall import slots
from composition.fiftyfour.common import past
from composition.fiftyfour.hallcut import direct
from composition.fiftysix._sources import count
from composition.fiftysix.onedelete import recover


def possible(a, m):
    return any(
        all(l <= x <= r for (l, r), x in zip(a, p, strict=True))
        for p in permutations(range(1, m + 1), len(a))
    )


class Delete(unittest.TestCase):
    def test_sites(self):
        for case in past(56, "onedelete")["cases"]:
            n, m = case["size"]
            if m > 4:
                continue
            for t in range(2, n + 1):
                obs = {}
                for a in product(slots(m), repeat=t):
                    rows = [a[:i] + a[i + 1 :] for i in range(t)]
                    self.assertEqual(
                        recover([direct(x, m, n) for x in rows], t, m, n),
                        direct(a, m, n),
                    )
                    if m <= 3 or n == t == 4:
                        r = tuple(
                            possible(y + x, m)
                            for y in rows
                            for x in product(slots(m), repeat=n - t + 1)
                        )
                        self.assertEqual(
                            obs.setdefault(r, possible(a, m)), possible(a, m)
                        )
                if obs:
                    self.assertEqual(len(obs), case["D"][t])

    def test_transitivity(self):
        for n, *_, alive, dead, total in count(5):
            domains = [
                [set(range(a, b + 1)) for a, b in slots(n) if a <= j <= b]
                for j in range(1, n + 1)
            ]
            mass = 0
            for rows in product(*domains):
                if all(rows[j - 1] <= v for v in rows for j in v):
                    mult = Counter(map(frozenset, rows))
                    mass += factorial(n) // prod(factorial(k) for k in mult.values())
            self.assertEqual(mass, alive)

    def test_newest(self):
        a, b = past(56, "onedelete")["cases"][-1]["late"]
        self.assertGreater(a[1], b[1])
        self.assertLess(a[2], b[2])
        self.assertEqual(past(56, "onedelete")["end"][-1][5], 418550084565706505)
