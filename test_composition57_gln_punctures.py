"""Independent matrix congruence and small ring tests for the common frame."""

import unittest
from itertools import combinations, product
from math import gcd
from random import Random

from composition.lvii_pilot.gln import punctures as p


def losses(P, rs, l):
    a, b, c, d = P
    for x, y, h, q in rs:
        u, v, w, z = -x * y, x * x, -y * y, x * y
        yield h + min(
            p.ordp(r, l)
            for r in (
                u * a + v * c - q * (a * u + b * w),
                u * b + v * d - q * (a * v + b * z),
                w * a + z * c - q * (c * u + d * w),
                w * b + z * d - q * (c * v + d * z),
            )
        )


def brute(rs, l, k):
    total = units = 0
    best = 2 * k
    for M in product(range(l**k), repeat=4):
        if min(losses(M, rs, l)) < k:
            continue
        total += 1
        a, b, c, d = M
        det = a * d - b * c
        if det % l:
            units += 1
        # Perturb one entry by a multiple of l^k or two diagonal entries.
        best = min(best, p.ordp(det, l), k + min(p.ordp(x, l) for x in M))
    info = p.inventory(rs, l, k)
    return (total, units, best), (info["all"], info["invertible"], info["minimum"])


class PunctureTests(unittest.TestCase):
    def test_exact_places(self):
        for k in (1, 2, 3, 4):
            for r in (p.punctures(3)[:2], p.punctures(3)):
                x, y = brute(r, 2, k)
                self.assertEqual(x, y)
        for l, k in ((2, 3), (3, 2), (5, 1)):
            for r in (
                [(0, -1, 4, 1)],
                [(1, 0, 0, l + 1)],
                [(-2, 1, 1, 1), (3, -5, 0, 2 * l + 1), (1, 1, 2, 1)],
                [(1, 0, 0, 1), (1, l, 0, 1 + l), (1, l * l, 0, l * l - 1)],
                [(1, 0, 0, 1), (1, 1, 1, l - 1), (0, 1, 1, 2 * l - 1)],
                [(1, 0, 0, 1), (1, 0, 0, 2 * l - 1)],
            ):
                x, y = brute(r, l, k)
                self.assertEqual(x, y)

    def test_compression(self):
        rng = Random(7523)
        vec = [(x, y) for x, y in product(range(-4, 6), repeat=2) if gcd(x, y) == 1]
        for l in (2, 3, 5, 7):
            for _ in range(40):
                R = [
                    (
                        *rng.choice(vec),
                        rng.randrange(6),
                        l * rng.randrange(9) + rng.randrange(1, l),
                    )
                    for _ in range(12)
                ]
                C = [R[i] for i in p.compress(R, l)]
                self.assertLessEqual(len(C), 3)
                for k in (1, 3, 8):
                    self.assertEqual(p.inventory(R, l, k), p.inventory(C, l, k))
                for _ in range(7):
                    P = [rng.randint(-90, 94) for _ in range(4)]
                    self.assertEqual(min(losses(P, C, l)), min(losses(P, R, l)))

    def test_three_needed(self):
        R = p.punctures(3)
        self.assertEqual(len(p.compress(R, 2)), 3)
        for v in combinations(R, 2):
            self.assertGreater(p.inventory(v, 2, 4)["invertible"], 0)
        self.assertFalse(p.inventory(R, 2, 3)["invertible"])

    def test_clusters(self):
        for l in (2, 3, 5):
            H = [
                (1, 0),
                (0, 1),
                (1, 1),
                (1, l),
                (1, 1 + l),
                (l * l, 1),
                (l, 1),
                (1, l**3),
            ]
            for q in (2, 3, 7, 9, 17, 31, 63):
                if q % l == 0:
                    continue
                for V in combinations(H, 4):
                    R = [(x, y, 0, q) for x, y in V]
                    r, d, t = p.geometry(V, q, l)
                    self.assertLessEqual(r, d)
                    for k in range(1, 7):
                        self.assertEqual(
                            bool(p.inventory(R, l, k)["invertible"]), k <= t
                        )


if __name__ == "__main__":
    unittest.main()
