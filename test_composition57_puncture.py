"""Direct determinant and reconstruction controls for punctured receivers."""

import unittest
from itertools import combinations
from math import gcd
from tempfile import TemporaryDirectory

import numpy as np
from sympy import Matrix

from composition.fiftyseven._puncture import native, normalized, screening
from composition.fiftyseven._rebuilt import Revised
from composition.fiftyseven.binthree import check
from composition.fiftyseven.closing import compile_solver


def D(m):
    return int(Matrix(m).det())


class Puncture(unittest.TestCase):
    def test_pins(self):
        # A diagonal with nonunit determinant. Each Y minor divided
        # by 25 is a genuine simultaneous replacement determinant.
        d = 5
        W = np.random.default_rng(746).integers(-8000, 8001, (5, 67))
        W[:3, :3] = np.array([[1, 0, 0], [0, 1, 0], [0, 0, -1]])
        Y = W.copy()
        Y[:, 1:] *= d
        with TemporaryDirectory() as loc:
            exe = compile_solver(loc, "_threeexchange")
            for m, rows, cols in [
                (67, 0, 0),
                (67, 2, 1),
                (67, 1, 2),
                (4, 3, 3),
                (4, 3, 0),
            ]:
                result = check(exe, Y[:, :m], 5, rows, cols)
                idx = np.array(
                    [
                        v
                        for v in combinations(range(m), 3)
                        if all(i in v for i in range(m - cols, m))
                    ]
                )
                small = 0
                expected = []
                for T in combinations(range(len(W)), 3):
                    if any(i not in T for i in range(rows)):
                        continue
                    a, b, c = Y[list(T)][:, idx]
                    values = np.sum(np.cross(a, b) * c, axis=1) // (d * d)
                    small += int(
                        np.sum((values % 65536 == 1) | (values % 65536 == 65535))
                    )
                    expected.extend([*T, *v] for v in idx[abs(values) == 1].tolist())
                self.assertEqual(result["pass16"], small)
                self.assertEqual(sorted(result["pass60"]), sorted(expected))

    def test_quotient(self):
        A = np.diag([15, 1, 1, 1])
        W = np.array(
            [
                [3, 1, -1, 0],
                [5, 1, 0, 1],
                [9, 0, 2, 1],
                [1, -1, 3, 0],
                [3, 1, 0, -2],
                [0, 0, 1, 0],
            ]
        )
        n = len(A)
        V = np.vstack([np.eye(n, dtype=int), W])
        Q = (V @ np.diag([1, 15, 15, 15])).tolist()
        t = V[:, 0].tolist()
        with TemporaryDirectory() as root:
            a = screening(native(root), n, Q, t, 15)
        valid = neither = singular = 0
        for j in range(n):
            for i, h in combinations(range(len(W)), 2):
                w, u = sorted((i, h), key=lambda q: -abs(Q[q + n][j]))
                R = A.copy()
                R[j] = W[w]
                F = np.vstack([R, W[u]])
                if D(R) == 0:
                    singular += 1
                if gcd(*(D(np.delete(F, k, axis=0)) for k in range(n + 1))) != 1:
                    continue
                valid += 1
                neither += all(gcd(int(W[q, 0]), 15) > 1 for q in (i, h))
                data = list(normalized(Q, t, 15, [j, w, u]))
                d, g = data.pop()
                self.assertEqual(d, abs(D(R)))
                self.assertEqual((np.array(g) @ R).tolist(), (d * W[u]).tolist())
                for v, (z, b) in zip([*V, A[j]], data, strict=True):
                    self.assertTrue(
                        all((x - z * y) % d == 0 for x, y in zip(b, g, strict=True))
                    )
                    self.assertEqual((np.array(b) @ R).tolist(), (d * v).tolist())
        self.assertGreater(neither, 0)
        self.assertEqual(
            (a["singular"], a["admissible"], a["neither_alone"]),
            (singular, valid, neither),
        )

    def test_exact_prices(self):
        A = np.diag([13, 1, 1])
        w = np.array([571, 2, -1])
        R = np.vstack([A, w, [211, 9, 83], [71, 51, 2]])
        model = Revised(A, 13, w, 0, R)
        self.assertEqual(model.D, 571)
        # Compare projections and the true inverse before the sign test.
        F = Matrix(model.R)
        C = np.array([[1, 0, 0], [0, -1, 1], [1, 1, -1]])
        for v, r in zip(C, model.project(C), strict=True):
            self.assertEqual(list(model.D * F.inv() * Matrix(v)), r)
        for word, z in zip(list(R), model.Z, strict=True):
            q = Matrix(word).T * F.inv()
            self.assertEqual(z, int(571 * q[0]) * pow(13, -1, 571) % 571)

    def test_four(self):
        from composition.fiftyseven.binfour import chart, reduced
        from composition.fiftysix._twominor import MASK

        A = np.random.default_rng(42).integers(-7, 8, (7, 8))
        A[0, -1] = 2
        A[1, -1] = 1
        Y = A.copy()
        Y[:, 1:] *= 7
        Y = Y.astype(np.uint64) & np.uint64(MASK)
        p, q, keep = chart(Y, 3)
        J = [i for i in range(Y.shape[1]) if i not in keep] + keep
        cols = [i for i in J if i != q]
        rows = [i for i in range(len(Y)) if i != p]
        M = reduced(Y[:, J], 7, p, J.index(q))
        for R in combinations(range(len(M)), 3):
            for i in range(M.shape[1] - 2):
                C = (i, M.shape[1] - 2, M.shape[1] - 1)
                I = [p, *[rows[i] for i in R]]
                K = [q, *[cols[c] for c in C]]
                x = D(Y[np.ix_(I, K)].astype(object)) * pow(7**3, -1, 1 << 60)
                self.assertEqual(D(M[np.ix_(R, C)].astype(object)) & MASK, x & MASK)
