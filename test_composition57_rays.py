"""Independent set traces, exact signs, complete words and commitments."""

import unittest
from itertools import product

from composition.fiftyseven import _tracelimit as cl
from composition.fiftyseven import rayextension as ext
from composition.fiftyseven import raywalk as rw
from composition.fiftyseven.raykeys import antisym, moments, r, series


class TestGuards(unittest.TestCase):
    def test_components(self):
        for k, j, x in ((12, 3, 7), (26, 4, 311), (40, 0, 29292), (40, 6, 137220)):
            w = ext.history(k, j, x)
            self.assertEqual(w.count("A"), k // 2)
            v = r.sequence(w, j)
            self.assertEqual(
                r.sequence(w, j),
                [b if x >> p & 1 else a for p, a, b in ext.table(k, j)[1]],
            )
            t = ext.normalized(w, j)
            self.assertEqual(
                ext.normalized(r.star(w), (-j - 9) % 7), {-i: c for i, c in t.items()}
            )
            if len(v) > 15:
                continue
            expected = {}
            for y in range(1 << len(v)):
                if y & (y << 1) or (y & 1 and y >> (len(v) - 1)):
                    continue
                z = sum((1 if y >> i & 1 else -1) * a for i, a in enumerate(v))
                expected[z] = expected.get(z, 0) + 1
            self.assertEqual(t, expected)

    def test_all_odd(self):
        a, b = [ext.normalized(w, 0) for w in (rw.A, rw.B)]
        self.assertEqual(antisym(a), antisym(b))
        self.assertNotEqual(a, b)
        for q in (2, 3, 9, 16, 2026):
            self.assertEqual(rw.tariffs(a, q)[-3:], [1, 1, 1])
            self.assertEqual(rw.tariffs(b, q)[-3:], [1, -1, -1])

    def test_walk(self):
        u, v = map(r.energy, (rw.A, rw.B))
        h = len(u)
        exact = max(
            next(k for k in range(h) if u[(i + k) % h] != v[(j + k) % h])
            for i, j in product(range(h), repeat=2)
        )
        self.assertEqual(exact, 26)
        self.assertEqual(rw.schedule([(rw.A, 0), (rw.B, 1)])[0], exact + 1)

    def test_at_two(self):
        D, E = [antisym(r.trace(series(w, 1))) for w in ("AABBAB", "BABBAA")]
        self.assertEqual(moments(D)[1], moments(E)[1])
        self.assertEqual(cl.evaluate(D, 2), -cl.evaluate(E, 2))
        self.assertNotEqual(moments(D)[2], moments(E)[2])

    def test_positive_coordinate(self):
        for n in range(2, 36):
            d = [(1, 2), (n, -1)]
            y = cl.transformed(d)
            for x in (2, 3, 7):
                t = sum(
                    c * (x - 1) ** (2 * i) * x ** (n - i - 1) for i, c in enumerate(y)
                ) * (x * x - 1)
                self.assertEqual(
                    t, sum(c * (x ** (n + a) - x ** (n - a)) for a, c in d)
                )
                self.assertEqual(cl.evaluate(d, x), r.sign(t))

    def test_not_just_crossing_at_endpoints(self):
        w = "ABAABABBBA"
        D = antisym(r.trace(series(w, 12)))
        self.assertEqual(cl.upper(D, 3)[0], 3)
        self.assertEqual(
            [cl.evaluate(D, p, q) for p, q in ((33, 32), (9, 8), (3, 2), (2, 1))],
            [-1, 1, -1, 1],
        )
