from fractions import Fraction as Q
from itertools import combinations
from random import Random
from unittest import TestCase

from composition.fiftyfour.activations import make
from composition.fiftyfour.common import past
from composition.fiftyfour.flags import generate, threshold
from composition.fiftythree.waivers import profile


class Charges(TestCase):
    def test_strict(self):
        R = Random(87)
        count = 0
        for req, S, L in past(54, "flags"):
            for mode, c, back, U, T in L:
                count += 1
                P = generate(req, tuple(S), mode, c, back)
                self.assertEqual(len(P), U)
                for _ in range(8):
                    p, f, w, h, g = [
                        Q(R.randrange(17), R.randrange(1, 8)) for _ in range(5)
                    ]
                    direct = any(
                        all(
                            a + b * p + x * f + y * w + h + z * g < 5 + p + f
                            for a, b, x, y, z in rows
                        )
                        for rows in P
                    )
                    self.assertEqual(
                        direct,
                        any(
                            t is not None and p > t
                            for rows, _ in T
                            if (t := threshold(rows, f, w, h, g)) is not None
                        ),
                    )
        self.assertEqual(count, 156)

    def test_correction(self):
        def win(S, mode, p, f, w, h=0, g=0, c=3):
            return any(
                t is not None and p > t
                for r in generate(3, S, mode, c)
                if (t := threshold(r, f, w, h, g)) is not None
            )

        for S in ((0, 1), (1, 2)):
            x = [
                win(S, m, Q(1, 2), Q(17, 10), Q(1, 6))
                for m in ("joint", "drain", "busy")
            ]
            self.assertEqual(x, [True, S == (1, 2), False])
        self.assertFalse(win((1, 2), "busy", 0, Q(1, 4), Q(7, 12)))
        self.assertTrue(win((1, 2), "busy", 0, Q(1, 4), Q(7, 12) - Q(1, 100)))

    def check_basis(self, A, V, k):
        witness = set()
        for S in combinations(range(len(A[0])), k):
            fail = []
            for j, (i, types, b) in enumerate(V):
                if (
                    i is not None
                    and i not in S
                    or sum(A[t][a] for t in types for a in S) > b
                ):
                    fail.append(j)
            self.assertTrue(fail)
            if len(fail) == 1:
                witness.add(fail[0])
        self.assertEqual(len(witness), len(V))

    def test_cheapest(self):
        D = past(54, "activations")
        self.assertEqual(
            [x[:4] for x in D["prices"]], [[4, 3, 1, 2], [3, 4, 2, 4], [2, 7, 3, 16]]
        )
        for top, n, k, t, A, V, _ in D["prices"]:
            self.assertEqual(max(map(max, A)), top)
            self.assertEqual(len(V), 1 + profile(n, k, t, None)[0])
            self.check_basis(A, V, k)
        A, V, _ = D["fixed"]
        for *_, clients, _ in V:
            self.check_basis(A, clients, 3)

    def test_continuation(self):
        for n, k, t in (
            (11, 4, 6),
            (12, 6, 40),
            (10, 9, 24),
            (12, 10, 37),
            (11, 5, 461),
            (12, 1, 5),
        ):
            for e in (0, 1, None, t):
                A, V = make(n, k, t, e, 11)
                self.assertEqual(len(V), profile(n, k, t + 1, e)[0])
                self.check_basis(A, V, k)
