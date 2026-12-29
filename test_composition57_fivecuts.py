"""Independent endpoint, equality, last-rank and shifted-length controls."""

import unittest
from itertools import combinations

from composition.fiftyseven.fivecuts import bundle, upper
from composition.fiftyseven.offsetloss import remnants, uniform
from composition.fiftysix.fourlost import profile, residue


class Dated(unittest.TestCase):
    def test_six_paths(self):
        record = bundle([3, 2])
        self.assertEqual(record["end"], 242)
        self.assertEqual(record["n"], 167)
        pairs = set()
        seen = []
        for _, times, answers, start in record["candidates"]:
            sites = []
            for j in range(167):
                if start & 1:
                    sites.append(j)
                    start = 3 * start + 1
                start //= 2
            self.assertEqual((start, sites), (242, times))
            pairs.add((answers[0], answers[2]))
            seen.append([int(i in times) for i in [0, 55, 110, 111, 166]])
        self.assertEqual(len(pairs), 6)
        for k in combinations(range(5), 2):
            self.assertLess(len({tuple(z[i] for i in k) for z in seen}), 6)
        self.assertEqual(len({(v[0], v[1], v[3]) for v in seen}), 6)

    def test_residuals(self):
        self.assertFalse(any(remnants(x)[1] for x in range(1, 10)))
        self.assertEqual(len(remnants(10)[1]), 3)
        for i in [1, 2, 7, 17, 100]:
            self.assertEqual(uniform(i)["end"], 26)
        a, b = (0, 5, 6, 14), (1, 5, 7, 12)
        self.assertEqual(residue(a), residue(b))
        g, r = profile(15, a)
        f, t = profile(15, b)
        self.assertEqual(sum(g) - sum(f), 30)
        self.assertEqual(sum(u != v for u, v in zip(r, t, strict=True)), 10)

    def test_all_masks(self):
        self.assertEqual(upper((3, 2))["anchored"][1][0], 6)
        self.assertEqual(upper((2, 2, 1))["monochrome"][1][0], 6)

    def test_first_eight(self):
        K = []
        for sites in combinations(range(7), 4):
            g, r = profile(7, sites)
            if g[:2] == [2, 2]:
                K.append((sites, tuple(r[:2])))
        self.assertEqual(len(K), 8)
        self.assertEqual(
            sorted(sum(t == r for _, r in K) for t in {y for _, y in K}), [3, 5]
        )


if __name__ == "__main__":
    unittest.main()
