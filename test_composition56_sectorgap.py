"""Small direct lifts in the original prefix cube."""

import unittest
from itertools import combinations

from composition.fiftysix.sectorgap import radii, templates, volumes
from composition.liv_pilot.punctures import cells


def placements(L, r, t):
    return [(r + i, t + i, i) for i in range(L - r)]


def comparable(x, y):
    return (x[0] <= y[0] and x[1] <= y[1] and x[2] <= y[2]) or (
        x[0] >= y[0] and x[1] >= y[1] and x[2] >= y[2]
    )


def lift(u, order):
    return tuple(u[i] for i in order)


class TestSector(unittest.TestCase):
    def test_sites(self):
        for L in range(1, 6):
            for r in range(L):
                for t in range(r + 1):
                    X = placements(L, r, t)
                    needed = volumes((L, r, t))
                    for order, lower in zip(
                        [
                            (0, 1, 2),
                            (0, 2, 1),
                            (1, 0, 2),
                            (2, 0, 1),
                            (1, 2, 0),
                            (2, 1, 0),
                        ],
                        needed,
                        strict=True,
                    ):
                        count = 0
                        for s in range(L):
                            for j in range(s + 1):
                                for o in range(1 + int(j < s)):
                                    ok = False
                                    for u in range(j, j + 1 + o):
                                        for y in placements(L, s, u):
                                            ok |= any(
                                                comparable(x, lift(y, order)) for x in X
                                            )
                                    count += ok
                        self.assertGreaterEqual(count, lower)

    def test_counts(self):
        n, need, P, mode = radii(20)
        self.assertEqual((need, P, mode[0]), (651, [193, 208, 249], 650))
        for n in range(20, 54):
            _, need, P, (score, _pattern) = radii(n)
            self.assertLess(score, need)

    def test_templates(self):
        for side in range(2, 15):
            for menu in templates():
                low = [-((b * side) // 8) for a, b in menu]
                high = [((8 - a) * side) // 8 for a, b in menu]
                active = 0
                for (x, y), *_ in cells(side):
                    z = (x - y, y, -x)
                    active += all(
                        3 * l <= p <= 3 * u
                        for p, l, u in zip(z, low, high, strict=True)
                    )
                self.assertLessEqual(active, 3 * side**2)

    def test_neighbors(self):
        for pattern in combinations(range(6), 3):
            selected = set(pattern)
            ready = [
                (i, j)
                for i in pattern
                for j in set(range(6)) - selected
                if (j - i) % 6 in (1, 5)
            ]
            self.assertTrue(
                any(i != k and j != l for (i, j), (k, l) in combinations(ready, 2))
            )
