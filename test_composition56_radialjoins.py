"""Independent backward interval test, using numerators in base three."""

import json
from itertools import product
from math import isqrt
from pathlib import Path
from unittest import TestCase

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/radialjoins.json").read_text()
)


def accepts(row):
    q = 1
    old = {i: [(-1, 1)] for i in range(4) if row[-1] in (i, None)}
    for h in row[-2::-1]:
        table = {}
        for i in range(4):
            if h not in (i, None):
                continue
            parts = []
            for j, data in old.items():
                for d in range(-2, 3):
                    if (2 * j - 3 * i - d) % 4:
                        continue
                    for a, b in data:
                        A = max(-3 * q, 2 * a - 2 * d * q)
                        B = min(3 * q, 2 * b - 2 * d * q)
                        if A < B:
                            parts.append((A, B))
            new = []
            for a, b in sorted(parts):
                if new and new[-1][1] > a:
                    u, v = new.pop()
                    new.append((u, max(v, b)))
                else:
                    new.append((a, b))
            if new:
                table[i] = new
        q *= 3
        old = table
    return bool(old)


class TestRadialJoin(TestCase):
    def test_backward(self):
        pattern = R["assignment"]
        self.assertFalse(accepts(pattern))
        self.assertGreater(R["arity"], 3)
        self.assertEqual(
            [i for i, n in R["delete"]],
            [j for j, t in enumerate(pattern) if t is not None],
        )
        self.assertEqual(len(R["delete"]), R["arity"])

    def test_physical(self):
        for i, start in R["delete"]:
            self.assertEqual((start + 1) % 4 ** R["size"], 0)
            for c, ordinary in product((1, 2), (False, True)):
                n = start
                for j, h in enumerate(R["assignment"]):
                    if h is not None:
                        r = (isqrt(n - c) + 1) // 2
                        self.assertEqual((r % 4 == h), j != i)
                    for _ in range(4 if ordinary else 2):
                        if ordinary:
                            n = 3 * n + 1 if n % 2 else n // 2
                        else:
                            self.assertEqual(n % 2, 1)
                            n = (3 * n + 1) // 2

    def test_rights(self):
        for t, count, _, rights in R["rights"][:4]:
            valid = [v for v in product(range(4), repeat=t) if accepts(v)]
            self.assertEqual(len(valid), count)
            for f, m in zip((1, 2), rights):
                classes = {
                    tuple(accepts(v + w) for w in product(range(4), repeat=f))
                    for v in valid
                }
                self.assertEqual(len(classes), m)
