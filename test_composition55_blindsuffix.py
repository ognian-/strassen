"""Decode signed coefficients independently by leaf elimination after one unknown loss."""

import unittest
from collections import defaultdict

from composition.fiftyfive.blindsuffix import cuts
from composition.fiftyfour._clauses import unpack_words
from composition.fiftyfour._tuplereads import census
from composition.fortyseven.common import past


def decode(F, A, n, lost):
    source = {x: (-1 if i % 2 else 1) * (1 + i) for i, x in enumerate(F)}
    v = defaultdict(int)
    G = defaultdict(dict)
    for x in F:
        a, b = A[x]
        v[a] -= source[x]
        v[b] += source[x]
        G[a][x] = -1
        G[b][x] = 1
    v.pop(lost, None)
    recovered = {}
    work = [i for i in G if i != lost and len(G[i]) == 1]
    for i in work:
        if not G[i]:
            continue
        x, sign = G[i].popitem()
        w = v[i] * sign
        recovered[x] = w
        a, b = A[x]
        j = a if b == i else b
        if j == lost:
            continue
        v[j] -= w * G[j].pop(x)
        if len(G[j]) == 1:
            work.append(j)
    return recovered == source


class Suffix(unittest.TestCase):
    def test_examples(self):
        _, frames, _ = census()
        for m, c, k, num, _, stats, data in past(55, "blindsuffix")["concealed"]:
            A = {z & 32767: (z >> 15 & 2047, z >> 26) for z in unpack_words(data, 5)}
            self.assertEqual(len(A), num)
            self.assertEqual(stats[0] * c, k)
            for (b, o, j, d), L in frames.items():
                if d != m or j:
                    continue
                F = max((f for _, f in L), key=len)
                for lost in {A[F[0]][0], 0, k + c - 1}:
                    self.assertTrue(decode(F, A, k + c, lost))

    def test_cycle(self):
        with self.assertRaises(AssertionError):
            cuts(range(3), [(0, 1), (1, 2), (0, 2)], 4)
