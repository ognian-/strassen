"""Brute-force labelled pairing moments independent of the trail solver."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise, permutations, product
from math import factorial

from composition.fiftysix import twinturns as C
from composition.fortyseven.common import past


def pairs(d, e, t):
    # cross labels 0..t-1 and t..2t-1. Additional arcs are loops.
    L = list(range(t))
    R = list(range(t, 2 * t))
    U = list(range(2 * t, t + d))
    V = list(range(t + d, d + e))
    out = []
    for a, b in product(permutations(L + U), permutations(R + V)):
        links = dict(zip(R + U + L + V, a + b, strict=True))
        x = 0
        for j in range(1, len(links) + 1):
            x = links[x]
            if x == 0:
                break
        if j == len(links):
            out.append((links[t] == 0, links[0] == t))
    return out


class TestTwins(unittest.TestCase):
    def test_graph(self):
        for d, e in product((2, 3, 4), repeat=2):
            for t in range(1, min(d, e) + 1):
                obs = pairs(d, e, t)
                n = len(obs)
                self.assertEqual(n, t * factorial(d - 1) * factorial(e - 1))
                u = sum(a for a, _ in obs)
                v = sum(b for _, b in obs)
                p = sum(a * b for a, b in obs)
                self.assertEqual(
                    Q(n * p - u * v, n * n), -Q((t - 1) ** 2, t * t * (d - 1) * (e - 1))
                )

    def test_longer(self):
        # Two visits to each centre, two hidden exterior routes and repeated runs.
        w = [1, 1, 3, 4, 2, 2, 1, 2, 3, 4]
        names, _extra = C.runs(w)
        edges = Counter(pairwise(w))
        records = []

        def rec(z):
            if len(z) == len(w):
                records.append(C.runs(z))
                return
            for u in (1, 2, 3, 4):
                if edges[z[-1], u]:
                    edges[z[-1], u] -= 1
                    rec(z + [u])
                    edges[z[-1], u] += 1

        rec(w[:1])
        self.assertGreater(len(records), 1)
        for fixed in (False, True):
            subset = [
                (a, b)
                for a, b in records
                if not fixed or C.paths(names, 1, 2) == C.paths(a, 1, 2)
            ]
            for mode in (1, 2):
                k, A, B = C.factors(names, {1: 1, 2: 1}, 1, 2, mode, fixed)
                expected = {
                    ((q, i), (p, j)): -k * x * y
                    for (i, p), x in A.items()
                    for (j, q), y in B.items()
                }
                self.assertEqual(expected, C.observed(subset, 1, 2, mode))

    def test_first(self):
        z = past(56, "twinturns")
        self.assertEqual([x[-1] for x in z["four"][1].values()], ["1/16"] * 4)
        self.assertEqual(len(z["boards"]), 24)
