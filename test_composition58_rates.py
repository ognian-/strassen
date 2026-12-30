"""Direct conditional weights on the two physical line arrangements."""

import unittest
from fractions import Fraction as Q
from itertools import combinations


def choose(s, k):
    return [frozenset(z) for z in combinations(sorted(s), k)]


class TestWeights(unittest.TestCase):
    def test_triangle(self):
        spokes = list(map(frozenset, ("cd", "be", "af")))
        sides = choose("cef", 2)
        lines = list(map(frozenset, ("abc", "ade", "bdf")))
        for trial, parents, columns in [
            ("A", spokes, [[0, 2, 2], [0, 0, 4], [0, 2, 2]]),
            ("B", choose("abd", 2), [[0, 0, 2], [2, 3, 3], [0, 1, 1]]),
        ]:
            for asks, goal in zip([spokes, sides, lines], columns, strict=True):
                for f in asks:
                    row = []
                    for p in parents:
                        avail = set("abcdef") - p
                        leaves = [
                            t
                            for t in choose(avail, 3)
                            if any(s <= t for s in spokes)
                            and any(e <= t for e in sides)
                        ]
                        self.assertEqual(len(leaves), 2)
                        if trial == "A":
                            leaves *= 2
                        else:
                            leaves += [frozenset("cef")] * 2
                        self.assertTrue(all(t <= avail for t in leaves))
                        row.append(sum(len(f & t) >= 2 for t in leaves))
                    self.assertEqual(sorted(row), goal)
        for t in choose("abcdef", 3):
            mass = 2 * sum(s <= t for s in spokes) + sum(f <= t for f in sides)
            self.assertLessEqual(mass, 3)
            if mass == 3:
                self.assertTrue(t == set("cef") or sum(s <= t for s in spokes) == 1)

    def test_rotation(self):
        radii = list(map(frozenset, ("adg", "beh", "cfi")))
        for p in radii:
            remaining = set("abcdefghi") - p
            leaves = choose(remaining, 3)
            weights = {t: Q(1, 8) if t in radii else Q(1, 24) for t in leaves}
            self.assertEqual(sum(weights.values()), 1)
            for pair in choose(remaining, 2):
                want = Q(1, 4) if any(pair <= r for r in radii) else Q(1, 6)
                self.assertEqual(sum(w for t, w in weights.items() if pair <= t), want)

    def test_partitions(self):
        sites = "abcdefghi"
        radii = list(map(frozenset, ("adg", "beh", "cfi")))
        lines = list(
            map(
                frozenset,
                ["abc", "def", "ghi", "aei", "afh", "bdi", "bfg", "cdh", "ceg"],
            )
        )
        asks = frozenset(lines + [pair for r in radii for pair in choose(r, 2)])
        triples = {
            t: frozenset(f for f in asks if len(t & f) >= 2)
            for t in choose(sites, 3)
            if t not in lines
        }
        self.assertEqual({len(v) for v in triples.values()}, {3})

        def enum(rem, path):
            if not rem:
                yield path
                return
            x = min(rem, key=sorted)
            for t, req in triples.items():
                if x in req and req <= rem:
                    yield from enum(rem - req, path + [t])

        partitions = list(enum(asks, []))
        self.assertTrue(partitions)
        eligible = set()
        for path in partitions:
            self.assertEqual({t for t in path if t in radii}, set(radii))
            eligible.update(path)
        for free in choose(sites, 6):
            pool = [t for t in eligible if t <= free]
            self.assertFalse(
                any(
                    all(
                        triples[a] & triples[b] == set()
                        for a, b in combinations(three, 2)
                    )
                    for three in combinations(pool, 3)
                )
            )
