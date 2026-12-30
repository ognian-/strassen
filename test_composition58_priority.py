"""Independent optimal prefix and priority checks."""

import unittest
from collections import Counter
from itertools import combinations, pairwise

from composition.fiftyeight.priority import decode
from composition.fiftyseven.contextdate import LINES, SETS, U, bits, labels, spans
from composition.fortyseven.common import past


class TestPriority(unittest.TestCase):
    def test_parent(self):
        record = past(58, "priority")
        chains = [[decode(x) for x in row] for row in record["parents"]]
        self.assertEqual([len(set(q)) for q in zip(*chains, strict=True)], [2, 3, 4, 7])
        for path in chains:
            self.assertEqual([v.bit_count() for v in path], [3, 4, 5, 6])
            self.assertTrue(all(x & y == x for x, y in pairwise(path)))
        # Determine prices directly by checking deletion of every exposed site.
        valid = [(h, sum(b for b in bits(h) if spans(h ^ b))) for h in SETS if spans(h)]
        tab = Counter()
        for r in SETS:
            x, y, z = [(r & decode(g)).bit_count() for g in ("adg", "beh", "cfi")]
            special = labels(r) in ("abc", "ceg")
            buy_b = (x, y, z) == (1, 0, 0) or (x >= 2 and max(y, z) <= 1) or special
            parent = decode("beh" if buy_b else "adg")
            ends = [p[-1] for p in chains if p[0] == parent]
            legal = [h for h, t in valid if r | t == U]
            cost = legal[0].bit_count()
            self.assertTrue(
                any(
                    h.bit_count() == cost and any(h & q == q for q in ends)
                    for h in legal
                )
            )
            tab[9 - r.bit_count(), cost] += 1
        self.assertEqual([[*k, v] for k, v in sorted(tab.items())], record["surcharge"])

    def test_coverage(self):
        # Exempt pairs on different radii each address a unique long line.
        lines = list(map(set, LINES))
        for a, b in combinations("abcdefghi", 2):
            self.assertEqual(
                sum({a, b} <= x for x in lines), int((ord(a) - ord(b)) % 3 != 0)
            )
        data = past(58, "priority")
        self.assertEqual(sum(n for k, n in data["sort"] if k <= 10), 720)
        self.assertEqual(
            {q: n for sizes, q, n, _ in data["pairs"]}, {0: 3, 9: 54, 12: 18}
        )
        self.assertEqual(
            sorted(x for _, _, t in data["rules"] for x in t), ["abc", "ceg"]
        )
