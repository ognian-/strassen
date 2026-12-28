"""Minimum-width tariffs and a direct eight-bit cross-check."""

import unittest
from fractions import Fraction as Q
from itertools import chain, combinations, pairwise, product

from composition.fiftysix import idleclocks as tt
from composition.fortyseven.common import past


class Narrow(unittest.TestCase):
    def test_tail(self):
        old = past(55, "seedlookup")
        new = past(56, "narrow")
        for model, cost in [("persistent", 12288), ("shared", 12322)]:
            # Price directly from the transition workload, single scan from
            # date 1 to date 4. Each outgoing transition may appear many times.
            row = old[model]
            permutation = {x: y for x, y in new[model]["moves"].values()}
            index = dict(
                zip(
                    "abcdefghijklmno",
                    [20, 21, 23, 25, 27, 30, 32, 35, 38, 42, 44, 45, 49, 53, 55],
                    strict=True,
                )
            )
            step = {(x, j): y for x, j, y in row["table"]}
            charge = [0] * 5
            for w in chain.from_iterable(tt.ideals()[0]):
                for seed, c in enumerate(row["start"]):
                    route = (
                        w if not seed else w.translate(str.maketrans("acil", "cali"))
                    )
                    words = [c]
                    for j in route:
                        words.append(step[words[-1], index[j]])
                    paid = [permutation.get(v, v) for v in words]
                    self.assertEqual(paid[:-1], words[:-1])
                    charge[len(w)] += sum(
                        (x ^ y).bit_count() for x, y in pairwise(paid)
                    )
            self.assertEqual(sum(charge), cost)
            self.assertEqual(charge[:4], [x["total"] for x in row["dates"][:4]])

    def test_unit(self):
        # q is either the axis of a simple child at x, or its sum with a.
        # The target for zpx must still reach ax after one letter.
        a, x, label = 1, 2, 64
        for q in [label, label + a]:
            for y in range(256):
                t = max(1 + (x ^ y).bit_count(), q.bit_count() + (q ^ y).bit_count())
                if t <= 3 and t + (y ^ a ^ x).bit_count() <= 4:
                    self.assertIn(y, [0, x, a, label + x, label + x + a])

    def test_axes(self):
        for simple in combinations("ehk", 2):
            # Two fresh axes, no two returns to the same parent pair.
            options = {*simple, "-"}
            choices = []
            for g, j, b, d in product(simple, simple, options | {"b"}, options | {"d"}):
                # b,d denote roots whose appended joint extension returns.
                if b != g or d != j or (g == j and b != "b" and d != "d"):
                    continue
                choices.append(set("abdf" + "".join(simple)) - set("dfb") - {g, j})
            self.assertEqual(choices, [{"a"}, {"a"}])

    def test_width(self):
        for t in (0, 4, Q(27, 2), 18, Q(223, 3), 1000):
            p8 = 12288 + 2 * t
            p9 = min(12066 + 4 * t, 12074 + 2 * t)
            p10 = min(11736 + 4 * t, 11790)
            self.assertGreater(2 * p9, p8 + p10)
            c9 = 12101 + 2 * t
            c10 = 11959 + t
            c11 = min(c10, 11905 + 4 * t)
            c12 = min(c10, 11736 + 4 * t)
            self.assertGreaterEqual(2 * c11, c10 + c12)
            self.assertGreater(2 * (c9 - c10), c10 - c12)
