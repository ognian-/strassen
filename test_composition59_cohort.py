from unittest import TestCase

from gmpy2 import mpq as Q

from composition.fiftyeight.calibrations_banks import price
from composition.fiftyseven.calibrations_clock import t
from composition.fortyseven.common import past


class Cohort(TestCase):
    def test_signed(self):
        old = past(58, "calibrations_jointclock")["joint"]
        for A, B in zip(past(59, "cohort")["signed"], old, strict=True):
            self.assertEqual(A["counts"][::4], list(reversed(B["silent"])))
            a, _, q, r = map(Q, B["new"])
            self.assertLess(q, r)
            for s, x, y in A["threshold"]:
                v = Q(s) - 1
                F = t.adverse(None, a, v * t.EPS)
                self.assertLess(t.val(F, Q(x)), 0)
                self.assertGreaterEqual(t.val(F, Q(y)), 0)
                x, y = Q(x), Q(y)
                self.assertEqual(
                    y.numerator * x.denominator - x.numerator * y.denominator, 1
                )
                self.assertGreater(x.denominator + y.denominator, A["cap"])

    def test_banks(self):
        D = past(59, "cohort")["cohorts"]
        old = past(58, "calibrations_banks")
        self.assertEqual({i for i, *_ in D["refits"]}, {i for i, _ in old["changes"]})
        for i, _, F in D["refits"]:
            for h, A, B in F:
                for j, trial in enumerate(A):
                    for x, y in price(old["laws"][i], h, j):
                        self.assertTrue(any(u <= x and v <= y for u, v in trial))
                    if j:
                        for x, y in trial:
                            self.assertTrue(any(u <= x and v <= y for u, v in A[j - 1]))
                for x, y, t0, t1 in B:
                    self.assertIn([x, y], A[t0])
                    if t1 is not None:
                        self.assertEqual(t0, t1 + 1)

    def test_delivery(self):
        old = past(58, "calibrations_spares")
        for A, B in zip(past(59, "cohort")["spares"], old, strict=True):
            self.assertEqual(A["kit"], B["palette"])
            for i, (r, late, b) in enumerate(A["prices"]):
                self.assertEqual(i + 1, r)
                self.assertLessEqual(late, 8 * ((5 + r - 1) // r) + 1)
                if b is not None:
                    self.assertGreaterEqual(b, late)
            for (_, W, m), (S, P, *_) in zip(B["leaves"], A["rows"], strict=True):
                self.assertIn(m, S)
                if len(W) > 1:
                    self.assertEqual(P[0][1], 1 + 8 * len(S))
                self.assertLessEqual(P[-1][1], 9)

    def test_deadlines(self):
        D = past(59, "cohort")["cohorts"]
        old = past(58, "calibrations_banks")
        J = {
            i
            for i, L in enumerate(old["laws"])
            if min(v[5] for v in L) < min(v[4] for v in L)
        }
        self.assertEqual(len(J), 37)
        self.assertTrue(J.isdisjoint(i for i, c, p in D["refits"]))
        self.assertEqual(sum(len(c) for i, c, p in D["refits"]), 287)
        for i, c, p in D["refits"]:
            self.assertTrue(c)
            for h, F, V in p:
                self.assertEqual(F, [F[0]] * (h + 1))
        self.assertEqual(
            [min(z for x, z in price(old["laws"][66], 4, j)) for j in range(5)],
            [4280, 4326, 4372, 4404, 4404],
        )

    def test_kit_switches(self):
        for state in past(59, "cohort")["spares"]:
            self.assertEqual(
                state["prices"], [[i, y, y] for i, y in enumerate((25, 17, 9, 9, 9), 1)]
            )
            self.assertEqual(len(state["rows"][10][0]), 3)
            self.assertEqual(state["rows"][36], [[31], [[1, 5]], True, [[1, 8]]])
