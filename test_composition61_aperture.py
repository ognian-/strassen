"""LXI. Independent bit masks, clock words, translated cells and field controls."""

import unittest
from fractions import Fraction as Q
from itertools import pairwise, product

import numpy as np

from composition.sixtyone import aperture as cap
from composition.sixtyone import aperture_angles as angles
from composition.sixtyone import aperture_calendar as clock
from composition.sixtyone import aperture_moves as moves
from composition.sixtyone import aperture_transport as shift
from composition.sixtyone import aperture_union as regions


def polygon(n, step, p, q, r, last):
    idle = ((1 << r) - 1) << p | (1 << n) - (1 << (p + r + q))
    seen = (1 << n) - 1
    coeff = []
    for _ in range(last + 1):
        seen &= idle
        coeff.append(seen.bit_count())
        idle = (idle >> step) | ((idle & ((1 << step) - 1)) << (n - step))
    return coeff


class Deadline(unittest.TestCase):
    def test_small_grids(self):
        for n in range(1, 11):
            for p in range(n + 1):
                for q in range(min(p, n - p) + 1):
                    for s in range((n - p - q) // 2 + 1):
                        r = n - p - q - s
                        for a in range(n // 2 + 1):
                            v = (p, q, r, s, a)
                            L = polygon(n, a, p, q, r, 8)
                            self.assertEqual(cap.direct(v, 8), (n, *L))
                            d = [1 + Q(2 * u + 5 * w, n) for u, w in pairwise(L)]
                            self.assertEqual(cap.decode(d), [Q(x, n) for x in L])
                            p1, p2, p3, p4, p5, p6, *_ = cap.returns([n, *L])
                            if p1 * p3 * p5:
                                self.assertLessEqual(2 * L[7], L[6])
                            if p4 * (p2 + p6):
                                self.assertGreaterEqual(2 * L[7], L[6])

    def test_grid_size_and_precision(self):
        for n, x, y, expected in (
            (
                134877,
                (49990, 12250, 47657, 12490),
                (38628, 7987, 79459, 63437),
                [0] * 6 + [368],
            ),
            (
                664097,
                (248206, 60482, 232845, 61282),
                (191588, 39167, 390895, 312433),
                [576, -576] * 3 + [576],
            ),
        ):
            A, B = [polygon(n, a, p, q, r, 7) for p, q, r, a in (x, y)]
            G = [v - u for u, v in zip(A, B, strict=True)]
            self.assertEqual([2 * u + 5 * v for u, v in pairwise(G)], expected)
            self.assertEqual(G[0], 15625 if n == 134877 else 77933)
            self.assertEqual(A[6], 0)
            self.assertGreater(B[6], 0)

    def test_single_and_closed_endpoints(self):
        self.assertEqual(len(cap.mandatory(3, -1, False)), 0)
        self.assertTrue(cap.mandatory(2, -1, False))

    def test_return_support_tag(self):
        fixed = []
        for row in moves.TRIANGLE:
            a, b = [cap.direct(v, 6) for v in (row[1:6], row[6:])]
            self.assertEqual(cap.traces(a), cap.traces(b))
            if not row[0]:
                fixed.append((Q(a[1], a[0]), Q(a[2], a[0])))
                continue
            self.assertEqual((b[1] - a[1], b[2] - a[2]), (15625, -6250))
            for v, bit in ((a, True), (b, False)):
                p = cap.returns(v)
                self.assertEqual(bool(p[0] * p[2] * p[4]), bit)
        self.assertEqual(fixed, [(Q(3, 4), Q(1, 2)), (Q(7, 10), Q(2, 5))])

    def test_angle_forms(self):
        n, p = cap.mandatory(6, -1)[16], cap.mandatory(6, 1)[14]
        self.assertEqual(tuple(sorted(cap.reduce_pair(n, p))), moves.TRIANGLE)
        for a, b in moves.corners():
            for rows, m in ((moves.SEPARATE, 2), (moves.POOLED, 5)):
                l, r = [cap.traces(cap.direct(v, 7)) for v in moves.data(rows, a, b)]
                self.assertEqual(l[:m], r[:m])
                self.assertNotEqual(l[m], r[m])
            self.assertTrue(moves.inclusion(moves.TRIANGLE, a, b))
            self.assertFalse(moves.inclusion(moves.TRIANGLE, b, a))


class Spectrum(unittest.TestCase):
    def test_angles(self):
        sample = angles.count(1000)
        pairs = 0
        for a in sample:
            for b in sample:
                if a == b:
                    continue
                q = Q(a, angles.BASE)
                t = Q(b, angles.BASE)
                if (
                    -1 + 2 * q + 2 * t > 0
                    and -20251 - 11432 * q + 118403 * t > 0
                    and 48434 - 70901 * q - 122835 * t > 0
                ):
                    pairs += 1
        self.assertEqual(pairs, 22)
        self.assertEqual(angles.census(sample, angles.ERR)[0], pairs)
        self.assertEqual(angles.census(sample, -angles.ERR)[0], pairs)

    def test_polygon_union(self):
        h = regions.hull(moves.TRIANGLE)
        walls = regions.events({h: (1, 1, (0, 1, 1), 25967)})
        data = list(regions.slices(walls, angles.count(1000)))
        self.assertEqual(sum(r[1] for r in data), Q(25967, 15094760))
        self.assertEqual(sum(r[2] for r in data), 44)
        self.assertFalse(any(row[0][0] and row[0][1] for row in data))

    def test_sharp_transport(self):
        self.assertEqual(shift.slots(1, 2), {3})
        self.assertEqual(shift.slots(3, 2), {2})
        self.assertEqual(shift.slots(2, 2), set())
        self.assertEqual(shift.slots(2, 1), {1, 3})
        self.assertIsNone(shift.endpoint(4, 3, 1))
        for d, m, r in [(3, 4, 1), (4, 3, 2)]:
            W = shift.endpoint(d, m, r)
            self.assertTrue(
                np.allclose(shift.real_path(W, 0.5) @ shift.real_path(W, 0.5), W)
            )
        self.assertEqual(
            [v["parallel_basis"] for v in shift.fibres()], [[0, 1, 2, 3], [0, 1]]
        )


class Calendar(unittest.TestCase):
    def test_actual_shift(self):
        out = [clock.history(z)[0] for z in range(8)]
        self.assertEqual(out, [0, 2, 1, 3, 2, 0, 3, 1])

    def test_early_choice(self):
        best = {}
        for word in product(*(clock.options(i, 0) for i in range(1, 4))):
            rows = [r for r, c, n in word]
            cost = sum(c for r, c, n in word)
            early = {}
            late = {}
            for h in range(8):
                signals = tuple((h & r).bit_count() % 2 for r in rows)
                _t, w, s, S, _u = clock.history(h)
                early.setdefault(signals[0], []).append((s, S))
                late.setdefault(signals, []).append({(w, j) for j in S})
            if not all(set.intersection(*choices) for choices in late.values()):
                continue
            for k in (0, 1):
                if all(
                    set.intersection(*(y[k] for y in group)) for group in early.values()
                ):
                    best[k] = min(best.get(k, 100), cost)
        self.assertEqual(best, {0: 7, 1: 12})

    def test_erasures(self):
        for h in range(1, 4):
            answer = clock.schedule(h - 1, 0)
            clock.check(answer, h, 0)
            self.assertEqual(
                answer["menus"]["retain"]["algebra"][0][0], (3, 9, 11)[h - 1]
            )
            self.assertFalse(answer["menus"]["retain_minimum"]["width"])


if __name__ == "__main__":
    unittest.main()
