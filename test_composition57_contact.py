"""Independent finite checks on annuli, erasures and shared-start contacts."""

from itertools import combinations, product
from math import gcd
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyseven._annular import loss, project
from composition.fiftyseven._records import certify, search
from composition.fiftyseven.closing import compile_solver
from composition.fiftyseven.contact import basic
from composition.fiftyseven.slopebasis import changes, determinant, receipt
from composition.fiftyseven.startlabels import marking
from composition.fiftyseven.supplyloss import robust
from composition.fiftysix.lagjoint import readings


class Reading(TestCase):
    def test_lifts(self):
        A = np.array([[1, 0], [2, 1], [-1, 0], [0, 2], [0, 1], [3, -2], [2, 2], [1, 1]])
        for k, r in ((3, 2), (4, 1), (5, 2)):
            v = np.array([r, 1])
            for n in (6, 34):
                t = np.array([n] * 8)
                t[2] = 2
                found, c = search(A, v, k, n, t)
                actual, q = certify(A, v, k, n, c, t)
                brute = []
                for x, y in product(range(-n, n + 1), repeat=2):
                    if (x - r) % k or (y - 1) % k:
                        continue
                    z = abs(A @ [x, y])
                    if np.all(z <= t) and sum(z) <= n:
                        brute.append([x, y])
                self.assertEqual(sorted(found), brute)
                self.assertEqual(sorted(actual), brute)
                self.assertEqual(q[0] + 1, q[1] + q[2] + len(found))

    def test_reserve(self):
        X = np.array([[1, 0, 3], [2, 0, 2]])
        fixed = np.array([0, 2, 1])
        m = robust(X, fixed)
        self.assertEqual(m.tolist(), [2, 3, 3])

        def valid(t):
            for i, a in enumerate(t):
                if not a:
                    continue
                q = t.copy()
                q[i] -= 1
                if not np.all(fixed <= q) or not any(np.all(x <= q) for x in X):
                    return False
            return np.all(fixed <= t) and np.all(X <= t)

        for t in product(range(5), repeat=3):
            self.assertEqual(valid(np.array(t)), np.all(m <= t))

    def test_starts(self):
        for k in (1, 2):
            trials = [0b00011, 0b00111, 0b01110, 0b10101, 0b11100]
            feasible = [
                a for a in range(32) if all((a & b).bit_count() >= k for b in trials)
            ]
            price = min(x.bit_count() for x in feasible)
            got = marking(5, trials, k)
            self.assertEqual(
                got[:2], [price, sum(x.bit_count() == price for x in feasible)]
            )
            self.assertIn(got[2], feasible)
        self.assertIsNone(marking(5, [1], 2))
        self.assertEqual(marking(5, [], 2)[:3], [0, 1, 0])

    def test_prior(self):
        for m in (5, 6):
            w, A, L, *_ = basic(m)
            for x, y in zip((w, A, L), readings(m), strict=True):
                self.assertTrue(np.array_equal(x, y))


class Annular(TestCase):
    def test_replacements(self):
        rng = np.random.default_rng(116)
        with TemporaryDirectory() as loc:
            exe = compile_solver(loc, "_slopes")
            for n in (4, 6):
                B = rng.integers(-4, 5, (n + 6, n)).tolist()
                A = dict(enumerate(B))
                D, Y = project(A, list(range(n)))
                self.assertEqual(D, abs(Matrix(B[:n]).det()))
                for k in (3, 4):
                    stats = changes(exe, D, [Y[i] for i in range(n, n + 6)], k, 10**9)
                    trials = []
                    for aa in combinations(range(6), k):
                        for bb in combinations(range(n), k):
                            U = [B[i] for i in range(n) if i not in bb] + [
                                B[n + j] for j in aa
                            ]
                            p = abs(int(Matrix(U).det(method="domain-ge")))
                            if p:
                                trials.append((p, list(aa), list(bb)))
                    self.assertEqual(stats["actual"], len(trials))
                    self.assertEqual(stats["best"], min(trials))

    def test_protection(self):
        A = {1: [2, 0], 2: [0, 3], 3: [1, 1], 4: [1, 2]}
        D, Y = project(A, [1, 2])
        self.assertEqual(D, 6)
        for h in range(1, 5):
            H = [k for k in A if h != k]
            minors = [determinant([A[i], A[j]]) for i, j in combinations(H, 2)]
            self.assertEqual(gcd(*minors), 1)
            t = receipt(A, H)
            j, y = t["response"]
            self.assertEqual(t["price"], max(map(abs, y)))
            self.assertEqual(
                (
                    Matrix([y]) * Matrix([A[k] for k in t["basis"] + [t["extra"]]])
                ).tolist(),
                [[int(i == j) for i in range(2)]],
            )
        self.assertEqual(loss(D, Y[3], Y[4]), 0)
