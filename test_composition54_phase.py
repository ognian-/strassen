"""Independent costs on the original histories and finite comparison checks."""

from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from unittest import TestCase

from composition.fiftyfour.common import old, past
from composition.fiftyfour.phaseinputs import realize
from composition.fiftythree._phase import table
from composition.fortythree.phase import observe


def physical_gap(tariffs, histories, unit):
    # Enumerate both endpoint rules first. The first action is common
    # to the whole first group, the second may adapt to the second reply.
    cuts = range(-1, 3)

    def partition(tuples, step, question):
        if question < 0:
            return [tuples]
        return [[t for t in tuples if observe(t, step, question) == b] for b in (0, 1)]

    def value(group, last):
        return min(
            256 * unit * (k >= 0)
            + max(
                min(
                    max(
                        tariffs[6 * a + t[1]] + tariffs[6 * b + t[2]] + last[t]
                        for t in part
                    )
                    for b in range(3)
                )
                for part in pieces
            )
            for k, a in product(cuts, range(3))
            if all(pieces := partition(group, 2, k))
        )

    best = [1000000 * unit] * 2
    for first, last in product(cuts, repeat=2):
        groups = partition(histories, 1, first)
        common = unit * (1 + 256 * ((first >= 0) + (last >= 0)))
        for ends in product(range(3), repeat=1 + (last >= 0)):
            charges = {
                t: tariffs[6 * ends[int(last >= 0 and observe(t, 3, last))] + t[3]]
                for t in histories
            }
            challenger = int(last in (0, 1) and ends[0] != ends[1])
            best[challenger] = min(
                best[challenger], common + max(value(g, charges) for g in groups)
            )
    return best[0] - best[1]


class PhaseDisclosure(TestCase):
    def test_six_obstructions(self):
        D = past(54, "phasesets")
        F = past(54, "phaseflags")
        B = past(54, "phaseschedule")
        self.assertEqual(
            [D[k] for k in ("triples", "policies", "faces")], [816, 60152, 2448]
        )
        self.assertEqual(
            B["bound_counts"], [[1, 1], [1, 1], [1, 35], [32, 1], [1, 1], [2, 1]]
        )
        for i in range(6):
            for name in ("optima", "bounds"):
                a, b = D[name][i]
                self.assertTrue(set(map(tuple, a)).isdisjoint(map(tuple, b)))
                key = "optimal_counts" if name == "optima" else "bound_counts"
                self.assertEqual([len(a), len(b)], B[key][i])
            for j in (0, 1):
                self.assertIn(F["proofs"][2 * i + j][1], D["optima"][i][j])
        P = past(54, "phasepairs")
        self.assertEqual(list(map(tuple, P["pairs"])), list(combinations(range(18), 2)))
        self.assertEqual(P["separation"], [[[2, 4], [11, 13]], [[4, 5]]])
        for a, b in (F["strict"][i] for i in (0, 1, 3)):
            self.assertTrue(a and b and set(map(tuple, a)).isdisjoint(map(tuple, b)))

    def test_reprice(self):
        S, tariffs, histories = table()
        U, W = Q(tariffs[2], S), Q(tariffs[11], S)
        A, C, D = 3584 - U, 3584 - W, 7680 - U - W
        R = past(54, "phaseschedule")
        self.assertEqual(R["nominal"], [S, tariffs[2], tariffs[11]])
        cases = old("initialphase")["cases"]

        def check(j, m, e, f, regret):
            i, sites, signs = R["proofs"][j]

            def point(row):
                a, b, c, d = map(Q, row)
                return a + b * m + c * e + d * f

            optimal = next(
                point(row)
                for stop, _, _, row in cases
                if stop is None or m <= point(stop)
            )
            if i in (4, 8):
                while m > point(cases[i][0]):
                    i += 1
            self.assertEqual(cases[i][1], sites)
            edits = list(map(point, cases[i][2][:3]))
            if i == 1:
                edits[1] = 512 + max(m, C - f)
            if i == 7:
                edits[2] = max(0, m - U + 256 + e)
            self.assertTrue(all(x * s >= 0 for x, s in zip(edits, signs, strict=True)))
            self.assertEqual(sum(map(abs, edits)), optimal + regret)
            scale = 6 * S
            J = [
                6 * t + scale * (f * (t == tariffs[11]) - e * (t == tariffs[2]))
                for t in tariffs
            ]
            for k, amt in zip(sites, edits, strict=True):
                x = amt * scale
                self.assertEqual(x.denominator, 1)
                J[k] += x.numerator
            self.assertEqual(physical_gap(J, histories, scale), scale * m)

        check(0, C - 10, 7, 10, 0)
        check(1, C - 10 + Q(1, S), 7, 0, 10 - Q(1, S))
        check(1, A + 7, 0, 0, 7)
        check(10, A + 7, 10, 0, 3)
        check(2, A + 10, 0, 10, 0)
        check(3, A + 515, 3, 0, 512)
        check(3, D, 0, 10, 10)
        check(11, D, 10, 0, 10)
        check(4, D + 10, 10, 0, 0)
        check(5, W - 256, 10, 0, 0)
        check(6, W - 251, 0, 10, 1664 + U - 256 - 3 * (W - 251) / 2)
        check(6, W, 2, 7, 0)
        check(7, W + 10, 0, 10, U - 8704 + 2 * (W + 10) + (W + 10) / 3)
        check(9, Q(4000), 10, 10, 0)

    def test_simultaneous(self):
        r = past(54, "phaseinputs")
        self.assertEqual(len(r["runs"]), 36)
        for M, N, c, k, rho in r["runs"]:
            self.assertEqual((c, k), (27, comb(M + N, M)))
            self.assertEqual(Q(rho), Q(10, min(2 * M, 2 * N, M + N - 1)))
        for n, _, a in r["grids"]:
            self.assertEqual(a[0][2], [[n, n]])
            self.assertEqual(a[2][2], [[n, n]])
            self.assertTrue(all(i + j == n + 1 for i, j in a[1][2]))
        for M, N in ((1, 9), (3, 13), (10, 9), (17, 16)):
            x, y = (-7, 13), (-4, 15)
            r, (P, T) = realize(x, y, M, N)
            for k, z, q in ((M, P, x), (N, T, y)):
                self.assertLessEqual(len(z), k)
                self.assertEqual((z[0][0], z[-1][1]), q)
                self.assertEqual([b for a, b in z[:-1]], [a for a, b in z[1:]])
            self.assertEqual(
                max(min(b - c, d - a) for (a, b), (c, d) in product(P, T)), r
            )
