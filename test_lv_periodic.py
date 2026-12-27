"""Independent finite checks for the periodic-centre pilot."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path

from composition.lv_pilot import periodic as p


def brute(w):
    counts = Counter()
    for signs in product((-1, 1), repeat=len(w)):
        xs = tuple(r + s for r, s in zip(w, signs))
        if all(abs(x - xs[i - 1]) <= 1 for i, x in enumerate(xs)):
            counts[signs.count(1)] += 1
    return tuple(counts[i] for i in range(len(w) + 1))


@cache
def formal(w, x, y):
    # Set common determinant to 1. Cyclically reduce equal consecutive letters.
    if not w:
        return 2
    if len(w) == 1:
        return x
    for _ in w:
        if w[0] == w[1]:
            return x * formal(w[1:], x, y) - formal(w[2:], x, y)
        w = w[1:] + w[:1]
    if len(w) == 2:
        return y
    return y * formal(w[2:], x, y) - formal(w[4:], x, y)


class TestPeriodic(unittest.TestCase):
    def test_loops(self):
        for k in range(1, 6):
            for outer in p.primitive(k):
                w = p.rings(outer)
                self.assertEqual(p.pressure(w), brute(w))
                self.assertEqual(p.pressure(w), p.pressure(w[::-1]))
        w = p.rings((2, 4))
        for z in (Q(1, 2), 1):
            t, u, v = [
                sum(c * z**i for i, c in enumerate(brute(w * j))) for j in (1, 2, 3)
            ]
            self.assertEqual(u, t * t - 2 * z ** len(w))
            self.assertEqual(v, t * u - t * z ** len(w))

    def test_strips(self):
        q = Q(2, 3)
        for word in product((-1, 1), repeat=7):
            x = y = Q(0)
            for s in word[::-1]:
                x, y = s - q * y, q * x
            for s in word:
                self.assertGreaterEqual(x * s, Q(1, 5))
                x, y = y / q, (s - x) / q
            self.assertEqual((x, y), (0, 0))

    def test_guard_prefixes(self):
        for signs in product(("011", "0111"), repeat=3):
            word = "".join(signs)
            for k in range(1, len(word) + 1):
                q = Q(1)
                for bit in word[:k][::-1]:
                    q = 2 * q if bit == "0" else (2 * q + 1) / 3
                    self.assertLessEqual(q, 10)
            hits = 0
            for x in range(1, 2 ** len(word) + 1):
                for b in word:
                    if x % 2 != int(b):
                        break
                    x = (3 * x + 1 if x % 2 else x) // 2
                else:
                    hits += 1
            self.assertEqual(hits, 1)

    def test_order(self):
        a, b = [p.rings(tuple(map(int, u))) for u in ("222224242244", "222242224244")]
        self.assertEqual(p.power(a), p.power(b))
        for i in range(1, 7):
            self.assertEqual(p.pairs(a, i), p.pairs(b, i))
        self.assertEqual(
            [dict(p.pairs(w, 7))[tuple(map(int, "2323232"))] for w in (a, b)], [2, 1]
        )
        self.assertLess(p.root(p.pressure(b))[1], p.root(p.pressure(a))[0])
        for w in (a, b):
            t = p.pressure(w)
            lo, hi = p.root(t)

            def value(z, w=w, t=t):
                return (
                    1
                    + z ** (7 * len(w))
                    - sum(c * z ** (3 * len(w) + i) for i, c in enumerate(t))
                )

            self.assertGreater(value(lo), 0)
            self.assertLessEqual(value(hi), 0)

    def test_unbounded_window(self):
        for m in range(1, 6):
            a = p.rings((2,) * m + (4,) * m + (2,) * (m + 2) + (4,) * (m + 2))
            b = p.rings((2,) * (m + 1) + (4,) * m + (2,) * (m + 1) + (4,) * (m + 2))
            self.assertEqual(p.pairs(a, 2 * m + 2), p.pairs(b, 2 * m + 2))
            self.assertNotEqual(p.pairs(a, 2 * m + 3), p.pairs(b, 2 * m + 3))
            delta = [x - y for x, y in zip(p.pressure(a), p.pressure(b))]
            for z in (Q(1, 5), Q(1, 2), 1):
                sigma = [0, 1]
                for _ in range(m + 1):
                    sigma.append((1 + z + z * z) * sigma[-1] - z * z * sigma[-2])
                self.assertEqual(
                    sum(d * z**j for j, d in enumerate(delta)),
                    z ** (2 * m + 1) * (1 + z**3) ** 2 * sigma[m] * sigma[m + 2],
                )

    def test_power_and_unbounded_window(self):
        twins = p.run()["first"]["pairs_and_power"]
        for pair in twins:
            a, b = [r["outer"] for r in pair["representatives"]]
            for x, y in product(range(13), range(7)):
                self.assertEqual(
                    formal(b, x, y) - formal(a, x, y),
                    x * x * (y - 2) * (x * x - y - 2) ** 2,
                )
        a, b = [r["outer"] for r in twins[0]["representatives"]]
        for m in range(1, 6):
            w, v = [p.rings(tuple(int(s) for s in u for _ in range(m))) for u in (a, b)]
            self.assertEqual(p.power(w), p.power(v))
            self.assertEqual(p.pairs(w, 4 * m + 2), p.pairs(v, 4 * m + 2))
            self.assertLess(sum(p.pressure(w)), sum(p.pressure(v)))
            self.assertLess(p.root(p.pressure(v), 80)[1], p.root(p.pressure(w), 80)[0])

    def test_archive(self):
        path = Path(__file__).parent / "artifacts/campaign55_pilot/periodic.json"
        self.assertEqual(path.read_text(), p.render(p.run()) + "\n")
