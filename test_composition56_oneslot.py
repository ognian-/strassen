"""Reidentify ordered labels and the mutable destination by direct enumeration."""

import unittest

from composition.fiftyfour.common import past


class Slot(unittest.TestCase):
    def test_program(self):
        for b, pairs, edges, example in past(56, "oneslot")["banks"]:
            self.assertEqual(len(edges), 91)
            self.assertEqual(len(pairs), 14)
            (U, L), (V, R) = example
            self.assertEqual(U[:-1], V[:-1])
            self.assertEqual(
                [
                    (i, 1 << j)
                    for i, (l, r) in enumerate(zip(L, R, strict=True))
                    for j, (x, y) in enumerate(zip(l, r, strict=True))
                    if x != y
                ],
                [(247, b ^ 258)],
            )
            for G, T in example:
                cells = past(24, "dispatch")["cells"]
                for i, g in enumerate(G):
                    for x in g:
                        self.assertTrue(all(c[x] for c in cells))
                        for a, d in [(1, 8), (8, 1)]:
                            after = T[T[i][a]][d]
                            self.assertIn(x | 258, G[after])

    def test_attacks(self):
        obs = past(56, "oneslot")["obstructions"]
        self.assertEqual(len(obs), 241)
        cells = past(24, "dispatch")["cells"]
        for (x, y), rows in obs:
            for j, (m, k) in zip([2, 256], rows, strict=True):
                C = cells[k]
                self.assertFalse(C[x | j | m] & C[y | j | m])

    def test_profiles(self):
        u = past(56, "oneslot")
        self.assertEqual(len({tuple(z) for z, v in u["pairs"]}), 269)
        self.assertEqual(sum(m for (p, n), m in u["repeat"] if p), 28)
