"""Fresh postings and accumulated OR errors under both reset conventions."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftysix import refreshlist as p


def groups(x):
    return sum(1 << j for j in range(4) if x & (48 << (2 * j)))


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/refreshlist.json").read_text())
        cls.rows = json.loads(Path("artifacts/campaign54/hubreads.json").read_text())[
            "masks"
        ]

    def test_orders(self):
        for b, flip, distinct, u, price, w, L in self.data["hints"]:
            if distinct:
                self.assertEqual(len(set(w)), 4)
            self.assertTrue(all(0 <= v < 1 << b for v in w))
            if flip:
                states = {
                    sum(1 << i for i, x in enumerate(w) if (x ^ y).bit_count() <= 1)
                    for y in range(1 << b)
                }
            else:
                states = {
                    sum(
                        1 << i
                        for i, x in enumerate(w)
                        if all(((x ^ y) >> k & 1) == 0 for k in range(b) if k not in z)
                    )
                    for y in w
                    for z in combinations(range(b), 2)
                }
            self.assertEqual(states - {0}, set(L))
            self.assertEqual(max(p.width(s, u) for s in L), price)
            if b == 2:
                self.assertEqual(price, (1 if u else 3) if flip else (2 if u else 4))

    def test_square_and_star(self):
        self.assertIn(15, p.lists((0, 1, 2, 3), 3, False))
        self.assertNotIn(15, p.lists((0, 1, 2, 3), 3, True))
        self.assertNotIn(15, p.lists((0, 1, 2, 4), 3, False))
        self.assertIn(15, p.lists((0, 1, 2, 4), 3, True))

    def test_repeated(self):
        for unit, factor, menu in self.data["fronts"]:
            d = 2 - int(unit)
            plans = self.data["plans"][int(unit)][1]
            for S, n, h, keep in menu:
                self.assertEqual(n, h.bit_count() * factor)
                mask = 15 if not unit else (3 if keep & 3 == 3 else 12)
                for w, b, m in self.rows:
                    true = groups(w)
                    self.assertEqual(true, p.groups(w))
                    for error in range(16):
                        if error & ~S:
                            continue
                        post = true ^ error
                        fixed = (post & ~h) | (true & h)
                        self.assertEqual(fixed & mask, true & mask)
                    node = plans[str(mask)][str(true & mask)]
                    replies = []
                    while len(node) > 1:
                        val = w >> node[0] & 1
                        replies.append(val)
                        node = node[1 + val]
                    self.assertTrue((m if unit else 1 << b) >> node[0] & 1)
                    self.assertLessEqual(len(replies), d)
                    # A split repeated OR spends the lie. Two raw probes recover that OR.
                    if factor == 2 and h:
                        self.assertLessEqual(len(replies) + 2, 2 * d + 1)
                    for lied in range(2 * len(replies)):
                        paid = 0
                        for i, j in enumerate(replies):
                            if i == lied // 2:
                                z = [j ^ (lied % 2 == 0), j ^ (lied % 2 == 1), j]
                                self.assertEqual(sum(z) >= 2, bool(j))
                                paid += 3
                            else:
                                paid += 2 if i < lied // 2 else 1
                        self.assertLessEqual(paid, 2 * d + 1)


if __name__ == "__main__":
    unittest.main()
