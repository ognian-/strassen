"""Independent finite phase and sign checks for the two-point experiment."""

import unittest
from fractions import Fraction as Q
from itertools import combinations, product

from composition.lvii_pilot.gln import cup as c


def discrete(n, edges, order):
    """Compare every pair of inputs after removing one common phase."""

    def cos(t):
        j = t % order
        return min(j, order - j)

    E = [(i, j, (a * order).numerator) for i, j, a in edges]
    assert all((a * order).denominator == 1 for _, _, a in edges)
    values = [
        tuple(cos(x[j] - x[i] + k) for i, j, k in E)
        for s in product(range(order), repeat=n - 1)
        for x in [(0, *s)]
    ]
    return min(sum(u != v for u, v in zip(a, b)) for a, b in combinations(values, 2))


class CupTest(unittest.TestCase):
    def test_self_pairs(self):
        for e in range(10):
            for fixed in (True, False):
                self.assertEqual(c.price(1, e + 1, fixed), 0)
                self.assertEqual(c.panel(1, e + 1, fixed), [])
        with self.assertRaises(ValueError):
            c.panel(2, 0)

    def test_phase_shift(self):
        for e in range(4):
            self.assertEqual(c.price(2, e + 1), 2 + e)
            self.assertEqual(c.price(2, e + 1, True), 2 + 2 * e)
        for n in range(3, 10):
            for fixed in (False, True):
                self.assertEqual(c.price(n, 1, fixed), 2 * n - 2)
                self.assertEqual(c.price(n, 2, fixed), 2 * n)
            self.assertEqual(c.price(n, 3), 3 * n - 1)
            self.assertEqual(c.price(n, 3, True), 3 * n + (n % 2))

    def test_full_inputs(self):
        for n in (2, 3):
            for k in range(1, 5):
                for fixed in (False, True):
                    E = c.panel(n, k, fixed)
                    t = max(a.denominator for _, _, a in E)
                    self.assertEqual(
                        discrete(
                            n,
                            E,
                            4 * t
                            if n == 2
                            else (12 if k in (3, 4) and not fixed else 8),
                        ),
                        k,
                    )

    def test_four_cycle(self):
        for a, w in [(Q(0), 0), (Q(1, 4), 1)]:
            E = c.bridge(a)
            self.assertEqual(discrete(4, E, 4), w)
            self.assertEqual(c.obstruction(4, E) is None, w == 1)

    def test_arbitrary_deletions(self):
        # A quarter shift has repeated comparison rights only in the
        # restricted model. Deleting any one read here leaves a full panel.
        E = c.panel(5, 2)
        for i in range(len(E)):
            self.assertIsNone(c.obstruction(5, E[:i] + E[i + 1 :]))
        self.assertIsNotNone(c.obstruction(5, E[1:3] + E[4:]))

    def test_volume_sign(self):
        # Standard complex 2-form on C^4. Each block gives one unit.
        def cup(u, v):
            return sum(u[i] * v[i + 1] - u[i + 1] * v[i] for i in (0, 2))

        u = ((1, 0, 0, 0), (0, 1j, 0, 0))
        v = ((0, 0, 1, 0), (0, 0, 0, 1))
        for c0 in [1, 1j, -1, -1j]:
            t = (v[0], tuple(c0 * z for z in v[1]))
            for sign in (-1, 1):
                delta = -4 * sum(
                    (sign * cup(u[i], u[j]).conjugate() * cup(t[i], t[j])).real
                    for i, j in product(range(2), repeat=2)
                )
                self.assertEqual(delta, -8 * sign * (-1j * c0).real)
