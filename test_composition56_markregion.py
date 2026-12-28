import unittest

from composition.fiftysix.markregion import bounds, evaluate, rays


class Wedges(unittest.TestCase):
    def test_radius(self):
        self.assertEqual(bounds(2), (7, 5))
        self.assertEqual(bounds(1), (5, 3))
        V = rays(17, 11)
        self.assertEqual(len(V), len(set(V)))
        for (x, y), (a, b) in zip(V, V[1:] + V[:1], strict=True):
            self.assertGreater(x * b - y * a, 0)

    def test_fees(self):
        for x, y in [(0, 0), (1, 3), (-1, 4), (-3, -8), (9, -11)]:
            s, v = evaluate(x, y, 17, 11)
            u, r, l, w, c, d, e, f = v
            self.assertGreater(l + r - u - w, 0)
            self.assertEqual(d + e - c - f, 0)
            self.assertGreaterEqual(f, 900 * s)
