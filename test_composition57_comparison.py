"""Independent complement and small-cover checks for the fixed announcement."""

import unittest
from itertools import combinations

from composition.fortyseven.common import past

SITES = frozenset("abcdefghi")
LINES = tuple(
    map(frozenset, ["abc", "def", "ghi", "aei", "afh", "bdi", "bfg", "cdh", "ceg"])
)


def faces(base, k):
    return [frozenset(x) for x in combinations(sorted(base), k)]


def available(omission, free):
    if len(omission) == 3:
        return free == SITES and omission not in LINES
    if len(omission) == 2:
        return all(not omission <= line or line <= free for line in LINES)
    return True


class TestComparison(unittest.TestCase):
    def test_histories(self):
        for key, counts in (
            ("compare", [2, 5, 5, 8]),
            ("reversed_tie", [2, 5, 5, 8]),
            ("threshold", [2, 4, 4, 7]),
        ):
            data = past(57, "comparison")[key]
            paths = [path for b in data["branches"] for path in b["paths"]]
            self.assertEqual([len({w[:k] for w in paths}) for k in range(3, 7)], counts)
            a, b = [frozenset(t["first"]) for t in data["branches"]]
            for i in range(10):
                for free in faces(SITES, i):
                    x, y = len(free & a), len(free & b)
                    second = (x > 1 or i == x == 1) if key == "threshold" else x > y
                    menus = data["branches"][int(second)]["paths"]
                    for n in range(3, -1, -1):
                        possible = [t for t in faces(free, n) if available(t, free)]
                        if possible:
                            break
                    self.assertTrue(
                        any(t.isdisjoint(w) for t in possible for w in menus),
                        (key, free),
                    )

    def test_only_three_radii_can_serve_all_ties(self):
        starts = [
            p for p in faces(SITES, 3) if all(len(p & line) <= 1 for line in LINES)
        ]
        self.assertCountEqual(starts, map(frozenset, ("adg", "beh", "cfi")))
        first = starts[0]
        for x, y in combinations(sorted(SITES - first), 2):
            if any({x, y} <= line for line in LINES):
                continue
            # A common alternative cannot avoid two full radii after four buys.
            self.assertTrue(any({x, y} <= radius for radius in starts))
            other = next(r for r in starts if x in r)
            self.assertFalse(any(p.isdisjoint(first | other) for p in faces(SITES, 4)))
