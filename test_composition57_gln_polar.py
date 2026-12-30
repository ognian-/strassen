from itertools import combinations
from math import prod
from unittest import TestCase

from composition.lvii_pilot.gln import polar as p


class PolarTests(TestCase):
    def test_same_histogram(self):
        d = p.reflected()
        self.assertEqual([d[k]["a"] for k in ("first", "second")], [-4, 4])
        self.assertEqual([d[k]["b"] for k in ("first", "second")], [6, 6])
        self.assertEqual([d[k]["Z"] for k in ("first", "second")], [80, 80])
        self.assertEqual([d[k]["O"] for k in ("first", "second")], [40, 40])
        self.assertEqual(d["first"]["histogram"], d["second"]["histogram"])

    def test_all_small(self):
        for q in (7, 11):
            for roots in combinations(range(q), 6):
                d = p.count(roots, q)
                self.assertEqual(d["a"] ** 2, d["symmetric"] + d["exterior"])

    def test_tangent(self):
        d = p.example(p.s.EXAMPLES[1], (17,))["panels"][0]
        self.assertEqual(d["singular_points_total"], 296)
        self.assertEqual(d["b"], 6)

    def test_graph_signs(self):
        # The only unordered critical pair above 25 is conjugate. Its node
        # splits downstairs. The anti-invariant loop has the opposite sign.
        roots = (1, 24, -24, 12, -4, 3)
        q, s, t = 59, 28, 9
        census = p.period_two(roots, q)
        self.assertEqual(census["cycles_per_value"], {1: 10})
        d = (s * s - 4 * t) % q
        factors = [(t - r * s + r * r) % q for r in roots]
        e = pow(d, -1, q)
        k = [pow(z, -1, q) for z in factors]
        self.assertEqual(prod(factors) * e**3 % q, 25)
        self.assertEqual((sum(k) + 12 * e) % q, 0)
        rows = list(zip(roots, k, strict=True))
        self.assertEqual((sum(r * z for r, z in rows) + 6 * s * e) % q, 0)
        j, b, a = [sum(r**i * z * z for r, z in rows) for i in range(3)]
        A = -a - 6 * e + 12 * s * s * e * e
        B = b - 24 * s * e * e
        C = -j + 48 * e * e
        # N'(u) = x + yu in F_q[u]/(u² - su + t).
        m = d * pow(6, -1, q)
        x = 1 - m * ((s * s - t) * j - 2 * s * b + a)
        y = -m * (2 * b - s * j)
        mu = (x * x + x * y * s + y * y * t) % q
        self.assertEqual(mu, 29)
        self.assertEqual(d**3 * (A * C - B * B) % q, 36 * (mu - 1) % q)
        signs = [p.chi(z, q) for z in (d, 1 - mu, B * B - A * C)]
        self.assertEqual(signs, [-1, -1, 1])
