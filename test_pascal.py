"""Finite controls for the Pascal simplex comparison."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, factorial, prod
import os
import unittest

from composition.geometry import basis, indices, multiply
from composition.lift import coefficients, support
from composition.panels import bits
from composition.pascal import (Probe, _signings, linear_product, observe, order_marks,
                                probe, restore, two_by_two)
from composition.recovery import sources
from composition.search import minimum_recipes
from exact_linalg import Z, identity_matrix, matrix_multiply, rational_rank, transpose


class SimplexTests(unittest.TestCase):
    def test_quadric_class_coordinates(self):
        # A matrix column is the image of one generator. Work in a^(d-j)b^j order.
        def power(matrix, d):
            x, y = transpose(matrix)
            columns = []
            for j in range(d + 1):
                values = linear_product([x]*(d-j) + [y]*j)
                columns.append([values[d-i, i] for i in range(d + 1)])
            return transpose(columns)

        for d in range(1, 8):
            h = power([[1, 1], [1, -1]], d)
            left = power([[1, 0], [1, -1]], d)
            right = power([[1, -1], [0, 1]], d)
            diagonal = identity_matrix(d+1)
            for i in range(d+1):
                diagonal[i][i] = 2**i
            self.assertEqual(matrix_multiply(left, matrix_multiply(h, right, Z), Z), diagonal)
            for i, j in product(range(d+1), repeat=2):
                gram = sum(Fraction(h[r][i]*h[r][j], comb(d, r)) for r in range(d+1))
                self.assertEqual(gram, Fraction(2**d, comb(d, i)) if i == j else 0)

    def test_assignment_sums(self):
        for d, k in product(range(1, 6), range(1, 5)):
            coefficients = linear_product([[1]*k]*d)
            self.assertEqual(len(coefficients), comb(d+k-1, d))
            self.assertEqual(sum(coefficients.values()), k**d)
            for alpha, m in coefficients.items():
                self.assertEqual(m * prod(map(factorial, alpha)), factorial(d))
            x = tuple(range(-1, k-1))
            self.assertEqual(sum(m * prod(a**(2*b) for a, b in zip(x, alpha))
                                 for alpha, m in coefficients.items()), sum(a*a for a in x)**d)
        # Reproduce Theory 134 by a recurrence and by direct ordered assignments.
        rows = ((1, 2, 3), (2, 1, 4), (3, 5, 1))
        expected = Counter()
        for word in product(range(3), repeat=3):
            alpha = tuple(word.count(i) for i in range(3))
            expected[alpha] += prod(row[i] for row, i in zip(rows, word))
        self.assertEqual(linear_product(rows), expected)
        self.assertEqual(sum(expected.values()), 378)
        self.assertEqual(linear_product([[1, 1], [1, -1]]), {(2, 0): 1, (1, 1): 0, (0, 2): -1})

    def test_join_cycles_lost_to_coefficients(self):
        # Top boundary rows are indexed by a missing slot and the remaining word.
        for k, d in ((3, 2), (4, 2), (2, 3), (3, 3), (3, 4)):
            words = list(product(range(k), repeat=d))
            boundary = [[int(w[:i] + w[i+1:] == face) * (-1)**i for w in words]
                        for i in range(d) for face in product(range(k), repeat=d-1)]
            square = [[int(tuple(sorted(w)) == alpha) for w in words]
                      for alpha in sorted({tuple(sorted(w)) for w in words})]
            self.assertEqual(k**d - rational_rank(boundary), (k-1)**d)
            self.assertEqual(k**d - rational_rank(boundary + square),
                             (k-1)**d - comb(k+d-2, d))

    def test_sparse_reconstruction(self):
        # Every directed 3 by 3 support, including loops and disconnected cases.
        for mask in range(1 << 9):
            arcs = [divmod(i, 3) for i in indices(mask)]
            entries = {(i, j): 5*i - 3*j + 2 for i, j in arcs}
            square, rows = observe(entries)
            marked = {e: entries[e] for e in order_marks(arcs)}
            self.assertEqual(restore(arcs, square, rows, marked), entries)
            # Direct rank, without using the forest construction.
            columns = [(1 << i) | (1 << (3 + 3*min(i, j) + max(i, j))) for i, j in arcs]
            self.assertEqual(len(marked), len(columns) - len(basis(columns)))
            with self.assertRaises(ValueError):
                restore(arcs, square, {**rows, 3: 1}, marked)

    def test_cycle_and_euclidean_energy(self):
        triangle = {(i, j): 1 if (j-i) % 3 == 1 else -1
                    for i, j in product(range(3), repeat=2) if i != j}
        square, rows = observe(triangle)
        self.assertFalse(any(square.values()) or any(rows.values()))
        self.assertEqual(order_marks(triangle), ((1, 2),))
        with self.assertRaises(ValueError):
            restore(triangle, square, rows, {})
        self.assertEqual(restore(triangle, square, rows, {(1, 2): 1}), triangle)
        for entries in (triangle, {(0, 0): 3, (0, 1): -1, (1, 0): 6, (2, 1): 4}):
            energy = 0
            for (i, j), s in observe(entries)[0].items():
                f = entries.get((i, j), 0) - entries.get((j, i), 0)
                energy += 2*s*s if i == j else s*s + f*f
            self.assertEqual(energy, 2*sum(v*v for v in entries.values()))


class SignedTests(unittest.TestCase):
    def test_square_census(self):
        panel = two_by_two()
        self.assertEqual(sum(panel.values()), 36)
        cycles = Counter()
        for row, count in panel.items():
            cycles[row.cycles] += count
            self.assertEqual(row.exact[1:], (8, 8))
        self.assertEqual(cycles, {0: 28, 1: 4, 2: 2, 3: 2})
        for field, counts in (("mod4", (3136, 304, 288)), ("exact", (872, 288, 288))):
            self.assertEqual(tuple(sum(n * getattr(p, field)[i] for p, n in panel.items())
                                   for i in range(3)), counts)

    def test_signing_completeness(self):
        # Independently build the mod-four system as bit rows, by occurrence.
        # Each signed visit contributes 1 minus twice the XOR of its factor signs.
        shape = (4,)*3
        target = bits(shape, multiply(2))
        for recipe in minimum_recipes(shape, multiply(2), 7):
            variables = {}
            rows, offset = Counter(), Counter()
            for h, masks in enumerate(recipe):
                for i, j, o in product(*map(indices, masks)):
                    key = (o, min(i, j), max(i, j))
                    offset[key] += 1
                    for leg, x in enumerate((i, j, o)):
                        if leg < 2 and x == min(indices(masks[leg])):
                            continue
                        bit = variables.setdefault((h, leg, x), len(variables))
                        rows[key] ^= 1 << bit
            for i, j, o in product(range(4), repeat=3):
                offset[o, min(i, j), max(i, j)] -= target[16*i + 4*j + o]
            expected = 1 << (len(variables) - len(basis(rows.values())))
            seen = set()
            for terms, _ in _signings(2, recipe):
                self.assertEqual(tuple(map(support, terms)), tuple(recipe))
                signs = sum(1 << b for (h, leg, x), b in variables.items() if terms[h][leg][x] < 0)
                self.assertTrue(all((v - 2*(rows[key] & signs).bit_count()) % 4 == 0
                                    for key, v in offset.items()))
                seen.add(signs)
            self.assertEqual(len(seen), expected)

    def test_false_square(self):
        # This seven-product formula agrees on all squares but fails on A != B.
        terms = (
            ((0,1,0,0), (0,1,0,1), (-1,1,-1,-1)),
            ((1,-1,0,0), (0,1,0,0), (0,1,0,0)),
            ((0,0,1,0), (1,1,1,1), (1,0,1,0)),
            ((1,0,-1,0), (1,0,0,0), (1,0,0,0)),
            ((0,1,-1,0), (0,1,1,1), (1,0,1,1)),
            ((0,1,0,-1), (0,0,1,0), (0,0,-1,1)),
            ((0,0,1,1), (0,0,1,1), (0,0,0,1)),
        )
        output = coefficients((4,)*3, terms)
        self.assertEqual({i: a-b for i, (a, b) in enumerate(zip(output, bits((4,)*3, multiply(2))))
                          if a != b}, {27: 2, 39: -2})

    def test_block26(self):
        _, scheme = next(sources())
        result = probe(3, [support(t.factors) for t in scheme.terms])
        self.assertEqual(result, Probe(2, 0, (32, 8, 8), (20, 8, 8)))

    @unittest.skipUnless(os.getenv("COMPOSITION_CACHE"), "optional verified JKU cache")
    def test_imported(self):
        expected = {
            "courtois-bard-hulme": Probe(7, 0, (1024, 256, 256), (448, 256, 256)),
            "laderman": Probe(9, 0, (4096,)*3, (4096,)*3),
            "oh-kim-moon": Probe(26, 6, (1024, 128, 128), (256, 128, 128)),
            "smirnov": Probe(6, 0, (4096, 512, 512), (1920, 512, 512)),
        }
        got = {name: probe(3, [support(t.factors) for t in scheme.terms])
               for name, scheme in sources(os.environ["COMPOSITION_CACHE"]) if name != "block26"}
        self.assertEqual(got, expected)
