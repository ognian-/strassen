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
