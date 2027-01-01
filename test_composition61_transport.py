"""Verify the repaired spin signs, each individual five-axis law and the shortest return."""

import itertools as it
import json
import unittest
from pathlib import Path

import numpy as np

from composition.sixtyone.transport import E, I, edges, pairs


class Frames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign61/transport.json").read_text()
        )

    def test_squares(self):
        for m, c in self.data["corrections"].items():
            S = set(map(tuple, c["sample"]))
            self.assertEqual(len(S), c["minimum"])
            for index, (i, j) in enumerate(pairs):
                a, b = 1 << i, 1 << j
                for x in range(16):
                    if x & (a | b):
                        continue
                    T = {(x, x + a), (x, x + b), (x + a, x + a + b), (x + b, x + a + b)}
                    self.assertEqual(len(S & T) % 2, (int(m) >> index) & 1)
        self.assertEqual(self.data["corrections"]["63"]["count"], 8)

    def test_simple(self):
        self.assertEqual(sum(self.data["cycles"].values()), 14704)
        z = self.data["neutral"]["word"]
        self.assertEqual(len(z), 20)
        states = [0]
        for j in z:
            states.append(states[-1] ^ (1 << j))
        self.assertEqual(len(set(states)), 20)
        self.assertEqual(states[-1], 0)
        for i, j in it.permutations(range(5), 2):
            self.assertEqual(
                sum(u == i and v >> j & 1 for u, v in zip(z, states[:-1], strict=True))
                % 2,
                0,
            )

    def test_join(self):
        R = self.data["join"]
        self.assertEqual(R["bottom"], 135)
        self.assertEqual(R["ratings"]["14"], 7)
        for trial in R["cases"]:
            H = {i: [] for i in range(32)}
            for side, key in enumerate(["first", "second"]):
                for i, (x, y) in enumerate(edges):
                    if trial[key] >> i & 1:
                        H[x + 16 * side].append(y + 16 * side)
                        H[y + 16 * side].append(x + 16 * side)
            for x in trial["vertical"]:
                H[x].append(x + 16)
                H[x + 16].append(x)
            self.assertEqual(sum(map(len, H.values())), 2 * trial["retained"])
            for s in it.product([1, 2], repeat=5):
                # Compose the actual 8x8 matrices from a basis of permanent and control axes.
                U = [E[a] @ E[3 + i] for i, a in enumerate(s)]
                T = {}
                for j in range(32):
                    if j in T:
                        continue
                    S = [j]
                    T[j] = I
                    while S:
                        x = S.pop()
                        for y in H[x]:
                            G = U[(x ^ y).bit_length() - 1]
                            Y = (G if y > x else G.T) @ T[x]
                            if y not in T:
                                S.append(y)
                            self.assertTrue(np.array_equal(Y, T.setdefault(y, Y)))
        self.assertEqual([x["retained"] for x in R["cases"][1:]], [40, 40])
