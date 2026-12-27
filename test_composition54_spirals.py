"""Walk both spirals, list short paths and check the integer bound machinery."""

from collections import Counter
from itertools import combinations, pairwise, product
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import sympy as sp

from composition.fiftyfour import _compass as cp
from composition.fiftyfour import _radiusproof as pf
from composition.fiftyfour.common import past


def square(n):
    x = y = 0
    d, e = 1, 0
    for _ in range(n):
        yield (x, y)
        x, y = x + d, y + e
        if x == y > 0 or x < 0 and y in (-x, x) or x > 0 and y == 1 - x:
            d, e = -e, d


def radius(s, p, q):
    a, b = p[0] - q[0], p[1] - q[1]
    if s == "triangle":
        return abs(a) + abs(b)
    if s == "hex":
        return max(abs(a), abs(b), abs(a + b))
    return max(abs(a), abs(b))


class Coordinates(TestCase):
    def test_inverses(self):
        for i, p in enumerate(square(6561), 1):
            self.assertEqual(cp.place("square", i), p)
            self.assertEqual(cp.address("square", *p), i)
        for k in ("hex", "triangle"):
            seen = set()
            for r in range(24):
                if k == "hex":
                    ring = {
                        (x, y)
                        for x, y in product(range(-r, r + 1), repeat=2)
                        if max(abs(x), abs(y), abs(x + y)) == r
                    }
                else:
                    ring = {(x, r - x) for x in range(r + 1)}
                indices = set(range(len(seen) + 1, len(seen) + 1 + len(ring)))
                self.assertEqual({cp.place(k, i) for i in indices}, ring)
                self.assertEqual({cp.address(k, *p) for p in ring}, indices)
                seen |= ring

    def test_lower_construction(self):
        points = list(square(169))
        for r in range(1, 7):
            for m in (r - 1, r):
                for i, j in product(range(-m, m + 1), range(-r, r + 1)):
                    a, b = (i, -m), (j, r)
                    if m == r:
                        a, b = b, a
                    self.assertLess(points.index(a), points.index(b))
                    self.assertEqual(radius("square", a, b), m + r)

    def test_short_paths(self):
        for k, rec in past(54, "pathfront")["boards"].items():
            labels = cp.board(k).coords
            R = np.array([[radius(k, a, b) for b in labels] for a in labels])
            for n in range(1, 4):
                free = Counter()
                fixed = Counter()
                for w in combinations(range(32), n + 1):
                    a = tuple(R[i, j] for i, j in pairwise(w))
                    free[a] += 1
                    if w[0] == 0:
                        fixed[a] += 1
                self.assertEqual(
                    rec["levels"][n][2:5],
                    [max(fixed.values()), fixed[(1,) * n], max(free.values())],
                )
            v, w, _ = rec["winners"]["ordered"]
            F = Counter({0: 1})
            for r in w:
                F = Counter(
                    {j: sum(F[i] for i in range(j) if R[i, j] == r) for j in range(32)}
                )
            self.assertEqual(v, sum(F.values()))

    def test_every_transition(self):
        for k, rec in past(54, "shellmap")["boards"].items():
            labels = list(map(tuple, rec["coordinates"]))
            R = Counter()
            for i, a in enumerate(labels):
                for j, b in enumerate(labels[i:], i):
                    R[i, radius(k, a, b)] += 1
                    for h in range(4):
                        u, v = cp.board(k).observe(i + 1, j + 1, h)[5]
                        self.assertEqual(
                            (u + 1j * v) * (1j**h), complex(b[0] - a[0], b[1] - a[1])
                        )
            self.assertEqual(
                rec["with_previous"][3],
                [len(R), max(R.values()), sum(v * (v - 1) // 2 for v in R.values())],
            )


class Certificates(TestCase):
    def test_coordinatewise(self):
        rng = np.random.default_rng(54089)
        with pf.compiler() as so:
            query = pf.Order(so)
            for n in (1, 43, 64, 65, 257, 513):
                a = np.zeros((n, 32), dtype=np.int64)
                a[:, :7] = rng.integers(0, 20, size=(n, 7))
                a[n // 2 :] = a[n // 2 :] // 2
                a[1 : 1 + n // 5] = a[: n // 5].copy()
                best = {
                    tuple(x)
                    for x in a
                    if x.any()
                    and not np.any(np.all(a >= x, axis=1) & np.any(a > x, axis=1))
                }
                H = np.ascontiguousarray(a[query.pareto(a)])
                self.assertEqual(len(H), len(best))
                self.assertEqual(set(map(tuple, H)), best)
                query.check(H, a)
                for _ in range(5):
                    i = int(rng.integers(n))
                    b = a.copy()
                    b[i, int(rng.integers(32))] = 30
                    self.assertEqual(query.miss(len(H), H, n, b), i)

    def test_cycles(self):
        result = past(54, "radiusrate")
        for a in [
            *result["series"],
            dict(name="prime2", length=3, **result["single_pattern"]),
        ]:
            k, b = a["name"], a["length"]
            r = cp.board(k).coords
            H = sp.eye(32)
            for j, d in enumerate(a["pattern"]):
                M = sp.Matrix(
                    [
                        [
                            int(radius(k, x, y) == d and (j % b == 0 or u <= v))
                            for v, y in enumerate(r)
                        ]
                        for u, x in enumerate(r)
                    ]
                )
                H = H * M
            p = sp.Poly(H.charpoly())
            e = a["period"]
            l, h = a["block_rate_units_1e16"]
            f = sp.Poly.from_list(a["factor"], p.gen)
            self.assertTrue(p.rem(f).is_zero)
            self.assertEqual(h, l + 1)
            lo = sp.Rational(l, 10**16) ** e
            hi = sp.Rational(h, 10**16) ** e
            self.assertLess(f.eval(lo) * f.eval(hi), 0)
            if b == 1:
                self.assertEqual(p.count_roots(hi, sp.oo), 0)
        self.assertGreater(result["series"][8]["block_rate_units_1e16"][0], 40 * 10**16)
        self.assertLess(
            result["single_pattern"]["block_rate_units_1e16"][1], 35 * 10**16
        )

    def test_short_closed_system(self):
        Z = pf.alphabet("square", 2)
        w = (2, 2)
        H = pf.cycle(Z, w)
        checks = []

        def independent(self, upper, images):
            for row in images:
                checks.append(any(all(a >= b for a, b in zip(u, row)) for u in upper))

        with patch.object(pf.Order, "check", independent), pf.compiler() as lib:
            data = pf.construct(lib, Z, w, H, pf.root(H))
        self.assertEqual(len(checks), 370)
        self.assertTrue(all(checks))
        self.assertEqual(data["rays"], past(54, "radiusrate")["series"][1]["rays"])
