from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.chiral_pilot import bracket, multiply
from composition.fiftyfive.marginal import bound, intervals, reduce_curve
from composition.fiftyfour._trinity import Triple
from composition.fiftythree._serial import compose, graph, paired


class MarkContest(TestCase):
    def test_cts_price_implication(self):
        for p, u, v, d in (
            (12, 3, 1, 7),
            (34, 21, 0, 50),
            (20, 0, 0, 22),
            (100, 0, 0, 170),
            (47, 5, 0, 61),
            (100, 125, 20, 45),
            (33, 0, 0, 55),
        ):
            C = paired(graph(1, True), (p, u, v), d)
            h, l = map(min, zip(*C[-1], strict=True))
            if all(max(x - h, y - l) > Q(31, 2) for x, y in C[-1]):
                self.assertGreaterEqual(p, 17)
                self.assertTrue(
                    h
                    >= max(
                        l, 51 + max(9 + u, 8 + v, p + 4), min(3 * p + 22, p + d + 17)
                    )
                )
                self.assertTrue(any(x == h and y <= h + d for x, y in C[-1]))
            price = compose(graph(2, True), graph(1, True), (p, u, v), d)
            self.assertLessEqual(price[2][-1] - price[1][-1], bound(2))

    def test_current(self):
        E = (0, 1, 0)
        for t in (65, 68, 72, 79, 91, 94):
            h = 2 * t + 78
            P = paired(graph(1, True), (t, 0, 0), t + 44, 2)[2]
            self.assertEqual(len(P), 3)
            scores = []
            for x, y in P + [(h, h)]:
                D = (x, 0, y)
                b = bracket(D, E)[1]
                a = multiply(D, E)[1]
                self.assertEqual((a, a - b), (x, y))
                self.assertEqual(bracket(E, D)[1], -b)
                scores.append(b)
            self.assertEqual(scores, [-t - 44, 0, t + 44, 0])
            self.assertNotIn((h, h), P)

    def test_all_order_envelope(self):
        for i, p, d in product(
            [1, 2, 3, 4, 19, 100, 1001], [17, 18, 22, 32, 41, 61, 83], range(1, 230)
        ):
            if d <= p - 9:
                continue
            q = p - 9
            e = d - q
            ell = max(min(k * q, e - 9 * k) for k in range(e // 9 + 1))
            R = i * e
            C = i + (i - 1) * e + ell
            A = i * (p - 16)
            x = min(R, C, A)
            paid = min(R + (i == 1), A + max(0, 2 * p + 5 - d))
            self.assertLessEqual(paid - x, bound(i))

    def test_opposite_signs(self):
        for n, P, d, U, eq in [
            (2, [65, 42, 48], 3, 4, [723, 723, 723, 722]),
            (1, [41, 0, 0], 63, 1, [389, 365, 374, 363]),
        ]:
            self.assertEqual(Triple(P, d, U, True).solve((n, 1, 1)), eq)
        v = [(Q(0), (5, 5, 5, 2)), (Q(1), (5, 4, 4, 2)), (Q(2), (5, 3, 3, 2))]
        self.assertEqual(len(reduce_curve(v)), 2)
        self.assertEqual(intervals(v), [["0", "3/2", 1], ["3/2", "2", -1]])
