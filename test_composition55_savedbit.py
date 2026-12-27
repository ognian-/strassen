"""Audit the one-bit decision table without the physical topology code."""

import unittest
from itertools import product

from composition.fiftyfive.savedbit import REWARDS, archive
from composition.fortyseven.common import past


class TestSavedBit(unittest.TestCase):
    def test_complete_table(self):
        rows, _ = archive()
        result = past(55, "savedbit")
        for cohort, (_, _, panels) in zip(rows, result["cohorts"], strict=True):
            for lane, record in zip(
                (cohort, cohort[:32], cohort[32:]), panels, strict=True
            ):
                C = [x[-1][0][3] + 1 for x in lane]
                self.assertEqual(len(C), record["n"])
                for r, bill in zip(REWARDS, record["bills"], strict=True):
                    n = len(C)
                    old = sum(2 * r - c for c in C)
                    take = sum(
                        2 * r - c for c in C if (r == 12 or r in (9, 10) and c <= 18)
                    )
                    keep = [2 * r - c for c in C if c - 3 <= bill[1]]
                    self.assertEqual(
                        bill[2:8],
                        [
                            old,
                            int(r >= 10) * old,
                            max(0, old),
                            sum(keep) - n,
                            sum(keep) - n - len(keep),
                            len(keep),
                        ],
                    )
                    self.assertEqual(bill[9:11], [take, take - 2 * n])
                    self.assertLessEqual(take - 2 * n, max(0, old))

    def test_all_encoders_on_reserves(self):
        rows, _ = archive()
        for cohort, (_, _, panels) in zip(
            rows, past(55, "savedbit")["cohorts"], strict=True
        ):
            C = [x[-1][0][3] + 1 for x in cohort[32:]]
            attainable = set()
            for word in product((False, True), repeat=8):
                vector = []
                for r in (9, 10):
                    left = sum(2 * r - c for c, w in zip(C, word, strict=True) if w)
                    right = 16 * r - sum(C) - left
                    vector.append(max(0, left) + max(0, right) - max(0, left + right))
                attainable.add(tuple(vector))
            frontier = {
                x
                for x in attainable
                if not any(x != y and x[0] <= y[0] and x[1] <= y[1] for y in attainable)
            }
            self.assertEqual(frontier, {(x, y) for _, x, y in panels[2]["pareto"]})

    def test_common_and_individual(self):
        pool = past(55, "savedbit")["pooled"][0]
        self.assertEqual(
            pool["pareto"], [[343 + j, 307 - j, 113 + j] for j in range(7)]
        )
        self.assertEqual(pool["after"][2][0], 6)
        self.assertEqual(pool["after"][0][0], 6)
        self.assertEqual(pool["cross"], [3, 2, 3])

    def test_move_path_union(self):
        from composition.fiftyfive.addresscost import depths

        # The complete depth-five tree has a unique path to each node.
        path = {}

        def build(mask, parents):
            path[mask] = parents
            if mask.bit_count() > 1:
                b = mask
                for _ in range(mask.bit_count() // 2):
                    b &= b - 1
                build(b, parents + (mask,))
                build(mask ^ b, parents + (mask,))

        root = (1 << 32) - 1
        build(root, ())
        clades = {x for x in path if x != root and x.bit_count() > 1}
        for m, c in path.items():
            for d, g in path.items():
                if m & d or m | d in path:
                    continue
                u, v, h = depths(clades, m, d)
                self.assertEqual((u, v), (len(c), len(g)))
                billed = (set(c) | set(g) | {d}) - {c[-1]}
                self.assertEqual(u + v - h, 1 + len(billed))

    def test_native_move_guards(self):
        from collections import Counter

        result = past(55, "addresscost")
        quoted, _ = archive()
        costs = Counter(x[-1][0][3] + 1 for group in quoted for x in group)
        projected = Counter()
        self.assertEqual(len(result["steps"]), 3)
        for t, rows in enumerate(result["steps"]):
            observed = Counter()
            hits = 0
            for (kind, u, v, h, c, g, m), n in rows:
                observed[kind] += n
                hits += n * m
                if kind == "valid":
                    self.assertLess(h, min(u, v))
                    self.assertEqual(c, u + v - h)
                if not t:
                    projected[c] += n
                    self.assertEqual(("valid", 2, 0, 2), (kind, u, h, g))
            counts = Counter()
            for word, n in result["timeline"]:
                counts[word[t]] += n
            self.assertEqual(observed, counts)
            if t < 2:
                # A graft above the destination makes both nodes siblings.
                self.assertLessEqual(
                    hits,
                    sum(
                        n
                        for w, n in result["timeline"]
                        if w[t] == "valid" and w[t + 1] == "sibling"
                    ),
                )
        self.assertEqual(costs, projected)
