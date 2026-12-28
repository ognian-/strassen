"""Literal continuations, public phases and lifted physical rows."""

import json
from itertools import product
from math import isqrt
from pathlib import Path
from unittest import TestCase

BASE = Path(__file__).parent / "artifacts/campaign56"
P = json.loads((BASE / "publicray.json").read_text())
R = json.loads((BASE / "radialjoins.json").read_text())


def radius(n, c):
    return ((isqrt(n - c) + 1) // 2) % 4


class TestPublic(TestCase):
    def test_intersections(self):
        old = P["older"]
        self.assertEqual(list(map(len, old["before"])), [17, 5, 8, 2, 5, 1, 2, 0])
        self.assertEqual(list(map(len, old["after"])), [16, 4, 8, 2, 4, 0, 2, 0])
        regular = set()
        for start in range(32, old["scan"] + 1, 16):
            if [radius(start >> i, 2) for i in range(5)] == [3, 2, 1, 1, 0]:
                regular.add(start)
        self.assertEqual(regular, {32})

    def test_laps(self):
        old = P["older"]
        for sched, cap, starts in old["branches"]:
            for row, x in zip(old["rows"], starts):
                self.assertEqual(x % 16, 0)
                self.assertEqual([radius(x >> i, 2) for i in range(5)], [3, 2, *row])
                y = x // 16
                for b in sched:
                    self.assertGreaterEqual(y, 2)
                    self.assertEqual(y % 2, b)
                    y = (3 * y + b) // 2 if b else y // 2
                self.assertGreaterEqual(y, 2)
        self.assertEqual([x[1] for x in old["branches"][-4:]], [32, 54, 82, 120])

    def test_real_paths(self):
        self.assertEqual(P["hidden"], 37)
        for i, j, z in P["lifts"]:
            for c, ordinary in product((1, 2), (True, False)):
                start = int(z)
                self.assertEqual((start + 1) % 4 ** R["size"], 0)
                h = 4 if ordinary else 2
                vector = []
                y = start
                for _ in range(h * R["size"]):
                    vector.append(radius(y, c))
                    if y % 2:
                        y = 3 * y + 1
                        if ordinary:
                            continue
                    y //= 2
                self.assertEqual(vector[1:h], [0] * (h - 1))
                self.assertEqual(
                    [
                        k
                        for k, d in enumerate(R["assignment"])
                        if d is not None and d != vector[k * h]
                    ],
                    [i],
                )
