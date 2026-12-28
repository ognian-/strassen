"""Independent forward and reverse checks for the paid destinations."""

import json
import unittest
from pathlib import Path

from composition.fiftysix import paidtarget
from composition.fiftythree._cut import check, source


class TestTarget(unittest.TestCase):
    def test_paid(self):
        S, P = next(source())[2:]
        p = P[9]
        rows = json.loads(
            (Path(__file__).parent / "artifacts/campaign56/paidtarget.json").read_text()
        )
        for l, row in enumerate(rows):
            X = row["start"][:]
            bill = [29, 21][l]
            self.assertEqual(check(S, l, p, X), bill)
            self.assertEqual(check(S, 1 - l, p, row["other"]), 50 - bill)
            self.assertEqual(row["length"], [4, 6][l])
            self.assertEqual(row["length"], sum(len(r) - 1 for r in row["balls"]))
            for rev in [False, True]:
                ops = paidtarget.reverse(row["steps"]) if rev else row["steps"]
                fees = []
                for a, b, x, y in ops:
                    for k in range(a, b + 1):
                        self.assertTrue(X[k] & x and not X[k] & y)
                        X[k] = X[k] - x + y
                    fees.append(check(S, l, p, X) - bill)
                self.assertEqual(max(fees), row["reserve"])
                self.assertEqual(X, row["start" if rev else "target"])
            first, second = (
                [row["other"], row["target"]] if l else [row["target"], row["other"]]
            )
            self.assertTrue(
                all(y & ~x == 0 for x, y in zip(first, second, strict=True))
            )
