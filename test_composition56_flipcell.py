"""Cross-check weighted cells and the small radius-one lists literally."""

import json
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

from composition.fiftysix import flipcell as p


def groups(w, b):
    return [
        tuple(i for i, x in enumerate(w) if (x ^ y).bit_count() <= 1)
        for y in range(1 << b)
    ]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/flipcell.json").read_text())

    def test_literals(self):
        for b in (2, 3):
            books = [w for w in product(range(1 << b), repeat=3) if w[0] == 0]
            cut = p.catalog(3)
            for distinct in (False, True):
                for w in books:
                    if distinct and len(set(w)) < 3:
                        continue
                    cells = groups(w, b)
                    f = sum(
                        1 << v
                        for v in range(1, 8)
                        if any(
                            all(not (v >> i & 1) or i in c for i in range(3))
                            for c in cells
                        )
                    )
                    self.assertEqual(p.family(w, b), f)
                    self.assertTrue(any(z & f == z for z in cut[b, distinct]))

    def test_cells(self):
        seen = Counter()
        self.assertEqual(len(self.data["cells"]), 90)
        for timing, mode, b, distinct, T in self.data["cells"]:
            self.assertEqual(len(T), 50)
            for i, (price, old, *witness) in enumerate(T):
                if i and old != price:
                    seen[timing, mode, b, distinct, price - old] += 1
                if not witness or not witness[0]:
                    continue
                hot, d, w = witness[0]
                self.assertEqual(len(w), 6 if timing == "late" else 3)
                if i:
                    c, h = divmod(i - 1, 7)
                    self.assertEqual(h, len(hot))
                    self.assertEqual(d, [j % 2 + c * (j not in hot) for j in range(6)])
                if distinct:
                    self.assertEqual(len(w), len(set(w)))
                v = max(p.lv.bill(J, timing, d, mode) for J in groups(w, b) if J)
                self.assertEqual(v, price)
        self.assertEqual(
            seen,
            {
                ("late", "binary", 2, 0, -1): 21,
                ("late", "binary", 4, 0, 1): 8,
                ("late", "binary", 4, 1, 1): 2,
                ("late", "site", 2, 0, -1): 41,
                ("late", "site", 4, 0, 1): 9,
                ("late", "site", 4, 1, 1): 3,
            },
        )

    def test_parity(self):
        for j in (1, 2, 4, 8, 15):
            for x in range(16):
                y = sum(
                    (-1) ** ((j & t).bit_count())
                    for t in range(16)
                    if (x ^ t).bit_count() <= 1
                )
                self.assertEqual(abs(y), 3)
        self.assertEqual(
            min(max(map(len, groups((0, *w), 2))) for w in product(range(4), repeat=5)),
            5,
        )


if __name__ == "__main__":
    unittest.main()
