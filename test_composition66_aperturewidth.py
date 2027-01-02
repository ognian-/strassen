"""Small irregular physical menus. Independent endpoint and cover checks."""

from fractions import Fraction as Q
from itertools import product
from math import ceil
from unittest import TestCase

from composition.fiftyseven.movement import read
from composition.sixtysix.aperturewidth import orbit


class Seam(TestCase):
    def test_irregular(self):
        for n in range(3, 8):
            for gaps in product((1, 2), repeat=n):
                for w in range(max(gaps) + 1, sum(gaps)):
                    masks = []
                    E = []
                    for i in range(n):
                        j = i
                        width = w
                        while gaps[j % n] < width:
                            width -= gaps[j % n]
                            j += 1
                        masks.append(sum(1 << (l % n) for l in range(i + 1, j + 1)))
                        E.append(j)
                    p, b = orbit(E, n)
                    y = 0
                    for i in range(n):
                        y = E[y % n] % n
                    U = []
                    for i in range(p):
                        U.append(y)
                        y = E[y] % n
                    self.assertEqual(len(set(U)), p)
                    self.assertEqual(y, U[0])
                    V = sum(1 << j for j in U)
                    self.assertTrue(all((V & r).bit_count() >= b for r in masks))
                    attacks = [
                        sum(((r >> h) & 1) << i for i, r in enumerate(masks))
                        for h in range(n)
                    ]
                    self.assertTrue(all((V & a).bit_count() == b for a in attacks))
                    sets = {0}
                    for s in range(1, 1 + (p - 1) // b + 1):
                        sets = {a | z for a in attacks for z in sets}
                        k = min(
                            (
                                r.bit_count()
                                for r in range(1, 1 << n)
                                if all(r & ~u for u in sets)
                            ),
                            default=0,
                        )
                        predicted = 0 if p <= b * s else 1 + s * ceil(Q(b, p - b * s))
                        self.assertEqual(k, predicted)

    def test_lifts(self):
        d = read("aperturewidth", 66)
        table = {}
        for n, k, panels in d["frames"]:
            for sign, N, A, rows in panels:
                self.assertEqual(Q(*rows[0][1:3]), Q(n, k - 1))
                self.assertEqual(Q(*rows[-1][1:3]), Q(n, k))
                table[n, sign] = [v[3] for v in rows]
                if sign:
                    self.assertEqual(
                        (N * N - A * A) ** 2 + (2 * N * A) ** 2, (N * N + A * A) ** 2
                    )
        self.assertEqual(table[598, -1], [301, 0, 0])
        self.assertEqual(table[598, 1], [301, 301, 0])
        self.assertEqual(table[1201, -1], [301, 601, 1201])
        self.assertEqual(table[1200, -1], [301, 901, 0])

    def test_return(self):
        from math import comb

        from composition.sixtysix.aperturewidth import assay

        for t in (3, 4):
            h = 298 + t
            self.assertLess(
                (1 << t) * comb(2 * h, t) * ((1 << t) - 1) ** 303, h * (1 << t) ** 303
            )
        _, _, frames = assay(1024, 3)
        self.assertEqual([x[-1][-1][1:3] for x in frames], [[1024, 3]] * 3)
        # One real prefix and its translates. The denominator is 1024.
        for center in (0, 1, 511, 1023):
            values = [-1 if i < center else 1 for i in range(1024)]
            v = sum(values)
            bad = []
            for j, h in enumerate(values):
                if abs(v) < 4:
                    bad.append(j)
                v -= 2 * h
            self.assertEqual(
                sorted(bad), sorted((center + k) % 1024 for k in (511, 512, 513))
            )

    def test_seven(self):
        tight, slack = read("aperturewidth", 66)["seven"]
        self.assertEqual(tight, [4, None])
        x, y, z = slack[1]
        for i, j, k in product(range(5), repeat=3):
            self.assertTrue(
                any(
                    (i - a) % 5 >= 2 and (j - b) % 5 >= 2 and (k - c) % 5 >= 2
                    for a, b, c in zip(x, y, z, strict=True)
                )
            )
