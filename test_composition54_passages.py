"""Independent comparisons for two-length storage and address recovery."""

from collections import defaultdict
from functools import cache
from itertools import product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.fiftyfour import _passages as code
from composition.fiftyfour import _twosizes as opt
from composition.fiftyfour.common import past


def slow(X, p):
    n = len(X)

    @cache
    def block(i, h):
        best = 10**9
        for u, v in product(range(1, 13), repeat=2):
            k = sum(
                abs(a) >= 2 ** (u - 1) or not -(2 ** (v - 1)) <= b < 2 ** (v - 1)
                for a, b, *_ in X[i : i + h]
            )
            if k > 2**v:
                continue
            best = min(best, opt.cost(h, k, u + v, p))
        return best

    @cache
    def tail(i):
        if i == n:
            return 0
        return min(block(i, j - i) + tail(j) for j in range(i + 1, n + 1))

    u = b = 10**9
    for a in range(1, n + 1):
        for t in range(a, n + 1):
            V = [0] * (n + 1)
            for i in reversed(range(n)):
                V[i] = min(block(i, min(h, n - i)) + V[min(i + h, n)] for h in (a, t))
            if a == t:
                u = min(u, V[0])
            b = min(b, V[0])
    return tail(0), u, b


class TestPassages(TestCase):
    def test_rank(self):
        for a, b in [(1, 2), (4, 7), (3, 16), (15, 17)]:
            for k in range(1, 8):
                A = defaultdict(set)
                for head in product((a, b), repeat=k - 1):
                    for h in range(1, b + 1):
                        sizes = (*head, h)
                        plan = [[u] for u in sizes]
                        n = sum(sizes)
                        if n < b:
                            continue
                        C, B, t = code.rank(a, b, n, plan)
                        m = code.restore(a, b, n, k, t)
                        self.assertEqual(
                            m, sum(1 << j for j, z in enumerate(head) if z == b)
                        )
                        self.assertEqual(B, (C - 1).bit_length())
                        A[n].add(t)
                for n, V in A.items():
                    self.assertEqual(
                        V, set(range(sum(x for _, x in code.family(a, b, n, k))))
                    )

    def test_reads(self):
        # Count actual word numbers touched by the individual fields.
        for w in range(2, 25):
            for h in [1, 3, 7, 10, 31, 32, 63, 64, 65, 123]:
                for k in range(h + 1):
                    data = h * w + k * 22
                    words = h
                    start = 0
                    for size in [w] * h + [22] * k:
                        words += 1 + (start + size - 1) // 64 - start // 64
                        start += size
                    self.assertEqual(
                        opt.cost(h, k, w, 1), 4 + 8 * ((data + 63) // 64) + words
                    )

    def test_against_all_pairs(self):
        with TemporaryDirectory() as d:
            exe = Path(d) / "all"
            opt.build(exe)
            r = Random(5501)
            for n in (1, 5, 15, 37, 48):
                X = [
                    r.choice([(3, -3, 1), (-1, 0, 1)])
                    if i % 19 < 12
                    else r.choice([(-511, -2048, 0), (457, 1400, 0)])
                    for i in range(n)
                ]
                for p in (0, 1):
                    info, Z, Q = opt.solve(X, exe, p)
                    low, one, pair = slow(X, p)
                    self.assertEqual(one, Z[2])
                    self.assertEqual(pair, Q[2])
                    self.assertLessEqual(info[0], low)
                    if not p:
                        self.assertEqual(info[0], low)
                    for tag in ("pinned", "compact", "inline"):
                        buf = code.encode(X, Q, tag)
                        _, f = code.decoder(buf, tag)
                        self.assertEqual(
                            [f(i)[:2] for i in reversed(range(n))],
                            [x[:2] for x in reversed(X)],
                        )

    def test_archive(self):
        S = past(54, "passages")
        self.assertEqual(len(S["streams"]), 12)
        for U in S["streams"]:
            A = {r[0]: r for r in U[-1]}
            for p in (0, 1):
                _, meta, N, _, _, V = A[f"pair{p}-pinned"]
                x = A[f"pair{p}-compact"]
                self.assertEqual(N - x[2], meta[2] - (meta[5] + 7) // 8)
                F = A[f"pair{p}-inline"][-1]
                for r, t in zip(V, F):
                    self.assertEqual(r[8], t[8])
                    self.assertLessEqual(r[6], t[6])
                    self.assertEqual(r[3] - 2 * r[0], t[3] - 2 * t[0] - (t[6] - r[6]))
                self.assertEqual([r[0] for r in V[-3:]], [4096] * 3)
                self.assertEqual(V[2][6], V[3][6])

    def test_comparison_cost(self):
        from fractions import Fraction
        from itertools import accumulate

        from composition.fiftyfour.blockfees import alphabetic, envelope, legs

        def levels(n):
            if n == 1:
                yield (0,)
            for j in range(1, n):
                for left in levels(j):
                    for right in levels(n - j):
                        yield tuple(d + 1 for d in left + right)

        for H in [(2, 9, 3, 1), (3, 2, 2, 3, 3, 2, 1), (1,), (1, 2)]:
            v, T = alphabetic(H)
            self.assertEqual(
                v, min(sum(x * y for x, y in zip(H, L)) for L in levels(len(H)))
            )
            S = list(accumulate(H, initial=0))
            self.assertEqual(v, sum(legs(S, T, i) for i in range(sum(H))))
        for _, rates, windows, _ in past(54, "blockfees")["switch"]:
            self.assertEqual(envelope(rates), windows)
            for name, L, U in windows:
                for t in (Fraction(L), Fraction(U) if U else Fraction(L) + 10):
                    self.assertIn(
                        name,
                        [
                            r
                            for r, a, b in rates
                            if a + t * b == min(c + t * d for q, c, d in rates)
                        ],
                    )
