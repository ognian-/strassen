"""Tiny brute-force controls for the cross-base Walsh pilot."""

import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from unittest import TestCase

from composition.digit_pilot import (
    CENTRE,
    edits,
    incidence,
    matched_faces,
    moments,
    sieve,
    spectral_edges,
    star,
    support_orders,
    walsh,
)


def direct(points, b):
    """Count substitutions using ordinary radix division."""
    edges = 0
    for x, y in combinations(points, 2):
        changes = 0
        while x or y:
            x, a = divmod(x, b)
            y, c = divmod(y, b)
            changes += a != c
        edges += changes == 1
    return edges


class DigitPilot(TestCase):
    def test_orders(self):
        for width, k in [(3, 1), (3, 3), (4, 2)]:
            orders = support_orders(width, k)
            n = 1 << width
            for mask in range(0, 1 << n, 1 if width == 3 else 139):
                f = [mask >> j & 1 for j in range(n)]
                pts = [x for x in range(n) if f[x]]
                powers = [x * x for x in walsh(f)]
                value, sums = spectral_edges(powers, orders, k, width)
                self.assertEqual(value, direct(pts, 1 << k))
                self.assertEqual(value, incidence(pts, k, width)[0])
                self.assertEqual(sum(sums), n * len(pts))

    def test_conditional_moments(self):
        points = [1, 3, 7, 9, 11, 13, 15]
        for k in (1, 2):
            for m in range(8):
                counts = [direct(c, 1 << k) for c in combinations(points, m)]
                mean = Fraction(sum(counts), len(counts))
                var = sum((x - mean) ** 2 for x in counts) / len(counts)
                self.assertEqual(moments(len(points), m, *incidence(points, k, 4)), (mean, var))

    def test_anchor(self):
        saved = json.loads(
            (Path(__file__).parent / "artifacts/campaign9/digit_pilot.json").read_text()
        )
        primes = sieve(2000)
        self.assertEqual(matched_faces(primes), saved["matched"])
        for r in saved["stars"]:
            self.assertEqual(json.loads(json.dumps(star(CENTRE, r["base"], primes))), r)
        for base, distance in ((2, 2), (4, 1), (8, 2), (10, 2), (12, 1), (16, 1)):
            ds = list(edits(CENTRE, base))
            self.assertEqual(any(12 in row for row in ds), distance == 1)
            if distance == 2:
                self.assertTrue(any(12 - x in b for a, b in combinations(ds, 2) for x in a))
