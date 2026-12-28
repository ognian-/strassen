import unittest
from fractions import Fraction as Q

from composition.fiftysix.latermark import duel, example, upper
from composition.fiftythree._serial import graph, paired


class SecondOrder(unittest.TestCase):
    def test_downstream(self):
        for p in (1, 9, 13, 17, 50):
            T = paired(graph(2, True), (p, 999, 999), 999)
            self.assertLessEqual(max(T[-1][0]), 5 * p + 22)
        p = 100
        for n in (0, 1, 7, 90, 91):
            T = paired(graph(2, True), (p * 7, 0, 70), 175 * 7 + n, unit=7)
            self.assertEqual(
                T[-1],
                [
                    (493 * 7 + 2 * n, 615 * 7 + 2 * n),
                    (522 * 7, 522 * 7),
                    (606 * 7 + n, 431 * 7),
                ],
            )

    def test_sharp(self):
        for i in [*range(1, 12), 120, 947]:
            gain = Q(example(i)[3])
            self.assertLessEqual(gain, upper(i))
            self.assertEqual(gain == upper(i), i >= 9)
        self.assertEqual(duel(Q(37, 3), 30), 900)

    def test_disproved_implication(self):
        for p, d, u, v in [(100, 93, 156, 5), (100, 212, 7, 12), (37, 38, 7, 43)]:
            W = paired(graph(2, True), (p, u, v), d)[-1]
            cap = min(max(x, y - d) for x, y in W) - W[0][0]
            self.assertLessEqual(cap, 1)
            if p == 100 and d == 93:
                self.assertEqual(cap, 1)
            if d >= 2 * p - 25:
                self.assertEqual(cap, 0)
