"""Independent finite checks of the LXVI lift comparisons."""

import json
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations as choose
from itertools import pairwise, product
from math import comb, prod
from pathlib import Path
from unittest import TestCase


@cache
def data(name, k=66):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign{k}/{name}.json").read_text()
    )


def det2(A):
    return A[0] * A[3] - A[1] * A[2]


def rank(L):
    # Independent modular minors. Rational spanning equalities are
    # checked by the producer and proved in the chapter.
    p = 1009
    A = [list(map(int, t)) for t in L]
    r = 0
    for j in range(len(A[0])):
        k = next((k for k in range(r, len(A)) if A[k][j] % p), None)
        if k is None:
            continue
        A[k], A[r] = A[r], A[k]
        for i in range(r + 1, len(A)):
            c = A[i][j] * pow(A[r][j], -1, p)
            A[i] = [(a - c * b) % p for a, b in zip(A[i], A[r], strict=True)]
        r += 1
    return r


class TestCalibrations(TestCase):
    def test_action(self):
        D = data("calibrationsactions")
        T = D["target"]
        self.assertEqual(rank(T), 7)
        self.assertEqual(rank(T + D["nine"]), 9)
        self.assertEqual(rank(T + D["installed"]), 10)
        self.assertEqual(rank(T + D["installed"] + D["extra"]), 11)
        self.assertEqual(rank(D["installed"] + D["extra"]), 11)
        self.assertEqual([det2(L) for L in D["bases"]], [1, 1, -1, -1])
        W = []
        for c, x, y in D["eleven"]:
            W.append(
                [
                    c * (x[i] + y[i]) * (x[j] - y[j])
                    for i, j in product(range(4), repeat=2)
                ]
            )
        self.assertTrue(all(not sum(v) for v in zip(*W, strict=True)))
        for j in range(11):
            self.assertEqual(rank(W[:j] + W[j + 1 :]), 10)
        # a sheared reference action retains first product.
        for s in (-3, 0, 4):

            def mul(x, y):
                a, b, c, d = x
                p, q, r, t = y
                return a * p + b * r, a * q + b * t, c * p + d * r, c * q + d * t

            A, B = (1, s, 0, 1), (1, -2 * s, 0, 2)
            self.assertEqual(mul(A, B), (1, 0, 0, 2))
            self.assertEqual(mul(B, A), (1, -s, 0, 2))

    def test_overlap(self):
        _, Q0, V, L, _ = data("calibrationsgold", 65)["marks"]
        self.assertEqual(len({j for e in L for j in e}), 16)
        counts = Counter()
        for u, v in L:
            diff = [i for i in Q0 if V[u][i] != V[v][i]]
            self.assertEqual(len(diff), 1)
            counts[diff[0]] += 1
        self.assertEqual(set(counts.values()), {2})
        for i in range(5):
            fibers = Counter(tuple(v[t] for t in Q0 if t // 5 != i) for v in V)
            self.assertEqual(max(fibers.values()), 1 if i == 4 else 2)

    def test_normal(self):
        def mul(x, y):
            a, b = x
            c, d = y
            return a * c + b * d, a * d + b * c + b * d

        def twist(z, s):
            a, b = mul(mul(z, s), (2, -1))
            return a + b, -b

        for j in range(7):
            S = [(1, 0)] * 3 + [(3 + 8 * j, 5 + 13 * j)]
            for V in product(((1, 0), (0, 1)), repeat=4):
                x = y = (1, 0)
                c = 1
                for a, b in zip(V, S, strict=True):
                    x = mul(x, a)
                    u = twist(a, b)
                    self.assertEqual(
                        u[0], sum(r * s for r, s in zip(a, b, strict=True))
                    )
                    y = mul(y, u)
                    c *= u[0]
                self.assertEqual(y[0], -x[0] + (j + 1) * x[1])
                self.assertEqual(y[1], -(2 + j) * x[0] + x[1])
                W = data("calibrationsgold", 65)["terms"][0][0]
                t = {"a": (1, 0), "b": (0, 1), "p": (1, 1), "n": (1, -1)}
                self.assertEqual(
                    y[0] - c,
                    sum(
                        f
                        * prod(
                            sum(q * r for q, r in zip(t[m], twist(a, b), strict=True))
                            for m, a, b in zip(w, V, S, strict=True)
                        )
                        for f, w in W
                    ),
                )

    def test_motion(self):
        _, X = data("calibrationsjets")
        for _, full, D in X:
            U = D[-1][2]
            for i, j, v, w in D[:-1]:
                if i == j:
                    self.assertEqual(v, w)
                for a, b, c, d in zip(v, w, U, full, strict=True):
                    self.assertFalse((a | b) & ~c)
                    self.assertFalse(c & ~d)
        for k, m, prices, _, _, V, _ in data("calibrationsloss"):
            self.assertEqual(prices, sorted(prices, reverse=True))
            self.assertEqual(
                prices[0],
                next(
                    z[2]
                    for z in data("calibrationsmotion", 65)["calendar"]["scores"]
                    if z[:2] == [k, m]
                ),
            )
            self.assertEqual(V[0][1], V[0][2])
            self.assertTrue(
                all(
                    all(a <= b for a, b in zip(x, y, strict=True))
                    for x, y in pairwise(V)
                )
            )

    def test_stationary_faults(self):
        for e in range(1, 6):
            m = 2 * e + 1
            L = [max(W) for W in choose(range(1, m + 1), e + 1)]
            self.assertEqual(sum(L) * (e + 2), comb(m, e + 1) * (m + 1) * (e + 1))

    def test_lists(self):
        for X in data("calibrationsrows"):
            for _, fee, skip, R in X:
                self.assertFalse(skip)
                for hist, [K, W, _] in R:
                    self.assertEqual(hist, [[1, 270], [3, 90]] if fee else [[1, 360]])
                    self.assertEqual(W, [[4, 6]])
                    self.assertEqual(len(K), 7)
        for _, h, T in data("calibrationsphase"):
            for k, (b, R, V) in enumerate(T):
                self.assertEqual(len(b), 5)
                for j, L in enumerate(R):
                    W = [{tuple(t[: j + 1]) for t in S} for S in V if len(S[0]) > j]
                    self.assertEqual(set.intersection(*W), set(map(tuple, L)))
                if k < 2:
                    self.assertTrue(
                        all(x >= y for x, y in zip(b, T[k + 1][0], strict=True))
                    )

    def test_crossed_terms(self):
        def triple(x):
            return [(x[i] ** 2 * x[(i + 1) % 3]) % 3 for i in range(3)]

        for x in product(range(3), repeat=3):
            self.assertNotEqual(triple(x), triple([j + 1 for j in x]))
            self.assertEqual(triple((x[0], 0, x[2]))[:2], triple((0, -x[1], 0))[:2])

    def test_thresholds(self):
        for L in data("calibrationslinks")["fox"]:
            for lo, hi, _, q, *_, T in L:
                self.assertLessEqual(lo, hi)
                self.assertLessEqual(T[0][0], q[-1])
                self.assertLessEqual(q[-1], T[0][1])
        U, _ = data("calibrationsstock")
        for p, _, _, W, _ in data("calibrationsstock", 63):
            if not any(Q(a) < p < Q(b) for a, b in U):
                continue
            F = [b + p * z for b, z, *_ in W]
            self.assertGreater(
                min(Q(F[j] - F[4], 4 - j) for j in range(4)),
                max(Q(F[4] - F[j], j - 4) for j in range(5, 12)),
            )

    def test_residual(self):
        # z=t^2, first-order separation and two higher-order contacts
        for c, d in ((1, 4), (2, -3), (-7, 1)):
            for typ in (0, 1):

                def mul(A, B):
                    T = [0] * 11
                    for i, x in enumerate(A):
                        for j, y in enumerate(B):
                            if i + j < 11:
                                T[i + j] += x * y
                    return T

                X = [0, 0, 1, c] if not typ else [0, 0, 2, 0, d]
                Y = X.copy()
                Y[2] -= 1
                Z = X.copy()
                Z[2] -= 2
                self.assertEqual(
                    mul(mul(Y, Y), mul(Z, Z)), [0] * 10 + [c * c if not typ else 0]
                )

    def test_two_quadratics(self):
        self.assertEqual([x[0] for x in data("ruler")[0][1]], [3] * 4)
        for _, T in data("ruler"):
            for tag, *z in T:
                if tag != 3:
                    continue
                m, F, G = [list(map(Q, v)) for v in z]
                self.assertEqual(sum(1 / x for x in m), 0)
                self.assertTrue(
                    any(F[i] * G[j] != F[j] * G[i] for i, j in choose(range(3), 2))
                )
                t = m[0] / m[1]
                for a, b, c in (F, G):
                    self.assertEqual(a + b * t + c * t * t, 0)

    def test_consumed_word(self):
        from composition.sixtyfour.calibrationsloss import I, J, code, registers

        R, T = registers()
        a, b, c = (R[j] >> 2 for j in (J, I, 0))

        def audit(record, Z, probe, flipped):
            _, _, _, _, word, names, *_ = record
            it = iter(word)
            hits = []

            def read(x, y, p=()):
                if next(it) == "0":
                    self.assertFalse(x if next(it) == "1" else y)
                    return
                j = int("".join(next(it) for i in range(6)), 2)
                mask = T[j][p.count(j)]
                q = (*p, j)
                if p and len(q) < 4 and x and y:
                    v = T[probe][q.count(probe)]
                    if flipped:
                        v = ~v
                    if not x & v and not y & ~v:
                        hits.append(j)
                read(x & ~mask, y & ~mask, q)
                read(x & mask, y & mask, q)

            read(code(~Z), code(Z))
            self.assertEqual(next(it, None), None)
            self.assertEqual(sorted(hits + [15]), sorted(names))

        A, C = data("calibrationslinks")["fox"]
        audit(max(A), a > b, 10, True)
        audit(max(C), c > a, 2, False)
        audit(max(t for t in C if t[2]), c > a, 2, False)
