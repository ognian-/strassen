from itertools import combinations, permutations, product
from unittest import TestCase

from composition.fiftyseven import pairpath as p
from composition.fortyseven.common import past


def crossing_price(W, k, closed):
    out = 0
    for i, j in combinations(range(2 * k), 2):
        test = []
        for w in W:
            a = (w >> (i // 2) & 1) == i % 2
            b = (w >> (j // 2) & 1) == j % 2
            if a != b:
                test.append(int(a))
        out += sum(x != y for x, y in p.lists(test, closed))
    return out


class PairTests(TestCase):
    def test_jumps(self):
        for k in (2, 3):
            # All orders on the square, and all choices of the two first
            # corners of the three-cube with four subsequent corners in any order.
            for S in (
                permutations(range(4))
                if k == 2
                else ((0, 1, *v) for v in permutations(range(2, 8)))
            ):
                for closed in (False, True):
                    self.assertEqual(
                        p.check(S, k, closed), crossing_price(S, k, closed)
                    )

    def test_cube(self):
        D = past(57, "pairpath")
        self.assertEqual([x[:2] for x in D["direct"][1][1:]], [[29, 36], [9, 12]])
        n = D["prices"][-1]
        self.assertEqual([r["total"] for r in n["tour"]], [5075, 5112, 5165, 5256])
        self.assertEqual([r[0] for r in n["first"]], [21, 20])
        for r in n["tour"]:
            receipts = {t: i for i, t in enumerate(r["read"])}
            for t, (X, a) in enumerate(p.replay(r["start"], r["word"]), 1):
                if t in receipts:
                    i = receipts[t]
                    self.assertEqual(a, 1023 ^ i ^ (i >> 1))

    def test_array(self):
        D = past(57, "signedgraph")
        G = D["graph"]
        self.assertEqual(G["any"]["positive"], [341, 392, -51])
        self.assertEqual(G["whole"]["positive"], [95, 98, -3])
        self.assertEqual(G["all_assignments"]["positive"][-1], 48589268)
        self.assertEqual([r[:2] for r in D["replays"]], [[5256, 5165], [2158, 2084]])
        for a, b, v, H in D["replays"]:
            self.assertEqual(sorted(r[1] for r in H), list(range(1024)))
            self.assertEqual(v, [-51, -3])
            self.assertTrue(
                all(
                    z == (-1) ** q.bit_count()
                    and y == bool(G["witness"][q])
                    and w == bool(G["whole_counts"][q])
                    for t, q, z, y, w in H
                )
            )
        for mask, x in G["cycles"]:
            self.assertEqual(mask, sum(1 << j for j, t in enumerate(x) if t))
            self.assertEqual(sum(x) % 2310, 0)
        self.assertEqual(len(G["cycles"]), 37)
        for t in D["six_and_longer"]:
            V = list(product(*t["slots"]))
            self.assertEqual(sum(sum(row) % t["grid"] == 0 for row in V), 1)
            self.assertEqual(sum(V[0]) % t["grid"], 0)
        for n, i, H in D["uniform"]:
            self.assertEqual(sum(j * w for j, w in H), n)
            self.assertEqual(sum(w for j, w in H), 1024)
