"""Finite checks for poly_complex_atg_global.md.

Run with python -m unittest -v test_global_comparison.
"""

import unittest
from fractions import Fraction
from itertools import combinations
from math import gcd

from composition.geometry import basis
from composition.obstruction import digit, replay
from composition.panels import bits
from composition.second import second_error
from exact_linalg import Z, determinant, identity_matrix, matrix_multiply, transpose


# Work 42048, actual-valued-star-coefficients-v1.json, chambers (0, point, line)
# listed by point 1,...,7. The vertex labels of the seven lines start at 8.
STAR = (
    (9, 11, 13),
    (8, 11, 12),
    (10, 11, 14),
    (8, 9, 10),
    (9, 12, 14),
    (8, 13, 14),
    (10, 12, 13),
)


def smith(matrix):
    """Nonzero Smith factors by determinantal divisors, for small integer examples."""
    previous = 1
    factors = []
    for k in range(1, min(len(matrix), len(matrix[0])) + 1):
        divisor = 0
        for rows in combinations(matrix, k):
            for cols in combinations(range(len(matrix[0])), k):
                minor = [[row[j] for j in cols] for row in rows]
                divisor = gcd(divisor, determinant(minor, Z))
        if not divisor:
            break
        factors.append(divisor // previous)
        previous = divisor
    return tuple(factors)


def mass(factors, prime):
    """exp(P_{prime,1}) for an integer matrix at unit distance."""
    result = Fraction()
    for entry in factors:
        weight = Fraction(1)
        while entry % prime == 0:
            entry //= prime
            weight /= prime
        result += weight
    return result


def moment(matrices):
    """Sum of real loop commutators."""
    result = [[0, 0], [0, 0]]
    for a in matrices:
        left = matrix_multiply(a, transpose(a), Z)
        right = matrix_multiply(transpose(a), a, Z)
        for i, j in ((0, 0), (0, 1), (1, 0), (1, 1)):
            result[i][j] += left[i][j] - right[i][j]
    return result


class GlobalComparison(unittest.TestCase):
    def test_link_and_integral_splitting(self):
        incidence = [[int((x & y).bit_count() % 2 == 0) for y in range(1, 8)]
                     for x in range(1, 8)]
        self.assertEqual(tuple(tuple(j for j, a in enumerate(row, 8) if a)
                               for row in incidence), STAR)
        self.assertEqual(smith(incidence), (1, 1, 1, 1, 2, 2, 6))
        gram = matrix_multiply(incidence, transpose(incidence), Z)
        power = identity_matrix(7)
        for m in range(1, 5):
            power = matrix_multiply(power, gram, Z)
            a, b = 2**m, (9**m - 2**m) // 7
            self.assertEqual(power, [[a * x + b for x in row] for row in identity_matrix(7)])
            factors = smith(power)
            self.assertEqual(factors, (1,) + (a,) * 5 + (a * 9**m,))
            self.assertEqual(mass(factors, 2), 1 + Fraction(6, a))
            self.assertEqual(mass(factors, 3), 6 + Fraction(1, 9**m))
            self.assertEqual(mass(factors, 7), 7)
        inclusion = [[1] + row for row in identity_matrix(6)] + [[1] + [-1] * 6]
        self.assertEqual(smith(inclusion), (1,) * 6 + (7,))

    def test_channel_and_precision(self):
        # On diagonal inputs, each matrix unit moves one entry along a flag.
        # Work with 9 times the composite to avoid denominators at 2.
        def step(entries):
            line_values = [sum(x for x, lines in zip(entries, STAR) if j in lines)
                           for j in range(8, 15)]
            return [sum(line_values[j - 8] for j in lines) for lines in STAR]

        self.assertEqual(step([1, 0, 0, 0, 0, 0, 0]), [3, 1, 1, 1, 1, 1, 1])
        constants = [1] * 7
        differences = [row + [-1] for row in identity_matrix(6)]
        for k in range(1, 9):
            constants = step(constants)
            differences = list(map(step, differences))
            self.assertEqual(constants, [9**k] * 7)
            self.assertTrue(all(x % 2**k == 0 for row in differences for x in row))
            self.assertEqual(differences, [[2**k * x for x in row + [-1]]
                                           for row in identity_matrix(6)])

    def test_frames_and_loop_orientation(self):
        zero = [[0, 0], [0, 0]]
        for x, expected, factors in (
            ([[3, 0], [0, 3]], zero, (1,)),
            ([[0, 3], [3, 0]], [[-9, 0], [0, 9]], (1, 12)),
        ):
            frame = [x, [[4, 0], [0, -4]]]
            # Both Parseval identities after clearing denominators.
            for maps in (frame, list(map(transpose, frame))):
                stacked = maps[0] + maps[1]
                self.assertEqual(matrix_multiply(transpose(stacked), stacked, Z),
                                 [[25, 0], [0, 25]])
            blocks = [matrix_multiply(c, [[1, 0], [0, 0]], Z) for c in frame]
            self.assertEqual(moment(blocks), expected)
            self.assertEqual(smith(blocks[0] + blocks[1]), (1,))
            separated = [[row[0] for row in block] for block in blocks]
            self.assertEqual(smith(separated), factors)
        diagonal = [[2, 0], [0, 1]]
        self.assertEqual(moment([diagonal]), zero)
        self.assertEqual(moment([diagonal[::-1]]), [[-3, 0], [0, 3]])

    def test_detector_specialization(self):
        for u, factors, expected in (
            (1, (1, 324), Fraction(82, 81)),
            (3, (3, 108), Fraction(10, 27)),
            (9, (9, 36), Fraction(2, 9)),
            (0, (9, 36), Fraction(2, 9)),
        ):
            matrix = [[9, u], [0, 36]]
            self.assertEqual(determinant(matrix, Z), 324)
            self.assertEqual(smith(matrix), factors)
            self.assertEqual(mass(factors, 3), expected)

    def test_detector_first_jet(self):
        for t in range(-9, 28):
            a, b = (t - 3)**2, (t - 6)**2
            self.assertEqual(smith([[a, 9], [0, b]]), smith([[a, 0], [0, b]]))
        # Multiplication by T-6 at T=3+epsilon on the basis (1, epsilon).
        linear = [[-3, 0], [1, -3]]
        lower = matrix_multiply(linear, linear, Z)
        for u, factors, value in (
            (1, (1, 1), 2),
            (3, (3, 3), Fraction(2, 3)),
            (9, (3, 9), Fraction(4, 9)),
            (27, (3, 27), Fraction(10, 27)),
            (0, (3, 27), Fraction(10, 27)),
        ):
            jet = [[u, 0], [0, u]] + lower
            self.assertEqual(smith(jet), factors)
            self.assertEqual(mass(factors, 3), value)

    def test_detector_pullback(self):
        # Build T in the power basis modulo T^(2h) - 6 T^h + 9,
        # then change to the pairs (T^j, T^j (T^h - 3)).
        for h in (1, 3, 9):
            size = 2 * h
            t = [[int(i == j + 1) for j in range(size)] for i in range(size)]
            t[0][-1], t[h][-1] = -9, 6
            s = identity_matrix(size)
            for _ in range(h):
                s = matrix_multiply(t, s, Z)
            for i in range(size):
                s[i][i] -= 6
            lower = matrix_multiply(s, s, Z)
            change = identity_matrix(size)
            expected = identity_matrix(size)
            for j in range(h):
                change[j][j+h] = -3
                expected[j][j] = expected[j+h][j+h] = 9
                expected[j+h][j] = -6
            self.assertEqual(determinant(change, Z), 1)
            self.assertEqual(matrix_multiply(lower, change, Z),
                             matrix_multiply(change, expected, Z))

    def test_root_tower_first_layer(self):
        # Valuations use v_3(3)=1. Check both the single power equation
        # and the differential of t_n^3=t_{n-1}.
        previous = Fraction(0)
        for n in range(1, 11):
            v = Fraction(1, 3**n)
            derivative = previous - 1 - 2 * v
            self.assertEqual(derivative, -n - (3**n - 1) * v)
            self.assertLess(derivative + n, 0)
            self.assertGreaterEqual(derivative + n + 1, 0)
            previous = derivative

    def test_campaign_three_augmented_ranks(self):
        shape = (3, 4, 3)
        for label, recipe, expected, count in (
            (10001720585, ((1,4,3), (1,11,5), (3,14,6), (5,13,6), (7,12,5), (7,15,2)),
             (26, 27, 1), 2),
            (10001978130, ((1,2,5), (3,6,3), (5,3,5), (6,7,6), (7,5,7), (7,10,1)),
             (25, 25, 1), 1),
        ):
            target = bits(shape, label)
            q, at = second_error(shape, recipe, target, fixed=True, signs=True)
            self.assertEqual(1 << len(q.linear), count)
            for i in range(count):
                terms = at(i)
                system = digit(shape, terms, target, precision=2, fixed=True)
                columns = [sum(1 << j for j in col) for col in system.columns]
                error = sum(1 << j for j, (a, b) in enumerate(zip(target, replay(shape, terms)))
                            if (a - b) % 8)
                self.assertEqual((len(basis(columns)), len(basis(columns + [error])),
                                  len(basis([error]))), expected)


if __name__ == "__main__":
    unittest.main()
