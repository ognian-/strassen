"""Compare direct coefficients, independent sets and 2-adic lifts."""

import unittest
from itertools import product

from composition.fiftyfive.pressure import guarded, steps
from composition.lvi_pilot import guardlength as g


class GuardLengthTests(unittest.TestCase):
    def test_independent_sets(self):
        for word in g.WORDS:
            self.assertEqual(g.trace(word), guarded(steps(word, True)))

    def test_reflection(self):
        for k in (1, 2, 3, 4, 6, 7):
            for choices in product("AB", repeat=k):
                w = "".join(choices)
                u = w[::-1].translate(str.maketrans("AB", "BA"))
                self.assertEqual(g.trace(w), {-i: m for i, m in g.trace(u).items()})

    def test_sign_certificates(self):
        a, b = [g.numerator(guarded(steps(w, True))) for w in g.WORDS]
        for shift, n in [(0, 1), (3, 3)]:
            sign = 1 if shift == 0 else -1
            c = [(x - y) * sign for x, y in zip(a + [0] * shift, [0] * shift + b)]
            q = g.divide(c, n)
            self.assertGreaterEqual(min(q), 0)
            self.assertGreater(max(q), 0)
            for _ in range(n):
                q = [x - y for x, y in zip([0] + q, q + [0])]
            self.assertEqual(q, c)

    def test_lifts(self):
        # Direct modular evaluation of each monomial on the original support.
        t = guarded(steps(g.WORDS[1], True))
        lifts = list(g.roots(g.numerator(t), 1055))
        for h in (1, 2, 4, 9, 37, 131, 777, 1055):
            x = lifts[h - 1]
            modulus = 1 << (h + 2)
            candidates = range(1 << h) if h <= 9 else (x, x ^ (1 << (h - 1)))
            passed = [
                y
                for y in candidates
                if sum(m * pow(2 * y, j + 1057, modulus) for j, m in t.items())
                % modulus
                == 0
            ]
            self.assertEqual(passed, [x])

    def test_report(self):
        result = g.run()
        self.assertEqual(result["q3_floor_scaled_exp_gap"], 2_131_430_084_320)
        self.assertEqual(result["q2_content"], [2, 8])
        self.assertEqual(result["adjusted_after_three_divisions"]["sum"], 285790720864)
