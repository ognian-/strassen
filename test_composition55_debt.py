"""Recompute the permutation metric, named paths and borrowing lower bounds."""

import json
from itertools import pairwise, permutations, product
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.debt import schedules


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/debt.json").read_text())


def dist(a, b):
    # Put the images in place from left to right. Each swap splits a cycle.
    u = list(a)
    k = 0
    for i, t in enumerate(b):
        if u[i] != t:
            j = u.index(t)
            u[i], u[j] = u[j], u[i]
            k += 1
    return k


class Releases(TestCase):
    def test_distance_lower(self):
        for rec, expected in zip(
            data()["proofs"], [[5, 4], [6, 4], [None, 4]], strict=True
        ):
            x, y = rec["reverse"]["lists"]
            self.assertEqual(len(set(x + y)), 16)
            G = [[sum((a - b) % z == 0 for z in (3, 9, 27, 81)) for b in y] for a in x]

            def layers(w, G=G):
                return sorted(G[i][t] for i, t in enumerate(w))

            ends = []
            starts = []
            for w in permutations(range(8)):
                if layers(w) == [0, 0, 1, 1, 2, 2, 3, 3]:
                    ends.append(w)
                if max(w[:4]) < 4 and layers(w[:4]) == [0, 1, 2, 3]:
                    starts.append(w)
            strict = [w for w in starts if 4 not in layers(w)]
            self.assertEqual(
                [
                    min((dist(a, b) for a in group for b in ends), default=None)
                    for group in (strict, starts)
                ],
                expected,
            )
            self.assertEqual(len(ends), rec["reverse"]["target"])
            for i, path in enumerate(rec["reverse"]["paths"]):
                if not path:
                    self.assertFalse(strict)
                    continue
                self.assertIn(tuple(path[0]), starts if i % 2 else strict)
                self.assertIn(tuple(path[-1]), ends)
                for a, b in pairwise(path):
                    self.assertEqual(dist(a, b), 1)
                    self.assertNotIn(4, layers(b))
                    if i >= 2:
                        self.assertEqual(set(layers(b)), set(range(4)))

    def test_borrow(self):
        for record in data()["four_dates"]:
            for _, _, _, fees, _, [best, count] in record["policies"]:
                v = [tuple(fees)]
                for i in range(3):
                    new = []
                    if fees[i]:
                        for z in v:
                            y = list(z)
                            y[i] -= 1
                            y[i + 1] += 1
                            new.append(tuple(y))
                    v += new
                low = min(max(z) for z in v)
                self.assertEqual(best[0], low)
                self.assertEqual(count, sum(max(z) == low for z in v))
                self.assertEqual(low, 3 if fees[2] else 0)
        for f in product(range(4), repeat=4):
            [high, _, held, used], _ = schedules(f)
            self.assertEqual(sum(f), sum(used))
            self.assertGreaterEqual(high, max(f) - 1)
            for i, k in enumerate(held):
                self.assertEqual(sum(used[: i + 1]) + k, sum(f[: i + 1]))

    def test_authorizations(self):
        a, b, c = data()["proofs"]
        self.assertEqual(
            [e["reverse"]["prices"] for e in (a, b, c)],
            [[5, 4, 5, 4], [6, 5, 6, 5], [-2, 5, -2, 5]],
        )
        self.assertEqual(
            [len(s["borrow"]) - 1 for trial in (a, b, c) for s in trial["fronts"]],
            [5, 4, 6, 4, 4],
        )
        self.assertEqual([r[1][0][0] for r in data()["faults"]], [110, 326])
