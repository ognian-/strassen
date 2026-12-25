"""Independent charges, swaps, transcript recursion and error injection."""

from collections import Counter
from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.fiftyfour.common import past


def eq(w):
    return sum(int(a == b) << j for j, (a, b) in enumerate(combinations(w, 2)))


def play(R, W, L, block=None):
    base = R[0][1]
    pool = set(R[0][2] + R[0][3])
    gain = {tuple(S): v for S, v in R[0][4]}
    for cap, (q, r) in enumerate(zip(*L[1:]), 3):
        best = min(v for j, v in q)
        assert [best, [j for j, v in q if v == best]] == L[0][cap - 3]
        for (j, p), (i, A) in zip(q, r, strict=True):
            assert j == i
            B = {k: set() for k in W}
            total = writes = 0
            for t, (key, (H, X, f, v)) in enumerate(zip(W, A, strict=True)):
                assert H == sorted(B[key])
                assert len(X) == len(set(X)) and not set(X) & B[key]
                assert key in W[t + 1 :] or not X
                assert all(x in pool and (key, x) != block for x in X)
                assert v == gain[tuple(H)]
                assert f == sum(16 + (x.bit_count() + 1) // 2 for x in X)
                B[key].update(X)
                total += base - v + f
                writes += len(X)
            assert (
                len(A[j - 1][1]) + len(A[j][1]) == 3 and max(len(t[1]) for t in A) == 2
            )
            assert writes <= cap and total == p


class TestSwaps(TestCase):
    def test_charges(self):
        R = past(54, "shelves")[0][1]
        Q = past(54, "farswap")
        for m, t, w, *L in Q["switch"]:
            self.assertEqual(L[0][0][1], [1 + t])
            self.assertEqual(L[0][1][1], [1 + t])
            self.assertEqual(sorted(Counter(w).values()), [m - 1, m, m])
            play(R, w, L)
        for k, F, G in Q["catalogues"]:
            for w, L in F:
                play(R, w, L, (0, 14335))
            self.assertEqual(
                (eq(F[0][0]) ^ eq(F[-1][0])).bit_count(), 0 if k == 3 else 8
            )

    def test_redistribution(self):
        S = past(54, "reassign")
        self.assertEqual(sum(len(V) for shape, R, V in S), 4140)
        self.assertEqual(sum(R["size"][1] for shape, R, V in S), 3687)
        for shape, R, V in S:
            lut = {x: q for _, x, q in V}
            self.assertEqual(len(lut), len(V))
            for k, zero, hard, d, w, path in R["witness"]:
                A = eq(w)
                for i, j, z in path:
                    w = w.copy()
                    w[i], w[j] = w[j], w[i]
                    self.assertEqual(w, z)
                B = eq(w)
                self.assertEqual((A ^ B).bit_count(), d)
                r = set(lut[A][k // 2][1])
                y = set(lut[B][k // 2][1])
                self.assertTrue(r.isdisjoint(y) if k % 2 else r != y)
            if shape == [3, 3, 2]:
                for _w, x, r in V:
                    for cap in (0, 1):
                        self.assertEqual(
                            min(
                                (x ^ b).bit_count()
                                for b, v in lut.items()
                                if r[cap][1] != v[cap][1]
                            ),
                            4,
                        )
                    self.assertTrue(set(r[0][1]) & set(r[1][1]))
            if shape == [4, 2, 2]:
                self.assertEqual(R["size"][-1], 0)

    def test_combinatorial_game(self):
        V = next(V for shape, R, V in past(54, "reassign") if shape == [4, 4])
        A = {x: {(a, b) for a in q[0][1] for b in q[1][1]} for w, x, q in V}
        Y = [frozenset(x for x in A if x >> j & 1) for j in range(28)]

        @cache
        def win(X, U, h):
            if set.intersection(*(A[x] for x in X)):
                return True
            return h > 0 and any(
                win(X & V | U, U & V, h - 1) and win((X - V) | U, U - V, h - 1)
                for V in Y
                if X & V and X - V
            )

        G = frozenset(A)
        for U, d in [(frozenset(), 3), (G, 6)]:
            self.assertFalse(win(G, U, d - 1))
            self.assertTrue(win(G, U, d))

    def test_all_responses(self):
        for key, shape in [
            ("thirdlie", [3, 3, 2]),
            ("timingwords", [4, 2, 2]),
            ("dualdates", [4, 4]),
        ]:
            V = next(V for z, R, V in past(54, "reassign") if z == shape)
            _, L, _B, Q = past(54, key)[0]
            for j, T in enumerate(Q):
                A = T[1]
                if not A:
                    continue
                for _w, x, r in V:
                    for count in range((T[0][-1][0] if j else 0) + 1):
                        p = d = 0
                        seen = set()
                        while A[p][0] >= 0:
                            k, b, c = A[p]
                            if j == 2:
                                self.assertNotIn(k, seen)
                            seen.add(k)
                            d += 1
                            p = c if ((x >> k & 1) ^ (count == d)) else b
                        self.assertLessEqual(d, T[0][-1][0])
                        for q, (v, y) in zip(L[A[p][1]], r, strict=True):
                            self.assertIn(q, y)

    def test_terminal_words(self):
        for shape, A, Q in past(54, "latecodes"):
            for e, (q, k, p, W, Z) in enumerate(Q):
                self.assertEqual(q + k, p)
                self.assertEqual(len(A), len(W))
                self.assertLess(max(W), 1 << k)
                self.assertGreaterEqual(
                    min((u ^ v).bit_count() for u, v in combinations(W, 2)), 2 * e + 1
                )
                for y, a, G, n in Z:
                    self.assertIn(a, G)
                    self.assertGreater(n, 0)
                    self.assertLessEqual((W[A.index(a)] ^ y).bit_count(), e)
