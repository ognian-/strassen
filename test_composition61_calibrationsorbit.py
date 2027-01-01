"""Independent finite tests for the five-position substitution argument."""

from itertools import combinations, product
from unittest import TestCase

import numpy as np

from composition.sixtyone import calibrationsorbit as c
from composition.sixtyone.calibrations import old


def explicit(x):
    first = next(v for v in x if v)
    return tuple((v * first) % 3 for v in x)


def solve(A):
    return [
        t
        for t in product(range(3), repeat=5)
        if sum(t) % 3 == 0
        and all((t[j] + t[k]) % 3 == int(i == A[1]) for i, (j, k) in enumerate(A[0]))
    ]


def full_tests(C, n, v):
    # Directly solve for evaluation 1 with any erased row among the
    # first five for each requested column.
    for i in v:
        r = {0, 1, 2, 3, 4}
        for z in product(range(3), repeat=n):
            if z.count(0) < n - 3:
                continue
            if all(
                sum(x * y for x, y in zip(C[j], z, strict=True)) % 3 == (i == j)
                for j in v
            ):
                r = {t for t in r if z[t] != 0}
                if not r:
                    break
        if r:
            return False
    return True


class Orbit(TestCase):
    def setUp(self):
        self.O = old(61, "calibrationsorbit")

    def test_assignment(self):
        O = self.O
        self.assertEqual(len(O["raw"]), 703)
        T = O["lists"]
        self.assertTrue(all(any(x & t == x for t in T) for x in O["raw"]))
        self.assertEqual([len(r[2]) for r in O["banks"]], [386, 32, 0, 0])
        self.assertEqual(O["stage"], [1777, 1494, 42, 12])
        self.assertEqual(O["moving"][0], 1168)
        self.assertEqual(
            O["moving"][1], [[q, 0] for q in sorted({q for q, a in O["mixed"]})]
        )
        A, D = (set(b[2]) for b in O["banks"][:2])
        P = {
            frozenset((x, y, z, c.WINDOW ^ x ^ y ^ z))
            for x, y, z in combinations(D, 3)
            if x + y + z == x | y | z and c.WINDOW ^ x ^ y ^ z in A
        }
        self.assertEqual(P, {frozenset(c.mask(g) for g in row) for row in O["pure"]})
        self.assertTrue(all(t == [[7, 0], [8, 0]] for _, t in O["west"]))
        for G, H in O["joint"]:
            for U in H:
                self.assertTrue(any(c.mask(G) & t == c.mask(U) for t in T))

    def test_new_column(self):
        # Exhaust the other possible check signs and all ways of reading
        # unchanged columns with the weighted pair. Recover the newcomer
        # by a free search over all projective candidates in F3^5.
        V = np.array(
            [
                v
                for v in product(range(3), repeat=5)
                if next((x for x in v if x), 0) == 1
            ]
        )
        W = np.array([[int(k in e) for k in range(5)] for e in c.PAIRS])
        for g, _ in c.orbits():
            A = c.columns(g)
            for i, z in enumerate(A):
                self.assertEqual(solve((g, i)), [z])
            for t in combinations(A, 3):
                self.assertGreaterEqual(max(5 - z.count(0) for z in t), 4)
            for i, pair in enumerate(g):
                R = np.array(A[:i] + A[i + 1 :])
                allowed = set()
                for checks in product((1, 2), repeat=4):
                    Q = np.array([1, *checks])
                    if np.any(R @ Q % 3):
                        continue
                    Z = W * Q
                    U = Z @ R.T % 3
                    needs = (U != 0).sum(axis=1)
                    allowed_v = V @ Q % 3 == 0
                    for j in range(3):
                        Rj = Z[(needs == 1) & (U[:, j] != 0)]
                        allowed_v &= ((V @ Rj.T) % 3 == 0).any(axis=1)
                    allowed.update(tuple(v) for v in V[allowed_v])
                self.assertEqual(
                    allowed, {explicit(A[i]), explicit(c.move(A[i], [pair]))}
                )

    def test_signatures(self):
        g = c.orbits()[-1][0]
        for C in (c.isolated(g, 2), next(c.moving(g, 3))):
            S = c.signatures([C])[0]
            m = len(C[0])
            for v in ((0, 1, 2, 3), (0, 1, 4, 5), (0, 1, 2, 4, 5), (0, 4)):
                self.assertEqual(bool(S >> c.mask(v) & 1), full_tests(C, m, v))

    def test_right_trajectory(self):
        for g, _ in c.orbits():
            U = c.isolated(g, 4)
            for i in range(5):
                G = [c.move(x, g[:i]) for x in U[:4]]
                self.assertEqual(list(U[4 : 4 + i] + U[i:4]), G)
