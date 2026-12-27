"""Independent small enumerations for three Ulam interaction controls."""

import json
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from math import prod
from pathlib import Path
from random import Random
from unittest import TestCase

from composition.campaign28 import render
from composition.lv_pilot import interactions as m

ARCHIVE = Path(__file__).parent / "artifacts/campaign55_pilot/interactions.json"


def observations(t):
    bits = [int(i in t) for i in range(6)]
    result = [bits[i] * bits[j] for i, j in combinations(range(6), 2)]
    for k in range(6):
        w = 0
        for j, b in enumerate(bits[k:] + bits[:k]):
            w = (1 + 2 * b) * w + b * (1 << j)
        result.append(w)
    return tuple(result)


def populations(support, mass):
    classes = defaultdict(list)
    columns = [observations(t) for t in m.TRIPLES]
    for labels in combinations_with_replacement(support, mass):
        counts = Counter(labels)
        key = tuple(map(sum, zip(*(columns[i] for i in labels))))
        classes[key].append(tuple(counts[i] for i in range(20)))
    return classes.values()


class Interactions(TestCase):
    def test_archive(self):
        self.assertEqual(render(m.run()) + "\n", ARCHIVE.read_text())

    def test_small_fibres(self):
        short = [i for i, t in enumerate(m.TRIPLES) if len({x % 3 for x in t}) < 3]
        self.assertEqual(short, list(m.SHORT))
        for support, first in [(range(20), 4), (short, 6)]:
            for n in (first - 1, first):
                groups = populations(support, n)
                self.assertEqual(any(len(G) > 1 for G in groups), n == first)
                for G in groups:
                    self.assertEqual(m.fibre(G[0])[1], len(G))

                    def unions(v):
                        return tuple(
                            sum(
                                count
                                for t, count in zip(m.TRIPLES, v)
                                if set(t) & set(query)
                            )
                            for query in [(0, 2, 4), (0, 1, 3)]
                        )

                    self.assertEqual(len(set(map(unions, G))), len(G))
                    if support == short:
                        self.assertEqual(len({unions(v)[1] for v in G}), len(G))

    def test_cubic_and_multiplicity(self):
        rng = Random(55005)
        for _ in range(40):
            counts = [rng.randrange(10) for _ in range(20)]
            a, h = rng.randrange(1, 36), rng.randrange(1, 16)
            W = [prod(a + i * h for i in t) for t in m.TRIPLES]
            feasible = 0
            for u, v in product(range(-9, 10), repeat=2):
                moved = [n + u * x + v * y for n, x, y in zip(counts, m.A, m.Z)]
                if min(moved) < 0:
                    continue
                feasible += 1
                self.assertEqual(
                    sum(w * (b - c) for w, b, c in zip(W, moved, counts)),
                    (-u + 4 * v) * h**3,
                )
            self.assertEqual(m.fibre(counts)[1], feasible)
        proof = json.loads(ARCHIVE.read_text())["six"]["witnesses"]["with_cubic"]
        self.assertEqual(sum(proof["positive"]), 22)
        self.assertEqual(m.dot(W, proof["positive"]), m.dot(W, proof["negative"]))

    def test_decoder_obstruction(self):
        # Every observation is divisible by 96, yet the first entry is 19.
        v = [
            19,
            0,
            67,
            -86,
            -159,
            -48,
            188,
            169,
            86,
            -188,
            172,
            -54,
            -137,
            -204,
            32,
            191,
            70,
            -83,
            32,
            -35,
        ]
        rows = list(zip(*map(observations, m.TRIPLES)))
        for q in [(0, 2, 4), (0, 1, 3)]:
            rows.append([int(bool(set(q) & set(t))) for t in m.TRIPLES])
        values = [sum(a * b for a, b in zip(v, row)) for row in rows]
        self.assertEqual(values, [0, 0, 96] + [0] * 15 + [864, 5760, 2496, 0, 0])

    def test_seam(self):
        seen = {(0, 0): 1}
        x = y = 0
        for t in range(1, 13):
            for dx, dy in [(1, 0), (0, 1)] if t % 2 else [(-1, 0), (0, -1)]:
                for _ in range(t):
                    x += dx
                    y += dy
                    seen[x, y] = 1 + len(seen)
        points, prices, coeff = m.cube(3)
        self.assertEqual([seen[tuple(p)] for p in points], prices)
        self.assertEqual(coeff, [11, 1, 19, 0, 45, 0, 16, 42])
        for a, b, c in product(range(2), repeat=3):
            temp = b * c
            self.assertEqual(
                11 + a + 19 * b + 45 * c + 16 * temp + 42 * a * temp,
                prices[a + 2 * b + 4 * c],
            )
        for d in range(3, 10):
            for distinct in (False, True):
                P, Q, C = m.cube(d, distinct)
                mixed = sum(n * (-1) ** (d - i.bit_count()) for i, n in enumerate(Q))
                self.assertEqual(mixed, C[-1])
                self.assertEqual(mixed, 8 * P[-1][0] + 2)
                if distinct:
                    self.assertEqual(len({*Q}), 2**d)

    def test_common_centres(self):
        for r in range(1, 4):
            cells = list(product(range(3), repeat=2))
            centres = list(product(range(-r, 3 + r), repeat=2))
            support = [
                {(x, y) for x, y in centres if max(abs(x - i), abs(y - j)) == r}
                for i, j in cells
            ]
            minimal = []
            for n in range(1, 10):
                for ids in combinations(range(9), n):
                    P = [cells[i] for i in ids]
                    shared = set.intersection(*(support[i] for i in ids))
                    self.assertEqual(m.hull_ok(P, r), bool(shared))
                    if not shared and all(
                        not subset.issubset(ids) for subset in minimal
                    ):
                        minimal.append(set(ids))
            self.assertEqual(max(map(len, minimal)), 4)
            self.assertIn({0, 1, 3, 4}, minimal)
