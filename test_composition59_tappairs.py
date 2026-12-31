"""Repeat tie, scale and cost checks independently on the marked populations."""

import json
from itertools import combinations, product
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine._units import U, population, units
from composition.fiftynine.blind import verify
from composition.fiftynine.diagnosis import HOLES, variants
from composition.fiftynine.retune import set_up
from composition.fiftynine.tappairs import PAIRS
from composition.fiftynine.together import masks


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


class TestTapPairs(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tab = data("tappairs")
        names = units()
        cls.X = np.array([[names[x] for x in r] for r in population()], dtype=np.int64)

    def test_tied(self):
        def join(y, w):
            k, f = w
            v = self.X[k].copy()
            if f >= 0:
                v[f] = 0
            for i, j in y:
                v[i] += v[j]
                v[j] = 0
            return v

        clean = []
        for t in ("single", "double"):
            for p, r in self.tab[t]:
                if r is None:
                    self.assertEqual(t, "single")
                    clean.append(tuple(p))
                    continue
                q = [p] if t == "single" else p
                a, b = r
                self.assertNotEqual(a[0], b[0])
                self.assertTrue(np.array_equal(join(q, a), join(q, b)))
        self.assertEqual(tuple(clean), PAIRS)

    def test_splits(self):
        X = self.X[self.tab["axis"]]
        self.assertTrue((X[:, :, [0, 1, 3, 4]] == 0).all())
        self.assertEqual(X.shape, (25, 8, 5))
        for i, j in PAIRS:
            self.assertTrue(np.array_equal(X[:, i], X[:, j]))
        levels = self.tab["counts"]
        self.assertEqual([r[0] for r in levels], list(range(8, 149)))
        self.assertEqual(sum(r[1] for r in levels), 4476816)
        self.assertEqual(sum(r[-1] for r in levels), 132420)
        self.assertEqual(next(r[0] for r in levels if r[4]), 64)
        self.assertEqual(sum(m for i, j, m in self.tab["local"]), 105181)
        for t, *w in self.tab["first"]:
            seen = {}
            for i, r in enumerate(X[:, :, 2]):
                for k in range(-1, 8):
                    z = sum(w[j] * r[j] for j in range(8) if k != j)
                    self.assertEqual(seen.setdefault(z, i), i)
            self.assertEqual(t, sum(w[i] == w[j] for i, j in PAIRS))

    def test_confirm(self):
        all_weights = set()
        for w, m, n in self.tab["winners"]:
            self.assertEqual(m, 8)
            self.assertEqual(sum(w), 148)
            self.assertEqual(verify(w), n)
            for a in U:
                y = tuple(w[U.index(a * j % 30)] for j in U)
                self.assertNotIn(y, all_weights)
                all_weights.add(y)
        self.assertEqual(len(all_weights), 24)
        for r in data("tapread"):
            self.assertEqual(sum(f * n for f, n in r["messages"]), 3339)
            w = r["weight"]
            self.assertEqual(
                [tuple(q[:2]) for q in r["all"]], list(combinations(range(8), 2))
            )
            for i, j, n, k, bad in r["all"]:
                a = np.array(w)
                a[[i, j]] = 0
                T = np.einsum("nik,i->nk", self.X, a)
                self.assertEqual(len(np.unique(T, axis=0)), n)
                self.assertEqual(bad is None, k == 7200)
                if (i, j) in PAIRS:
                    self.assertLess(n, 371)

    def test_control_bit(self):
        D = data("diagnosis")
        self.assertEqual([r[:3] for r in D["prices"]], [[1, 24, 0], [2, 300, 240]])
        self.assertEqual(list(map(tuple, D["laws"])), HOLES)
        W = [r[0] for r in self.tab["winners"]]
        A = list(variants(W, D["conflicts"]))
        I, B = D["prices"][1][-1][0][1]
        self.assertEqual(sorted(x for G in B for x in G), list(range(37)))
        self.assertEqual(I, [0, 1])
        self.assertEqual(B[1], [12, 23, 29, 32])
        # Every incompatible pair of date types is a potential
        # counterexample. Verify actual histories on the selected laws.
        _, L, R = set_up()
        X = self.X @ (1025 ** np.arange(5, dtype=np.int64))
        for idx, G in zip(I, B, strict=True):
            Y = []
            for a in G:
                w = np.array(A[idx][0])
                for i in HOLES[a]:
                    w[i] = 0
                Y.append(X @ w)
            for x, y in product(Y, repeat=2):
                U1 = x[L] - y[R]
                # Date protocol includes arbitrary subsets. Pick the
                # observed distinguishing dates against each minimal one.
                h = (U1 != 0) @ (1 << np.arange(30))
                self.assertTrue(
                    np.logical_or.reduce([h & m == m for m in masks()]).all()
                )
