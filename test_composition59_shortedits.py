"""Verify the digit failure bounds independently from local records."""

from itertools import combinations
from math import comb
from unittest import TestCase

from composition.fiftynine.shortedits import flats
from composition.fiftyseven.movement import read


class TestShortEdits(TestCase):
    def test_population(self):
        D = read("shortedits", 59)
        self.assertEqual(D["vertical"][0] * 64, comb(64, 5))
        self.assertEqual(len({tuple(sorted(x)) for x in flats()}), 11160)
        for q, C, *T in D["singles"][1]:
            self.assertEqual(len(C), 8)
            self.assertTrue(all(x ^ y ^ C[0] in C for x, y in combinations(C, 2)))
            self.assertTrue(all(x not in C for x in T))

    def test_displacement(self):
        # Exhaust the numerical cost lower bound for all possible sizes
        # of the changed slices through 23 units of excess.
        def costs(u):
            return 6 * u - 2 * sum(i.bit_count() for i in range(u))

        states = [()]
        for _ in range(4):
            states = [
                (*s, j)
                for s in states
                for j in range((s or (1,))[-1], 25)
                if sum(costs(x) - x for x in s) + (costs(j) - j) <= 23
            ]
            if _:
                for s in states:
                    if sum(costs(x) - x + max(0, 2 * x - sum(s)) for x in s) <= 23:
                        self.assertLessEqual(sum(s), 6)
        self.assertEqual([u for u in range(1, 33, 2) if costs(u) <= 23], [1, 3, 5])

    def test_exact_endpoint(self):
        from composition.fiftysix.commonorbit import (
            directed,
            signvec,
            support,
            transfers,
        )

        r = read("shortedits", 59)
        h, A = transfers()["01022313324"][7], set(r["vertical"][2][2])
        for j, U in ((0, A), (7, {63 - i for i in A})):
            g = [x ^ (64 if x % 64 in U else 0) for x in range(128)]
            self.assertEqual(directed(g), [992, 270])
            f = signvec(h, j, 64)
            self.assertEqual(support([(f + [-z for z in f])[i] for i in g]), 16)
        self.assertEqual(r["vertical"][2][0], 24)
        self.assertTrue(all(x[0] >= 16 for x in r["singles"][1]))

    def test_cuts(self):
        energy = [sum(j.bit_count() for j in range(i)) for i in range(65)]
        self.assertTrue(
            all(
                energy[i + j] >= energy[i] + energy[j] + min(i, j)
                for i in range(65)
                for j in range(65 - i)
            )
        )

    def test_six_lift(self):
        from itertools import permutations

        # The two exceptional axes are lower x, top t. Each square
        # indexed by the five fixed bits is permuted separately.
        pieces = set()
        for g in permutations(range(4)):
            for slope in [0, 1]:
                h = [(i >> 1) ^ ((i & 1) * slope) for i in range(4)]
                u = [0] * 4
                for i, z in enumerate(g):
                    u[z] = h[z] ^ h[i]
                if u[:2] != u[2:]:
                    continue
                l = []
                a = []
                for b in (1, 2):
                    points = [i for i in range(4) if (g[i] ^ i) & b and not i & b]
                    l.append(len(points))
                    a.append(sum(int((g[i ^ b] ^ i ^ b) & b != 0) for i in points))
                if any(l):
                    pieces.add((sum(u[:2]), *l, *a))
        # Keep how many squares change each coordinate exactly once
        # in each slice, and how many twice.
        states = {(0,) * 7}
        for _ in range(6):
            nxt = set()
            for row in states:
                for s, x, t, r, q in pieces:
                    v = tuple(
                        i + j
                        for i, j in zip(
                            row, (s, x, t, r, q, x == 2, t == 2), strict=True
                        )
                    )
                    if v[0] <= 5 and v[1] + v[2] <= 6:
                        nxt.add(v)
            states |= nxt
        cases = set()
        for s, x, t, r, q, i, j in states:
            if s != 5 or x + t != 6 or min(x, t) < 2:
                continue
            if x > t:
                x, t, r, q, i, j = t, x, q, r, j, i
            if (20 if x == 2 else 22) + r + q <= 23:
                cases.add((x, t, r, q, i, j))
        for x, t, r, q, i, j in cases:
            if (x, t) == (3, 3):
                self.assertEqual((r + q, i, j), (1, 0, 0))
            else:
                self.assertEqual((x, t, r + q), (2, 4, 3))
                self.assertIn(q, (2, 3))
                if q == 2:
                    self.assertEqual((r, i), (1, 0))
        self.assertTrue(cases)
