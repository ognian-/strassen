"""Private fault paths and tariff checks for the two-step public selector."""

import json
import unittest
from pathlib import Path

from composition.fiftysix import digitquote as p


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/digitquote.json").read_text())

    def test_failure_geometry(self):
        for s, record in self.data.items():
            rows = p.lv.frequencies(s)
            first, second = p.propagate(rows)
            count = 0
            for x, Y in first.items():
                expected = {x} | {x ^ (1 << i) for i in range(9)}
                if x >> 7 in (0, 3):
                    expected.add(x ^ 384)
                self.assertEqual(Y, expected)
                if x >> 6 & 3 in (0, 3):
                    count += 1
                    expected.add(x ^ 192)
                self.assertEqual(second[x], expected)
            self.assertEqual(record["changes"][0], [[192, count]])
            legal = {x: d for x, d, _ in rows}
            x, i, y = (7, 3, 7) if s == p.lv.JOINT else (165, 2, 209)
            alias = x & 255 | (x & 128) << 1
            self.assertIn(alias, legal)
            lo = (1 << i) - 1
            self.assertEqual(alias & lo | (alias >> 1) & ~lo, y)
            high = set.union(*(first[z] for z, d in legal.items() if d and not d & 1))
            self.assertNotIn(y ^ 192, high)
            self.assertTrue(legal[y] and not legal[y] & 1)

    def test_envelopes(self):
        for s, record in self.data.items():
            for err, cells in record["prices"].items():
                self.assertEqual(len(cells), 24)
                for n, f, o, t, den, pay, lines in cells:
                    self.assertEqual(den, 40 * p.lv.SCALES[n] * f)
                    self.assertEqual(lines[0][0], 1)
                    self.assertIsNone(lines[-1][1])
                    for l, u, a, b, (name, use, fee) in lines:
                        self.assertIn(fee, (0, pay))
                        if name[0] == "mask":
                            k = name[1]
                            r = p.lv.update(p.lv.update(k)).bit_count()
                            self.assertEqual(
                                a, r + 9 * (k != 511) + (1 << (k.bit_count() - 1)) + fee
                            )
                        for x in (l, u if u else l + 10000):
                            self.assertEqual(
                                a * den + b * x,
                                min(c * den + d * x for _, _, c, d, _ in lines),
                            )
                    if n == 0 and f == 32 and not t:
                        self.assertEqual(
                            lines[1][0],
                            (55 if s == p.lv.JOINT else 79)
                            if err == "reliable"
                            else 5 * pay,
                        )
                        if err == "reliable":
                            self.assertEqual(lines[2][0], 240)


if __name__ == "__main__":
    unittest.main()
