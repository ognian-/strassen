import json
import unittest
from pathlib import Path

import numpy as np
from sympy import isprime

from composition.fiftysix._oriented import board, cuts
from composition.fiftysix.physicalodd import segment


def label(r, j, m, c, key):
    h = 4 * r // m

    def mark(i):
        x = (2 * r - 1) ** 2 + c + j - 1 + i * h
        if key == "prime":
            return int(isprime(x))
        for _ in range((h & -h).bit_length() - 1 + int(key[8:])):
            x = (3 * x + 1) // 2 if x % 2 else x // 2
        return x % 2

    assert 1 <= j <= h and r % m == 0
    return sum(mark(i) << i for i in range(2 * m))


class TestPhysical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/physicalodd.json").read_text())

    def test_supply(self):
        for n, b in self.data.items():
            n = int(n)
            _, C, O, reps, _ = board(n // 2)
            for band in b["bands"].values():
                for sel, bank in band["labels"].items():
                    c, key = sel.split("/")
                    columns = band["table"][sel]["attained"]
                    need = abs(C[:, columns]).max(axis=1)
                    self.assertEqual(
                        {x: len(v) for x, v in bank},
                        {x: need[x] for x in reps if need[x]},
                    )
                    addresses = set()
                    for x, group in bank:
                        for r, j, w in group:
                            self.assertEqual(w, label(r, j, n // 2, int(c), key))
                            self.assertEqual(x, O[w])
                            self.assertNotIn((r, j), addresses)
                            addresses.add((r, j))

    def test_segment_and_cuts(self):
        for a in (100, 575, 2026):
            small = [p for p in range(2, 50) if isprime(p)]
            self.assertEqual(
                segment(a, 184, small).tolist(), [isprime(i) for i in range(a, a + 184)]
            )
        for n in (12, 14):
            possibilities = set(cuts(n))
            for q in (6, 16, 19, 64):
                for b in range(q):
                    for a in range(q):
                        x = sum(int(2 * ((a + i * b) % q) >= q) << i for i in range(n))
                        self.assertIn(x, possibilities)

    def test_swaps(self):
        for n, b in self.data.items():
            n = int(n)
            masks, C, *_ = board(n // 2)
            for j, row in b["witnesses"].items():
                a = list(range(n))
                for i in row["swaps"]:
                    a[i], a[i + 1] = a[i + 1], a[i]
                k = row["cut"]
                a = a[k:] + a[:k]
                self.assertEqual(sorted(a[n // 2 :]), row["window"])
                signs = np.ones(len(masks), dtype=np.int64)
                beta = np.zeros(len(masks), dtype=np.int64)
                for i, h in enumerate(a):
                    x = (masks >> h) & 1
                    beta = beta * (1 + 2 * x) + (x << i)
                    if i >= n // 2:
                        signs *= 2 * x - 1
                self.assertEqual(C[masks, int(j)] @ beta, row["offset"])
                self.assertEqual(C[masks, int(j)] @ signs, row["signed"])
