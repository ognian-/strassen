"""Recompute the cost bound without stored population frontiers."""

import unittest
from fractions import Fraction as Q
from functools import cache
from itertools import product

from composition.fiftyfour.pathprices import tariff
from composition.fiftysix import firstballs as f


def feasible(M, n):
    @cache
    def max_truth(i, j):
        if i >= len(M) or j >= len(M[i]) or not M[i][j]:
            return 0
        return max(M[i][j], 2 * max_truth(i + 1, j), 2 * max_truth(i, j + 1))

    @cache
    def rec(i, j, c, s):
        if not (c + s):
            return True
        if i >= len(M) or j >= len(M[i]) or not M[i][j]:
            return False
        if c + s > max_truth(i, j):
            return False
        if c + s <= M[i][j]:
            return True
        for ordinary in [1, 0]:
            for a in range(1 + c // 2):
                b = c - a
                room = max_truth(i + 1 - ordinary, j + ordinary)
                # Feasible assignments to the first child are a prefix.
                # Test its largest member against the decreasing demand
                # of the other child.
                low = max(0, s + b + ordinary * a - room)
                high = min(s, room - a - ordinary * b)
                while low < high:
                    u = (low + high + 1) // 2
                    if rec(i + 1 - ordinary, j + ordinary, a, u + ordinary * b):
                        low = u
                    else:
                        high = u - 1
                if (
                    low == high
                    and rec(i + 1 - ordinary, j + ordinary, a, low + ordinary * b)
                    and rec(i + 1 - ordinary, j + ordinary, b, s - low + ordinary * a)
                ):
                    return True
        return False

    return rec(0, 0, n, 0)


class Tests(unittest.TestCase):
    def test_population(self):
        for name, (M, _, z) in f.run({}, None)["caps"].items():
            self.assertTrue(feasible(M, z))
            self.assertFalse(feasible(M, z + 1))
            self.assertLess(z, 32 if name.startswith("five") else 64)

    def test_geometry(self):
        c, s = f.six_blocks()
        self.assertEqual(len(set.union(*[f.ball(6, j) for j in c])), 56)
        self.assertEqual(set(s), set(range(64)) - set.union(*[f.ball(6, j) for j in c]))
        A = f.ball(5, 0) | f.ball(5, 7) | {10, 13, 18, 21}
        for names, B in [((26, 29), A), ((3, 4), set(range(32)) - A)]:
            for j in names:
                self.assertEqual(len(f.ball(5, j) & B), 2)

    def test_policies(self):
        for n, u, fun, V in [
            (5, Q(5, 16), f.five, Q(39, 16)),
            (6, Q(1, 3), f.mixed, Q(17, 6)),
            (6, Q(1, 4), f.ordinary, Q(9, 4)),
        ]:
            rows = f.audit(n, fun)[2]
            self.assertEqual(max(Q(i, 2) + j * u + d for i, j, d, v in rows), V)
            self.assertLess(V, tariff(n, 12 * u, 6, 6, 0)[0] / Q(12))
            for x, r in product(range(1 << n), range(-1, 9)):
                t = 0

                def vote(bit, secure=False, r=r):
                    nonlocal t
                    if secure:
                        return int(bit)
                    t += 1
                    return int(bit) ^ (t - 1 == r)

                response, radius = fun(x, vote)
                self.assertLessEqual((response ^ x).bit_count(), radius)
