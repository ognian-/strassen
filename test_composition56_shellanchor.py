"""Jump-one transitions, and direct integer cut identities on complete lists."""

import unittest
from itertools import product

from composition.fiftysix import shellanchor as sa


class Anchors(unittest.TestCase):
    def test_strips(self):
        # Extend column triples cell by cell, pruning immediately at each row.
        def ways(h, L):
            if h == 7:
                return 1
            count = 0
            for z in range(8):
                if h >= 2 and (L & 7).bit_count() + (
                    L >> 3 & 5
                ).bit_count() + z.bit_count() not in (1, 4, 6):
                    continue
                count += ways(h + 1, (L >> 3) + (z << 3))
            return count

        self.assertEqual(ways(0, 0), sa.transfer()["arcs"])

    def test_basis(self):
        for r in range(1, 7):
            h = r // 2
            n = 8 * r
            for a, b in product(range(h - r + 1, h + 1), repeat=2):
                k = sorted(
                    sa.central(r, x, y)
                    for x in range(a - r, a + r + 1)
                    for y in range(b - r, b + r + 1)
                    if max(abs(a - x), abs(b - y)) == r
                )
                self.assertEqual(k, list(range(n)))
            for i in k:
                row = [int((j <= i) ^ (j % 2)) for j in range(n + 1)]
                if i % 2:
                    row = [-t for t in row]
                self.assertLessEqual(
                    max(abs(sum(row)), n + 1 - abs(sum(row))), n // 2 + 1
                )
                for j in k:
                    self.assertEqual(
                        row[j] + row[j + 1] - row[0] - row[-1], int(i == j)
                    )
