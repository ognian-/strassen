"""Independent branch, threshold and observation tests for the two twists."""

import json
from itertools import combinations, product
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine import maskednodes as m


class TestMasked(TestCase):
    def test_orders(self):
        z = (4, 0, 0)
        s, t, u = (1, 1, 0), (1, 0, 1), (3, 0, 1)
        self.assertEqual(m.mul(s, s), (0, 0, 0))
        for a in [t, u]:
            self.assertEqual(m.mul(a, a), z)
        self.assertEqual(m.mul(s, t), m.mul(t, s))
        self.assertEqual(m.mul(s, u), m.mul(z, m.mul(u, s)))
        self.assertEqual(
            m.group(),
            [
                [-1, 4, -1, 4, 28],
                [-1, 8, -1, 8, 8],
                [-1, 8, 3, 4, 4],
                [1, 2, 1, 2, 16],
                [3, 4, -1, 8, 4],
                [3, 16, 3, 16, 4],
            ],
        )

    def test_independent_permutation(self):
        # Act on 0, infinity, 1, i, -1, -i directly on the projective line.
        for j, d, c in product(range(8), range(2), range(2)):
            image = [d, 1 - d]
            for a in range(4):
                t = -a if c else a
                if d:
                    t = 2 - t
                image.append(2 + ((t + j) % 4))
            pairs = [set(p) for p in combinations(range(6), 2)]
            self.assertEqual(
                1 + sum({image[x] for x in p} == p for p in pairs),
                m.read((j, d, c))[1],
            )

    def test_sign_addresses(self):
        result = json.loads((ARCHIVE / "maskednodes.json").read_text())["prime_check"]
        for p in [43, 67]:
            for choices in m.lifts(p):
                for x in choices:
                    left, right = (m.read(m.word(*x, a)) for a in (1, 3))
                    self.assertEqual(sum(left), sum(right))
                    self.assertEqual(
                        (left[0] - left[1]) != (right[0] - right[1]), p == 43
                    )
        addresses = []
        for p in range(7, 5001):
            if p == 11 or any(p % i == 0 for i in range(2, int(p**0.5) + 1)):
                continue
            if p % 8 == 3 and p % 5 in (2, 3) and p % 11 not in (1, 3, 4, 5, 9):
                addresses.append(p)
        self.assertEqual(addresses, result["active_primes"])

    def test_flag_prices(self):
        cells = list(product((0, 1), repeat=3))
        for k in range(4):
            for indices in combinations(range(3), k):
                safe = [
                    bits
                    for bits in cells
                    if all(bits[i] == (1, 1, 0)[i] for i in indices)
                ]
                self.assertEqual(len(safe), 8 >> k)
                self.assertIn((1, 1, 0), safe)
