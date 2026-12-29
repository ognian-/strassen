"""Literal faces and small independent searches on the marked switches."""

from itertools import product
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from composition.fiftyseven import grayfaces, marktails
from composition.fiftyseven.firsteven import trace
from composition.fiftyseven.omissions import root
from composition.fiftysix import switchdegree as sd
from composition.fiftysix.gainlaw import trace as sequence


class Switches(TestCase):
    def test_substitute(self):
        for i, z in enumerate(sequence(1, 2, 68)):
            self.assertEqual(trace(i, 1 << 36), z % (1 << 36))
        for b in range(3, 10):
            q = 1 << (b + 2)
            a = root(b + 2)
            for k in range(0, 1 << (b - 2), 2):
                v = [(2 - a) * pow(a, k - 1 - i, q) % q for i in range(b)]
                h = sd.gaptest(v + [1, 1])
                for j in (1, 2, 3):
                    w = [x * pow(a, j << (b - 2), q) % q for x in v]
                    self.assertEqual(b in h, b in sd.gaptest(w + [1, 1]))

    def test_markings(self):
        with TemporaryDirectory() as h:
            prices = marktails.driver(marktails.build(h), [(1, 5, 5000), (2, 5, 5000)])
        sets = [list(marktails.menu(t)) for t in range(1, 6)]
        for d, k, cap, T in prices:
            self.assertTrue(all(v[4] for v in T))
            for t in range(1, 6):
                hits = 0
                for coeff in product(*sets[:t]):
                    y = sd.values(coeff[::-1], t + 1)
                    if grayfaces.inverse(list(map(int, y)), t, t + 1) <= d:
                        hits += 1
                self.assertEqual(hits, T[t - 1][2])

    def test_unreduced(self):
        for n in range(4, 8):
            for unit in (0, 1):
                y = grayfaces.table(n, unit, 0)
                self.assertEqual(sd.degree(np.argsort(y)), grayfaces.inverse(y, n, n))
                g = grayfaces.table(n, unit, 1)
                self.assertLessEqual(grayfaces.inverse(g, n, n + 1), n)

    def test_halves(self):
        from random import Random

        from composition.fiftyseven import halfcarry
        from composition.fiftyseven.omissions import parity

        r = Random(5567)
        with TemporaryDirectory() as h:
            exe = halfcarry.build(h)
            for b in range(1, 13):
                scales = [1, 0, *r.choices(range(1 << (b + 2)), k=5)]
                terms = [r.randrange(1 << (b + 2 - i)) << i for i in range(b)]
                vals = [0]
                for x in terms:
                    vals += [t + x for t in vals]
                self.assertEqual(
                    parity(exe, b, terms, scales),
                    [sum((u * z) >> (b + 1) for u in vals) % 2 for z in scales],
                )

    def test_projected_options(self):
        from composition.fiftyseven import markcarry as m

        u = sequence(1, 2, 70)
        for k in range(1, 56):
            bound = min(
                [k - 1]
                + [i + max(m.v(x) for x in sd.options(k - i, u)) for i in range(k)]
            )
            self.assertEqual(m.gap(k), bound)
            for q in (min(6, k), k):
                for i, row in enumerate(m.projected(k, q)):
                    self.assertEqual(
                        set(row), {t % (1 << (q - i)) for t in sd.options(k - i, u)}
                    )

    def test_length_twenty(self):
        # Independent literal both-direction search, arbitrary signed marks.
        for sides in ((0,), (1,)):
            self.assertIsNone(sd.find_schedule(20, 14, sides))
        from composition.fiftyseven import markcarry as m

        trials = [(k, m.gap(k), k - 1, 3, 20000000) for k in range(5, 14)]
        trials += [(20, 6, 11, i, 3000000) for i in (1, 2, 3)]
        with TemporaryDirectory() as h:
            panels = m.test(m.build(h), trials)
        for row in panels[:-3]:
            self.assertEqual(m.replay(row)[1], [row[0] - row[1]] * 2)
        for row in panels[-3:]:
            self.assertFalse(row[6] or row[-1])
            self.assertEqual(row[-2][-1], (744, 0))
