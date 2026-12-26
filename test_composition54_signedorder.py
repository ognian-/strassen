"""Literal path graphs for the connected-component and orientation recurrences."""

from collections import Counter
from itertools import permutations
from math import prod
from random import Random
from unittest import TestCase

from composition.fiftyfour._legalorders import components, descent
from composition.fiftyfour.common import past


def words(n, forbidden):
    paths = set()
    edges = {0: set()}
    for p in permutations(1 << j for j in range(n)):
        x = 0
        steps = []
        for t in p:
            x |= t
            if (x, t) in forbidden:
                break
            steps.append((x, t))
        else:
            paths.add(p)
            for x, t in steps:
                edges.setdefault(x, set()).add(t)
    return paths, {x: sorted(edges[x]) for x in sorted(edges)}


class Orders(TestCase):
    def test_graph(self):
        gen = Random(945)
        for n in range(2, 7):
            standard = tuple(1 << i for i in range(n))
            for _ in range(8):
                forbidden = {
                    (x, e)
                    for x in range(1 << n)
                    for e in standard
                    if x & e and x != 2 * e - 1 and gen.randrange(4) == 0
                }
                options, D = words(n, forbidden)
                C, i, _s = components(D, (1 << n) - 1)
                sinks = 0
                remaining = options.copy()
                counts = []
                while remaining:
                    seen = {remaining.pop()}
                    stack = list(seen)
                    while stack:
                        p = stack.pop()
                        local = True
                        for j in range(1, n):
                            q = p[: j - 1] + (p[j], p[j - 1]) + p[j + 1 :]
                            if q in options:
                                if q < p:
                                    local = False
                                if q in remaining:
                                    remaining.remove(q)
                                    seen.add(q)
                                    stack.append(q)
                        sinks += local
                    if standard in seen:
                        self.assertEqual(len(seen), C[i])
                    counts.append(len(seen))
                self.assertEqual(sorted(C), sorted(counts))
                self.assertEqual(descent(D, (1 << n) - 1), sinks)

    def test_obligations(self):
        T = past(54, "signedorder")
        self.assertEqual(T["totals"]["length"], 54372)
        self.assertEqual(prod(x["count"] for x in T["words"].values()), 1024)
        counts = Counter()
        for key, z in T["words"].items():
            for g in z["groups"]:
                m = len(g.get("flips", []))
                self.assertEqual(g["pairs"][0] - g["pairs"][1], 4 * m)
                self.assertEqual(len(g["classes"]), 1 << m)
                self.assertEqual(max(z["nominal"]), 31)
                if m:
                    counts[int(key)] += m
                    t = g["weights"]
                    self.assertEqual(
                        int(z["total"], 16) * t[0], int(z["component"], 16) * sum(t)
                    )
                    for j in range(1 << m):
                        self.assertEqual(
                            t[j] * t[0] ** m,
                            prod(t[(1 << k) & j] for k in range(m)) * t[0],
                        )
        self.assertEqual(counts, {508: 5, 509: 2, 539: 1, 565: 2})
