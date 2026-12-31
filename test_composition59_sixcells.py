"""Address counts, algebraic lifts and aliasing at a single Walsh crossing."""

import unittest
from collections import Counter
from itertools import combinations, product

from composition.fortyseven.common import past


def sign(x, y):
    return (-1) ** ((x & y).bit_count())


class Rectangles(unittest.TestCase):
    def test_population(self):
        for g, lifts in zip(past(59, "cells"), past(59, "five"), strict=True):
            n = g["n"]
            self.assertEqual(past(57, "voidcells")[6 - n]["stages"][5][1], g["stages"])
            self.assertEqual(g["words"], sum(g["statuses"].values()))
            self.assertEqual(len(g["classes"]), 460 if n == 5 else 233)
            seen = set()
            for (dim, group), (i, c, kind, *rest) in zip(
                g["classes"], lifts["classes"], strict=True
            ):
                self.assertEqual(c, len(group))
                if n == 5 and i in {70, 126, 129}:
                    self.assertTrue(rest[0])
                    self.assertEqual(len(rest[1]), 17)
                for w in group:
                    self.assertNotIn(tuple(w), seen)
                    seen.add(tuple(w))
                    p = [divmod(t, 16) for t in w]
                    t = sum(
                        sign(a, c) * sign(b, d) != sign(a, d) * sign(b, c)
                        for (a, b), (c, d) in product(p[:n], p[n:])
                    )
                    self.assertEqual(t, 5)
            self.assertEqual(len(seen), g["statuses"]["possible"])
            self.assertEqual(lifts["outcomes"].get("irrational", 0), 4 if n == 5 else 0)

    def test_return(self):
        p = past(59, "realcells")
        self.assertEqual(len(p["checks"]), 55)
        q = Counter()
        direct = []
        for key, w, d, r in p["checks"]:
            n = key[1]
            kind, data, *extra = r
            if kind == "lines":
                self.assertEqual((data, extra), ([5, 7, 11], ["2176*b + 512"]))
            elif kind == "family":
                self.assertEqual(len(data), 28)
                self.assertEqual(sum(v == [[], []] for _, v in data), 18)
            else:
                self.assertEqual(kind, "finite")
                for row in data:
                    q[n, row[1]] += 1
                    if row[1] == "direct":
                        self.assertEqual(row[2], "-3")
                        direct.append((key, row[0]))
                    if n == 5 and row[1] == "addresses":
                        ((lines, ok),) = row[2]
                        self.assertFalse(ok)
                        self.assertTrue(
                            len(lines) > 2 or any(len(g) == 1 for g in lines)
                        )
                    if n == 4 and row[1] == "addresses":
                        self.assertFalse(all(row[2]))
        self.assertEqual((q[5, "addresses"], q[4, "addresses"]), (34, 36))
        g = past(59, "golden")
        self.assertEqual(len(g), 18)
        self.assertEqual(direct, [(z["list"], z["root"]) for z in g])
        self.assertEqual(len({tuple(z["list"]) for z in g}), 9)
        for z in g:
            a, b = map(int, z["complement"])
            self.assertEqual(abs(a), 1)
            self.assertEqual(b, -3 * a)
            x, y = z["slots"]
            self.assertEqual(sum(sign(i, j) < 0 for i, j in product(x, y)) % 2, 1)

    def test_reconstruct(self):
        from sympy import sqrt, sympify

        q = past(59, "golden")[0]
        self.assertEqual(q["list"], [3, 4, 79])
        x, y = q["slots"]
        h = [
            [
                sympify(a) * sympify(b) * sign(i, j)
                for b, j in zip(q["extra"][1], y, strict=True)
            ]
            for a, i in zip(q["extra"][0], x, strict=True)
        ]
        den = -sum(map(sum, h)) / 3
        self.assertNotEqual(den.expand(), 0)
        phi = (1 + sqrt(5)) / 2
        for r, v in zip(h, [[-phi, -1], [-1, phi - 1]], strict=True):
            for a, b in zip(r, v, strict=True):
                self.assertEqual((a - b * den).expand(), 0)

    def test_prices(self):
        # Coordinates in Z[phi] with phi^2=1+phi.
        panels = {}
        for i, j, k in product([1, -1], repeat=3):
            s = (i, j, k, i * j * k)
            panels[s] = (-j - k - s[3], -i + s[3])
        (good,) = [s for s, v in panels.items() if v == (1, 0)]
        self.assertEqual(good, (1, -1, -1, 1))
        for b, e in [(2, 8), (4, 2), (8, 1)]:
            W = [s for s, (a, c) in panels.items() if (a - 1) % b == c % b == 0]
            self.assertEqual(len(W), e)
            if b == 4:
                self.assertEqual(sum(s[1] == good[1] for s in W), 1)
                self.assertTrue(all(s[0] == good[0] and s[3] == good[3] for s in W))
        for n in (2, 3):
            for cols in combinations(range(4), n):
                survivors = [s for s in panels if all(s[i] == good[i] for i in cols)]
                self.assertEqual(len(survivors), 2 ** (3 - n))
