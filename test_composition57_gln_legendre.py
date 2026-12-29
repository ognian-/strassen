"""Independent power series, puncture and divided coefficient tests."""

import unittest
from itertools import combinations
from math import comb

from composition.lvii_pilot.gln import legendre as s


def obstruction(p, t, w):
    # Taylor solve qY'=AY through degree p-2, then form the obstruction
    # at degree p-1. Compare with H_p(t) applied to a column w.
    q = t * (1 - t)
    prev = (0, 0)
    for n in range(p):
        a, b = w
        c, d = prev
        r = (1 - t) * b - d
        u = pow(4, -1, p) * (t * a + c) + t * b + d
        z = tuple(
            h - n * (1 - 2 * t) * i + (n - 1) * j for h, i, j in zip((r, u), w, prev)
        )
        if n == p - 1:
            return tuple(-v % p for v in z)
        prev, w = w, tuple(v * pow((n + 1) * q, -1, p) % p for v in z)


def eval_at(H, p, t):
    return [sum(a * t**j for j, a in enumerate(e)) % p for e in zip(*H)]


def action(M, d, p):
    (a, b), (c, e) = M
    out = []
    for j in range(d + 1):
        col = [0] * (d + 1)
        for k in range(j + 1):
            for l in range(d - j + 1):
                col[k + l] += (
                    comb(j, k)
                    * comb(d - j, l)
                    * a**k
                    * c ** (j - k)
                    * b**l
                    * e ** (d - j - l)
                )
        col[j] -= 1
        out.append([x % p for x in col])
    return list(map(list, zip(*out)))


class LegendreTests(unittest.TestCase):
    def test_horizontal_defect(self):
        for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 43):
            H = s.prediction(p)
            self.assertEqual(eval_at(H, p, 0), [0, p - 1, 0, 0])
            self.assertEqual(eval_at(H, p, 1), [0] * 4)
            for t in range(2, p):
                a, b, c, d = eval_at(H, p, t)
                self.assertEqual((a, c), obstruction(p, t, (1, 0)))
                self.assertEqual((b, d), obstruction(p, t, (0, 1)))
                self.assertTrue(a or b or c or d)
                self.assertEqual(((a + d) % p, (a * d - b * c) % p), (0, 0))

    def test_matrix_interactions(self):
        for p in (5, 7, 13, 19, 23, 41, 97, 131):
            H = s.higher(p)
            Ms = [eval_at(H, p, t)[:3] for t, v in s.local(p)["test"]]
            self.assertEqual(s.kernel(Ms, p), 0)
            for (a, b, c), (e, f, g) in combinations(Ms, 2):
                h = [b * g - c * f, 2 * (a * f - b * e), 2 * (c * e - a * g)]
                self.assertEqual(s.kernel([[a, b, c], [e, f, g], h], p), 0)
            for t, r in s.slopes(p).items():
                a, b, c = eval_at(H, p, t)[:3]
                if r < 0:
                    self.assertEqual((a, b), (0, 0))
                else:
                    self.assertEqual((a, c), (-r * b % p, -r * r * b % p))

    def test_pure_words(self):
        g, h, j = s.check_punctures()
        for p in (3, 5, 7, 11):
            for d in range(p + 5):
                M = action(g, d, p) + action(h, d, p)
                self.assertEqual(s.kernel(M, p), s.dickson(d, p))
                self.assertEqual(s.kernel(M + action(j, d, p), p), s.dickson(d, p))
                self.assertEqual(s.both(d, p)[2], d // p + 1 if d % p == 0 else 0)

    def test_dickson_meet(self):
        for p in (3, 5, 7):
            for i in [1, p, p + 1, p * (p - 1), p * p, p * (p + 1)]:
                _d, a, b, F = s.both(i, p)
                if i == p:
                    self.assertEqual((a, b), (0, 2))
                if i == p + 1:
                    self.assertEqual((a, b), (1, 0))
                if i == p * (p + 1):
                    self.assertEqual([x[-1] for x in F[:2]], [1, 0])

    def test_cover(self):
        # Exhaustive vertex covers of all Moore minors in the degree range.
        for p, f in ((3, 1), (3, 2), (3, 3), (5, 1), (5, 2)):
            for D in [1, 3, 4, 8, 9, 10, 11, 12, 24, 30, 39, 85, 110, 250, 520, 730]:
                v = [p**j for j in range(10) if p**j <= D]
                E = [
                    {a, b} for i, a in enumerate(v) for b in v[i + f :: f] if a + b <= D
                ]
                m = next(
                    k
                    for k in range(len(v) + 1)
                    if any(
                        all(e.intersection(w) for e in E) for w in combinations(v, k)
                    )
                )
                r = s.orders(D, p, f)
                self.assertEqual(len(E), r["pairs"])
                self.assertEqual(m, len(r["after_group"]))
                self.assertEqual(2 * len(v), r["alone"])


if __name__ == "__main__":
    unittest.main()
