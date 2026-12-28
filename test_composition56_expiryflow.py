"""Brute-force reduction checks independent of the price-flow update."""

import json
import unittest
from itertools import product

from composition.campaign56 import ARCHIVE
from composition.fiftysix.expiryflow import flow, periods


class TestExpiryFlow(unittest.TestCase):
    def test_direct_minimax(self):
        for c, q in product(range(1, 8), [3, 4, 5]):
            for W in product(range(q + 1), repeat=3):
                X = [0] + [11 * q] * 5
                y = (0,) + (c * q,) * 5
                for a in W:
                    y = flow(y, a, q)
                    X = [0] + [
                        min(
                            j * a + max(X[i], X[i - 1] + (11 + c - j) * q)
                            for j in range(c + 1)
                        )
                        for i in range(1, 6)
                    ]
                for b in range(6):
                    self.assertEqual(
                        sum(y[: b + 1]), (11 * min(4, b) + c * b) * q - X[b]
                    )

    def test_clocks(self):
        for q in range(1, 18):
            for c in (1, 2, 3):
                want = [
                    1
                    + b * q
                    + (
                        0
                        if c == 1
                        else q // 2
                        if c == 2
                        else q - 1 - (q - 1) // (6 * 4 ** (b - 1))
                    )
                    for b in range(1, 6)
                ]
                self.assertEqual(periods(c, q, 5), want)

    def test_boards(self):
        r = json.loads((ARCHIVE / "expiryflow.json").read_text())
        self.assertEqual(sum(x[-1] for x in r["merges"]), 47545)
        self.assertEqual(len(r["boards"]), 24)
        self.assertEqual(r["star"][0], [209088, 81, 136080])
        for c, group in [
            (3, [x[-1] for x in r["boards"] if x[2] == 3]),
            (4, [x[-1] for x in r["star"][1]]),
        ]:
            self.assertEqual(len(group), 12 if c == 3 else 3)
            for (A, D), rows in group:
                for k, (B, E), _, after in rows:
                    self.assertEqual(A[0], B[0])
                    self.assertEqual(
                        [i for i in range(len(A)) if A[i] != B[i]], [k + 1]
                    )
                    self.assertEqual(D[k] + 1, E[k])
                    self.assertEqual(after[0][0][0], after[1][0][0])
                    self.assertEqual(after[0][0][k + 1], after[1][0][k + 1] + 1)


if __name__ == "__main__":
    unittest.main()
