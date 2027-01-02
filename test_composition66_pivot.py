"""Parity supports and reciprocal clock shifts."""

from itertools import combinations
from unittest import TestCase

from composition.fortyseven.common import past


class Checks(TestCase):
    def test_parity(self):
        E = past(66, "pivotpairs")["triples"]
        S = {tuple(sorted(x + y)) for x, y in combinations(E, 2) if not set(x) & set(y)}
        self.assertEqual(len(S), 1556)
        U = past(66, "pivotrank")
        self.assertEqual(U["zero"], [])
        X = past(66, "pivotlast")
        self.assertEqual([e[0] for e in X], U["survivors"])
        for z, M, *_ in X:
            self.assertIn(tuple(z), S)
            self.assertTrue(all(a % 2 == b % 2 == 0 for a, b in M))
            self.assertIn([2, 0], M[4:])
            self.assertIn([0, 2], M[4:])

    def test_orientations(self):
        for x, w in past(66, "pivotturn"):
            self.assertEqual(w[1], -w[-2])
            self.assertEqual(w[2], -w[-1])
            self.assertTrue(all(v > 0 for v in w[:4]) if x else not any(w))
