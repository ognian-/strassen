"""Direct controls on the two signed maps and the finite cyclic test."""

import json
import unittest
from collections import Counter
from itertools import product

from composition import rival_pilot as r


def valuation(d):
    assert d
    v = 0
    while d % 3 == 0:
        v += 1
        d //= 3
    return v


def direct(row, t):
    # The two labelled copies of a common integer are different observations.
    A = [i for i, v in enumerate(row) if v & 1]
    B = [i for i, v in enumerate(row) if v & 2]
    hist = Counter(valuation(y - x) for x in A for y in B if x != y)
    match = []
    for level in range(t + 1):
        m = 3**level
        a, b = (Counter(i % m for i in labels) for labels in [A, B])
        match.append(sum((a & b).values()))
    return match, [hist[i] for i in range(t)]


def binary_span(q, B):
    """Eliminate rows of all translates and unit dilates, including the constant."""
    pivots = {q - 1: (1 << q) - 1}
    for u in range(q):
        if not u % 3:
            continue
        for z in range(q):
            row = sum(1 << j for j in range(q) if (z + u * j) % q in B)
            while row:
                i = row.bit_length() - 1
                if i not in pivots:
                    pivots[i] = row
                    break
                row ^= pivots[i]
    return len(pivots)


class Rival(unittest.TestCase):
    def test_artifact(self):
        self.assertEqual(r.run(), json.loads(r.OUTPUT.read_text()))

    def test_short_controls(self):
        expected = {
            (1, 53): ([50, 46, 44], [46, 45, 45, 44, 44], [1515, 508, 174, 59]),
            (1, 128): ([78, 74, 72], [74, 74, 73, 72, 72], [3844, 1287, 427, 142]),
            (-1, 53): ([27, 24, 0], [24, 23, 17, 8, 0], [432, 152, 53, 11]),
            (-1, 128): ([27, 25, 0], [25, 24, 18, 9, 0], [449, 159, 55, 12]),
        }
        self.assertEqual(r.horizon(4), 53)
        for (s, h), (sizes, match, counts) in expected.items():
            row = r.visits(4, s, [h])[h]
            # No early exits or orbit shortcuts in this version.
            brute = []
            for j in range(81):
                n = 6 * j + 3
                seen = set()
                for _ in range(h + 1):
                    seen.add(n)
                    n = n // 2 if n % 2 == 0 else 3 * n + s
                brute.append(int(1 in seen) + 2 * int(5 in seen))
            self.assertEqual(list(row), brute)
            self.assertEqual(direct(row, 4), (match, counts))
            data = r.profile(row, 4)
            self.assertEqual(data["sizes"], sizes)
            self.assertEqual(data["M"], match)
            self.assertEqual(
                data["delta"], [list(v) for v in zip(counts, [4374, 1458, 486, 162])]
            )

    def test_valuations_and_representatives(self):
        for s in (-1, 1):
            order = r.orbit(81, s)
            for i, j in product(range(81), repeat=2):
                if i != j:
                    self.assertEqual(valuation(order[i] - order[j]), valuation(i - j))
            for j in order:
                x, y = 6 * j + 3, 6 * r.affine(j, s) + 3
                self.assertEqual(3 * y + s, 64 * (3 * x + s))
            small = r.visits(3, s, [r.horizon(3)])[r.horizon(3)]
            large = r.visits(7, s, [r.horizon(7)])[r.horizon(7)]
            for j, v in enumerate(small):
                for i in (j, r.affine(j, s)):
                    self.assertEqual(v & large[i], v)

    def test_ternary_bounds(self):
        for row in product(range(4), repeat=3):
            data = r.profile(list(row), 1)
            self.assertEqual(direct(row, 1), (data["M"], [data["delta"][0][0]]))
        row = r.delayed_colors(9, 4, 4)
        self.assertEqual(row[: 3**7], r.delayed_colors(7, 4, 4))
        for j in range(len(row)):
            if r.affine(j) >= len(row):
                break
            self.assertEqual(row[j], row[r.affine(j)])

    def test_first_disagreement(self):
        for d in range(1, 25):
            colors = []
            for path in r.deeper_conflict(d)["paths"]:
                v = path["vertices"][0]
                self.assertEqual(v % 6, 3)
                odds = [v]
                for _ in range(path["ordinary"]):
                    v = v // 2 if v % 2 == 0 else 3 * v + 1
                    if v % 2:
                        odds.append(v)
                self.assertEqual(odds, path["vertices"])
                self.assertEqual(odds[d + 1], 11)
                colors.append(odds[d] % 4)
            self.assertEqual(colors, [3, 1])
        first = r.two_step_conflict([r.geometric_color(j) for j in range(3**7)])
        self.assertEqual([x["vertices"] for x in first], [[9, 7, 11], [309, 29, 11]])
        second = r.two_step_conflict(r.delayed_colors(7, 4, 4), start=81)
        self.assertEqual(
            [x["vertices"] for x in second], [[645, 121, 91], [1293, 485, 91]]
        )

    def test_literal_span(self):
        # Exhaust all nonconstant indicator functions on Z/9, including period 3.
        for mask in range(1, 511):
            B = {j for j in range(9) if mask >> j & 1}
            h = 1 if {(x + 3) % 9 for x in B} == B else 2
            self.assertGreaterEqual(binary_span(9, B), 1 + 2 * 3 ** (h - 1))
