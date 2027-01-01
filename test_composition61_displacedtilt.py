import unittest
from fractions import Fraction as Q

from composition.sixtyone import displacedtilt as d
from composition.sixtyone.calibrations import old


class RankTest(unittest.TestCase):
    def test_outward(self):
        record = old(61, "displacedtilt")
        a = record["bound"]
        unit = a["scale"]
        self.assertEqual(Q(record["upper"]) - Q(record["lower"]), Q(1, 10**39))
        self.assertLess(Q(record["upper"]), Q(record["relaxation"]))
        self.assertGreater(a["left"], sum(a["right"]))
        H, F, tau = [Q(i, unit) for i in a["eig"]]
        T = Q(record["upper"]) ** 2
        w = Q(a["w"], unit)
        delta = Q(a["defect_upper"], unit)
        self.assertGreater(delta, (1 + 2 * w) / 10**6 - T - H - F - tau)
        y = 8 * w * T
        J = 4 * w * d.NU
        k = 2 * w * (1 - T / 4 + d.NU)

        def ha(z):
            return ((y - 11 * z) * (4 - z) - z * z) * (2 * k - z) - 2 * J * J * (4 - z)

        def fr(z):
            return (y - 6 * z) * (2 * k - z) - 2 * J * J

        for z, poly in ((H, ha), (F, fr), (tau, ha)):
            self.assertLessEqual(poly(z) * poly(z + Q(1, unit)), 0)
        self.assertLess(tau, T)
        self.assertLess(fr(T + Q("4e-21")), 0)
        self.assertGreater((1 + 2 * w) / 10**6 - H - F - T - tau, 0)
        cert = record["checks"]
        self.assertEqual(len(cert["gain_milli"]), 12)
        self.assertLess(max(cert["gain_milli"]), 100000)
        for q in cert["slacks_1e55"]:
            self.assertEqual(len(q), 28)
            self.assertGreater(min(q), 0)

    def test_rank_mixture(self):
        # Work in the nine-space and compare the four signed pairs directly.
        from sympy import Matrix, diag
        from sympy import Rational as R

        g = diag(1, 1, 6, 11, 5, R(1, 4), R(1, 4), R(1, 2), R(1, 2))
        g[3, 5] = g[5, 3] = R(1, 2)
        g[4, 6] = g[6, 4] = -R(1, 2)

        def check(seed, t, reverse=False):
            B, C, b, c = seed
            if reverse:
                B, b = -B, -b
            v = Matrix.eye(9)[:, :5]
            v[5, 3], v[5, 1], v[6, 0], v[7, 2], v[8, 3], v[8, 1] = d.A, B, c, C, d.D, b
            m = v * (v.T * g * v).inv() * v.T
            rows = []
            for e in (-1, 1):
                for z in (-t, t):
                    rows.extend(
                        (
                            [z, z * e, 0, 0, 0, e, 1, 0, 0],
                            [
                                0,
                                0,
                                2 * z,
                                e * 2 * z,
                                0,
                                0,
                                0,
                                1 + z / 2,
                                e * (1 + z / 2),
                            ],
                        )
                    )
            U = Matrix(rows)
            return list((U * m * U.T).diagonal())

        self.assertLess(max(check(d.TRUE, d.LOW)), d.E)
        a, b = [check(d.PAIR, d.MIX, q) for q in (True, False)]
        self.assertGreater(min(max(a), max(b)), d.E)
        self.assertLess(max(x + y for x, y in zip(a, b, strict=True)), 2 * d.E)
