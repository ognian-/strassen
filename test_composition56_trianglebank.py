"""Reconstruct every witness count table and test literal rays in Python."""

import json
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from composition.fiftysix.trianglebank import FOUR, THREE
from composition.liv_pilot.punctures import (
    cells,
    conjugacy,
    necklace,
    ray_reader,
    spatial,
)


def readings(group, panel, cyclic):
    F = list(cells(5))
    read = ray_reader(5, [F[i - 1][0] for i in panel])
    seen = {}
    for E in group:
        receipt = conjugacy(read(E)) if cyclic else read(E)
        want = necklace(E) if cyclic else E
        if seen.setdefault(receipt, want) != want:
            return False
    return True


def histories(E):
    used = Counter(E)
    successors = defaultdict(set)
    for u, v in E:
        successors[u].add(v)

    def extend(path, last):
        if len(path) == len(E):
            assert last == (0, 0)
            yield path
        for v in successors[last]:
            x = last, v
            if used[x]:
                used[x] -= 1
                yield from extend(path + (x,), v)
                used[x] += 1

    yield from extend((), (0, 0))


class TestTriangle(unittest.TestCase):
    def test_witness(self):
        table = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign56/trianglebank.json"
            ).read_text()
        )
        self.assertEqual(table["triple"], THREE)
        self.assertEqual(table["four"], FOUR)
        for key, cyclic, B in [
            ("same_menus", True, THREE),
            ("sector_test", False, FOUR[:3]),
        ]:
            result = table[key]["free" if cyclic else "based"]
            target = None
            for M, pair in zip(B, result["first_pairs"], strict=True):
                edges = [
                    spatial(tuple({"E": 1, "N": 3, "D": 6}[c] for c in w)) for w in pair
                ]
                if target is None:
                    target = sorted(edges[0])
                self.assertEqual(list(map(sorted, edges)), [target] * 2)
                self.assertFalse(readings(edges, M, cyclic))
            X = list(histories(target))
            self.assertTrue(any(readings(X, panel, False) for panel in THREE))
            self.assertTrue(any(readings(X, panel, True) for panel in FOUR))
            sites = set(range(1, 151))
            self.assertEqual(
                [x for x in sorted(sites) if not readings(X, sites - {x}, cyclic)],
                result["first_forced"],
            )
            if cyclic:
                self.assertTrue(
                    any(set(result["first_forced"]) <= set(panel) for panel in THREE)
                )
            else:
                self.assertGreater(len(result["forced_in_failed"]), 48)

    def test_nontriangular(self):
        self.assertEqual(len(set.union(*map(set, THREE))), 96)
        self.assertTrue(all(len(set(panel)) <= 48 for panel in FOUR + THREE))
