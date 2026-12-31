"""Rebuild conditional prices from unsimplified response probabilities."""

import unittest
from math import log2

from composition.fortyseven.common import past


def entropy(masses):
    total = sum(masses)
    return sum(v * log2(total / v) for v in masses if v)


def difference(theta, split):
    w = 1 - theta
    a = (1 + 2**theta) ** (1 / theta)
    b = 2 ** (1 / theta)
    g = a + b + 1
    t = min(b / (b + g), 2 ** (-1 / w))
    k = 2 / (1 + 2**theta)
    r = (t * g / ((1 - t) * b)) ** theta
    j = (1 - k) / (2 - k)
    # Columns in physical order X,Y,Z,W.
    P = [
        [1, 0, 0, 0],
        [k, 1 - k, 0, 0],
        [k / 2, (1 - k) / 2, 1 / 2, 0],
        [0, j, 1 - j, 0],
        [0, j, 1 - j, 0],
        [0, 0, 1, 0],
        [k * r, (1 - k) * r, 0, 1 - r],
        [0, 0, r, 1 - r],
    ]
    law = [((1 - t) * v / g) ** w for v in (a, b, 1, a / 2, a / 2, b)] + [t**w] * 2
    law = [v / sum(law) for v in law]
    mass = [
        sum(v * p for v, p in zip(column, law, strict=True))
        for column in zip(*P, strict=True)
    ]
    initial = entropy(mass) - sum(
        v * entropy(row) for v, row in zip(law, P, strict=True)
    )
    new = law.copy()
    for pair in ("ab", "de", "fv"):
        if pair != split:
            i, idx = map("abcdefuv".index, pair)
            new[i] += new[idx]
            new[idx] = 0
    first = entropy([sum(mass[:2]), sum(mass[2:])]) - sum(
        v * entropy([sum(row[:2]), sum(row[2:])]) for v, row in zip(new, P, strict=True)
    )
    A, _, C, D, E, F, U, _ = new
    return (
        first
        + entropy([A, (D + E) * j])
        + entropy([C / 2 + D * (1 - j) + F, U * (1 - r)])
        - initial
    )


class WarningCheck(unittest.TestCase):
    def test_graph(self):
        source = past(59, "calendar")["menus"]["3"]
        report = past(59, "sixalarms")
        allowed = {tuple(p): s for p, s, _ in source["menus"]}
        self.assertIn([11, 14], report["eu_exceptions"])
        self.assertEqual(len(source["forward"]), 31)
        for side, starts in enumerate(report["starts"]):
            for prefix, letters in allowed.items():
                if prefix[0] in starts:
                    pivot, others = ("u", "cdf") if side else ("a", "de")
                    if pivot in letters:
                        self.assertTrue(set(others).isdisjoint(letters))
        groups = report["surviving_split"]
        self.assertEqual(sorted("".join(groups)), sorted("abcdefuv"))
        self.assertEqual([x for x in groups if len(x) == 2], ["de", "fv"])

    def test_information(self):
        report = past(59, "sixalarms")
        self.assertEqual(report["slopes"], ["39/64", "41/64"])
        self.assertEqual(report["pieces"], 512)
        for theta in (39 / 64, 0.6285, 41 / 64):
            for key, (lo, hi) in report["bounds_in_thousandths"].items():
                gap = 1000 * difference(theta, key)
                self.assertLess(lo, gap)
                self.assertGreater(hi, gap)
                self.assertEqual(gap < 0, key == "ab")


if __name__ == "__main__":
    unittest.main()
