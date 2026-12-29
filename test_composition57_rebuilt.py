"""Independent controls on nearby windows and the price of a lost address."""

from itertools import permutations
from unittest import TestCase

from composition.fiftyseven.replacing import distances, individual
from composition.fiftysix.readback import moves


class Windows(TestCase):
    def test_calendar(self):
        for frozen in (True, False):
            for n in (2, 3):
                reached = {}
                for order in permutations(range(2 * n)):
                    if frozen and max(order[:n]) >= n:
                        continue
                    length = sum(
                        x > y for i, x in enumerate(order) for y in order[i + 1 :]
                    )
                    for k in range(2 * n):
                        v = sum(1 << (order[(k + i) % (2 * n)]) for i in range(n))
                        reached[v] = min(length, reached.get(v, 20))
                self.assertEqual(distances(n, frozen), reached)

    def test_paths(self):
        order = [1, 0, 6, 4, 3, 5, 2, 7, 11, 12, 8, 15, 10, 13, 9, 14]
        for frozen in (True, False):
            d = distances(8, frozen)
            for i, r in enumerate(sorted(d)):
                if i % 131:
                    continue
                mask = sum(((r >> j) & 1) << v for j, v in enumerate(order))
                self.assertEqual(moves(order, mask, frozen)[0], d[r])

    def test_scalar_lift(self):
        for d in (41, 64):
            for x in range(1, d):
                g = [13, -17, d * 3 + 1]
                f = [y * x % d for y in g]
                a = individual(d, f, g, x)
                prices = []
                for i in range(-4, 5):
                    z = x + d * i
                    y = [(u - z * v) // d for u, v in zip(f, g, strict=True)] + [z]
                    prices.append((max(map(abs, y)), sum(map(abs, y))))
                self.assertEqual(a[:2], min(prices))
