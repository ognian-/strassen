"""Rebuild the seven-release geometry independently of the bitset enumerator."""

from collections import Counter
from unittest import TestCase

from composition.fiftyfive._sixlabels import cost, words
from composition.fiftyfour.common import old, past
from composition.fiftyfour.release import unpack
from composition.fiftysix.sevenlabels import subspace7


class TestLabels(TestCase):
    def test_shorter_codes(self):
        # Reproduce all twelve tempting eight-column weights with the old
        # row generator. Check the first nine-column stress case separately.
        T = past(56, "sevenlabels")
        forms = dict(T["small"])
        count = 0
        for i, B in enumerate(subspace7()):
            count += 1
            if i in forms:
                self.assertEqual(sorted(words(cost(B), 8)), forms[i])
        self.assertEqual(count, 2162)
        i, B, a, b = T["example"]
        Y = sorted(words(cost(B), 9))
        self.assertEqual((len(Y), Y[0], Y[-1]), (1604, a, b))

    def test_all_arrays(self):
        T = past(56, "sevenlabels")
        self.assertEqual(len(T["accept"]), 275)
        self.assertEqual(sum(m for _, _, m, k in T["accept"]), 903)
        self.assertEqual(len(T["packed"]), 322)
        oldpairs = [
            {(y, z) for _, y, z in w} for _, _, w, _ in past(52, "split")["types"]
        ]
        goal = old("lift")["target"]
        seen = set()
        hist = Counter()
        for d, *L in T["packed"]:
            w = unpack(L)
            hist[d] += 1
            self.assertEqual(len(w), 15)
            self.assertNotIn(tuple(w), seen)
            seen.add(tuple(w))
            self.assertTrue(all(x and y and z for x, y, z in w))
            A = {(y, z) for x, y, z in w}
            self.assertEqual(d, min(len(S - A) for S in oldpairs))
            # Independently expand the 9 by 9 cells with the third leg packed.
            for i, M in enumerate(goal):
                for j in range(9):
                    val = 0
                    for x, y, z in w:
                        if x >> i & 1 and y >> j & 1:
                            val ^= z
                    self.assertEqual(val, M >> (9 * j) & 511)
        self.assertEqual(hist, {5: 48, 6: 136, 7: 138})
