"""Checks of the Pascal height, angle, Gamma and Work2 comparison."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial
import unittest

from composition.geometry import indices, multiply
from composition.pascal import _readings, _signings, linear_product, observe, order_marks
from composition.pascal_routes import (
    CENTRE, CHOSEN_CHORDS, CONTRACT, STRATUM, TRANSPORT, contract, flow, gamma_pairing,
    matching, pairing, read_column, skew, work2_loops,
)
from composition.search import minimum_recipes
from exact_linalg import Z, determinant


def product_moment(word, shape):
    """Integrate a monomial under independent shape-alpha, unit-rate Gamma laws."""
    value, seen = Fraction(1), Counter()
    for i in word:
        value *= shape + seen[i]
        seen[i] += 1
    return value


class HeightAndAngles(unittest.TestCase):
    def test_equal_fan_and_self_product(self):
        for k in range(2, 6):
            for h in range(1, 4):
                terms = linear_product([[1]*k]*h)
                square = Counter()
                for (u, a), (v, b) in product(terms.items(), repeat=2):
                    square[tuple(i+j for i, j in zip(u, v))] += a*b
                self.assertEqual(square, linear_product([[1]*k]*(2*h)))
                self.assertEqual(sum(square.values()), k**(2*h))
                self.assertEqual(len(terms), comb(h+k-1, h))
                # Dirichlet integral in the first k-1 coordinates.
                for exponent, m in terms.items():
                    integral = Fraction(m, factorial(h+k-1))
                    for a in exponent:
                        integral *= factorial(a)
                    self.assertEqual(integral, Fraction(1, factorial(k-1)*len(terms)))

    def test_gamma_by_independent_monomial_integration(self):
        cycles = [flow((0, 1, 2)), flow((1, 0, 3))]
        k = 4
        for a in (Fraction(1, 2), Fraction(2)):
            for h in (2, 3, 4):
                # Integrate S(X)^(2h-4) * (X^t Z Y) * (X^t W Y) directly.
                extra = Counter(tuple(sorted(w)) for w in product(range(k), repeat=2*h-4))
                for z, w in product(cycles, repeat=2):
                    total = Fraction()
                    for (i, j), x in skew(z).items():
                        for (m, n), y in skew(w).items():
                            for word, count in extra.items():
                                total += (x*y*count * product_moment((i, m)+word, a)
                                          * product_moment((j, n), a))
                    self.assertEqual(total, gamma_pairing(z, w, k, a, h))
                    radial = product_moment([0]*(2*h-2), k*a)*product_moment([0]*2, k*a)
                    self.assertEqual(total/radial, gamma_pairing(z, w, k, a, h, normalized=True))

    def test_projected_steps(self):
        for k in range(2, 10):
            # Multiply the tangent projection by k to keep its coordinates integral.
            vectors = [[k*(i == j)-1 for i in range(k)] for j in range(k)]
            for i, j in product(range(k), repeat=2):
                dot = sum(a*b for a, b in zip(vectors[i], vectors[j]))
                self.assertEqual(dot, k*(k-1) if i == j else -k)


class MarkedRoutes(unittest.TestCase):
    def setUp(self):
        self.loops = work2_loops()
        self.cycles = {label: flow(loop) for label, loop in self.loops.items()}
        self.edges = sorted(set().union(*self.cycles.values()))

    def test_work2_lattice_and_quotient(self):
        self.assertEqual(set().union(*self.edges), set(range(41)))
        self.assertEqual(len(self.edges), 54)
        arcs = self.edges + [(j, i) for i, j in self.edges]
        chords = order_marks(arcs)
        self.assertEqual(len(chords), 14)
        # Work 2507 orders its columns by transport ID.
        minor = [[self.cycles[t].get(e, 0) for t in sorted(self.cycles)] for e in chords]
        self.assertEqual(determinant(minor, Z), -1)
        self.assertEqual(tuple(map(self.edges.index, chords[:4])), CHOSEN_CHORDS)
        self.assertEqual([[t for t, z in self.cycles.items() if z.get(e)] for e in chords[:4]],
                         [[561], [519], [49], [100]])
        # Edge 43 is contracted. Its cochain differs from edge 31 by a coboundary.
        branch = {3, 17, 30}
        for e, (i, j) in enumerate(self.edges):
            self.assertEqual((j in branch) - (i in branch), (e == 43) - (e == 31))
        for i, cycle in enumerate(self.cycles.values(), 1):
            self.assertEqual(read_column(cycle, {CENTRE}).get(i+14), 1)
            square, rows = observe(skew(cycle))
            self.assertFalse(any(square.values()) or any(rows.values()))

    def test_tree_contraction_and_angles(self):
        collapsed = {(i, j) for i, j in self.edges if {i, j} <= CONTRACT}
        self.assertEqual(collapsed, {(0, 29)} | {(29, j) for j in range(30, 41)})
        triangles = {t: flow(contract(loop)) for t, loop in self.loops.items()}
        for i, t in enumerate(TRANSPORT, 1):
            self.assertEqual(triangles[t], flow((CENTRE, i, i+14)))
        for s, t in product(TRANSPORT, repeat=2):
            expected = 4 if s == t else int({s, t} <= {49, 519, 561})
            self.assertEqual(pairing(self.cycles[s], self.cycles[t]), expected)
            self.assertEqual(pairing(triangles[s], triangles[t]), 3 if s == t else 0)

    def test_transported_marks(self):
        table = matching()
        self.assertEqual(set(table), set(TRANSPORT))
        self.assertEqual(len(set(table.values())), 14)
        self.assertEqual(Counter(t.output for t in table.values()), {0: 3, 1: 4, 2: 4, 3: 3})
        self.assertEqual({t.vertices for t in table.values()}, set(combinations(range(4), 3)))
        for i, (t, block) in enumerate(zip(TRANSPORT, STRATUM), 1):
            triangle = table[t]
            self.assertEqual(triangle.block, block)
            root, a, b = triangle.rooted({0, 1})
            vertex_map = {CENTRE: root, i: a, i+14: b}
            pushed = flow(tuple(vertex_map[v] for v in contract(self.loops[t])))
            self.assertEqual(pushed, flow((root, a, b)))
            col = read_column(pushed, {0, 1})
            self.assertEqual(col, {a: -1, b: 1} if root in {0, 1} else {a: 1, b: -1})
        good = [m for m in range(16)
                if all(read_column(flow(t.vertices), set(indices(m))) for t in table.values())]
        self.assertEqual(good, [3, 5, 6, 9, 10, 12])

    def test_remaining_mod_four_errors(self):
        failed = Counter()
        for recipe in minimum_recipes((4,)*3, multiply(2), 7):
            for _, error in _signings(2, recipe):
                _, rows = _readings(error, 4)
                if any(v % 4 for v in rows.values()) or not any(v % 4 for v in error.values()):
                    continue
                _, marked = _readings({cell: x for cell, x in error.items() if cell//4 % 4 < 2}, 4)
                self.assertTrue(any(x % 4 for x in marked.values()))
                failed[recipe] += 1
        self.assertEqual(sorted(failed.values()), [8, 8])


if __name__ == "__main__":
    unittest.main()
