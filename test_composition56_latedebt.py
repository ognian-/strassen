"""Independent path checks and capacity cuts for a two-slot reserve."""

import json
from itertools import pairwise, permutations
from pathlib import Path
from unittest import TestCase

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/latedebt.json").read_text()
)


def layers(X, Y, p, d):
    l = []
    for i, j in enumerate(p):
        t = X[i] - Y[j]
        z = 0
        while t % 3 == 0 and z < d:
            t //= 3
            z += 1
        l.append(z)
    return l


class TestLate(TestCase):
    def test_paths(self):
        for row in R["profiles"]:
            d, e = row["layers"], row["early"]
            X, Y = row["x"], row["y"]
            for reserve, floor, rules in row["paths"]:
                for strict, (cost, trail) in zip((True, False), rules, strict=True):
                    if cost < 0:
                        self.assertFalse(trail)
                        continue
                    self.assertEqual(len(trail), cost + 1)
                    self.assertEqual(sorted(trail[0][:e]), list(range(e)))
                    scores = layers(X, Y, trail[0], d)
                    self.assertTrue(
                        all(scores[:e].count(i) == e // d for i in range(d))
                    )
                    if strict:
                        self.assertNotIn(d, scores)
                    for a, b in pairwise(trail):
                        self.assertEqual(
                            sum(i != j for i, j in zip(a, b, strict=True)), 2
                        )
                        self.assertEqual(sorted(a), sorted(b))
                        t = layers(X, Y, b, d)
                        self.assertLessEqual(t.count(d), reserve)
                        if floor:
                            self.assertTrue(all(t.count(j) >= e // d for j in range(d)))
                    self.assertTrue(all(t.count(j) == len(X) // d for j in range(d)))

    def test_obstruction(self):
        row = R["profiles"][1]
        x, y = row["x"], row["y"]
        t = [
            p
            for p in permutations(range(8))
            if sorted(layers(x, y, p, 4)) == [0, 0, 1, 1, 2, 2, 3, 3]
        ]
        self.assertEqual(len(t), 4)
        self.assertTrue(all(min(p[:4]) == 4 for p in t))
        # A shortest provisional source has four blocked pairs. No source with
        # only one blocker can reach the target by splitting four-cycles.
        self.assertEqual(min(j for h, j, _ in row["bins"]), 4)
        self.assertEqual(min(j for h, j, _ in row["bins"] if h <= 1), 6)

    def test_changing_capacity(self):
        for fees, (peak, _, b, paid) in R["reserved"]["permutations"]:
            self.assertEqual(max(paid), peak)
            self.assertEqual(sum(fees), sum(paid))

            def feasible(k, fees=fees):
                due = 0
                for i, q in enumerate(fees):
                    if due > k:
                        return False
                    due = max(0, due + q - k)
                    if due > (2 if i < 3 else 0):
                        return False
                return True

            self.assertTrue(feasible(peak))
            self.assertFalse(feasible(peak - 1))
            self.assertTrue(all(0 <= p <= min(2, q) for p, q in zip(b, fees)))
