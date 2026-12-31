"""Independent distance checks on the six-word reduction and physical calendar."""

import json
from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine._units import population, units
from composition.fiftynine.diagnosis import HOLES, variants
from composition.fiftynine.holelaw import members
from composition.fiftynine.shortmark import histories


def receipt(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


def radius(S):
    x = [sum((m >> j & 1) << i for i, m in enumerate(S)) for j in range(6)]
    return min(max((a ^ b).bit_count() for a in x) for b in range(1 << len(S)))


class TestNames(TestCase):
    def test_graphs(self):
        D = receipt("sixmessages")
        P = receipt("diagnosis")
        W = [v for v, *_ in receipt("tappairs")["winners"]]
        A = list(variants(W, P["conflicts"]))
        for (_, g), (i, j) in zip(A, D["witnesses"], strict=True):
            self.assertTrue(g[i] >> j & 1)
            self.assertTrue({i, j}.issubset(D["forbidden"]))
        used = set()
        for k, X in D["independent_complements"]:
            self.assertFalse(used.intersection(X))
            used.update(X)
            mask = sum(1 << j for j in X)
            for i, neighbors in enumerate(A[k][1]):
                if i not in X:
                    self.assertFalse(neighbors & ~mask)
        self.assertEqual(len(used), 24)

    def test_radius(self):
        D = receipt("sixmessages")
        self.assertEqual(len(D["six"]), 15)
        for X in D["six"]:
            self.assertEqual(radius(X), 3)
            self.assertTrue(all(radius(Y) > 2 for Y in combinations(X, 4)))
        for f, X in [
            (1, D["columns"]),
            (2, D["four_survivors"]),
            (3, D["basis"] + [7] * 4),
        ]:
            self.assertTrue(all(radius(Y) > f for Y in combinations(X, 2 * f)))

    def test_physical(self):
        D = receipt("twogaps")
        idx = [members(i) for i in range(1, 31)]
        dates = [(a, b) for a, b in combinations(range(30), 2) if not idx[a] & idx[b]]
        self.assertEqual(len({tuple(sorted((idx[a], idx[b]))) for a, b in dates}), 17)
        names = units()
        P = population()
        T = np.array([[names[x] for x in row] for row in P], dtype=np.int64)
        masks = np.array([[int(k not in H) for k in range(8)] for H in HOLES])
        A, B = histories(P)
        L, R = A[::240], B[:240]
        for tab, charge in zip(D["runs"], [37, 57], strict=True):
            (w,) = tab["success"]
            self.assertEqual(sum(w), charge)
            self.assertEqual(tab["bill"][-1][0], charge)
            # Assign names globally to exact vectors, then test all pairs.
            X = np.einsum("nik,hi->nhk", T, masks * w)
            _, ids = np.unique(X.reshape(-1, 5), axis=0, return_inverse=True)
            codes = ids.reshape(X.shape[:2])
            n = codes.max() + 1
            for i, j in dates:
                left = n * codes[L[:, i]] + codes[L[:, j]]
                right = n * codes[R[:, i]] + codes[R[:, j]]
                self.assertFalse(np.intersect1d(left, right).size)
            for i, j, l, a, r, b in tab["cut"]:
                self.assertIn((i, j), dates)
                self.assertTrue(
                    any(
                        not np.array_equal(X[L[l, k], a], X[R[r, k], b]) for k in (i, j)
                    )
                )
