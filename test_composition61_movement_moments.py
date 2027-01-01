"""Reconstruct line systems without retaining names or positive-partner counts."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixtyone import movement_moments as m


class Moments(TestCase):
    def test_intervals(self):
        for pair in read("movement_moments", 61)["local"]:
            for jobs, expected, power in pair:

                def feasible(omit, jobs=jobs):
                    live = {0}
                    for i, (l, r) in enumerate(jobs):
                        if i in omit:
                            continue
                        live = {
                            x | 1 << j
                            for x in live
                            for j in range(l, r + 1)
                            if not x >> j & 1
                        }
                    return bool(live)

                raw = [0] * len(jobs)
                for a, b in combinations(range(1, len(jobs)), 2):
                    if feasible((0, a, b)):
                        raw[a] += 1
                        raw[b] += 1
                self.assertEqual(sorted(raw)[1:], expected)
                self.assertEqual([sum(x**k for x in raw) for k in (1, 2, 3)], power)

    def test_reconstruct(self):
        for n in range(3, 10):
            for model in m.c.prior.models(n):
                if not m.c.prior.contracts(*model):
                    continue
                h = m.c.histogram(*model)
                for method in (False, True):
                    self.assertEqual(m.decode(h, method), m.c.key(*model))
        self.assertEqual(m.polynomial(), 343)
