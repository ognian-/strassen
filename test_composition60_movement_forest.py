"""Cross-check higher reservations, exact charge counts and native controls."""

import unittest
from itertools import accumulate, combinations, pairwise

from composition.fiftyseven.rightsets import read
from composition.fiftysix.tailguard import palettes


def admissible(short, w, d, s):
    x, y, a = short
    assert sorted(set(x + y)) == sorted(x + y)
    higher = [
        sum(p[i : i + k])
        for p in (x, y)
        for k in range(3, len(p) + 1)
        for i in range(len(p) - k + 1)
    ]
    assert sorted(higher) == a and not set(s) & set(a)
    for p in (x, y, w):
        assert d[p[0] - 1] == 1 and all(u + v in s for u, v in pairwise(p))
        assert all(d[i - 1] == 2 for i in p[1:-1])
    assert not set(x + y) & set(w) and d[w[-1] - 1] == 2
    z = [b - a for p in (x, y, w) for a, b in combinations(accumulate(p, initial=0), 2)]
    return len(set(z)) == len(z) and all(
        sum(w[i : i + k]) not in s
        for k in range(3, len(w) + 1)
        for i in range(len(w) - k + 1)
    )


class PaidPaths(unittest.TestCase):
    def test_population(self):
        D = list(palettes(3))
        records = [row for i in range(3) for row in read(f"movement_bids{i}", 60)]
        count = 0
        for j, m, n, a, b, c, k, t, z in records:
            self.assertLessEqual(b, c)
            self.assertEqual(a - c, sum((h - 1) * v for h, _, v in k))
            if t:
                w = t["letters"][:3]
                self.assertEqual(
                    [admissible(f, w, *D[j]) for f in t["prior"]], t["letters"][-1]
                )
            for short, (w, first), _ in z:
                count += 1
                self.assertEqual(len(w), 4)
                self.assertEqual(
                    [admissible(f, w, *D[j]) for f in short], [first, not first]
                )
        self.assertEqual(count, 61)
        for j in (6, 7):
            results = read(f"movement_forest{j}", 60)
            for batch, record in zip(results, records[3 * j : 3 * j + 3], strict=True):
                x = batch["record"]
                self.assertEqual(x[:5], record[:4] + [record[5]])
                self.assertEqual(batch["solutions"], [])
                if x[1] == 3:
                    self.assertEqual(x[3], x[5])

    def test_controls(self):
        data = read("movement_windows", 60)
        self.assertEqual(sum(r["count"]["palettes"] for r in data), 1389)
        self.assertEqual(sum(r["count"]["overlapping"] for r in data), 147468)
        self.assertEqual(sum(r["count"]["joint"] for r in data), 117221)
        for w in data:
            self.assertEqual(sum(t[-1] for t in w["joint"]), w["count"]["joint"])
        self.assertEqual(
            read("movement_physical", 60), read("jacobiforest", 59)["controls"]
        )
        raw = read("movement_trials", 60)
        self.assertEqual(len(raw), 24)
        for w, s, p, _, choices in raw:
            self.assertEqual(len(choices), int(not p))
            if not p:
                self.assertEqual(choices[0], min(w, w[::-1]))
