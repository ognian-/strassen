import json
import unittest
from itertools import combinations
from pathlib import Path


class StopBooks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(Path("artifacts/campaign56/bookbounds.json").read_text())

    def test_distance(self):
        for row in self.rows:
            for _, _, b, (H, P, Q), _ in row["new"]:
                seen = {}
                for length, address in H:
                    ball = [address]
                    if any(w == length for w, x in P):
                        ball.extend(address ^ (1 << k) for k in range(b))
                    for received in ball:
                        self.assertEqual(seen.setdefault(received, length), length)
                self.assertEqual(len(set(map(tuple, Q))), len(Q))
                for (u, x), (v, y) in combinations(P, 2):
                    self.assertTrue(u != v or (x ^ y).bit_count() >= 3)
                for i, (u, x) in enumerate(Q):
                    for j, (v, y) in enumerate(P):
                        self.assertTrue(i == j or u != v or (x ^ y).bit_count() >= 2)

    def test_contacts(self):
        for i, k, p, q, pair in [
            (0, "reliable", 1, 1, [1, 2, 3]),
            (0, "exposed", 2, 3, [2, 5]),
            (0, "exposed", 3, 2, [0, 2]),
            (1, "exposed", 3, 5, [0, 5]),
        ]:
            b = [q * t + p * j for j, t in enumerate(self.rows[i][k])]
            self.assertEqual([j for j, t in enumerate(b) if t == min(b)], pair)
