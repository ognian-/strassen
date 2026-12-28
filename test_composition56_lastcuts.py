"""Direct fourteen-edit certificate on the hard reserve-three start."""

import json
import unittest
from pathlib import Path

from composition.fiftythree._cut import check, source


class TestLast(unittest.TestCase):
    def test_fourteen(self):
        folder = Path(__file__).parent / "artifacts/campaign56"
        start = json.loads((folder / "crosscuts.json").read_text())["groups"][0]["last"]
        case = json.loads((folder / "lastcuts.json").read_text())
        self.assertEqual((case["upper"], case["minimum"], case["tests"]), (14, 14, 105))
        for full, active in case["details"]:
            self.assertEqual(len(full), 14)
            self.assertEqual(len(active), 14)
            for x, y in zip(full, active, strict=True):
                self.assertGreaterEqual(x, y)
                self.assertGreater(y, 0)
        S, P = list(source())[2][2:]
        X, Y = [list(r) for r in zip(*start, strict=True)]
        self.assertTrue(any(y & ~x for x, y in zip(X, Y, strict=True)))
        steps = [
            (0, 37, 37, 51, 54),
            (0, 35, 35, 30, 63),
            (0, 36, 36, 51, 63),
            (0, 34, 34, 5, 63),
            (0, 33, 33, 5, 30),
            (0, 18, 18, 34, 54),
            (0, 3, 5, 5, 6),
            (0, 1, 1, 6, 13),
            (0, 0, 1, 5, 6),
            (1, 27, 27, 39, 61),
            (1, 10, 26, 39, 33),
            (1, 8, 9, 6, 33),
            (1, 8, 26, 33, 46),
            (1, 27, 35, 61, 46),
        ]
        for t, (l, a, b, r, s) in enumerate(steps):
            z = (X, Y)[l]
            for i in range(a, b + 1):
                self.assertTrue(z[i] & (1 << r))
                self.assertFalse(z[i] & (1 << s))
                z[i] ^= (1 << r) | (1 << s)
            self.assertEqual(check(S, 0, P[1], X), 29)
            self.assertEqual(check(S, 1, P[1], Y), 21 + ([0] * 10 + [3, 2, 3, 0])[t])
        self.assertTrue(all(y & ~x == 0 for x, y in zip(X, Y, strict=True)))
