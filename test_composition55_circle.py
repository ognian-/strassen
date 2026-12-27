"""Independent audit by direct expansion in polar coordinates with all rotations sampled in a finite field."""

import json
import operator
from collections import defaultdict
from fractions import Fraction
from functools import cache, reduce
from math import factorial as fac
from unittest import TestCase

import numpy as np
from sympy import isprime, primitive_root

from composition.campaign55 import ARCHIVE

P = 1000033
assert isprime(P)


def inv(a):
    return pow(int(a), -1, P)


r0 = pow(int(primitive_root(P)), (P - 1) // 16, P)
i = pow(r0, 4, P)
assert i**2 % P == P - 1
root = np.array([pow(r0, j, P) for j in range(16)], dtype=np.int64)


def frac(x):
    v = Fraction(x)
    return (v.numerator * inv(v.denominator)) % P


@cache
def H(m, r, p):
    # [v^p] (1-v)^(-(m+2)/4) log^r(1-v)
    if r:
        return -sum(H(m, r - 1, p - l) * inv(l) for l in range(1, p + 1)) % P
    if not p:
        return 1
    return (H(m, 0, p - 1) * (m + 2 + 4 * (p - 1)) * inv(4 * p)) % P


def index(m, r):
    return 7 * (m // 2 + 3) + r


M = {}
for d in range(7):
    for p in range(d + 1):
        q = d - p
        mat = np.zeros((49, 49), dtype=np.int64)
        for m in range(-6, 7, 2):
            new = m // 2 + p - q
            if new % 2 or abs(new) > 6:
                continue
            for r in range(7):
                for j in range(r + 1):
                    C = sum(
                        fac(r)
                        * inv(fac(j) * fac(k) * fac(r - j - k))
                        * inv(2**j * 4 ** (r - j))
                        * H(m, k, p)
                        * H(-m, r - j - k, q)
                        for k in range(r - j + 1)
                    )
                    for R in range(j, 7):
                        n = index(new, R)
                        k = index(m, r)
                        mat[k, n] = (
                            int(mat[k, n]) + C * (-d) ** (R - j) * inv(fac(R - j))
                        ) % P
        M[d, p] = mat


def wlist(word, close):
    steps = reduce(
        operator.iadd,
        (
            [(1, 0), (0, 2), (2, -2), (1, 0)]
            if c == "A"
            else [(1, 0), (2, 2), (0, -2), (1, 0)]
            for c in word
        ),
        [],
    )
    if close:
        steps.append((-4 * len(word), 0))
    return steps


def compute(words):
    n = len(words[0])
    batch = 16 * len(words)
    coeff = []
    for j in range(n):
        U = np.concatenate([((x[j][0] + i * x[j][1]) % P) * root % P for x in words])
        V = np.concatenate(
            [
                ((x[j][0] - i * x[j][1]) % P) * root[(-np.arange(16)) % 16] % P
                for x in words
            ]
        )
        table = {}
        for d, p in M:
            v = 1
            for k in range(p):
                v = v * U % P
            for k in range(d - p):
                v = v * V % P
            table[d, p] = v
        coeff.append(table)
    F = np.zeros((batch, 7, 49), dtype=np.int64)
    F[:, 0, 21] = 1
    E = np.zeros((batch, 7), dtype=np.int64)
    E[:, 0] = 1
    L = np.zeros((batch, 7), dtype=np.int64)
    for k in range(1, 7):
        X = F[:, : k + 1].copy()
        for table in coeff:
            Y = np.zeros_like(X)
            for (d, p), mat in M.items():
                if d > k:
                    continue
                if d:
                    Y[:, d:] += ((X[:, : k + 1 - d] @ mat) % P) * table[d, p][
                        :, None, None
                    ]
                else:
                    Y += X @ mat
            X = Y % P
        W = X[:, k]
        for j in range(1, k):
            W[:] = (W - E[:, j, None] * F[:, k - j]) % P
        E[:, k] = W[:, 21]
        W[:, 21] = 0
        for r in range(1, 7):
            W[:, 21 + r] = W[:, 21 + r] * inv(1 - pow(2, -n * r, P)) % P
        F[:, k] = W
        for r in range(7 - k + 1, 7):
            F[:, k, r::7] = 0
        L[:, k] = E[:, k]
        for j in range(1, k):
            L[:, k] = (L[:, k] - ((j * inv(k)) % P) * L[:, j] * E[:, k - j]) % P
    return L.reshape((-1, 16, 7))


class Circle(TestCase):
    def test_recompute(self):
        data = json.loads((ARCHIVE / "pressure.json").read_bytes())
        groups = defaultdict(list)
        for row in data["controls"] + data["holonomy"]:
            n = 4 * len(row["words"][0]) + int(row["close"])
            groups[n].append(row)
        self.assertEqual(sum(map(len, groups.values())), 14)
        for rows in groups.values():
            words = [wlist(w, row["close"]) for row in rows for w in row["words"]]
            R = compute(words)
            for irow, row in enumerate(rows):
                D = (R[2 * irow] - R[2 * irow + 1]) % P
                assert np.all(D[:, :4] == 0)
                a = D[0, 4:]
                b = D[:, 4:].sum(axis=0) * inv(16) % P
                for key, found in zip(
                    ["log_difference_fixed", "log_difference_angular_mean"], [a, b]
                ):
                    expected = [frac(x) for x in row[key]]
                    self.assertEqual(list(found), expected, row["words"])
