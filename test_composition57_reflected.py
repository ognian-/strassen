"""Independent finite differences, power pairs and literal masks."""

from collections import Counter
from itertools import product
from unittest import TestCase

from composition.fiftyseven import reflected as r
from composition.fiftyseven import windprice as w
from composition.fiftysix import powerfibres as p


class Reflected(TestCase):
    def test_equal(self):
        for k in range(1, 15):
            pairs = p.exact(k)
            hist = Counter(i ^ j for i, j in pairs)
            self.assertEqual(hist, r.many(k))
            bound, edges = r.cover(hist)
            self.assertTrue(all(a & bound for a in hist))
            if k in (5, 14):
                self.assertEqual(
                    bound.bit_count(),
                    min(
                        i.bit_count() for i in range(1 << k) if all(i & d for d in hist)
                    ),
                )
            self.assertEqual(
                set(edges),
                {a for a in hist if not any(z != a and z & a == z for z in hist)},
            )

    def test_tied(self):
        for k in range(1, 13):
            m, _q = r.tied(k)
            acquired = 0
            for i, j in p.exact(k):
                u = [i >> s & 1 for s in range(k)]
                v = [j >> s & 1 for s in range(k)]
                d = [v[s] + u[-1 - s] - 1 for s in range(k)]
                self.assertEqual(r.exact(k, u)[1], r.exact(k, v)[1])
                if d == d[::-1]:
                    for s in range((k + 1) // 2):
                        if i >> s & 1 != j >> s & 1:
                            acquired |= 1 << s
            self.assertEqual(m, acquired)

    def test_local_payment(self):
        for a, b in product((-1, 0, 1), repeat=2):
            choices = {
                (x != y, u != v)
                for x, y, u, v in product((0, 1), repeat=4)
                if y + u - 1 == a and x + v - 1 == b
            }
            self.assertEqual(any(not x for x, y in choices), abs(a - b) != 2)
            self.assertEqual(any(not y for x, y in choices), abs(a - b) != 2)
            self.assertEqual((False, False) in choices, a == b)
        d, _ = w.unique_hole(19, 0)
        self.assertTrue(d)
        for mask in range(1 << 5):
            H = sum(1 << (i if mask >> i & 1 else 18 - i) for i in range(1, 10))
            x, y = w.expand(19, d, H)
            self.assertTrue(
                all(
                    a == b
                    for i, (a, b) in enumerate(zip(x, y, strict=True))
                    if H >> i & 1
                )
            )
