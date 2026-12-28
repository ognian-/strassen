"""Direct label counts and all alternating sums on the physical read cubes."""

import unittest
from collections import Counter
from itertools import combinations

from composition.fiftyfour.common import past


class Lists(unittest.TestCase):
    def test_scopes(self):
        new = past(56, "jointread")
        h = Counter()
        old = past(54, "patchclosure")
        for (g, n, rows), baseline in zip(new["groups"], old["groups"], strict=True):
            self.assertEqual(g, baseline["group"])
            self.assertEqual(n, sum(y["size"][0] for y in baseline["settings"]))
            for (p, d, m), w in rows:
                self.assertLessEqual(p, d)
                if p >= 4:
                    self.assertEqual(m, 1)
                h[p] += w
        self.assertEqual([h[i] for i in range(6)], [25392, 4977, 2805, 2035, 356, 240])
        self.assertEqual(sum(m for u, m in new["pooled"]), 233)

    def test_packets(self):
        for trial in past(56, "jointread")["tests"]:
            seen = set()
            for s, (b, g, live) in enumerate(trial["rows"]):
                self.assertEqual(b, 35 + s.bit_count())
                self.assertFalse(live)
                self.assertEqual(g, sorted(g))
                seen.add(tuple(map(tuple, g)))
            self.assertEqual(len(seen), 32)
            x = [frozenset(map(tuple, t[1])) for t in trial["rows"]]
            for a, b in combinations(x, 2):
                self.assertTrue(a ^ b)
