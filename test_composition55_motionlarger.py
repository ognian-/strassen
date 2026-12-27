"""Direct twelve-step decoding and the asymptotic neighborhood formula."""

from collections import defaultdict
from math import sqrt
from unittest import TestCase

from composition.fiftyfive import motionlarger as p
from composition.fiftyfour._walkmenus import ids


class Twelve(TestCase):
    def test_per_panel(self):
        points = [x for x, *_ in p.cells(4)]
        classes = defaultdict(list)
        for w in p.balanced(4):
            E = p.spatial(w)
            classes[tuple(sorted(E))].append(E)
        for bank, free in [(p.BANK3, False), (p.bank4(), True)]:
            readers = [p.ray_reader(4, [points[j - 1] for j in U]) for U in bank]
            for L in classes.values():
                if len(L) == 1:
                    continue
                total = len({p.necklace(E) if free else E for E in L})
                for read in readers:
                    got = {p.conjugacy(read(E)) if free else read(E) for E in L}
                    if len(got) == total:
                        break
                else:
                    self.fail("no installed menu decodes this class")

    def test_projection_boxes(self):
        def area(X):
            a, b, c = X
            # One integer square or triangle at a time in the projected count box.
            return {
                (x, y)
                for x in range(-3 * c, 3 * a)
                for y in range(-3 * c, 3 * b)
                if (x % 3) * (y % 3) == 2 and -3 * b < x - y < 3 * a
            }

        for m in range(1, 8):
            for r in range(m + 1):
                for t in range(r + 1):
                    d = m - r
                    left = area((m, t + d, d))
                    right = {(3 * m - x, 3 * m - y) for x, y in area((d, m - t, m))}
                    # Reflect all three coordinates about their midpoint. The common
                    # shift cancels after projection to differences.
                    right = {(x - 3 * m, y - 3 * m) for x, y in right}
                    expected = m * m + 2 * d * m - t * (r - t)
                    self.assertEqual(len(left | right), 2 * expected)
        self.assertLess(1 - 0.75**2 + (4.75 - sqrt(22)), 0.5)

    def test_completing_a_private_cell(self):
        D = {1: 0b0011, 2: 0b0111, 3: 0b1110, 4: 0b1100}
        reached = p.saturated(D, 3)
        brute = set()
        for u in range(16):
            if u.bit_count() > 3:
                continue
            v = 0
            for i in ids(u):
                v |= D[i]
            if v.bit_count() > 3:
                continue
            e = p.mask(i for i, d in D.items() if not d & ~v)
            brute.add((e.bit_count(), e, v))
        self.assertEqual(brute, set(reached))
