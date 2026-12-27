"""Small unrestricted binary-digit trees and exact legal receipt replays."""

from itertools import product
from unittest import TestCase

from composition.fiftyfive.momentreads import (
    JOINT,
    ORDER,
    adaptive,
    encode,
    family,
    fixed,
    registers,
)
from composition.liv_pilot.codes import MESSAGES, channel


class Price(TestCase):
    def test_literal_trees(self):
        V = [[0, 1, 7, 5, 4, 0], [4, 2, 1, 5, 2, 1], [-4, -3, -5, -5, -6, 1]]
        A = list(map(encode, V))
        G = (0, 1, 2, 0, 1, 2)
        p = (2, 1, 2, 3, 1, 3)

        def brute(S, P, d):
            if len({G[i] for i in S}) <= 1:
                return 0
            if not d:
                return 1000
            ans = 1000
            for j, col in enumerate(A):
                if P[j] == len(col):
                    continue
                q = [*P]
                q[j] += 1
                left = [i for i in S if col[P[j]] >> i & 1]
                right = list(set(S) - set(left))
                ans = min(
                    ans,
                    sum(p[i] for i in S)
                    + brute(left, q, d - 1)
                    + brute(right, q, d - 1),
                )
            return ans

        _, b, _ = fixed(A, G)
        D, W, *_ = adaptive(A, G, p, b)
        self.assertEqual(W, brute(range(6), [0] * 3, D))
        self.assertEqual(1000, brute(range(6), [0] * 3, D - 1))

        def ok(u):
            x = [
                tuple(
                    (v[i] - min(v)) >> (len(a) - q)
                    for v, a, q in zip(V, A, u, strict=True)
                )
                for i in range(6)
            ]
            return len(set(zip(x, G, strict=True))) == len(set(x))

        self.assertEqual(
            b, min(sum(z) for z in product(*(range(1 + len(a)) for a in A)) if ok(z))
        )

    def test_bank(self):
        for s in (ORDER, JOINT):
            v, _, books = family(s)
            for book in books:
                for m, vs in channel(s)[2].items():
                    self.assertNotIn(
                        book[MESSAGES.index(m)], {book[MESSAGES.index(j)] for j in vs}
                    )
            q = registers(v)
            self.assertEqual(q["T27"], [x // 27 % 3 for x in v])
            self.assertEqual(
                q["P-1/0"], [sum((-1) ** j for j in range(11) if x >> j & 1) for x in v]
            )

    def test_signed_gain(self):
        w, ps, books = family(JOINT)
        A = list(map(encode, registers(w).values()))
        self.assertEqual(fixed(A[:19], books[0])[1], 6)
        self.assertEqual(fixed(A, books[0])[1], 5)
        self.assertEqual(adaptive(A, books[0], ps[0], 4)[:3], (4, 126, 8))
