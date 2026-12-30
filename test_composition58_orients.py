"""Independent propagation of the returned chain and matrix witnesses."""

import unittest
from functools import cache

from composition.fiftyseven.skeleton import matrix
from composition.fortyseven.common import past


def determinant(A):
    A = sorted(A, key=lambda r: sum(bool(x) for x in r))

    @cache
    def expand(mask):
        if not mask:
            return 1
        row = A[len(A) - mask.bit_count()]
        return sum(
            x * (-1) ** (mask % (1 << j)).bit_count() * expand(mask ^ (1 << j))
            for j, x in enumerate(row)
            if x and mask >> j & 1
        )

    return abs(expand((1 << len(A)) - 1))


class TestOrients(unittest.TestCase):
    def test_return(self):
        for p, hits, plain, signed, cert in past(58, "orients")["comparison"]:
            self.assertEqual(bool(hits), bool(signed))
            if not hits:
                continue
            self.assertIn(p, hits)
            for record in [signed, plain]:
                if not record:
                    continue
                self.assertEqual(len(record), 10)
                self.assertEqual(record[0], 1)
                self.assertEqual(record[-1], p)
                for k, v in enumerate(record[1:], 1):
                    pool = record[:k]
                    self.assertTrue(all(x % p for x in pool))
                    self.assertTrue(
                        any(
                            x + y == v or (record is signed and x - y == v)
                            for x in pool
                            for y in pool
                        )
                    )
            color, sign, _, edges, u = cert
            A = matrix(list(zip(edges[::2], edges[1::2], strict=True)), color, sign)
            self.assertTrue(any(u))
            self.assertTrue(
                all(
                    sum(x * t for x, t in zip(row, u, strict=True)) % p == 0
                    for row in A
                )
            )
            self.assertEqual(determinant(A), p)

    def test_orientation(self):
        # Direct recursive orientation assignment for one large witness.
        key = next(t for t in past(58, "orients")["comparison"] if t[0] == 193)
        c, _, expected, f, _ = key[4]
        edges = list(zip(f[::2], f[1::2], strict=True))
        target = [2 - ((c >> i) & 1) for i in range(16)]

        @cache
        def count(i, left):
            if i == len(edges):
                return int(not any(left))
            ans = 0
            for v in edges[i]:
                if left[v]:
                    t = list(left)
                    t[v] -= 1
                    ans += count(i + 1, tuple(t))
            return ans

        self.assertEqual(count(0, tuple(target)), expected)
