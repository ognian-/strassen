"""Independent checks on physical histories, clocks, guards and the Pascal rule."""

import json
import unittest
from itertools import combinations, pairwise, product
from math import comb, pi, sin, sqrt
from pathlib import Path

import numpy as np

from composition.sixtyone.triples import ADVANCED, FIRST
from composition.sixtythree import pascal
from composition.sixtythree.fresh import rank
from composition.sixtytwo.retire import read


def table(name):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign63/{name}.json").read_bytes()
    )


class Retention(unittest.TestCase):
    def test_sections(self):
        for case, (count, values) in table("carry")["menus"].items():
            p, n = map(int, case.split("/"))
            self.assertEqual(p**n, count)
            for k, v in enumerate(values, 1):
                r = next(i for i in range(n) if (2 * i + 1) * k >= n)
                self.assertAlmostEqual(
                    v**2, 1 - 4 * sin(pi / p) ** 2 * r * (n - r) / n**2, 9
                )

    def test_angles(self):
        a = table("sharedangle")
        self.assertEqual(a["count"], 72)
        self.assertEqual(len(a["windows"]), 2)
        for w in a["windows"]:
            self.assertEqual(w["weights"], [["0", "0"], ["1/4", "5/8"], ["1", "1"]])
        from math import cos

        self.assertAlmostEqual(
            cos(4 * a["threshold_deg"] * pi / 180),
            (8003840 + 19209216 * sqrt(3)) / 7696**2,
            9,
        )

    def test_pfaffian(self):
        a = table("frame")
        w = (0, 1, 0, 2, 0)
        seen = set()
        for i, s in product(range(5), [-1, 1]):
            v = w[:i] + w[i + 1 :]
            row = tuple(s * 9 * ((b - a + 1) % 3 - 1) for a, b in combinations(v, 2))
            seen.add(row)
        self.assertEqual(len(seen), 10)
        self.assertEqual([u["resolved"] for u in a["windows"]], [0, 0, 18])
        for _, _, _, _, x in a["transports"]:
            self.assertTrue(np.array_equal(np.array(x).T @ x, np.eye(8)))
            self.assertAlmostEqual(np.linalg.det(x), 1)

    def test_probe_erasures(self):
        a = table("guards")
        for t in (a, table("gallery")["knots"]):
            self.assertEqual(len(t["panel"]), len(set(t["panel"])))
            self.assertTrue(all(t.get("minors", t.get("minors_mod1009"))))
            for (l, r), (p, q) in a["guards"].items():
                for w in t["panel"]:
                    u = r + p + w + q + l
                    self.assertFalse(any(x.swapcase() == y for x, y in pairwise(u)))

        def power(u):
            return u in (u + u)[1:-1]

        for n in range(1, 8):
            for letters in product("gh", repeat=n):
                w = "".join(letters)
                p, q = a["guards"][w[0] + w[-1]]
                self.assertLessEqual(sum(power(w + p + v + q) for v in a["panel"]), 1)

    def test_gallery(self):
        for g, paths in table("gallery")["gallery"].items():
            base = {"ss": [5, 6], "tt": [6, 5], "ts": [6, 6], "st": [6, 6]}[g]
            for i, t in enumerate(paths):
                self.assertEqual(
                    [sum(map(len, row)) for row in t["prefix"]],
                    [u + int(i > 0) for u in base],
                )

    def test_trades_fail_physically(self):
        census = table("trades")["survivors"]
        self.assertEqual(list(map(len, census)), [13, 11])
        for k, old, panels in zip(
            ("first", "advanced"), (FIRST, ADVANCED), census, strict=True
        ):
            answers = table("integral")[k]
            old = [w[1:] for w in old] + ["o0123", "o4567"]
            for extra, (p, fail) in zip(panels, answers, strict=True):
                x = np.array([read(w) for w in old + extra])
                self.assertFalse((x[72:].sum(0) % 2).any())
                self.assertLess(rank(np.delete(x, fail, 0), p), 70)
        j, i, replacement, fail = table("fresh")["retire"][0]
        names = (
            [w[1:] for w in FIRST] + ["o0123", "o4567"] + census[0][j] + [replacement]
        )
        names.pop(i)
        x = np.array(list(map(read, names)))
        self.assertLess(rank(np.delete(x, fail, 0), 3), 70)
        self.assertEqual(len(table("survive")["extension"]["pairs"]), 4)

    def test_pascal_decisions(self):
        for spec in table("pascal")["illustrations"]:
            k = spec["k"]
            y, x, _, _ = pascal.switch(k)
            delta, low = spec["d"], spec["d0"]
            threshold = spec["threshold"]
            visited = set()
            samples = [
                (1 / (1 + t), lambda j, t=t: t**j) for t in [i / 16 for i in range(17)]
            ]
            samples.append(((pi - 3) / 2, lambda j: 1 / (3 * comb(2 * j + 4, 3))))
            for value, m in samples:
                for s, t, w in product([-1, 1], repeat=3):
                    a = m(0) + s * value * low
                    b = m(1) + t * value * delta
                    j = k - 1 if b >= threshold * a else k
                    visited.add(j)
                    high = m(j) + w * value * delta
                    den = j - 1 + j * y
                    u = 1 + y * (1 - (1 + y) / den)
                    v = y ** (2 - j) / den
                    p = u * a - b + v * high
                    d = (-(u - x + v * x**j) + (1 + x) * (1 - j * v * x ** (j - 1))) / (
                        1 + 2 * x - threshold
                    )
                    top = p / (u - u * low - delta * (1 + v))
                    h = u - d * threshold
                    bottom = (p + d * (b - threshold * a)) / (
                        (1 + x) * (h + (d - 1) * x + v * x**j)
                        + low * h
                        + delta * (1 - d + v)
                    )
                    self.assertLessEqual(bottom, value + 1e-10)
                    self.assertGreaterEqual(top, value - 1e-10)
                    estimate = 2 * bottom * top / (bottom + top)
                    self.assertLessEqual(
                        abs(estimate / value - 1), spec["error"] + 1e-10
                    )
            self.assertEqual(visited, {k - 1, k})

    def test_blind_cycles(self):
        data = table("directions")
        for w in data["six"]:
            used = set()
            point = 0
            pairs = set()
            triples = set()
            for i in w:
                self.assertNotIn(point, used)
                used.add(point)
                others = [j for j in range(5) if j != i and point >> j & 1]
                for j in others:
                    if i < j:
                        pairs.symmetric_difference_update([(i, j)])
                for j, k in combinations(others, 2):
                    triples.symmetric_difference_update([(i, j, k)])
                point ^= 1 << i
            self.assertEqual((point, pairs, len(triples)), (0, set(), 6))
            for v in range(5):
                self.assertTrue(any(v not in t for t in triples))
        self.assertEqual(data["success_by_price"][:9], [0] * 8 + [5])

    def test_two_circle_formula(self):
        for n, m in product([1, 2, 4, 6, 8, 10, 16], repeat=2):
            for r, s in product(range(n // 2 + 1), range(m // 2 + 1)):
                a, b = min(n, 2 * r + 1), min(m, 2 * s + 1)
                k = 1
                while (k * a) // n * b < m or (k * b) // m * a < n:
                    k += 1
                v = k * b // m
                covered = {
                    ((i * n // k + j) % n, (i * v * m // k + l) % m)
                    for i, j, l in product(range(k), range(a), range(b))
                }
                self.assertEqual(len(covered), n * m)

    def test_three_circle_obstruction(self):
        profiles = table("tori")
        self.assertEqual(len(profiles), 16)
        for t in profiles:
            centers = []
            for x, y, z in product(range(8), repeat=3):
                ok = True
                for index, (a, b, c) in enumerate([(x, y, z), (y, x, z), (z, x, y)]):
                    for j in [(a - 1) % 8, a, (a + 1) % 8]:
                        if j in [0, 2, 4]:
                            r, h = t["axes"][index][j // 2]
                            if (r * b + h - c) % 8:
                                ok = False
                if ok:
                    centers.append([x, y, z])
            self.assertEqual(len(centers), t["available"])
            self.assertEqual(len({tuple(c) for c, _ in t["required"]}), 24)
            for c, i in t["required"]:
                x, y, z = i // 64, (i // 8) % 8, i % 8
                self.assertEqual(
                    [
                        u
                        for u in centers
                        if (x - u[0] + 1) % 8 < 3
                        and (y - u[1] + 1) % 8 < 3
                        and (z - u[2] + 1) % 8 < 3
                    ],
                    [c],
                )

    def test_filled_menu(self):
        face = table("directions")["filled_search"]
        self.assertEqual(face["menus"][:17], [0] * 16 + [3])
        v = face["sample"]
        for triple in reversed(list(combinations(range(5), 3))):
            self.assertEqual(
                v % 5, 1 if 0 in triple and len(set(triple) & {3, 4}) == 1 else 4
            )
            v //= 5
