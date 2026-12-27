from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfive.spare import objective, partitions, triples, validator
from composition.fiftyfour._reserve import MASKS, P, mask


class OrderedErasures(TestCase):
    def test_partition(self):
        words = [
            word
            for word in product(range(5), repeat=5)
            if list(dict.fromkeys(word)) == sorted(set(word))
            and max(word) + 1 == len(set(word))
        ]
        for choices in product(range(1, 4), repeat=5):
            direct = set()
            for word in words:
                sets = [{j for j in range(5) if word[j] == k} for k in set(word)]
                if all(
                    any(all(choices[j] & c for j in block) for c in (1, 2))
                    for block in sets
                ):
                    direct.add(tuple(sorted(map(len, sets), reverse=True)))
                if len(direct) == 7:
                    break
            self.assertEqual(set(partitions(dict(enumerate(choices)))), direct)

    def test_transcripts(self):
        for m in range(1, 10):
            for protect in (False, True):
                for y in [9] + ([0] if m == 1 else []):
                    leaves = set()
                    for x in range(m):
                        live = (set(range(9)) - {x}) | {y}
                        for z in live:
                            if not protect or z != y:
                                leaves.add(tuple(sorted(live - {z})))
                    self.assertEqual(
                        objective([m], protect), (1, len(leaves), len(leaves))
                    )

    def test_cover(self):
        B = mask([0, 1, 2, 3, 4, 5, 7, 9, 15, 18, 24])
        t = triples(B, validator())
        forced = list(combinations([0, 1, 2, 3, 4, 6, 8, 9, 10], 2)) + [(5, 7)]
        self.assertTrue(all(sum(set(p) <= set(a) for p in forced) == 1 for a in t))
        self.assertEqual(len(t), len(forced))

    def test_kraft(self):
        def parts(n, k):
            if not n:
                yield ()
            for j in range(1, min(n, k) + 1):
                for tail in parts(n - j, j):
                    yield (j, *tail)

        def size(p):
            return sum(1 << (objective([m])[1] - 1).bit_length() for m in p)

        self.assertEqual(min(map(size, parts(9, 8))), 80)
        self.assertEqual(size((4, 1, 1, 1, 1, 1)), 112)
        self.assertEqual(size((7, 2)), 96)
        self.assertEqual(sum(p for j, p in enumerate(P) if MASKS[6] >> j & 1), 27935)
