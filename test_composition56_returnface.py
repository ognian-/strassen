"""Cross-check the controller on raw monomials and literal decision tables."""

import unittest
from itertools import product

from composition.fiftyfour.common import past


def solvable(x, y):
    # Every monic polynomial vanishing at these nodes permits reducing the degree.
    A = [
        [pow(t, j, 625) for j in range(len(x))] + [z % 625]
        for t, z in zip(x, y, strict=True)
    ]
    for k in range(len(x)):
        p, i, j = min(
            (
                next(d for d in [1, 5, 25, 125, 625] if d == 625 or A[i][j] % (d * 5)),
                i,
                j,
            )
            for i in range(k, len(x))
            for j in range(k, len(x))
        )
        if any(s[-1] % p for s in A[k:]):
            return False
        if p == 625:
            return True
        A[i], A[k] = A[k], A[i]
        for s in A:
            s[k], s[j] = s[j], s[k]
        inv = pow(A[k][k] // p, -1, 625)
        for t in range(k + 1, len(x)):
            q = A[t][k] // p * inv
            A[t] = [(v - u * q) % 625 for v, u in zip(A[t], A[k], strict=True)]
    return True


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = past(56, "returnface")

    def test_strip(self):
        for row in self.p["ten"]:
            for t in range(1024):
                x = [u for i, u in enumerate(row["labels"]) if t >> i & 1]
                y = [
                    u
                    for i, u in enumerate([0, 0, 125, 0, 0, 0, 0, 216, 0, 0])
                    if t >> i & 1
                ]
                self.assertEqual(
                    solvable(x, y), not any(s & t == s for s in row["triggers"])
                )
            self.assertEqual(row["support"].bit_count(), row["depth"][0])

    def test_gray(self):
        for row in self.p["path"]:
            axes = row["axes"]
            for bits in product(range(2), repeat=len(axes)):
                s = sum(a << i for i, a in enumerate(bits))
                y = sum(
                    row["weights"][i] * a for i, a in zip(axes, bits, strict=True)
                ) % (1 << row["width"])
                value = ((y ^ (y >> 1)) >> row["bit"]) & 1
                self.assertEqual(value, row["raw"]["values"][s])
                self.assertEqual(
                    value ^ sum((t & s) == t for t in row["raw"]["lower"]) % 2,
                    all(bits),
                )

    def test_decisions(self):
        self.assertEqual(
            [a[:2] for a in self.p["selectors"]], [[64, 1], [16, 2], [1, 3]]
        )
        for t, (a, b) in enumerate(self.p["signed"]["errors"]):
            self.assertEqual(a, -int(t == 7))
            self.assertEqual(b, int(t == 3))
        self.assertTrue(any([1, 0, 0] in r["working"] for r in self.p["path"]))
        self.assertTrue(any([1, 1, 0] in r["working"] for r in self.p["path"]))
