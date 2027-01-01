import unittest
from collections import Counter
from itertools import combinations
from math import factorial, prod

from sympy import I, Matrix, eye, zeros
from sympy import Rational as Q

from composition.sixtyone.calibrations import old


def unpack(M):
    return Matrix(M[1]) / M[0]


class Frame(unittest.TestCase):
    def test_expansion(self):
        r = old(61, "rulerframe")
        A, L, H = map(
            unpack, (r["matrix"], r["recovered_input"], r["recovered_output"])
        )
        self.assertEqual(L.det(), 1)
        self.assertEqual(H.det(), -12)
        self.assertEqual(A, H.T * H)
        for t in (1, 2, -1):
            v = Matrix([t + i for i in range(8)])
            z = (L * v).applyfunc(lambda a: a * a)
            self.assertEqual(
                (z.T * A * z)[0], sum(a * prod(v[int(i)] for i in k) for k, a in r["F"])
            )
            m = sum(
                Q(a)
                * prod(v[int(i)] for i in k)
                * factorial(8)
                / prod(factorial(i) for i in Counter(k).values())
                for k, a in r["moments"]
            )
            self.assertEqual(m, factorial(8) * prod(L.inv().T * v) / (48 * H.det()))
        self.assertEqual(Q(r["socle"]) * Q(r["orientation"]), -256)
        self.assertEqual(
            r["visible_squares"], [list(x) for x in combinations((1, 3, 5, 7), 2)]
        )

    def test_two_lifts(self):
        r = old(61, "rulerframe")
        Q1, Q2, H = map(unpack, (r["support"], r["rival"], r["recovered_output"]))
        panels = [eye(8)[:, i] for i in range(8)]
        panels += [u + v for u, v in combinations(panels, 2)]
        for a, w in zip(r["hessians"], panels, strict=True):
            self.assertEqual(Q(a), -Q(r["derivative"]) * (w.T * Q1 * w)[0] / 2)
        c = H.T * Matrix([1, I, 0, 0, 0, 0, 0, 0])
        self.assertEqual((c.T * Q1 * c).expand(), zeros(1))
        self.assertEqual((c.T * Q2 * c)[0].expand(), 1 - 2 * I)
        self.assertEqual(Q1.det(), Q2.det())


class Quintic(unittest.TestCase):
    def test_contact(self):
        r = old(61, "rulerodd")["quintic"]
        a, b, v, c, w = map(
            unpack, (r["solution"], r["altered"], r["b"], r["hessian"], r["reading"])
        )
        self.assertEqual(c.rank(), 8)
        self.assertEqual(c * a * v, zeros(8, 1))
        self.assertEqual(c * b * v, w)
        self.assertEqual(w[7], Q(32, 81))
        self.assertEqual(Q(r["square"]) ** 4 * 4**8 / 6, 216)
        self.assertEqual(r["kernels"], [0, 0, 4, 36])

    def test_delays(self):
        for d, N, a, b in old(61, "rulerodd")["delays"]:
            self.assertEqual(sum(N), 3 * d - 8)
            self.assertEqual(b, -a * d * (d - 1) // 2)
            for x, t in ((-2, 3), (5, 1)):
                y = 7
                g = x ** (d - 1) + y ** (d - 1)
                h = g + (d - 1) * x ** (d - 1)
                rest = g + t * (d - 1) * sum(
                    (-t) ** k * x ** (d - 2 - k) for k in range(d - 1)
                )
                self.assertEqual(x * g + t * h, (x + t) * rest + a * t**d)

    def test_weighted_split(self):
        for row in old(61, "rulersplit"):
            d, D, u = row["d"], row["weight"], row["signal"]
            r, l = divmod(d, D)
            self.assertEqual(len(row["sizes"]), r)
            self.assertEqual(row["last"], u * (-1) ** (r - 1))
            for x, y, v, w, s in ((3, 2, 1, -1, 2), (-2, 1, 1, 2, -3)):
                f, b = x**D - y**D, v**D - w**D
                g = x ** (d - D) - 2 * y ** (d - D)
                c = y**l * f ** (r - 2)
                h = g + c * (b + u * f)
                # Absorb the b term directly in the other component.
                corr = sum((-s) ** j * f ** (r - 2 - j) for j in range(r - 1))
                lifted = (f + s) * (g + u * s * y**l * corr) + b * s * c
                self.assertEqual(f * g + s * h - lifted, row["last"] * s**r * y**l)

    def test_rival_forms(self):
        packet = old(61, "rulerinverse")
        a, b, c, d = [[Q(x) for x in r] for r in packet["binary"]]
        self.assertEqual(
            [3 * u - v for u, v in zip(a[:3], b[:3], strict=True)],
            [2 * u for u in c[:3]],
        )
        self.assertEqual(d[:3], [Q(1, 18), 0, 0])
        L = list(map(Q, packet["pole"][0]))
        self.assertEqual(
            [str((L[j] + 2 * L[j + 2] + L[j + 4]) / 8) for j in (0, 2)],
            packet["pole"][1],
        )
        for x, y, z, w in ((1, 2, -3, 4), (-2, 1, -1, 2), (4, 5, 1, -1)):
            a = z * z + Q(3, 2) * x * y
            b = x**3 - Q(9, 4) * x * y * y - 2 * y**3 - 3 * y * z * z
            self.assertEqual(x * b + a * a - w**4, x * (x**3 - 2 * y**3) + z**4 - w**4)
