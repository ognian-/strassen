import unittest
from collections import Counter

import numpy as np

from composition.fiftyfour._clauses import unpack_words
from composition.fiftyseven import bankfour as c
from composition.fiftyseven import suffixpath as s
from composition.fiftysix import twostars as t
from composition.fortyseven.common import past


class FourBanks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.menus = t.menus()

    def test_sizes_and_three_cuts(self):
        for rec in past(57, "fourbanks"):
            m = rec["length"]
            T = sorted(set(self.menus[m]), key=lambda row: (-len(row), row))
            k = rec["symbols"]
            n = rec["rows"]
            self.assertEqual(len(T), rec["distinct"])
            A = {
                v & 32767: (v >> 15 & 2047, v >> 26)
                for v in unpack_words(rec["map"], 5)
            }
            for j in range(2):
                wanted = rec["checks"][j]
                if j:
                    for x, u, v in rec["changed"]:
                        A[x] = (u, v)
                stats = Counter()
                for F in T:
                    # Independent union with no cycle and the promised
                    # worst cost in each projected list, including repeats.
                    V = {a: {a} for x in F for a in A[x]}
                    for x in F:
                        a, b = A[x]
                        self.assertNotEqual(V[a], V[b])
                        joined = V[a] | V[b]
                        self.assertLessEqual(len(joined), k // 4 + 1)
                        for u in joined:
                            V[u] = joined
                    stats[len(F)] += len(F) * n
                self.assertEqual(stats.total(), wanted["signed_distinct"]["pairs"])
            if m == 1:
                self.assertTrue(all(len(item[3]) == 3 for item in rec["obstruction"]))

    def test_catalogue(self):
        B = past(57, "bankfour")
        self.assertEqual(B["partitions"], 302538)
        checks = B["checks"]
        self.assertEqual(checks["edges"]["partitions"], 134107)
        self.assertFalse(checks["tight"]["partitions"])
        opt, S, _ = c.catalog("tight")
        n = 0
        # Independently solve the dual systems over parity after deleting
        # each row. Neither the empty nor singleton cut is admissible.
        for mask in S:
            if mask.bit_count() != 4:
                continue
            n += 1
            X = [opt[i] for i in c.bits(mask)]
            for e in range(5):
                effects = {}
                for y in range(32):
                    if y >> e & 1:
                        continue
                    effects[
                        sum(((y & x).bit_count() % 2) << j for j, x in enumerate(X))
                    ] = y.bit_count()
                self.assertEqual(len(effects), 16)
                self.assertLessEqual(max(effects[1 << i] for i in range(4)), 3)
        self.assertEqual(n, 120)
        D = past(57, "weightcuts")
        self.assertEqual((D["cheap"], D["minimal"], len(D["short"])), (949, 268, 12))
        for q in D["short"]:
            self.assertLess(sum(i in q["bank"] for i in D["weights"]), 2)
            self.assertTrue(q["smaller"])
            for p in q["smaller"]:
                self.assertTrue(
                    any(set(row) & set(q["bank"]) == set(p) for row in self.menus[1])
                )

    def test_odd_mergers(self):
        for rec in past(57, "suffixpath"):
            d = rec["d"]
            m = rec["m"]
            k = d + 1
            A = {
                v & 32767: ((v >> 15) & 3, (v >> 17) & 511, v >> 26)
                for v in unpack_words(rec["map"], 5)
            }
            samples = set()
            for f in sorted(set(self.menus[m]), key=lambda t: (-len(t), t)):
                banks = [[] for _ in range(4)]
                for x in f:
                    b, a, z = A[x]
                    banks[b].append((a, z))
                for i, edges in enumerate(banks):
                    self.assertLessEqual(len(edges), d)
                    self.assertEqual(len(edges), len(set(edges)))
                    # Explicitly drop coordinates at both sorts of receivers.
                    key = (i, any(z - a > 1 for a, z in edges))
                    if key in samples or not edges:
                        continue
                    samples.add(key)
                    X = np.zeros((k + 1, len(edges)), dtype=int)
                    for j, (a, z) in enumerate(edges):
                        X[a, j] += 1
                        X[z, j] += 1
                        X[0, j] -= 1
                        X[k, j] -= 1
                    X[k] += X[1]
                    X = np.delete(X, 1, 0)
                    self.assertLessEqual(np.count_nonzero(X, axis=0).max(), 4)
                    j = next((u for u, (a, z) in enumerate(edges) if z - a > 1), 0)
                    h = s.checkout(k, [(0, 1), *edges], j + 1)
                    H = np.array([h >> u & 1 for u in range(k + 1) if u != 1])
                    target = np.zeros(len(edges), dtype=int)
                    target[j] = H @ X[:, j]
                    self.assertEqual(abs(target[j]), 1)
                    for e in (0, 1, k // 2, k - 1):
                        Z = np.delete(H - H[e], e)
                        self.assertLessEqual(np.count_nonzero(Z), rec["peak"])
                        self.assertTrue(
                            np.array_equal(Z @ np.delete(X, e, axis=0), target)
                        )
            self.assertEqual(len(samples), 8)
