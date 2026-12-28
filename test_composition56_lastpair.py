"""Independent determinants, support coverage and fourth-to-fifth reading tests."""

import itertools
import json
from fractions import Fraction
from functools import cache
from math import comb, perm
from pathlib import Path
from unittest import TestCase

import numpy as np
import sympy as sp

ARCHIVE = Path(__file__).parent / "artifacts/campaign56/lastpair.json"


def sign(i, j):
    return (-1) ** ((i & j).bit_count())


@cache
def minors(p):
    C = np.asarray(list(itertools.combinations(range(15), p)))
    P = np.asarray(list(itertools.permutations(range(p))))
    sg = np.array(
        [(-1) ** sum(x > y for x, y in itertools.combinations(q, 2)) for q in P]
    )
    return C, P, sg


@cache
def candidates(coeff):
    if not any(coeff):
        return set()
    a = abs(next(i for i in coeff if i))
    b = abs(next(i for i in reversed(coeff) if i))
    return {
        t
        for d in range(1, b + 1)
        if b % d == 0
        for n in range(d + 1, a + 1)
        if a % n == 0
        and sum(x * (t := Fraction(n, d)) ** i for i, x in enumerate(coeff)) == 0
    }


def check(A):
    V = np.array([[sign(x, y) for y in range(1, 16) if y != 8] + [1] for x, _ in A])
    W = np.array([[sign(z | 8, y) for y in range(1, 16) if y != 8] + [1] for _, z in A])
    p = len(A)
    C, P, S = minors(p)
    coeff = np.zeros((len(C), p + 1), dtype=np.int64)
    for row in range(p):
        a, b = P[:, row], C[:, row, None]
        X = V[a, b]
        Y = W[a, b]
        if not row:
            s = X * S
            e = (X != Y).astype(np.int32)
        else:
            s *= X
            e += X != Y
    for i in range(p + 1):
        coeff[:, i] = (s * (e == i)).sum(axis=1)
    values = {Fraction(121)}
    for poly in set(map(tuple, coeff.tolist())):
        values.update(candidates(poly))
    if p == 3:
        for poly in set(map(tuple, coeff[C[:, -1] < 14].tolist())):
            values.update(
                candidates(tuple((-1) ** i * k for i, k in enumerate(reversed(poly))))
            )
    return {
        str(t): int(
            np.count_nonzero(
                coeff
                @ np.array(
                    [t.numerator**i * t.denominator ** (p - i) for i in range(p + 1)]
                )
            )
        )
        for t in values
    }


class UnequalMarks(TestCase):
    def test_leibniz(self):
        for row in json.loads(ARCHIVE.read_text())["panels"]:
            self.assertEqual(check(row["pairs"]), {r[0]: r[1] for r in row["tests"]})

    def test_coverage(self):
        # Use the action of elementary row operations to count every orbit.
        actions = []
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            actions.append([x ^ (((x >> i) & 1) << j) for x in range(8)])
        for p in (3, 4, 5):
            seen = set()
            for row in json.loads(ARCHIVE.read_text())["panels"]:
                A = tuple(map(tuple, row["pairs"]))
                if len(A) != p:
                    continue
                q = [A]
                while q:
                    g = q.pop()
                    if g in seen:
                        continue
                    seen.add(g)
                    for v in actions:
                        q.append(tuple(sorted((v[x], v[y]) for x, y in g)))
                    q.append(tuple(sorted((x ^ 1, y) for x, y in g)))
                    q.append(tuple((x, y ^ 1) for x, y in g))
            self.assertEqual(len(seen), comb(8, p) * perm(8, p))

    def test_forced_triple(self):
        total = 0
        for row in json.loads(ARCHIVE.read_text())["panels"]:
            A = row["pairs"]
            for text, _, _, cases, _ in row["tests"]:
                t = Fraction(text)
                a, b = (1 + t) / 2, (1 - t) / 2
                for masks, _ in cases:
                    responses = []
                    for m in masks:
                        D = [
                            j
                            for j in range(1, 16)
                            if j != 8 and (m >> (j - 1 - (j > 8))) & 1
                        ]
                        M = sp.Matrix(
                            [
                                [a * sign(x, y) + b * sign(z + 8, y) for y in D]
                                for x, z in A
                            ]
                        )
                        v = M.solve_least_squares(sp.ones(4, 1))
                        self.assertEqual(M * v, sp.ones(4, 1))
                        self.assertTrue(all(v))
                        responses.append(
                            [
                                sum(k * sign(x, y) for k, y in zip(v, D, strict=True))
                                for x in range(16)
                            ]
                        )
                    free = set(range(16)) - {x for x, z in A} - {8 + z for x, z in A}
                    for X in itertools.combinations(sorted(free), 3):
                        U = [x for x in X if x < 8]
                        V = [x for x in X if x >= 8]
                        if not U or not V:
                            continue
                        if len(U) == 2:
                            (x, y), (z,), c, d = U, V, a, b
                        else:
                            (x, y), (z,), c, d = V, U, b, a
                        rhs = [1 - d * R[z] for R in responses] + [c]
                        L = [R[x] for R in responses] + [1]
                        J = [R[y] for R in responses] + [1]
                        # Eliminate a coefficient using the fixed sum.
                        tvals = set()
                        for l, j, r in zip(L, J, rhs, strict=True):
                            if l == j:
                                if r != c * l:
                                    break
                            else:
                                tvals.add((r - j * c) / (l - j))
                        else:
                            self.assertFalse(
                                len(tvals) < 2 and not tvals.intersection({0, c})
                            )
                        total += 1
        self.assertEqual(total, 7152)

    def test_three_pairs(self):
        def det(x, y, z):
            a, b, c = x
            d, e, f = y
            g, h, i = z
            return a * (e * i - f * h) + b * (f * g - d * i) + c * (d * h - e * g)

        def rk(B):
            if any(det(*p) for p in itertools.combinations(B, 3)):
                return 3
            if any(
                a * z != c * x or a * y != b * x
                for (a, b, c), (x, y, z) in itertools.combinations(B, 2)
            ):
                return 2
            return int(bool(B))

        for row in json.loads(ARCHIVE.read_text())["panels"]:
            A = row["pairs"]
            if len(A) != 3:
                continue
            for t, *_ in row["tests"]:
                a, b = 1 + int(t), 1 - int(t)
                G = [
                    tuple(a * sign(x, y) + b * sign(z + 8, y) for x, z in A)
                    for y in range(1, 16)
                    if y != 8
                ]
                F = [
                    tuple(b * sign(x, y) - a * sign(z + 8, y) for x, z in A)
                    for y in range(1, 16)
                    if y != 8
                ]
                T = (1, 1, 1)
                pack = {0: 0}
                for n in range(2, 7):
                    for D in itertools.combinations(range(14), n):
                        if rk([F[i] for i in D]) == 3:
                            continue
                        k = rk([G[i] for i in D])
                        if rk([G[i] for i in D] + [T]) != k or any(
                            rk([G[i] for i in D if i != j] + [T]) != k for j in D
                        ):
                            continue
                        m = sum(1 << j for j in D)
                        for u, h in list(pack.items()):
                            if not m & u:
                                pack[u | m] = max(pack.get(u | m, 0), h + 1)
                self.assertLess(max(pack.values()), 5)
