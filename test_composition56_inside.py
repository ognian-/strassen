"""Recompute selected conditional certificates directly from sparse bills."""

import unittest
from itertools import combinations, product

from composition.fiftyfour.common import past


def receipts():
    q = past(54, "maskreplay")
    denied = {i: b for i, _, _, b in q["packets"]}
    alpha = {tuple(w): v for w, v in q["coefficients"]}
    axes = {i: x for x in q["axes"] for i in x}

    def bill(w):
        if any(denied[i] >> j & 1 for i, j in combinations(w, 2)):
            return None
        return sum(alpha.get(v, 0) for r in (1, 2, 3) for v in combinations(w, r))

    return axes, bill


class Inside(unittest.TestCase):
    def test_strict(self):
        axes, bill = receipts()
        w = past(56, "inside")["ask"]
        self.assertEqual(w["pairs"], {"tie": 102, "strict": 6})
        gap, (_, _, X, Y, matrix, pair, bits, k, s, t) = w["services"]["drop"]
        self.assertEqual(X, axes[7])
        self.assertEqual(Y, axes[12])
        for row, y, z in zip(matrix, Y, bits, strict=True):
            fees = [bill((x, y)) for x in X]
            self.assertEqual(row, [f - min(fees) for f in fees])
            self.assertEqual(row[X.index(pair[z])], 0)
        self.assertTrue(all(max(column) >= s for column in zip(*matrix, strict=True)))
        self.assertEqual(max(row[X.index(k)] for row in matrix), s)
        self.assertEqual((s, t, gap), (1, 0, 1))

    def test_nine(self):
        axes, bill = receipts()

        def gap(w, A, C):
            def values(Z):
                return product(
                    *(
                        [x] if C >> i & 1 else axes[x]
                        for i, x in enumerate(w)
                        if Z >> i & 1
                    )
                )

            base = min(v for y in values(A) if (v := bill(y)) is not None)
            fees = {}
            for y in values(-1):
                cost = bill(y)
                if cost is not None:
                    fees[y] = cost
            best = min(fees.values())
            choices = [
                bill(tuple(x for j, x in enumerate(y) if A >> j & 1)) - base
                for y, v in fees.items()
                if v == best
            ]
            return min(choices), max(choices)

        row = next(q for k, q in past(56, "inside")["cuts"] if k == [1, 1, 2])
        for j in (0, 1):
            value, w, a, c = row[1 + j]
            self.assertEqual(gap(w, a, c)[j], value)
            self.assertEqual(value, (5, 9)[j])

    def test_bounds(self):
        x = past(56, "inside")
        self.assertEqual(sum(r[0] for k, r in x["cuts"]), 10032564)
        self.assertEqual(len(x["all"]), 27)
        for k, (u, v, w) in x["all"]:
            self.assertEqual(u[0], v[0])
            self.assertLessEqual(v[0], w[0])
