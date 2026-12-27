"""Enumerate labelled trees and sets of exactly one regional replacement."""

from functools import cache
from unittest import TestCase

from composition.fiftyfour._boxes import ALL, OBS, arrays, physical, single
from composition.fiftyfour.common import past


@cache
def trees(s):
    if s.bit_count() == 1:
        return [(s,)]
    return [
        l + r + (s,)
        for p in range(1, s)
        if p & s == p and p & (s & -s)
        for l in trees(p)
        for r in trees(s ^ p)
    ]


class Reeval(TestCase):
    def test_witness(self):
        env = arrays()
        for row in past(55, "reeval")["programs"].values():
            for (_, key), (_, _, a, b, word) in row["examples"]:
                self.assertIn(key, OBS)
                self.assertLessEqual(len(word), 3)
                self.assertNotEqual(
                    physical(single(env, a), word, key),
                    physical(single(env, b), word, key),
                )

    def test_frontier(self):
        tree = trees(ALL)
        self.assertEqual(len(tree), 10395)
        for t in (0, 1, 2, 3):
            for name in ["D2", "quadratic"]:
                row = past(55, "reeval")["programs"][name]
                F = []
                for l in row["regions"]:
                    self.assertTrue(all(flags in (1, 15) for i, width, n, flags in l))
                    F.append(
                        tuple(
                            min(
                                (
                                    width
                                    for i, width, n, flags in l
                                    if bool(i >= 0) == k and flags >> t & 1
                                ),
                                default=100000,
                            )
                            for k in (0, 1)
                        )
                    )
                H = [0, 0]
                m, n = [p[0] for p in row["plans"][t]]
                for y in tree:
                    z = [F[i - 1] for i in y[:-1]]
                    nom = max(p for p, q in z)
                    self.assertGreaterEqual(nom, m)
                    H[0] += nom == m
                    bad = [j for j, (p, q) in enumerate(z) if p > n]
                    if len(bad) == 1:
                        v = z[bad[0]][1]
                        self.assertGreaterEqual(
                            max(v, max(p for p, q in z if p <= n)), n
                        )
                        H[1] += v <= n
                self.assertEqual(H, [p[1] for p in row["plans"][t]])
