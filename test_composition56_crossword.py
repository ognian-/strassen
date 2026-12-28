import unittest
from collections import Counter
from itertools import combinations_with_replacement

from composition.fiftyfour.common import past
from composition.fiftysix.crossword import inspect


class Crossing(unittest.TestCase):
    def test_control(self):
        # R = u^6 y^2 + u^5 y^2. The final row is R u^5 y^2.
        u = ["uy", "uuuy", "uuuuuuyy", "u" * 11 + "y" * 4]
        self.assertIsNone(inspect(u, u))
        self.assertEqual(past(56, "crossword")["residual"]["possible"], u[-1])

    def test_first(self):
        u, v = past(55, "coflags")["cubic"]["degree15"][9]
        self.assertIsNone(inspect(u, v, False))
        self.assertEqual(inspect(u, v), [3, []])

    def test_cancellation(self):
        A = list("adelruy") + ["uy", "uuuy"]
        for n in range(2):
            h = Counter(
                "".join(sorted("".join(w)))
                for k in (2, 3)
                for w in combinations_with_replacement(A, k)
            )
            self.assertEqual(
                sorted(j for j, v in h.items() if v > 1 and len(j) > [8, 15][n]),
                ["u" * 12 + "y" * 4] * n,
            )
            A.append("uuuuuuyy")
