"""Independent substitutions for the two-date cell certificates."""

import json
import math
import unittest
from functools import reduce
from itertools import combinations
from operator import and_
from pathlib import Path

from mpmath import mp

ROOT = Path(__file__).resolve().parent / "artifacts"


def panel(name):
    return json.loads(
        (ROOT / "campaign60" / ("walkcells" + name + ".json")).read_text()
    )


def h(*values):
    return math.fsum(
        [sum(values) * math.log(sum(values))] + [-x * math.log(x) for x in values if x]
    )


def trial(theta):
    # Rebuild the unnormalized weights without the interval chart.
    w = 1 - theta
    A = (1 + 2**theta) ** (1 / theta)
    D = 2 ** (1 / theta)
    t = 2 ** (-1 / w)
    Z = (1 - t) / (A + D + 1)
    vals = [(Z * x) ** w for x in (A, D, 1, A / 2, A / 2, D)] + [0.5, 0.5]
    a, b, c, d, _, _, u, _ = (x / sum(vals) for x in vals)
    k = 2 / (1 + 2**theta)
    q = 2 * d * (1 - k) / (2 - k)
    r = (t / (D * Z)) ** theta
    return a, b, c, q, u, k, r


class WalkCells(unittest.TestCase):
    def test_grid(self):
        data = panel("")
        self.assertEqual(2 ** data["bits"], data["grid"] ** 2)
        d = 1 / data["grid"]
        self.assertLess(h(2 * d, 1 - 2 * d) + 2 * d * math.log(5), 0.0004)
        self.assertLess(104 * d, 0.025**2 / (2 * 0.15))
        self.assertLess(100 * d * d, 0.6e-7)
        self.assertLess(5.2 * 0.4 * d, 2 * 0.004**2)
        for t in data["right_ends"].values():
            self.assertEqual(t, sorted(set(t)))
            self.assertEqual(t[-1], 900000)
        # Reconstruct the derivative of I3-I2 numerically on a fixed contour.
        with mp.workdps(45):
            for theta in (0.60, 0.73, 0.86, 0.90):
                a0, b0, _c, q, u, _k, r = map(mp.mpf, trial(theta))
                x = (1 - r) * u

                def H(t, s):
                    return (s + t) * mp.log(s + t) - t * mp.log(t) - s * mp.log(s)

                def J(a, v, y, a0=a0, b0=b0, u=u, x=x, q=q):
                    b = b0 + a0 - a
                    f = b0 + u - v
                    end = H(a, b) + H(v, f) - H(x, y)
                    early = H(a, q) + H(mp.mpf(".5") - y, x + y) - H(y, v - y)
                    return end, end - early

                base, diff = J(a0, u, x)
                step = mp.mpf("1e-8")
                for da, dv in ((1, 0), (0, 1), (1, 1), (1, -1)):
                    vals = []
                    for sign in (-1, 1):
                        a = a0 + sign * step * da
                        v = u + sign * step * dv
                        root = mp.findroot(
                            lambda y, _a=a, _v=v, diff=diff: J(_a, _v, y)[1] - diff,
                            (x, x + step),
                        )
                        self.assertLess(abs(root - (1 - r) * v), step)
                        vals.append(J(a, v, root)[0])
                    self.assertLess(sum(vals) - 2 * base, 0)

    def test_all_prefixes(self):
        j = panel("triple")
        raw = json.loads((ROOT / "campaign59/calendar.json").read_text())["menus"]["3"]
        install = {"X": "abcu", "Y": "bcdeu", "Z": "cdefv", "W": "uv", "R": "eu"}
        original = {(a, b): L for (a, b), L, _ in raw["menus"]}
        used = {}
        for p, paths in j["physical"]["parents"].items():
            for a, b, L in paths:
                self.assertEqual(a in (4, 12), p in "XY")
                self.assertLessEqual(set(L), set(install[p]))
                used[a, b] = L
        self.assertEqual(original, used)
        self.assertEqual(len(used), 38)
        self.assertEqual(len(raw["forward"]), 31)
        self.assertEqual(
            j["triple"]["pair_limits_100000"],
            [[243718, 243718], [241320, 245018], [242741, 237043]],
        )

    def test_implicit_tangents(self):
        with mp.workdps(40):
            V = mp.mpf

            def H(*m):
                return sum(m) * mp.log(sum(m)) - sum(t * mp.log(t) for t in m)

            for args in (
                (V(105) / 241, ".1", ".18", ".2", "1.7", "2.47330"),
                (".545320", ".635960", ".166214", ".184123", "1.565377", "2.44822"),
            ):
                p, q, y, v, lam, price = map(V, args)

                def value(t, v=v, lam=lam):
                    a, b, r, c = t
                    z = 4 - a - b
                    # Cancel the two r log r summands exactly before differentiation.
                    C = z - c - 1 + b / 2
                    extra = (
                        (C + r) * mp.log(C + r)
                        - C * mp.log(C)
                        + (1 - r) * mp.log(1 - r)
                    )
                    return (
                        H(2 + a + b, z - c + r, 1 - r + c)
                        - H(a, 1 - a)
                        - H(b, 2 - b)
                        + H(1, b)
                        - H(c, v - c)
                        + extra
                        + lam * (H(v, 1 - v) - H(1 - r, c))
                    )

                T = [p, q, V(0), y]
                slopes = [
                    mp.diff(lambda z, j=i, T=T: value(T[:j] + [z] + T[j + 1 :]), s)
                    for i, s in enumerate(T)
                ]
                self.assertGreater(slopes[2], V(".07"))
                err = abs(slopes[0]) + 2 * abs(slopes[1]) + v * abs(slopes[3])
                if v == V(".2"):
                    self.assertLess(slopes[1], 0)
                    self.assertGreater(slopes[3], 0)
                    err = abs(slopes[0]) + y * slopes[3]
                self.assertGreater(mp.exp((value(T) - err - V("3e-8")) / 7), price)

    def test_transfer(self):
        data = panel("triple")["six"]
        p, q, _ = map(float, data["common"])
        left = 1 / 16
        points = [(0.01, 0.01), (0.95, data["last_ordinate"] / 10**8)]
        for R, N in data["middle_right_and_ordinate"]:
            right = R / 4096
            center = (left + right) / 2
            y0 = N / 10**8
            slope = math.log((1 - center) / center) / math.log(1 + 1 / y0)
            for t in (left, center, right):
                points.append((t, y0 + slope * (t - center)))
            left = right
        self.assertEqual(left, 0.5)
        for s in (0, 0.05, 0.4, 0.85):
            for t, Y in points:
                v = s + t
                y = s + Y
                x = 1 - s
                z = 4 + s - p - q
                E = (
                    h(2 + p + q, z + x)
                    - h(p, 1 - p)
                    - h(q, 2 - q)
                    + h(1, q)
                    + h(z - y, x + y)
                    - h(y, v - y)
                )
                L = h(1, 1, 1, 1, 1, 1 - t, v, x) - h(x, y)
                self.assertLess(math.exp(E / 7), 2.44823)
                self.assertLessEqual(L, 7 * math.log(7) + 2e-12)

    def test_all_tiles(self):
        j = panel("contacts")
        a = 60000
        count = 0
        for b, start, tiles in j["tiles"]:
            for theta in (a / 100000, b / 100000):
                _a, F, _c, _q, u, _k, r = trial(theta)
                g = 1 - r
                M = 1 + F / u
                Z = 0.5 / u
                beta = math.log2(M - 1)
                E = h(Z - g, 2 * g) - h(g, r)
                L = h(1, M - 1) - h(g, g)
                left = start
                self.assertLess(h(g, Z), E)
                self.assertLess(h(1 + left / 10000, M - 1 - left / 10000), L)
                for right, corr in tiles:
                    for d in (left / 10000, (left + right) / 20000, right / 10000):
                        t = 1 + d
                        y = g + beta * d - corr * d * d / 100
                        self.assertTrue(0 < y < t)
                        self.assertLessEqual(h(Z - y, g + y) - h(y, t - y), E + 2e-12)
                        self.assertLessEqual(h(t, M - t) - h(g, y), L + 2e-12)
                    left = right
                self.assertEqual(left, 4200)
            count += len(tiles)
            a = b
        self.assertEqual((a, count), (88000, 729))

    def test_seats(self):
        j = panel("seats")
        archive = json.loads((ROOT / "campaign59/retirement.json").read_text())[
            "stocks"
        ]
        self.assertEqual(j["direction_counts"], [39, 108, 44, 3, 0])
        self.assertEqual(j["minimum_coordinate_masks"], [120, 240, 1928, 1968])
        cols = [t["compressed"] for t in j["tables"]]
        for (case, timing, bill), index in j["records"]:
            ref = archive[case][("hidden", "told")[timing]][bill]
            for seat, count, _ in ref["seats"]:
                bit = {0: 1, 8: 2, 64: 4}[seat]
                self.assertEqual(
                    8 * sum(not val & bit for val in cols[index]), count - ref["count"]
                )
        for layer in j["joint"]:
            ker = {s >> 3 for s in layer["kernel"]}
            self.assertEqual({i ^ t for i in ker for t in ker}, ker)
            reads = {
                n: [reduce(and_, (tab[n ^ i] for i in ker)) for tab in cols]
                for n in range(256)
            }
            for signatures in reads.values():
                self.assertTrue(
                    any(
                        all(
                            m & {0: 1, 8: 2, 64: 4}[s]
                            for m, s in zip(signatures, label, strict=True)
                        )
                        for label in layer["responses"]
                    )
                )
            for n, m in combinations(layer["clique"], 2):
                self.assertTrue(
                    any(
                        not x & y
                        for x, y in zip(reads[n >> 3], reads[m >> 3], strict=True)
                    )
                )
            self.assertEqual(len(layer["clique"]), len(layer["responses"]))
        c = cols[4]
        for K, T in j["tables"][4]["affine_exceptions"]:
            for d in K:
                self.assertTrue(all(c[t] & c[t ^ (d >> 3)] for t in range(256)))
            self.assertFalse(reduce(and_, (c[t >> 3] for t in T)))
        self.assertEqual(
            [len(t["affine_exceptions"]) for t in j["tables"]], [0, 0, 0, 0, 12, 0]
        )


if __name__ == "__main__":
    unittest.main()
