from functools import cache
from unittest import TestCase

from composition.fiftyeight.calibrations_rotate import charge
from composition.fiftynine.rotpair import kernel, nav, neighbors, ordered
from composition.fortyseven.common import past


class Rotations(TestCase):
    def test_complete(self):
        @cache
        def trees(i, j):
            if j == i + 1:
                return ((i,),)
            return tuple(
                (p, X, Y)
                for p in range(i + 1, j)
                for X in trees(i, p)
                for Y in trees(p, j)
            )

        n = 6
        L, R = nav(kernel([8, 12, 17, 7, 9, 13], 3))
        cases = [[] for _ in range(5)]
        for T in trees(0, n):
            left = charge(L, T, 0, n)
            marked = {T: 0}
            for e, S in neighbors(T):
                marked[S] = 1
                for f, U in neighbors(S):
                    if T != U:
                        marked[U] = 3 if set(e) & set(f) else 2
            for V in trees(0, n):
                z = left + charge(R, V, 0, n)
                cases[-1].append(z)
                if V in marked:
                    cases[marked[V]].append(z)
        self.assertEqual(
            [(min(v), v.count(min(v))) for v in cases],
            [(z, m) for z, m, _, _ in ordered(L, R)],
        )

    def test_seven(self):
        d = past(59, "rotpair")
        self.assertEqual(len(d["runs"]), 7)
        for i, q, row in d["runs"]:
            r = row[-1]
            self.assertLess(r[2][0], r[3][0])
            self.assertEqual(row[3], r[0][0])
            if i == 0:
                self.assertEqual(r[3][5], 10)
                if q in (2, 4):
                    self.assertEqual(min(v[-1] for v in r), r[3][-1])
        for _, _, _, (a, b) in d["flush"]:
            self.assertLess(a[-2], 0)
            self.assertGreater(a[-1], 0)
            self.assertLess(b[-1], 0)
