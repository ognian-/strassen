import unittest

from gmpy2 import mpq as Q

from composition.fiftyfour._clockopt import EPS
from composition.fiftyfour._drift import jobs
from composition.fiftysix.clockends import C, S, cutoff, tail


class Remote(unittest.TestCase):
    def score(self, j, h, q, delta):
        V = jobs()[j]
        A = sorted(
            (
                abs(x + h * (y + q * z * (1 + delta.get(i, 0))))
                for i, (x, y, z) in enumerate(V)
            ),
            reverse=True,
        )
        return A[4] / A[0]

    def test_derivative(self):
        d = cutoff(jobs())
        for h in [Q(1, 10**11), Q(1, 10**17)]:
            v = self.score(114, h, 0, {})
            self.assertGreater(self.score(114, h, Q(1, C[0]), {8: -d, 9: EPS}), v)
            self.assertLess(
                self.score(114, h, Q(1, C[0]), {8: EPS - d + Q(1, 10**6), 9: EPS}), v
            )

    def test_above(self):
        V = jobs()
        data = tail(V)
        self.assertEqual(data["limits"], [122, 128])
        for N, m, b in data["sufficient"]:
            h = Q(1, S)
            x, y, z = V[122][12]
            a = 1 if (x + y * h) * z > 0 else -1
            self.assertGreaterEqual(
                self.score(122, h, Q(1, N), {12: a * m}), self.score(122, h, 0, {})
            )
