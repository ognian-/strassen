"""Recompute all upper policies and both effective lower tables."""

from unittest import TestCase

from composition.sixty.movement_gauge import fixed, history, read, verify


class Gauge(TestCase):
    def test_histories(self):
        for i in [0, 1]:
            for (f, s, d, a, *_), tree in read(f"movement_gauge{i}", 60)["adaptive"]:
                if a < 0:
                    continue
                self.assertEqual(verify(history(), f, s, d, tree), len(tree))

    def test_thresholds(self):
        adaptive = {}
        tables = []
        for i in [0, 1, 2]:
            for (f, s, d, a, *_), _ in read(f"movement_gauge{i}", 60)["adaptive"]:
                adaptive[f, s, d] = a >= 0
            tables.extend(read(f"movement_gauge{i}", 60)["fixed"])
        for f, chain in enumerate([(3, 4, 6, 7, 8), (3, 4, 5, 6, 7)]):
            for s, d in enumerate(chain):
                self.assertFalse(adaptive[f, s, d - 1])
                if s != 4:
                    self.assertTrue(adaptive[f, s, d])
        for f, s, d, n, a, *word in tables:
            self.assertEqual(d - (a == 1), 6 - f)
            if a:
                fixed(history(), f, word, s)
            else:
                self.assertEqual(n, 2 * 15 ** (d - 1))
