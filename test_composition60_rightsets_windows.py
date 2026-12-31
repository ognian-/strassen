"""A separate check of catalogue numbers, dual prices and physical calls."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read


class FirstWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.W = read("rightsets_windows", 60)
        cls.Q = read("beforerate")["questions"]["joint"]["catalogue"]

    def test_duals(self):
        self.assertEqual(len(self.Q), 144)
        self.assertEqual(
            [i for i, (_, a) in enumerate(self.Q) if a.bit_count() == 8], [51, 78, 79]
        )
        for r in self.W["results"]:
            i = r["root"]
            first = self.Q[i][1]
            halves = r["halves"]
            self.assertFalse(set(halves[0]) & set(halves[1]))
            for d, bound, k, cost, cap, weights in r["certificates"]:

                def req(P, first=first, bound=bound, d=d):
                    if len(P) == 1:
                        self.assertIn(P[0], (first, first ^ 65535))
                        return bound
                    self.assertEqual(len({(first >> x) & 1 for x in P}), 1)
                    self.assertEqual(len(set(P)), len(P))
                    if len(P) == 2:
                        return d
                    self.assertEqual((len(P), d), (3, 3))
                    return 5

                self.assertEqual(cost, sum(req(v) * u for v, u in weights))
                self.assertEqual(k, 1 + (cost - 1) // cap)
                for data, q in self.Q:
                    if data[2] == self.Q[i][0][2]:
                        continue
                    paid = 0
                    for P, w in weights:
                        good = (
                            (q & P[0]).bit_count() == 4
                            if len(P) == 1
                            else len({(q >> x) & 1 for x in P}) == 2
                        )
                        paid += w * good
                    self.assertLessEqual(paid, cap)
            self.assertEqual(
                [z[2] for z in r["certificates"]], [7, 6 if i == 78 else 7, 10]
            )
            self.assertEqual(len(r["short"]), {51: 1, 78: 61, 79: 3}[i])

    def test_calls(self):
        for r in self.W["results"]:
            i = r["root"]
            side = self.Q[i][1]
            self.assertEqual(len(r["attained"]), 3 + int(i == 78))
            for d, fixed, S, F, roads in r["attained"]:
                high = 1 + len(S)
                if d == 2:
                    self.assertEqual(
                        high, (7 if i == 78 else 8) if fixed else (10 if i == 79 else 9)
                    )
                else:
                    self.assertEqual(high, 11)
                clean = Counter()
                for x, date, kind, way in roads:
                    self.assertEqual(way[0], i)
                    self.assertTrue(set(way[1:]) <= set(S))
                    self.assertEqual(len({self.Q[u][0][2] for u in way}), len(way))
                    v = F[1 - (side >> x & 1)]
                    for a, t in enumerate(way[1:], 1):
                        self.assertEqual(v[0], t)
                        ans = self.Q[t][1] >> x & 1
                        if a == date:
                            ans = 1 - ans if kind > 0 else -1
                        v = v[2 - ans]
                    self.assertEqual(x, v)
                    if not kind:
                        clean[x] += 1
                self.assertEqual(clean, Counter(range(16)))
                if fixed:
                    self.assertEqual(len({u[3][1] for u in roads}), 1)
                self.assertEqual(
                    max(len(w) for _, _, _, w in roads), 5 + 2 * (d == 3) + fixed
                )
