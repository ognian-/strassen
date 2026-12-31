"""Directed overlap bounds and the independent reverse walk at twelve gaps."""

import unittest
from collections import Counter
from itertools import accumulate, combinations, pairwise

import numpy as np

from composition.fiftyseven.rightsets import read
from composition.fiftysix.tailguard import palettes
from composition.sixty.movement_support import model, pack, project, whole


def reverse(env, path, start, end):
    # Grow in the opposite direction and charge each added site by its distance
    # to every older site of that partial path.
    E, I, D = env
    ds = [y - x for x, y in combinations(accumulate(path, initial=0), 2)]
    assert len(ds) == len(set(ds)) == 78
    assert path[0] in E and path[-1] in E and set(path[1:-1]) <= set(I)
    used = {u + v for u, v in pairwise(path)}
    assert len(used) == 11 and set(D) & set(ds) == used
    assert sum(path) == sum(E) + sum(I) - 285
    assert not (set(range(1, 34)) - set(E) - set(I)) & set(ds)
    assert set(E) - set(path) == {start, end}
    room = set(I) - set(path)
    count = Counter()

    def step(A, free, orders, spent):
        count[len(A) - 1] += 1
        for g in free or [end]:
            d = A[-1] - A[-2] + g
            if d not in orders:
                continue
            now = A[-1] + g
            new = {now - j for j in A[:-2]}
            if not new & spent:
                step(A + [now], free - {g}, orders - {d}, spent | new)

    step([0, start], room, set(D) - used, set(ds) | set(D) | set(range(1, 34)))
    return count


class JoinedWindows(unittest.TestCase):
    def test_twelve(self):
        data = read("movement_twelve", 60)
        panels = [model(d, s) for d, s in palettes(2)]
        hits = Counter()
        self.assertEqual(len(data["passed"]), 101)
        self.assertEqual(sum(data["spare"]), 307)
        self.assertEqual(data["starts"], [134, 271, 200, 140, 24, 0])
        for i, path, u, v, terms in data["complements"]:
            self.assertEqual(len(path), 12)
            self.assertEqual(len(path), len(set(path)))
            hits += reverse(panels[i], path, v, u)
            self.assertEqual(terms[-1], 0)
        self.assertEqual(hits, dict(enumerate((134, 366, 350, 240, 44, 7), 1)))
        self.assertEqual(sum(n for a, b, n in data["three"] if a > b), 9)

    def test_widths(self):
        for d in read("movement_support", 60):
            b = d["paths"]
            table = read("movement_windows", 60)[b - 1]
            self.assertEqual([x[:4] for x in d["windows"]], table["joint"])
            for row in d["windows"]:
                self.assertEqual(row[3:], sorted(row[3:], reverse=True))
            for shape, a, t, accepted, live, amount in d["shapes"]:
                self.assertEqual(sum(shape), 22 + b)
                self.assertLessEqual(amount, min(live, accepted))
                if max(shape) <= 12:
                    self.assertEqual((a, t, amount), (0, 0, live))
            rows = [model(d, s) for d, s in palettes(b)]
            # Verify that ignoring all interactions really does leave
            # a possible whole twelve-span, when that length is available.
            if b > 1:
                self.assertTrue(all(whole(12, *q) for q in rows))

    def test_edges(self):
        # Complementary windows differing by one gap on both sides.
        # Endpoints u,v must satisfy v=u+1. Widths 1,11,1 give totals
        # u,285-u,u+1 and the final height 286+u.
        for b in (2, 3):
            rows = [model(d, s) for d, s in palettes(b)]
            stage = np.zeros((9, len(rows)), dtype=bool)
            project(b, pack(rows), [1, 11, 1], [0, 12], False, stage, {0})
            for (E, I, D), ok in zip(rows, stage[5], strict=True):
                if not ok:
                    continue
                total = sum(E) + sum(I)
                r = 22 + b - 13 - 2 * (b - 1)
                pay = sum(E[: 2 * b - 2]) + sum(D[: 2 * b - 2])
                mins = sorted(set(range(34, 77)) - set(D))[:r]
                self.assertTrue(
                    any(
                        u + 1 in E and 3 * (total - 286 - u) >= sum(mins) + pay
                        for u in E
                    )
                )

    def test_outer_labels(self):
        for b in (1, 2, 3):
            for d, s in palettes(b):
                E, I, D = model(d, s)
                self.assertLess(sum(D[-10:]) + max(E) + 33, 570)
                if b >= 2:
                    self.assertLess(sum(E[-2:]) + 1, 34)
        d, s = next(palettes(3))
        E, I, D = model(d, s)
        a = (9, 29, 17, 27, 22, 31, 16, 32, 19, 33, 24, 26, 28, 11)
        b = (9, 33, 19, 32, 16, 31, 26, 28, 22, 27, 17, 24, 29, 11)
        self.assertEqual(sorted(a), sorted(b))
        charges = []
        for i, w in enumerate((a, b)):
            self.assertEqual((w[0], w[-1], sum(w)), (9, 11, 324))
            self.assertTrue({9, 11} <= set(E))
            self.assertTrue(set(w[1:-1]) <= set(I))
            distances = [q - p for p, q in combinations(accumulate(w, initial=0), 2)]
            self.assertEqual(len(set(distances)), 105)
            self.assertEqual({x for x in distances if x <= 33}, set(w))
            pairs = {x + y for x, y in pairwise(w)}
            self.assertEqual(len(pairs), 13)
            self.assertEqual(set(distances) & set(D), pairs)
            self.assertEqual([x in distances for x in (285, 286)], [not i, not i])
            charges.append(pairs)
        self.assertEqual(len(charges[0] & charges[1]), 10)

    def test_move_prices(self):
        data = read("movement_rims", 60)
        a = data["first"]
        _, fees = next(palettes(3))
        base = {u + v for u, v in pairwise(a)}
        rows = data["tests"]
        choices = {tuple(sorted((base - set(h)) | set(k))) for h, k, *_ in rows}
        expected = {tuple(sorted(base))}
        for u, v in combinations(base, 2):
            for j in set(fees) - base:
                k = u + v - j
                if k in set(fees) - base and k > j:
                    expected.add(tuple(sorted((base - {u, v}) | {j, k})))
        self.assertEqual(choices, expected)
        self.assertEqual(len(expected), 20)

        # Start from the higher end and count all complete adjacency lists,
        # inspecting higher intervals only after the final payment.
        def visit(w, remaining, sums):
            if not remaining:
                if w[-1] + 9 in sums:
                    yield w + [9]
                return
            for n in sums:
                t = n - w[-1]
                if t in remaining:
                    yield from visit(w + [t], remaining - {t}, sums - {n})

        for h, k, _, count, bypass, left in rows:
            costs = (base - set(h)) | set(k)
            offered = list(visit([11], set(a[1:-1]), costs))
            self.assertEqual(len(offered), count)
            clear = 0
            for w in offered:
                ds = [v - u for u, v in combinations(accumulate(w, initial=0), 2)]
                if 285 in ds and 286 in ds:
                    continue
                clear += 1
                self.assertTrue(
                    len(set(ds)) < 105
                    or set(ds) & set(fees) != costs
                    or {v for v in ds if v <= 33} != set(a)
                )
            self.assertEqual((clear, left), (bypass, 0))
