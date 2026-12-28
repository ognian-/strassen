from itertools import accumulate, combinations, permutations
from unittest import TestCase

from composition.fiftysix import tailguard as t


class TightTest(TestCase):
    def test_strict(self):
        for b in (1, 2, 3):
            all_pairs = list(t.palettes(b))
            self.assertEqual(len(set(all_pairs)), [1005, 375, 9][b - 1])
            for seq, sums in all_pairs:
                self.assertEqual(sorted(set(sums)), list(sums))
                self.assertEqual(len(sums), 22)
                self.assertEqual(
                    sum(sum(1 for v in seq if v == k) for k in (0, 1)), 11 + b
                )
                self.assertEqual(sum(i * x for i, x in enumerate(seq, 1)), sum(sums))
                self.assertLessEqual(
                    sum(i + 1 for i, v in enumerate(seq, 1) if not v),
                    [75, 61, 46][b - 1],
                )

    def test_against_permutations(self):
        for gaps in [(1, 2), (2, 3, 4), (1, 3, 4, 6)]:
            W = sum(gaps) + len(gaps)
            footprints = {
                sum(3 << (u - 1) for u in list(accumulate(g + 1 for g in p))[:-1])
                for p in permutations(gaps)
            }
            for q in range(4):
                for points in combinations(range(1, W - 1), q):
                    marks = sum(1 << j for j in points)
                    avail = {w for w in footprints if not w & marks}
                    result = t.arrange(gaps, marks)
                    if avail:
                        self.assertIn(result, avail)
                    else:
                        self.assertIsNone(result)

    def test_seam(self):
        self.assertFalse(t.plausible([1, 2, 11], (1, 2), False))
        self.assertTrue(t.plausible([1, 2, 11], (1, 2), True))
        self.assertIsNone(t.check((1, 2, 3, 4, 5, 6, 7, 8), True)[0])
        self.assertEqual(t.example()["charge"], 0)
