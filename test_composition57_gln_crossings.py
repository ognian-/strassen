"""Independent finite controls for positive and signed crossings."""

import unittest
from itertools import product

from composition.lvii_pilot.gln import crossings as x


def options(k, b):
    # independently choose counts on direct, via-left, via-right and menu
    for direct in range(b + 1):
        for left in range(k - direct + 1):
            for right in range(k - direct - left + 1):
                yield left, right, k - direct - left - right


def best_price(k, b):
    costs = []
    for (a, c, i), (p, q, j) in product(options(k, b), repeat=2):
        ab, bc, cd, da = a + p, a + q, c + q, c + p
        lo = max(ab - b, cd - b, 0)
        hi = min(k + b - bc, k + b - da, k)
        if lo <= hi:
            costs.append(i + j)
    return min(costs)


class CrossingTests(unittest.TestCase):
    def test_routes(self):
        for k in range(1, 8):
            for b in range(k + 1):
                self.assertEqual(best_price(k, b), x.costs(k, b))
        for bad in ((0, 0), (1, -1), (3, 4)):
            with self.assertRaises(ValueError):
                x.costs(*bad)

    def test_saturated(self):
        for b in range(1, 9):
            k = 4 * b
            self.assertEqual(x.rank_bound(k, b), 1 << (2 * k))
            self.assertEqual(x.costs(k, b), b % 2)
        self.assertEqual(x.evaluate(4, 1)[3:], [256, 2, 128])
        self.assertEqual(x.evaluate(4, 2)[3:], [256, 1, 256])

    def test_wire_fault(self):
        split = list(x.schedule(5, 1))
        x.axes(split)
        split[4] += 1
        with self.assertRaises(AssertionError):
            x.axes(split)

    def test_signed(self):
        rows = x.signed()["terms"]
        # The two grouped matrices really have rank one on their own cuts.
        for index, order in [(-2, (0, 1, 2, 3)), (-1, (0, 3, 2, 1))]:
            m = {tuple(t[i] for i in order): t[index] for t in rows}
            self.assertTrue(any(m.values()))
            for a, b, c, d in product(product(range(2), repeat=2), repeat=4):
                self.assertEqual(m[a + c] * m[b + d], m[a + d] * m[b + c])
        dot = sum(t[-2] * t[-1] for t in rows)
        self.assertEqual(-2 * dot, 4**2 // (1 + 1) - 4)
        self.assertTrue(any(t[-2] < 0 and t[-1] > 0 for t in rows))


if __name__ == "__main__":
    unittest.main()
