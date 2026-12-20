"""Independent controls on the XXVI inclusion assessment."""

import json
import re
import unittest
from collections import Counter
from itertools import combinations, product
from math import gcd, lcm, prod
from pathlib import Path

from composition import (
    knot_pilot as knots,
    planar_pilot as tl,
    retention_pilot as pilot,
)
from composition.campaign6 import report_json
from composition.frontier import ROOT, identifiers


EVIDENCE = Path(__file__).parent / "artifacts/campaign26/retention_pilot.json"


def cofactor(word):
    # Unreduced three-dimensional Burau at -1, with one row and column deleted.
    rows = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for s in word:
        i = "ab".index(s.lower())
        for row in rows:
            x, y = row[i : i + 2]
            row[i : i + 2] = [2 * x + y, -x] if s.islower() else [-y, x + 2 * y]
    return abs((1 - rows[0][0]) * (1 - rows[1][1]) - rows[0][1] * rows[1][0])


def det3(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)


class Retention(unittest.TestCase):
    def test_scope(self):
        inherited = identifiers(ROOT / "campaign25.md")
        self.assertEqual(
            identifiers(ROOT / "campaign26_plan.md"), inherited | {"knots", "search"}
        )
        table = (
            (ROOT / "campaign26_search.md")
            .read_text()
            .split("## Where the framework")[1]
            .split("## Reproduction")[0]
        )
        self.assertCountEqual(re.findall(r"`([a-z-]+)`", table), inherited)

    def test_burau(self):
        for size in range(5):
            for letters in product(("aa", "bb", "AA", "BB", knots.Z), repeat=size):
                word = "".join(letters)
                readings = tuple(cofactor(word + w) for w in knots.TRIPLE)
                self.assertEqual(knots.decode(readings), knots.matrix(word))
                for w in knots.GRID:
                    self.assertEqual(
                        cofactor(word + w), knots.closure(knots.matrix(word + w))
                    )
        self.assertEqual(knots.decode((1, 1, 1)), knots.inv(knots.X))
        for bad in ((1, 3, 5), (3, 3, 3), (1, 2, 3), (-1, 5, 7)):
            with self.assertRaises(ValueError):
                knots.decode(bad)

    def test_code(self):
        four = json.loads(EVIDENCE.read_text())["knots"]["one_erasure"]
        for params in [four, *(knots.redundant_panel(n) for n in range(3, 10))]:
            panel = [knots.equal_diagonal(*p) for p in params]
            for group in combinations(panel, 3):
                self.assertTrue(det3([row[:3] for row in group]))
                self.assertTrue(
                    any(
                        8 % gcd(*(x + y for x, y in zip(a, b))) != 0
                        for a, b in combinations(group, 2)
                    )
                )

    def test_heights(self):
        for n in range(2, 10):
            profile = Counter()
            for tree in tl.trees(n):
                h = height = 0
                for s in tl.dyck(tree):
                    h += 1 if s == "(" else -1
                    height = max(h, height)
                if height > 1:
                    profile[2 * lcm(*range(1, (height + 1) // 3 + 1))] += 1
            self.assertEqual(profile, tl.smith(n))
        for n in range(2, 7):
            rows = tl.loop_rows(n)
            det = prod(x**e for x, e in tl.smith(n).items())
            for base in (len(rows) // 2, len(rows) - 1):
                d = tl.centered(rows, base)
                self.assertEqual(abs(tl.bareiss(d)), det)
                self.assertEqual(tl.rank2(tl.binary_rows(d)), tl.smith(n)[2])

    def test_augmented_kernel(self):
        # Directly stack chords as undirected edges without using alternating parity.
        states = [tl.matching(tl.dyck(t)) for t in tl.trees(6)]
        rows = tl.loop_rows(6)
        for i, j in combinations(range(len(states)), 2):
            roots = list(range(12))
            for diagram in (states[i], states[j]):
                for a, b in enumerate(diagram):
                    x, y = roots[a], roots[b]
                    if x != y:
                        roots = [x if r == y else r for r in roots]
            self.assertEqual(len(set(roots)), rows[i][j])
        kernel = tl.planar()["kernel"]
        self.assertEqual(sum(kernel["weights"].values()), 1024)
        self.assertEqual(min(k for k in kernel["weights"] if k), 20)
        early, late = kernel["support"][:10], kernel["support"][10:]

        def signal(group):
            return [
                sum((rows[i][j] - rows[i][0] - rows[0][j] + 6) // 2 for i in group) % 2
                for j in range(132)
            ]

        self.assertEqual(signal(early), signal(late))

    def test_obligations(self):
        actions = {0: [3, 5, 6]}
        bad = pilot.obstructions([0, 1, 2], actions)
        self.assertEqual(bad, {(0, 1, 2): [0]})
        self.assertEqual(pilot.minimum_panels(bad, [lambda h: 0]), [])
        self.assertEqual(pilot.minimum_panels(bad, [lambda h: h % 2]), [(0,)])
        repair = pilot.repairs()
        self.assertEqual(repair["panels"], [[(0,), (5,)], [(0, 5)]])
        self.assertEqual(Counter(map(len, repair["one_error"])), {4: 13})
        self.assertEqual(repair["two_errors"], [])
        self.assertTrue(all((h ^ 507).bit_count() <= 2 for h in (219, 443, 504)))
        # Pairwise radius-one intersections alone do not rule out a decoder.
        words = (0, 3, 5, 6)
        self.assertTrue(
            all((i ^ j).bit_count() == 2 for i, j in combinations(words, 2))
        )
        self.assertTrue(
            all(any((r ^ h).bit_count() > 1 for h in words) for r in range(8))
        )
        # Every two-bit projection already fills the square. No radius-one
        # ball in the square contains all four corners.
        self.assertEqual(pilot.binary_panels([words], 3, 1), [(0, 1), (0, 2), (1, 2)])

    def test_closed_cover(self):
        # Four-cycle example in the assessment. Enumerate potential controller states.
        states = [frozenset((i, (i + 1) % 4)) for i in range(4)]
        states += [frozenset([i]) for i in range(4)]

        def closed(cover):
            return all(
                any({(i + 1) % 4 for i in block} <= target for target in cover)
                for block in cover
            )

        covers = [
            c
            for n in range(1, 5)
            for c in combinations(states, n)
            if len(set.union(set(), *c)) == 4
        ]
        self.assertEqual(min(map(len, covers)), 2)
        self.assertEqual(min(len(c) for c in covers if closed(c)), 4)

    def test_sectors(self):
        planar = tl.planar()
        self.assertEqual((planar["signals"], planar["differences"]), (132, 8646))
        self.assertEqual(
            [
                (s["edges"], s["components"], s["rank_half_mod_two"])
                for s in planar["sectors"].values()
            ],
            [(210, 1, 121), (120, 32, 100), (266, 1, 121)],
        )
        self.assertEqual(
            planar["sectors"]["rotation_only"]["variation"],
            {2: 56, 3: 30, 4: 20, 5: 14},
        )

    def test_replay(self):
        data = pilot.run()
        self.assertEqual(report_json(data) + "\n", EVIDENCE.read_text())
        for field, total in (
            ("tasks", 36802),
            ("zero", 2358350),
            ("first", 2246126),
            ("all", 1469015),
        ):
            self.assertEqual(sum(r[field] for r in data["paths"].values()), total)
