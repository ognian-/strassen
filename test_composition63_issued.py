"""Recompute the cost, the deletion constraints and the price of an instruction."""

from itertools import combinations, pairwise
from unittest import TestCase

from composition.sixty.glue import rank
from composition.sixtythree import issued_warning
from composition.sixtytwo.issued_pairs import inspect, lift, read, signature, sphere


class Physical(TestCase):
    @classmethod
    def setUpClass(cls):
        G, _, _, _, D, _, _, _, z = sphere()
        cls.chart = (G, D, z)

    def test_392(self):
        G, D, z = self.chart
        data = read("issued_reach", 63)
        self.assertEqual(len(read("issued_four", 63)["survivors"]), 20)
        self.assertEqual(data["prefix"][:12], read("issued_twelve", 61)["prefix"])
        self.assertEqual(
            [(i, j) for i, j, _ in data["tails"]], list(combinations(range(15), 2))
        )
        self.assertTrue(all(len(w) == 28 and min(w) >= 15 for w in data["prefix"]))
        costs = []
        mixed = []
        for i, j, W in data["tails"]:
            Y = data["prefix"] + W
            self.assertLessEqual(len(Y), 17)
            costs.append(sum(map(len, Y)))
            for w in Y:
                self.assertFalse(set(w) & {i, j})
                self.assertTrue(all(k in G[a] for a, k in pairwise(w + w[:1])))
            S = [signature(w, D) & (z[i] | z[j]) for w in Y]
            if j not in G[i] and any(x & z[i] and x & z[j] for x in S[13:]):
                mixed.append([i, j])
            self.assertTrue(
                all(
                    rank(S[:t] + S[t + 1 :]) == (14 if j in G[i] else 16)
                    for t in range(len(S))
                )
            )
        self.assertTrue(mixed)
        self.assertEqual(max(costs), 392)

    def test_inventory(self):
        G, D, z = self.chart
        H = inspect(G, D, z)[0]
        data = read("issued_wide", 63)
        self.assertEqual(data["seats"]["cost"], 6)
        self.assertTrue(
            all(len(rec) == 36 and all(rec) for _, _, rec in data["controls"])
        )
        for R in data["joint"]:
            V = R["hidden"]
            i, j = V["pair"]
            acts = [R["purchases"], V["other"]]
            early = [[signature(lift(G, H[p], r), D) for p, r in a] for a in acts]
            for b in z:
                self.assertEqual(rank([v & b for v in early[0]]), 8)
            for k in (i, j):
                self.assertEqual(*[sorted(y & z[k] for y in Y) for Y in early])
            for t, U in enumerate(V["tails"]):
                for l, Y in enumerate(early):
                    self.assertEqual(
                        rank(
                            [
                                v & (z[i] | z[j])
                                for v in Y + [signature(w, D) for w in U]
                            ]
                        )
                        == 16,
                        l == t,
                    )

    def test_fee(self):
        result = issued_warning.run()
        self.assertEqual(result, read("issued_warning", 63))
        self.assertEqual(len(result["upper"]), 4)
        self.assertEqual(len(result["lower"]), 3)
