from fractions import Fraction as Q
from unittest import TestCase

from composition.fiftyfive.privatelatch import components
from composition.fiftyfour.common import past
from composition.liv_pilot import shells


class PrivateLatch(TestCase):
    def test_components(self):
        self.assertEqual(
            components([{1, 2}, {2, 3}, {4}, {3}, set()]), [[11, 5], [4, 1]]
        )
        # Independent bipartite closure using iterative destination unions.
        for row in shells.panel(False):
            vertices = set().union(*row)
            S = {min(vertices)}
            while True:
                A = set().union(*(t for t in row if S.intersection(t)))
                if A == S:
                    break
                S = A
            self.assertEqual(S, vertices)
            ids = [j for j, t in enumerate(row) if t]
            for mask, *_ in past(54, "centerprice")["profiles"]:
                self.assertEqual({mask >> j & 1 for j in ids}, {0, 1})

    def test_runs(self):
        trial = past(55, "privatelatch")
        self.assertEqual(trial["runs"], [32, 992, 967])
        for j, c in enumerate([23, 725, 495]):
            q = trial["reliable"]["none"][j]
            r = q["private"]["tree"]
            self.assertEqual(
                (r["changes"], r["attempts"], r["reuse"]), (c, c + 1, 991 - c)
            )
            self.assertEqual(Q(r["shared"]) + 992, Q(r["prefix"]))
            self.assertEqual(
                Q(r["pulse"]) + 991 * Q(r["cross"]), Q(q["plain"]["tree"]["prefix"])
            )
            self.assertEqual(
                Q(trial["reliable"]["raw"][j]["private"]["tree"]["shared"]),
                Q(r["shared"]) + Q(1, 32),
            )
            self.assertLess(Q(r["poll"]), Q(q["plain"]["tree"]["prefix"]))
        cost = trial["reliable"]["hint"][0]["private"]["tree"]
        self.assertEqual(
            (cost["attempts"], cost["sent"], cost["writes"]), (25, 3780, 24)
        )
