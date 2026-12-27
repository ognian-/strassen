"""Cross-check calendar prices and the order statistic lost by thirds."""

import unittest
from itertools import accumulate, product

from composition.fiftyfive.thirdrent import WORDS, check, last, sharp, sweep
from composition.fiftyfour._renewal import step


class ThirdRent(unittest.TestCase):
    def test_grid(self):
        for Q in range(1, 11):
            self.assertEqual(
                sharp(Q, 5),
                [1]
                + [
                    1 + (k + 1) * Q - (Q + 6 * 4 ** (k - 1) - 1) // (6 * 4 ** (k - 1))
                    for k in range(1, 6)
                ],
            )
        self.assertEqual(last(10**12, 17), 17 * (10**12 + 1))

    def test_words(self):
        for w in product(range(4), repeat=5):
            direct = (0, 33, 33, 33)
            for a in w:
                direct = step(direct, a, 3, 3)
            self.assertEqual(check(w, 3, 3, 3), direct)

    def test_contact(self):
        profiles = []
        for w in WORDS:
            rev = w[::-1] + (4,)
            profiles.append([x % 2 for x in accumulate(rev * 4)])
        self.assertEqual(*profiles)
        self.assertEqual([sweep(w)[-2] for w in WORDS], [["2/3", "0"], ["5/6", "0"]])
