"""Literal support and update counters on the small cubes."""

from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.fiftyfive.supportgap import boundary, costs, parity, stars, transfers


def support(h):
    return sum(
        bool(sum(int(t) * (-1) ** ((u & x).bit_count()) for x, t in enumerate(h)))
        for u in range(len(h))
    )


def swap(h, xs):
    return [(-t if x in xs else t) for x, t in enumerate(h)]


class Costs(TestCase):
    def test_literal(self):
        for k in range(3, 7):
            m = 1 << (k - 1)
            h = 1 - 2 * (parity(k)[:m] >> (k - 1))
            old, i, best, ext = stars(h)
            one = [m - support(swap(h, [j])) for j in range(m)]
            self.assertEqual((old, i), (max(one), one.index(max(one))))
            all_costs = [[], []]
            for a, b in combinations(range(k - 1), 2):
                for j in range(m):
                    xs = [j, j ^ 1 << a, j ^ 1 << b]
                    val = m - support(swap(h, xs))
                    all_costs[0].append(val)
                    if any(one[x] == old for x in xs):
                        all_costs[1].append(val)
            self.assertEqual([best[0], ext[0]], list(map(max, all_costs)))
            _, x, p, q = best
            address = [
                z ^ (m if z % m in (x, x ^ p, x ^ q) else 0) for z in range(m * 2)
            ]
            self.assertEqual(
                support([int(h[a % m]) * (-1) ** (a // m) for a in address]),
                m - best[0],
            )
            self.assertEqual(
                sum(
                    (v ^ address[z ^ (1 << j)]).bit_count()
                    for z, v in enumerate(address)
                    for j in range(k)
                ),
                2 * m * k + 4 * (3 * k - 7),
            )

    def test_slice(self):
        for a in range(9):
            b = min(
                sum((x ^ (1 << j)) not in K for x in K for j in range(3))
                for K in combinations(range(8), a)
            )
            self.assertEqual(b, boundary(3, a))

    def test_exchange(self):
        s = transfers()["labels"][1][:32]
        h = np.array([(-1) ** int(v) for v in s])
        kind, prev, _, after, (j, p) = costs(s)
        self.assertEqual(
            (kind, prev, after), ("even", support(h), support(swap(h, [j, j ^ p])))
        )
