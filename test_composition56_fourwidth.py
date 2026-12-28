from fractions import Fraction
from itertools import combinations
from unittest import TestCase

from composition.fiftysix import fourwidth as f


class Width(TestCase):
    def test_antipode(self):
        for r in [8000, 8005, 8015, 12010]:
            X, Y, w, _ = f.packing(r)
            labels = [*X, *[tuple(w + t for t in y) for y in Y]]
            points = {x for b in labels for x in b}
            self.assertTrue(all((x + w) % (2 * w) not in points for x in points))
            self.assertEqual(len(points) - len(labels), r)
            lengths = [y - x for b in labels for x, y in combinations(b, 2)]
            self.assertEqual(len(set(lengths)), len(lengths))
            self.assertLessEqual(2 * w - f.tri(r), 5 * r / 12 + 260)

    def test_margin(self):
        e = Fraction(1, 10**7)
        a, b, c = f.errors()
        self.assertLess(
            Fraction(a, 3000) + (b + 220) * e + Fraction(c, 10**4), Fraction(182, 100)
        )

    def test_loss(self):
        for h in range(1, 14):
            r = 2 * h
            for b in range(1, h + 1):
                high = range(r - h + b + 1, r + 1)
                ends = range(r - h - b + 1, r - h + b + 1)
                self.assertEqual(
                    2 * sum(high) + sum(ends), 2 * (f.tri(r) - f.tri(r - h)) - b * b
                )
