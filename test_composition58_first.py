"""Independent checks for prefix histories and the inverse protocol."""

import unittest
from itertools import combinations

from composition.fortyseven.common import past


def faces(base, n):
    return [frozenset(t) for t in combinations(sorted(base), n)]


def plans(u, lines, c):
    if c == u:
        return [t for t in faces(c, 3) if not any(t <= line for line in lines)]
    pairs = [p for p in faces(c, 2) if all(not p <= l or l <= c for l in lines)]
    return pairs or faces(c, min(1, len(c)))


def histories(document):
    previous = [frozenset()]
    for size, menu in enumerate(document["nested"], 1):
        m = [frozenset(p) for p in menu]
        assert all(len(t) == size and any(a <= t for a in previous) for t in m)
        previous = m
    return previous


class TestFirst(unittest.TestCase):
    def test_points_and_prices(self):
        for rec in past(58, "first"):
            pts = dict(zip("abcdef"[: rec["n"]], rec["points"], strict=True))
            lines = [frozenset(t) for t in rec["lines"]]
            for t in faces(pts, 3):
                (a, b), (c, d), (e, f) = (pts[k] for k in sorted(t))
                self.assertEqual(
                    a * (d - f) + c * (f - b) + e * (b - d) == 0,
                    any(t <= l for l in lines),
                )
            u = frozenset(pts)
            final = histories(rec)
            for k in range(len(u) + 1):
                for c in faces(u, k):
                    self.assertTrue(
                        any(x.isdisjoint(p) for x in plans(u, lines, c) for p in final)
                    )

    def test_unique_obstruction(self):
        u = frozenset("abcdef")
        pairs = list(map(frozenset, ["cd", "be", "af", "ce", "cf", "ef"]))
        all_three = [
            m
            for m in combinations(faces(u, 3), 3)
            if all(any(a.isdisjoint(t) for t in m) for a in pairs)
        ]
        self.assertEqual(len(all_three), 2)
        self.assertTrue(
            all(len(p & q) == 1 for m in all_three for p, q in combinations(m, 2))
        )
        failed = [
            r for r in past(58, "first") if r["single"] != list(map(len, r["nested"]))
        ]
        self.assertEqual([r["lines"] for r in failed], [["abc", "ade", "bdf"]])

    def test_inverse(self):
        data = past(58, "measure")
        self.assertEqual((data["population"], data["classes"]), (352, 337))
        cases = [[frozenset(t) for t in g] for _, two in data["ambiguity"] for g in two]
        for kind, n in [("quadrilaterals", 30), ("control", 31)]:
            if n == 31:
                cases.append([])

            def reading(g, c):
                return len(plans(frozenset("abcdef"), g, frozenset(c))[0]) == (
                    2 if len(c) == 2 else 1
                )

            depth, tree, _ = data[kind]["adaptive"]
            count, qs, *_ = data[kind]["fixed"]
            self.assertEqual((depth, count, len(qs)), (7, 10, 10))
            self.assertEqual(len({tuple(reading(g, c) for c in qs) for g in cases}), n)
            for i, g in enumerate(cases):
                r = tree
                for _ in range(depth):
                    if isinstance(r, int):
                        break
                    r = r[1 + int(reading(g, r[0]))]
                self.assertEqual(r, i)

    def test_blind(self):
        data = past(58, "blind")
        u = frozenset("abcdef")
        both = [list(map(frozenset, row)) for row in data["lines"]]
        for k in range(7):
            for c in faces(u, k):
                x, y = [plans(u, g, c) for g in both]
                self.assertTrue(
                    any(
                        all(any(p.isdisjoint(t) for t in ts) for ts in (x, y))
                        for p in histories(data["unknown_until_stop"])
                    )
                )
                options = set(x) & set(y) or faces(c, 1)
                self.assertTrue(
                    any(
                        p.isdisjoint(t)
                        for p in histories(data["final_common_at_best_worst_premium"])
                        for t in options
                    )
                )
