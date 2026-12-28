"""Independent prefix partitions and last-mark verification."""

import unittest
from collections import defaultdict
from itertools import combinations

from composition.fiftysix import roundlimit as r


def depth(V):
    if not V:
        return -1
    if V == [""]:
        return 0
    a, b = (depth([w[1:] for w in V if w.startswith(c)]) for c in "01")
    return max(a, b) + (a == b)


class TestBatch(unittest.TestCase):
    def test_full_depth(self):
        for h in range(1, 4):
            W = [format(i, f"0{h}b") for i in range(1 << h)]
            # Include even forbidden cylinders ending in zero.
            edges = sorted({w[:t] for w in W for t in range(1, h + 1)})
            for k in range(1, (1 << h) - 1):
                best = h
                for cut in combinations(edges, k):
                    S = defaultdict(list)
                    for w in W:
                        S[tuple(w.startswith(x) for x in cut)].append(w)
                    best = min(best, max(map(depth, S.values())))
                self.assertEqual(best, h - ((k + 1).bit_length() - 1))

    def test_decisions(self):
        for k in [1, 2, 3]:
            A = r.patterns(k)
            self.assertEqual(len(set(A.values())), 1 << k)
        for w in ["1" * 30, "0" * 30, "1010" * 7 + "00", "1" + "0" * 28 + "1"]:
            used = []

            def truth(Q, w=w, used=used):
                used.extend(Q)
                return tuple(int(w.startswith(x)) for x in Q)

            self.assertEqual(r.block(len(w), 6, 2, truth), w)
            self.assertLessEqual(len(used), 2 * len(w))
            for j in range(max(0, w.rfind("1")), len(w)):
                self.assertGreaterEqual(used.count(w[:j] + "1"), 2)

    def test_exhaustive(self):
        # Expose every full-tree and chain choice on a short block.
        counts = r.replays(9, 4, 2)
        self.assertTrue(
            all(clean != rejected and n for clean, flag, rejected, n in counts)
        )
        for q in range(256):
            self.assertLessEqual(4 * ((q + 1).bit_length() - 1), q + 5)
