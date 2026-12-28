from itertools import product
from unittest import TestCase

from composition.fiftysix import centralcut as c


class MeridianTest(TestCase):
    def test_graph(self):
        a, b, d = [c.spelling(z) for z in ("ABCDEFDBFA", "ABFDBCDEFA", "ABCDBFDEFA")]
        self.assertEqual(a[0], b[0])
        self.assertEqual(d[0], b[0])
        self.assertEqual([x[1] for x in (a, b, d)], [c.X, c.Y, c.p.Z])

    def test_pure_shifts(self):
        words = [c.based(q) for q in range(-3, 4)]
        self.assertEqual(len({c.p.P.conjugacy(w) for w in words}), 7)
        for word in words:
            for i in range(len(word)):
                self.assertEqual(c.signed(word[i:] + word[:i]), c.signed(word))
        for g in (c.BETA, c.p.inverse(c.BETA), (1, 1), (2, -3, -3, -2), (-2, -2)):
            shifts = {
                tuple(a - b for a, b in zip(c.signed(c.p.motion(w, g)), c.signed(w)))
                for w in words
            }
            self.assertEqual(len(shifts), 1)
            if g == c.BETA:
                self.assertEqual(shifts, {(-1, -1)})

    def test_counts(self):
        for size in range(1, 6):
            seen = set()
            for code in product("xy", repeat=size):
                w = sum((c.X if j == "x" else c.P for j in code), ())
                seen.add(c.p.P.conjugacy(w))
                if "y" in code:
                    continue
                self.assertEqual(c.signed(w), [0, code.count("x")])
                self.assertEqual(c.signed(c.p.motion(w, c.BETA)), [-code.count("x"), 0])
            self.assertEqual(len(seen), [2, 3, 4, 6, 8][size - 1])

    def test_overlap(self):
        for q in range(-3, 4):
            self.assertEqual([r[-1] for r in c.chart(q)["overlap"]], [1, 1 + q % 2])
        for w in (c.X, c.Y):
            self.assertTrue(c.t.automorphism(c.frame(w)))
            self.assertEqual(c.frame(w + w), c.t.I)
        self.assertNotEqual(c.frame(c.X), c.frame(c.Y))
