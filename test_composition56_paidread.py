"""Cross-check all billed vertices by subset evaluation and differencing."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyfour.common import past


class Paid(TestCase):
    def test_cells(self):
        raw = past(54, "maskreplay")
        panel = past(56, "paidread")
        forbidden = {x: m for x, _, _, m in raw["packets"]}
        self.assertEqual(len(panel["sensors"]), 4)
        for pair, partners, table, diff, delta, fees in panel["tables"].values():
            for i, f in enumerate(fees):
                X = i % 32
                Y = (i // 32) % 4
                edit = {p for j, p in enumerate(partners) if Y >> j & 1}
                if i >= 128:
                    edit.add(pair[X == 31])
                self.assertFalse(
                    any(forbidden[a] >> b & 1 for a, b in combinations(edit, 2))
                )
                fee = sum(c for s, c in raw["coefficients"] if set(s) <= edit)
                self.assertEqual(35 + X.bit_count() + fee, f)
            for x in (fees, fees[128:]):
                while len(x) > 1:
                    x = [b - a for a, b in zip(x[::2], x[1::2], strict=True)]
                self.assertEqual(x, [delta])
        self.assertEqual(panel["tables"]["strong"][4], -3)

    def test_sum(self):
        cases = past(56, "paidread")["cases"]
        self.assertEqual(sum(n for k, n in cases), 699)
        self.assertEqual(sum(n for (_, a, b), n in cases if a), 86)
        self.assertEqual(sum(n for (_, a, b), n in cases if b), 8)
