"""Independent polynomial and Frobenius checks for the unramified pullback."""

import unittest
from collections import Counter
from itertools import product

from sympy import Poly, cancel, symbols

from composition.lvii_pilot.gln import unramified as u
from test_composition57_gln_descent import U, V, eigen, plus, power, scalar, times


def sub(a, b):
    return plus(a, b, -1)


def pair(v):
    assert v[1] == v[3] == 0
    return v[0], v[2]


def quad(t):
    return t[0], 0, t[1], 0


def evalf(t, c, a):
    x = times(t, t)
    return times(
        times(times(scalar(c), x), sub(x, scalar(3))),
        plus(sub(x, times(t, scalar(a))), scalar(3)),
    )


class CurveTests(unittest.TestCase):
    def test_equation(self):
        T = symbols("T")

        def f(t):
            return 3 * t**2 * (t**2 - 3) * (t**2 - 7 * t + 3)

        p = cancel(f(3 / T) - f(T) * (6 / T**2) ** 4).as_numer_denom()[0]
        self.assertTrue(Poly(p, T, modulus=17).is_zero)
        self.assertEqual(Poly(f(T), T, modulus=17).sqf_part().degree(), 5)
        self.assertEqual(pow(6, 2, 17) * pow(9, -1, 17) % 17, 4)
        self.assertEqual(2 * 5 - 2, -8 + 2 * 2 + 4 * 3)

    def test_rational_points(self):
        pts = u.points()
        N = []
        for q in (17, 289):
            A = [quad(t) for t in u.F if q == 289 or not t[1]]
            freq = Counter(power(y, 4) for y in A)
            above = sum(freq[evalf(t, 3, 7)] for t in A if t != scalar(0))
            at = sum(power(y, 2) in (scalar(-27), scalar(3)) for y in A)
            N.append(above + at)
        self.assertEqual(N, [24, 280])
        self.assertEqual(pts["counts"], N)
        self.assertEqual(pts["degree_two"], 128)
        for obj in pts["points"].values():
            self.assertEqual(power(quad(obj["y"]), 4), evalf(quad(obj["T"]), 3, 7))

    def test_all_curves(self):
        r = u.classify()
        quad_powers = {power(quad(y), 4) for y in u.F}
        rat_powers = {power(scalar(y), 4) for y in range(17)}
        wins = set()
        for c, a in product([1, 3, 9, 10], range(17)):
            pos = {
                key
                for key, ts in r.items()
                if any(
                    evalf(quad(t), c, a) in (quad_powers if t[1] else rat_powers)
                    for t in ts
                )
            }
            if {"00", "10", "01", "r2", "diagram", "b2"} <= pos and (
                "b0" in pos or "b1" in pos
            ):
                wins.add((c, a))
        self.assertEqual(wins, set(u.census()["simultaneous"]))
        self.assertEqual(len(wins), 27)

    def test_frobenius(self):
        # Solve over F_(17^8). Write eta^i z with eta^2=lambda, i=0,1,
        # z in the quartic field. The odd case is needed for two readings.
        self.assertEqual(power(U, (17**4 - 1) // 2), scalar(-1))

        def oct_power(x, j):
            i, z = x
            h, r = divmod(i * j, 2)
            return r, times(power(U, h), power(z, j))

        def scale(x, a, sign):
            i, z = x
            return oct_power((i, eigen(z, a, 1)), sign)

        data = {
            "00": (0, 0, 0, 1),
            "10": (0, 0, 1, 1),
            "01": (1, 0, 0, 1),
            "r2": (0, 0, 0, 2),
            "diagram": (0, 1, 1, 2),
            "b0": (0, 0, 1, 2),
            "b2": (1, 1, 1, 2),
        }
        sq = {quad(u.PANEL[k]): [] for k in data}
        for z in product(range(17), repeat=4):
            t = times(z, z)
            if t in sq:
                sq[t].append(z)

        def ratio(s, h):
            return times(sub(s, h), power(plus(s, h), -1))

        roots = {ratio(s, h): [] for vs in sq.values() for s in vs for h in (U, V)}
        D = times(U, U)
        for z in product(range(17), repeat=4):
            x = times(z, z)
            t = times(x, x)
            if t in roots:
                roots[t].append((0, z))
            w = (3 * t[2] % 17, 3 * t[3] % 17, t[0], t[1])
            if w in roots:
                self.assertEqual(w, times(D, t))
                roots[w].append((1, z))
        for t, choices in roots.items():
            self.assertEqual(len(choices), 4)
            self.assertTrue(all(oct_power(x, 4) == (0, t) for x in choices))
        for k, (a, b, e, j) in data.items():
            n = 0
            sign = (-1) ** e
            for s in sq[quad(u.PANEL[k])]:
                self.assertEqual(power(s, 17**j), times(s, scalar(sign)))
                for x, y in product(roots[ratio(s, U)], roots[ratio(s, V)]):
                    exp = (
                        (scale(y, b, sign), scale(x, a, -sign))
                        if j == 1
                        else (scale(x, a, -sign), scale(y, b, -sign))
                    )
                    n += int(exp == (oct_power(x, 17**j), oct_power(y, 17**j)))
            self.assertGreater(n, 0, k)


if __name__ == "__main__":
    unittest.main()
