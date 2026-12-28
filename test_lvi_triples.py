"""Independent geometric and interval checks for the two ternary observations."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product

from sympy import Matrix

from composition.lvi_pilot import calibration, triples


class TripleTests(unittest.TestCase):
    def test_constant_frame(self):
        gram, phi, table = triples.lookup()
        self.assertEqual(Matrix(gram).det(), 100)
        self.assertEqual(
            phi, [[0, 0, 4, -4, -4, 0, 4, 0], [-1, 3, 3, -1, -1, -1, -1, -1]]
        )
        for t in product(range(2), repeat=5):
            i, j, k, l, m = t
            self.assertEqual(
                table[t],
                (
                    24 if (i == 0 and j == 0 or i == 1 and k == 1) else 8,
                    15 if (k == 0 and l != m) else 23,
                ),
            )

    def test_critical_orbits(self):
        # Independent exact bounds by iterating the real lower and upper perturbation envelopes.
        eps = Q(1, 1024)
        for a, b in [(24, 23), (23, 24)]:
            v = w = Q(0)
            for _ in range(7):
                for h in (a, b):
                    v, w = v * v + Q(h, 80), w * w + Q(h, 80) + eps
            self.assertGreater(2 * v - w, 2)
        for a, b in [(8, 23), (15, 24), (8, 15)]:
            self.assertLess(Q(1, 2) ** 2 + Q(a, 80) + eps, Q(11, 25))
            self.assertLess(Q(11, 25) ** 2 + Q(b, 80) + eps, Q(1, 2))

    def test_joint_population(self):
        masks = calibration.prime_masks()
        left, right = [
            [x for w in group for x in calibration.rotations(w)]
            for group in (masks[:3], masks[3:])
        ]
        for indices in combinations(range(10), 4):
            q = sum(1 << j for j in indices)
            self.assertEqual(
                Counter(x & q for x in left), Counter(x & q for x in right)
            )

        def off(x):
            i, j, k, l, m = [(x >> y) & 1 for y in [0, 1, 3, 5, 7]]
            return ((not i and not j) or (i and k)) and (k or l == m)

        self.assertEqual([sum(map(off, v)) for v in (left, right)], [10, 12])
        self.assertEqual(
            triples.run()["prime_counts"], [[10, 2, 12, 6], [12, 0, 10, 8]]
        )

    def test_fixed_law_rotation(self):
        record = triples.run()["rotated"]
        a, b = record["alpha_times_841"]
        hits = record["disconnected_words"]
        self.assertEqual(hits, [0, 1, 4, 6, 7, 20, 22, 23, 28, 30, 31])
        self.assertEqual(sum((-1) ** (5 - h.bit_count()) for h in hits), 1)
        for x, (r, s) in enumerate(record["disc_hundredths_or_escape_steps"]):
            u, v = Q(a[x // 4], 841 * 80), Q(b[x % 8], 841 * 80)
            if x not in hits:
                self.assertLess(Q(r, 100) ** 2 + u + triples.EPS, Q(s, 100))
                self.assertLess(Q(s, 100) ** 2 + v + triples.EPS, Q(r, 100))
                continue
            for k, constants in [(r, (u, v)), (s, (v, u))]:
                # Lower enclosure of the reference, upper enclosure of the perturbed real orbit.
                z = t = 0
                m = 10**15
                for j in range(k):
                    c = constants[j % 2]
                    z = int(Q(z * z, m) + c * m)
                    t = 1 + int(Q(t * t, m) + (c + triples.EPS) * m)
                self.assertGreater(2 * z - t, 2 * m)
