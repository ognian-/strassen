"""Small exact checks of the length-envelope proof and stored prices."""

import unittest
from collections import Counter
from itertools import combinations
from math import gcd

from composition.fiftyfour.common import past
from composition.fiftysix.rangeprices import bounds, ranges


class Range(unittest.TestCase):
    def test_partition(self):
        for n in (45, 48, 73, 256):
            direct = Counter()
            for a, b in combinations(range(1, n + 1), 2):
                k = (n + b - 1) // b
                if k <= 48:
                    direct[k, min(48, (n + a - 1) // a)] += 1
            self.assertEqual({(k, h): t for k, h, x, t in ranges(n)}, dict(direct))

    def test_blocks(self):
        for h in (1, 2, 7, 9, 73, 128):
            for w in range(2, 25):
                g = gcd(64, w)
                for k in range(min(h, 42) + 1):
                    z = h * w + 22 * k
                    R = sum(
                        1 + ((p % 64 + q) > 64)
                        for p, q in [
                            *((w * i, w) for i in range(h)),
                            *((w * h + 22 * i, 22) for i in range(k)),
                        ]
                    )
                    D = (z + 63) // 64
                    self.assertLessEqual(
                        9 * z + (128 - g) * h + 62 * k + 130 + g,
                        64 * (4 + 8 * D + h + R),
                    )

    def test_files(self):
        old = past(55, "sloperefit")["files"]
        new = past(56, "rangeprices")["files"]
        for a, b in zip(old, new, strict=True):
            for i, (p, q) in enumerate(zip(b["rows"], a["fits"][1::2], strict=True)):
                x, y, z, d, r, e, w = p["fit"]
                self.assertEqual(sum(u[0] for u in w), b["n"])
                self.assertLess(x, y)
                self.assertEqual(z, d + (i > 0) * r + (i == 2) * e)
                self.assertLessEqual(z, q["cost"])
                self.assertEqual(
                    bounds(b["n"], p["prices"], z, i),
                    [*(p["floor"][:-1]), list(map(tuple, p["floor"][-1]))],
                )
