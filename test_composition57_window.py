"""Independent checks for closed windows and the two omitted arcs."""

from itertools import combinations
from math import gcd
from unittest import TestCase

from composition.fiftyseven import thirdphase as phase
from composition.fiftyseven import windowbound as bounds
from composition.fiftysix.twothirds import DIG, deck, jets


class Windows(TestCase):
    def test_cells(self):
        for t in (-2, 2):
            for s in range(-1, t // 2 + 1):
                I, J = bounds.cut(t, s)
                for p in (12, 18, 24, 30, 36, 96, 198, 312):
                    P = p + t
                    for Y in range(2, p - t + s + 1, 2):
                        X = P - 3 * t - Y
                        if (
                            not 0 < X <= p - s
                            or gcd(P, X, Y) != 2
                            or (X % P == 0 or Y % P == 0)
                        ):
                            continue
                        c, d = p - s, p - t + s
                        a = c - X
                        L = 2 * p - 5
                        # Equate exactly the overlap intervals on the periodic word.
                        groups = list(range(P))

                        def join(i, j, groups=groups, P=P):
                            r = groups[i % P]
                            z = groups[j % P]
                            if r != z:
                                groups[:] = [r if u == z else u for u in groups]

                        for i in range(L - c):
                            join(a + i, c + i)
                        for i in range(L - d):
                            join(i, i + Y)
                        self.assertEqual(len(set(groups)), 2)
                        self.assertEqual(
                            {(c + i) % P for i in range(L - c)},
                            set(range(P)) - {v % P for v in I},
                        )
                        self.assertEqual(
                            set(range(L - d)), set(range(P)) - {v % P for v in J}
                        )

    def test_origins(self):
        T = phase.masks(12)
        for k in (7, 8):
            masks = [sum(1 << j for j in c) for c in combinations(range(12), k)]

            def ok(m):
                return {t & m for t in T[:12]}.isdisjoint({t & m for t in T[12:]})

            self.assertEqual(sum(map(ok, masks)), 3 if k == 8 else 0)

    def test_powers(self):
        for p in (12, 18, 24):
            W = phase.pair(p)
            a, b = (jets(w) for w in W)
            for w in W:
                self.assertEqual(
                    jets(w),
                    [
                        sum(DIG[t] << j for j, t in enumerate(w[r:] + w[:r]))
                        for r in range(len(w))
                    ],
                )
            for k in range(1, 2 * p):
                self.assertEqual(deck(a, k) == deck(b, k), k < 2 * p - 4)
            self.assertEqual(
                phase.study(p)["origins"], [2 * p - 3, 2 * p - 1, 2 * p, 2 * p + 2]
            )
