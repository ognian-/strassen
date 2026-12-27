"""Independent forward closure of the two kinds of witness."""

from unittest import TestCase

from composition.fiftyfour.common import past
from composition.twentyfour.fold import BITS


class Other(TestCase):
    def test_direct(self):
        D = past(55, "otherorigins")
        C = past(24, "dispatch")["cells"]
        for q, G, H in D["witness"]:
            self.assertEqual(len(H), 248)
            origin = {x: i for i, g in enumerate(G) for x in g}
            self.assertEqual(set(origin), set(range(512)) - set(q))
            arrivals = set()
            for v, s in origin.items():
                for order in [[1, 8], [8, 1]]:
                    t, x = s, v
                    for j in order:
                        arrivals.add((t, x))
                        t = H[t][j]
                        x |= BITS[j]
                    self.assertIn(x, G[t])
            for i, g in enumerate(G):
                for z in g:
                    if z & 258 == 258:
                        for j, b in enumerate(BITS):
                            self.assertIn(z | b, G[H[i][j]])
            for i in range(len(H)):
                for F in C:
                    answer = -1
                    for j, v in arrivals:
                        if i == j:
                            answer &= F[v]
                    self.assertGreater(answer, 0)

    def test_fraction(self):
        D = past(55, "otherorigins")
        C = past(24, "dispatch")["cells"]
        W = set(D["safe"])
        good = {
            (x | 2, y | 256)
            for x in W
            for y in W
            if x != y and all(row[x | 2] & row[y | 256] for row in C)
        }
        self.assertEqual(good, set(map(tuple, D["across"])))

    def test_duplicates(self):
        from itertools import combinations

        M = {s[0][3] for s in past(54, "fibrecost")["groups"] if s[2] == 3}
        self.assertEqual(len(M), 12)
        for x, y in combinations(M, 2):
            self.assertTrue(
                any(
                    x | m != y | m and x | m not in M and y | m not in M
                    for m in range(512)
                )
            )
