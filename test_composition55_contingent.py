"""Recompute the mixed charges directly and check graph component flips."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyfive.contingent import difference
from composition.fiftyfour.common import past


class Contingent(TestCase):
    def test_tables(self):
        for i, row in enumerate(past(55, "contingent")["examples"]):
            self.assertEqual(len(row["lists"]), 8)
            self.assertEqual(len({str(x["incoming"]) for x in row["lists"]}), 8)
            for x in row["controller"]:
                self.assertEqual(len({str(t["offers"][x]) for t in row["lists"]}), 1)
            bill = row["bills"]
            for k, q in enumerate(row["coefficients"]):
                self.assertEqual(
                    q,
                    sum(
                        v * (-1) ** ((k ^ m).bit_count())
                        for m, v in enumerate(bill)
                        if m & k == m
                    ),
                )
            self.assertEqual(row["coefficients"][-1], 2 * i - 1)
            hub = row["frozen_suffix"]
            gated = [line[j] for j, line in zip(row["branch"], hub[2], strict=True)]
            self.assertEqual(difference(bill[:8] + gated)[-1], hub[3])
            self.assertEqual(hub[3], [9, 11][i])

    def test_cheapest(self):
        row = past(55, "contingent")["examples"][1]
        z = row["actual_bills_by_rank"]
        gains = []
        for i, j in combinations(range(32), 2):
            u = [q[i] - q[j] for q in z]
            if min(u) < 0 < max(u):
                gains.append(
                    difference(row["bills"][:8] + [min(t[i], t[j]) for t in z])[-1]
                )
        self.assertEqual(sorted(gains), [0] * 7 + [1] * 26 + [2] * 2)

    def test_valid(self):
        for row in past(55, "contingent")["examples"]:
            self.assertEqual(row["fixed_refused"], [False] + [True] * 7)
            for i, idx in enumerate(row["incoming_type"]):
                info = row["lists"][idx]
                self.assertEqual(info["incoming"], sorted(info["incoming"]))
                for local, total in zip(
                    info["local"], row["actual_bills_by_rank"][i], strict=True
                ):
                    self.assertEqual(total, row["bills"][i] - info["original"] + local)
