"""Client support and site timing tests."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read


class Clients(unittest.TestCase):
    def test_support(self):
        D = read("rightsets_clients", 61)
        self.assertEqual(sum(D["multiplicities"]), 87)
        names = D["clients"]
        for pos, pre in enumerate(D["coverage"]):
            self.assertEqual(len(pre["sites"]["two"]), 36)
            self.assertEqual({q.bit_count() for q in pre["sites"]["two"]}, {3})
            for mode in ("now", "later"):
                t = pre[mode]
                self.assertEqual(t["forces_mask"], t["rules"])
                self.assertEqual(
                    Counter(q.bit_count() for q in t["rules"]),
                    {4: 24, 5: 2} if pos and mode == "now" else {4: 16, 5: 4},
                )
                for q in t["rules"]:
                    missed = {q & ~z for z, _ in t["classes"]}
                    self.assertNotIn(0, missed)
                    self.assertEqual(
                        sum(x.bit_count() == 1 for x in missed), q.bit_count()
                    )
        for j, mode in enumerate(("now", "later")):
            A = D["coverage"][2][mode]["rules"]
            R = D["retiming"]["price"][j]
            self.assertEqual(len(R["robust"]), 8 - j)
            self.assertEqual(R["robust"], R["unique"])
            for v in R["robust"]:
                self.assertEqual(v.bit_count(), 8)
                for i in range(len(names)):
                    self.assertTrue(any(x & (v & ~(1 << i)) == x for x in A))

    def test_local(self):
        D = read("rightsets_clients", 61)
        low, high = D["local"]
        self.assertEqual(low["all"], [1, 4, 8, 16])
        self.assertEqual(high["all"], [64])
        self.assertEqual(low["sites"], [0, 2, 3, 4])
        self.assertEqual(high["sites"], [6])
        (lost,) = [v for v in low["conflicts"] if v[0] == 6]
        self.assertEqual(lost[1], 63)
        self.assertEqual(Counter(x.bit_count() for x in lost[3]), {1: 1, 2: 25})
        self.assertEqual(D["clients"][lost[2].bit_length() - 1], [137, 172])
        for x, C, (V, W) in D["retiming"]["postponed"]:
            domains = lambda z: {(v.bit_length() - 1) // 2 for v in z}
            self.assertEqual(bool(domains(V) & domains(W)), x == 1011)

    def test_shared_bank(self):
        D = read("rightsets_clients", 61)
        F = {}
        for x, c, H in D["retiming"]["postponed"]:
            if c[0] == 15:
                F[x] = [sum(T) for T in H]
        self.assertEqual(F, {887: [29, 64], 1011: [128, 64]})
        for h in (1, 2, 3):
            losses = [
                sum(3 << (2 * j) for j in range(5) if z >> j & 1)
                for z in range(32)
                if z.bit_count() <= h
            ]
            for jobs, expected in [(F[1011], 2), (F[1011] + F[887], 2 + int(h == 3))]:
                best = min(
                    bank.bit_count()
                    for bank in range(1024)
                    if all(r & (bank | ~lost) for r in jobs for lost in losses)
                )
                self.assertEqual(best, expected)
