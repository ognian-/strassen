"""Independent finite layouts and the exact weighted correlation margin."""

import unittest
from fractions import Fraction
from itertools import pairwise, permutations

from composition.fiftyfive.endpoints import check, kernel


class Ends(unittest.TestCase):
    def test_slack(self):
        counts = set()
        below = 0
        for seq in permutations(range(1, 8), 5):
            for mask in range(16):
                paths = [[seq[0]]]
                for i, x in enumerate(seq[1:]):
                    if mask >> i & 1:
                        paths.append([])
                    paths[-1].append(x)
                values = [
                    sum(b[i:j])
                    for b in paths
                    for i in range(len(b))
                    for j in range(i + 1, len(b) + 1)
                ]
                if len(set(values)) != len(values):
                    continue
                below += any(a + b < 5 for path in paths for a, b in pairwise(path))
                _, h, m, d, *_ = check(paths)
                counts.add((h, m, d))
        self.assertGreater(below, 0)
        self.assertTrue(any(x[1] == 2 and x[2] > 0 for x in counts))

    def test_taper(self):
        w = [3, 7, 9, 10, 10, 9, 7, 3]
        z = kernel(w)
        corr = [sum(x * y for x, y in zip(w, w[j:])) for j in range(len(w))]
        vals = list(map(Fraction, z["upper"]))
        result = 2 * sum(x * y for x, y in zip(corr, vals)) - corr[0] * vals[0]
        self.assertLess(result, -7)
        self.assertGreater(Fraction(kernel([1] * 7)["score"]), 0)
        self.assertGreater(Fraction(kernel([1] * 8)["score"]), 0)
