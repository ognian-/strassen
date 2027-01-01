"""Independent contact and parity replays for the anonymous and integral models."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product

from composition.fortyseven.common import past
from composition.sixty.bridgewalk import sign_tables


def get(k):
    return past(64, "pivot" + k)


def pair(X, Y):
    return sum(a * b * (-1) ** ((i & j).bit_count()) for i, a in X for j, b in Y)


def norm(X):
    return sum(a * a for a in X)


def unpack(X):
    return [[(i, Q(x)) for i, x in row] for row in X]


class TestPivots(unittest.TestCase):
    def test_triangles(self):
        reserves = get("funds")
        boards = []
        for n, E, *r in get("triangles"):
            P = {i for e in E for i in e}
            for t in combinations(sorted(P), 3):
                self.assertFalse(all(list(e) in E for e in combinations(t, 2)))
            if not r:
                continue
            _k, V = r
            _, F, G = reserves[n][1]
            self.assertEqual(len({i for w in V for i, x in w}), 7)
            self.assertEqual(len({pair(f, g) for f, g in product(F, V + G)}), 1)
            boards.append(n)
        self.assertEqual(boards, [12, 13, 14, 15, 16, 20, 22, 24, 27])

    def test_blind(self):
        D = get("blind")
        self.assertEqual(len(D["laws"]), 5)
        self.assertEqual(len(D["planes"]), 47)
        for h, (a, b), i in D["planes"]:
            self.assertEqual(norm([complex(*z) for z in h]), 0)
            self.assertEqual(a % 2, 0)
            self.assertEqual(b % 2, 1)
            self.assertEqual(i is None, a == 4)
        for T, d, n, w in D["lost"]:
            self.assertEqual(
                bool(w),
                any(
                    len(set(T) & {t + a - b for t in T}) >= len(T) - d
                    for a, b in product(T, repeat=2)
                    if a != b
                ),
            )
        self.assertIn([False, True, True, True, True], get("ports"))

    def test_saturated(self):
        closed = []
        for n, (m, d, b, T), costs in get("odd"):
            self.assertEqual(m, len(set(T)))
            p = {0}
            for _ in range(2):
                p |= {x ^ y for x in p for y in T}
            if d is None:
                closed.append(n)
                basis = {}
                for x in T:
                    while x and x.bit_length() in basis:
                        x ^= basis[x.bit_length()]
                    if x:
                        basis[x.bit_length()] = x
                while b and b.bit_length() in basis:
                    b ^= basis[b.bit_length()]
                self.assertTrue(b)
            else:
                self.assertTrue(b in p or any((b ^ x) in p for x in T))
                self.assertEqual(
                    d,
                    0
                    if not b
                    else 1
                    if b in T
                    else 2
                    if any((v ^ b) in T for v in T)
                    else 3,
                )
        self.assertEqual(closed, [19, 23])

    def test_three_answers(self):
        A = past(61, "pivotmixed")["masks"]
        T = sign_tables()
        for n, (s, F, G) in get("funds"):
            old = []
            for side, q in enumerate(A[n]["groups"]):
                M = {}
                for i, j, z in q:
                    M[i, j] = [
                        (16 * a + b, Q(v, 4))
                        for (a, b), v in zip(product(T[side][i], T[side][j]), z)
                    ]
                old.append(M)
            active = [old[k][tuple(v[1])] for k, v in enumerate(A[n]["tests"])]
            for side, cols in enumerate((F, G)):
                self.assertEqual(len(cols), 3)
                reserved = {i for row in old[side].values() for i, x in row}
                allowed = {i for i, x in active[side]}
                self.assertFalse((reserved - allowed) & {i for r in cols for i, x in r})
                self.assertEqual(
                    sum(map(len, cols)), len({i for r in cols for i, x in r})
                )
                for r, c in product(cols, old[1 - side].values()):
                    self.assertEqual(
                        pair(r, c), (s if side else 1) * pair(active[side], c)
                    )
            for u, v in product(F, G):
                self.assertEqual(pair(u, v), s * pair(*active))

    def test_rectangles(self):
        boards = past(60, "batchdistance")["partial"]
        A = get("loss")["rectangles"]
        self.assertEqual(A[0][3][0][:2], [10, 12])
        self.assertFalse(A[1][3])
        for p, q in zip(boards, [A[0][3][0][2], get("extend")[2]]):
            R, S = [[[(i, Q(x)), (j, Q(y))] for i, j, x, y in p[z]] for z in ("P", "Q")]
            F, G = unpack(q[:2]), unpack(q[2:])
            for r, c in product(R + F, S + G):
                self.assertEqual(pair(r, c), 1)
            for D in (R + F, S + G):
                self.assertEqual(
                    sum(map(len, D)), len({i for row in D for i, x in row})
                )

    def test_short(self):
        T = sign_tables()
        A = past(61, "pivotmixed")["masks"]
        D = past(63, "pivotpaired")["mixed"]
        for n, K in get("cuts"):
            if n == 26:
                i, d, W = 0, 4, get("26")["cuts"][0]
            else:
                i, d, _count, _num, W = K[-1]
            self.assertTrue(W)
            I, a, b = D[n][1][i]
            F = [[(k, int(x)) for k, x in zip(I, w) if int(x)] for w in (a, b)]
            I = set(D[n][2][0][0][:4])
            Z = {k for w in W for k, x in w}
            self.assertEqual(len(Z), sum(map(len, W)))
            self.assertEqual(len(Z - I), 2 * d)
            ref = []
            for g, h, w in A[n]["groups"][1]:
                J = [16 * x + y for x, y in product(T[1][g], T[1][h])]
                if set(J) == I:
                    ref = list(zip(J, [Q(x, 4) for x in w]))
            self.assertTrue(ref)
            for g, h, w in A[n]["groups"][0]:
                X = [
                    (16 * x + y, Q(v, 4))
                    for (x, y), v in zip(product(T[0][g], T[0][h]), w)
                ]
                self.assertEqual([pair(X, v) for v in W], [pair(X, ref)] * 2)
            self.assertEqual(len({pair(u, z) for u, z in product(F, W + [ref])}), 1)

    def test_saturated_dyads(self):
        B = get("26")["ranks"]
        self.assertEqual(Counter(k for _s, k, *_ in B), {7: 68})
        U = get("class")
        self.assertEqual(sum(m for t, m, q in U), 2666)
        self.assertEqual(sum(len(q) for t, m, q in U), 2042)
        counts, R = get("lift")
        self.assertEqual(counts, [14902, 0, 0])
        self.assertEqual(len(R), 60)
        for S, H in R:
            self.assertTrue(
                any((7 & ~k) == (h & g) for k, h, g in product(H, repeat=3))
            )
        self.assertEqual(
            Counter((r, m) for t, r, m in get("whole")), {(8, 2): 24, (8, 4): 36}
        )
        self.assertEqual([S for S, H in R], [t for t, r, m in get("whole")])

    def test_binary_projections(self):
        U = list(product(range(2), repeat=2))[1:]

        def dot(a, b):
            return sum(x * y for x, y in zip(a, b)) % 2

        P = [(a, b) for a, b in product(U, repeat=2) if dot(a, b)]
        self.assertEqual(len(P), 6)
        self.assertEqual(
            max(
                sum(dot(a, u) * dot(b, v) for a, b in P)
                for u, v in product(U, repeat=2)
            ),
            3,
        )
