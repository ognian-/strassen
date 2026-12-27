"""Small physical controls with and without a cutoff."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyfive.shelljoint import lists, sharp, switch
from composition.liv_pilot.shells import point


class ShellJoint(TestCase):
    def test_ordered(self):
        for r in range(2, 22):
            labels, _, _ = sharp(r)
            P = [lists(i, r, max(labels), "past") for i in labels]
            self.assertFalse(set.intersection(*P))
            self.assertTrue(all(set.intersection(*q) for q in combinations(P, 3)))

    def test_filtered(self):
        for r in [1, 2, 3]:
            for rule in ["past", "board", "open"]:
                I = [lists(i, r, 16, rule) for i in range(1, 17)]
                for p in combinations(range(16), 5):
                    a = set.intersection(*(I[i] for i in p))
                    if rule != "past" or a:
                        self.assertTrue(
                            any(
                                a == set.intersection(*(I[i] for i in p if i != k))
                                for k in p[1:]
                            )
                        )
                    else:
                        self.assertTrue(
                            any(
                                not set.intersection(*(I[i] for i in p if i != k))
                                for k in p
                            )
                        )

    def test_cube(self):
        self.assertEqual(
            switch([0, 1, 2]), [3, 42, 1, 1, [11, 12, 30, 31, 56, 57, 91, 134]]
        )
        label = {point(i): i for i in range(1, 140)}
        self.assertEqual(label[5, 6], 134)
