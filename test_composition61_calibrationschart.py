"""Independent arithmetic and volume checks at the two Jones chart boundaries."""

from unittest import TestCase

from composition.sixtyone.calibrations import old


class Chart(TestCase):
    def test_graph(self):
        flags = old(55, "coflags")["cubic"]["degree15"]
        local = old(61, "calibrationschart")
        bounds = old(60, "calibrationsflags")
        rows = local["graph"]
        self.assertEqual(len(rows), 30)
        self.assertEqual(sum(r[1] == 4 for r in rows), 25)
        self.assertEqual(sum(bool(r[2]) for r in rows), 20)
        self.assertEqual(sum(len(r[2]) for r in rows), 27)
        for i, k, picks, _ in rows:
            g, h = flags[i]
            self.assertEqual(g, h)
            _, _, x, y = bounds["charts"][i]
            self.assertGreater(min(max(x), max(y)), 6**7 * 2 * 3**3)
            for j, a, op in picks:
                self.assertLess(j, k)
                self.assertGreater(len(g[j]), 3)
                self.assertEqual(a, "a")
                self.assertNotIn(a, "".join(g[: j + 1]))
                self.assertEqual(sorted("".join(op)), list(g[j]))
                self.assertTrue(all(w in g[:j] or len(w) == 1 for w in op))

    def test_quadratic(self):
        from fractions import Fraction as Q

        a = old(61, "calibrationschart")
        self.assertEqual(a["powers"], [[3, 7, 24, -1, -3, -3], [4, 9, 32, -1, -4, -4]])
        self.assertEqual([r[:2] for r in a["poles"] if r[-1]], [[4, 1], [3, 1]])
        for t in (Q(3, 2), Q(-1, 4)):
            n, d, k, l = 7, 2, 3, -4
            e = (n * t + 2 * d * t * t) / k
            r = -Q(n, 2 * d) - t
            for h in (3, 4):
                b = l * (k / t) ** h - 1
                L = e ** (4 - h) * l * ((n + 2 * d * t) ** h + (n + 2 * d * r) ** h)
                J = L - (-2 * k * d) ** h * l**2 * e ** (4 - h)
                self.assertEqual(e**4 * (b + 1) ** 2, J + b * L)
                self.assertEqual((b * b - 1) * t**4, (b - 1) * t ** (4 - h) * l * k**h)
