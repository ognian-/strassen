from functools import cache
from itertools import product
from unittest import TestCase

from composition.fiftyfive.distant import eligible, label, partitions, pos, weights
from composition.fiftyfour.common import past
from composition.liv_pilot.shells import index


class Distant(TestCase):
    def test_infinite_codes(self):
        for r in range(3, 14):
            steps = [
                (x, y)
                for x, y in product(range(-r, r + 1), repeat=2)
                if max(abs(x), abs(y)) == r
            ]
            for d0 in range(-10 * r, 10 * r + 1):
                for h0 in (-3 * r, 0, r + 1):
                    x, y = pos(d0, h0)
                    names = set()
                    inner = set()
                    for a, b in steps:
                        h = max(x + a, y + b)
                        d = d0 + b - a
                        if (h, d) <= (h0, d0):
                            continue
                        q = label(r, d, h, True)
                        self.assertNotIn(q, names)
                        names.add(q)
                        if r < 5 and -r - 1 <= d < 3 * r:
                            q = label(r, d, h, False)
                            self.assertNotIn(q, inner)
                            inner.add(q)

    def test_independent(self):
        for r, n, price, baseline in [(3, 62, 25, 4), (4, 138, 39, 7)]:
            v = list(weights(r, baseline))
            self.assertEqual(len(v), n)
            P = [(h + r + 1 - max(d, 0), h + r + 1 + min(d, 0)) for d, h, w in v]
            self.assertEqual(max(max(map(abs, p)) for p in P), [10, 15][r - 3])
            # Generate every conflict by scanning the physical board.
            R = max(max(map(abs, p)) for p in P)
            supports = [0] * n
            for x, y in product(range(-R, R + 1), repeat=2):
                k = index(x, y)
                J = [
                    j
                    for j, (a, b) in enumerate(P)
                    if max(abs(a - x), abs(b - y)) == r and k < index(a, b)
                ]
                mask = sum(1 << j for j in J)
                for j in J:
                    supports[j] |= mask
            self.assertTrue(all(supports))
            self.assertEqual(sum(q[2] for q in v), (price - 1) * baseline + 1)

            @cache
            def rec(U, v=v, supports=supports):
                if not U:
                    return 0
                low = U & -U
                i = low.bit_length() - 1
                return max(rec(U ^ low), v[i][2] + rec(U & ~supports[i]))

            self.assertEqual(rec((1 << n) - 1), baseline)

    def test_classes(self):
        self.assertEqual(len(eligible()), 9)
        self.assertEqual(sum(1 for _ in partitions(12)), 77)
        rows = past(55, "distant")[1]["permutations"]
        self.assertEqual(sum(q[1] for q in rows), 1667)
        self.assertEqual(sum(q[2] for q in rows), 34563411)
