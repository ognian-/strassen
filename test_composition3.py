"""Cross-checks for the geometric and arithmetic parts of Campaign III."""
from itertools import combinations
import os
from random import Random
import shutil
import unittest

from finite_normal_form import FORMAT_222, GF2, declared_orbit_rows
from brent import strassen_decomposition

from composition.geometry import basis, multiply, span
from composition.lift import coefficients, lift, support
from composition.obstruction import compare, digit, replay
from composition.optimize import (best_edit, eligible, linear_cost, linear_weight,
                                  optimize, panel, selected_windows)
from composition.panels import bits, cut_rank
from composition.planes import PlaneStats, three_keys
from composition.rectangular import (SHAPES, census, integer_minimum, oracle,
                                     recover_thirds, signed_extra, tables)
from composition.recovery import SHAPE, TARGET, deletion_sets, sources
from composition.search import complete, minimum_recipes
from composition.second import Quadratic, fixed_exception, second_error, sign_test

RECT = (3, 4, 3)
FIRST = ((1, 4, 3), (1, 11, 5), (3, 14, 6), (5, 13, 6), (7, 12, 5), (7, 15, 2))
SECOND = ((1, 2, 5), (3, 6, 3), (5, 3, 5), (6, 7, 6), (7, 5, 7), (7, 10, 1))


class CompilerTests(unittest.TestCase):
    def test_partial_planes_against_all_subspaces(self):
        rng = Random(31)
        spaces = {frozenset(span(triple)[1:]) for triple in combinations(range(1, 16), 3)
                  if len(basis(triple)) == 3}
        for _ in range(50):
            buckets = {i: [0]*rng.randrange(4) for i in range(1, 16)}
            occupied = {i for i in buckets if buckets[i]}
            need = rng.randrange(3, 18)
            expected = {plane for plane in spaces
                        if len(basis(plane & occupied)) == 3
                        and sum(len(buckets[x]) for x in plane) >= need}
            found = list(three_keys(buckets, need, PlaneStats()))
            self.assertEqual(len(found), len(expected))
            self.assertEqual(set(map(frozenset, found)), expected)

    def test_three_dimensional_closure(self):
        shape, target = (4,)*3, multiply(2)
        recipes = list(minimum_recipes(shape, target, 7))
        self.assertEqual(len(recipes), 36)
        self.assertEqual(set(recipes), set(declared_orbit_rows(strassen_decomposition(GF2),
                                                              FORMAT_222)))
        self.assertEqual(complete(shape, target, 7, max_slack=3, dictionary=recipes[-1]),
                         recipes[-1])
        self.assertIsNone(complete(shape, 10932295209482665981, 7, max_slack=3))
        self.assertIsNotNone(complete((4, 1, 1), 15, 4, cap=1, max_slack=3))

    def test_optimizer_matches_all_signed_bases(self):
        for shape, t, k in [((3,)*3, 19441825, 5), ((3,)*3, 19440292, 4),
                            ((4,)*3, multiply(2), 7)]:
            target = bits(shape, t)
            recipes = list(minimum_recipes(shape, t, k))
            feasible = [r for r in recipes if lift(shape, r, target)]
            feasible.sort(key=linear_weight)
            original = feasible[-1]
            # Reject the cheapest proposal to exercise the host filter.
            forbidden = {original, feasible[0]}
            expected = min(linear_weight(r) for r in feasible if r not in forbidden)
            result = optimize(shape, target, original,
                              lambda signed: tuple(map(support, signed)) not in forbidden)
            self.assertEqual(coefficients(shape, result), target)
            self.assertEqual(linear_weight(map(support, result)), expected)
            self.assertIsNone(optimize(shape, target, original, lambda _: False))
        with self.assertRaises(ValueError):
            optimize((2, 1, 1), (1, 1), ((1, 1, 1), (2, 1, 1)), lambda _: True)

    def test_host_cost_and_ownership(self):
        scheme = next(sources())[1]
        host = tuple(x.factors for x in scheme.terms)
        slots = tuple(range(8))
        chosen = best_edit(host, slots)
        self.assertEqual(chosen[8:], host[8:])
        self.assertEqual(coefficients(SHAPE, chosen), TARGET)
        self.assertNotEqual(set(map(support, chosen)), set(map(support, host)))
        self.assertEqual(linear_weight(map(support, chosen))-linear_weight(map(support, host)), 2)
        self.assertEqual(len(list(eligible(host, deletion_sets(len(host), 8)))), 6)
        self.assertEqual(len(selected_windows(host)), 12)

    @unittest.skipUnless(os.getenv("COMPOSITION_CACHE"), "optional verified JKU cache")
    def test_classic_repair(self):
        scheme = dict(sources(os.environ["COMPOSITION_CACHE"]))["courtois-bard-hulme"]
        row = panel(scheme, [(1, 3, 5, 6, 8, 15, 17, 19, 20)])
        self.assertEqual(linear_cost(scheme), 107)
        self.assertEqual(row["best"]["after"], 102)


class ArithmeticTests(unittest.TestCase):
    def test_quadratic_signing(self):
        shape = (3,)*3
        for t in (19440292, 19441825):
            target = bits(shape, t)
            for recipe in minimum_recipes(shape, t, 5):
                self.assertEqual(sign_test(shape, recipe, target) is None,
                                 lift(shape, recipe, target) is None)
        with self.assertRaises(ValueError):
            sign_test((1,)*3, ((1, 1, 1),)*7, (1,))

    @unittest.skipUnless(os.getenv("COMPOSITION_QUADRATIC"), "full sign cross-check")
    def test_every_rectangular_sign(self):
        counts = [0, 0]
        for shape in SHAPES:
            for t, _ in tables(shape):
                target = bits(shape, t)
                for recipe in minimum_recipes(shape, t, cut_rank(shape, t)+2):
                    success = sign_test(shape, recipe, target) is not None
                    self.assertEqual(success, lift(shape, recipe, target) is not None)
                    counts[success] += 1
        self.assertEqual(counts, [6594, 65078])

    def test_boolean_quadratic_solver(self):
        rng = Random(23)
        for n in range(8):
            for _ in range(5):
                q = Quadratic(rng.randrange(16), tuple(rng.randrange(16) for i in range(n)),
                              {ij: rng.randrange(16) for ij in combinations(range(n), 2)})
                expected = [i for i in range(1 << n) if not q.value(i)]
                self.assertEqual(q.zeros(), (len(expected), expected[0] if expected else None))

    def test_defect_by_direct_replay(self):
        target = bits(RECT, 10001720585)
        q, at = second_error(RECT, FIRST, target)
        self.assertEqual(len(q.linear), 15)
        self.assertTrue(q.cross)
        self.assertEqual(q.zeros()[0], 20480)
        rng = Random(42)
        for _ in range(32):
            mask = rng.randrange(1 << 15)
            z = at(mask)
            system = digit(RECT, z, target, precision=2)
            self.assertEqual(bool(q.value(mask)), bool(system.dual))
            # Compare the entire class using the same descending bit section.
            error = sum(1 << i for i in system.rhs)
            pivots = basis(sum(1 << i for i in col) for col in system.columns)
            for x in sorted(pivots, reverse=True):
                error = min(error, error ^ x)
            self.assertEqual(error, q.value(mask))

    def test_sign_counterexamples(self):
        for t, recipe, total, good in ((10001720585, FIRST, 2, 0), (10001978130, SECOND, 1, 1)):
            target = bits(RECT, t)
            self.assertIsNone(lift(RECT, recipe, target))
            self.assertIn(recipe, minimum_recipes(RECT, t, 6))
            free, fixed = compare(RECT, recipe, target)
            self.assertFalse(fixed.dual)
            self.assertIsNone(recover_thirds(RECT, recipe, target, free, attempts=0))
            nums, _ = recover_thirds(RECT, recipe, target, free)
            self.assertEqual(replay(RECT, nums), tuple(27*x for x in target))
            proof = fixed_exception(RECT, recipe, target)
            self.assertEqual((proof["first"], proof["extendible"]), (total, good))
            if good:
                witness = proof["fixed_witness"]
                self.assertEqual(replay(RECT, witness), target)
                self.assertEqual(tuple(map(support, witness)), recipe)
                self.assertEqual(max(abs(x) for g in witness for v in g for x in v), 3)

    def test_whole_target_and_explicit_integer_formula(self):
        t = 9968329361
        recipes = list(minimum_recipes(RECT, t, 3))
        self.assertEqual(len(recipes), 3)
        for recipe in recipes:
            self.assertIsNone(second_error(RECT, recipe, bits(RECT, t)))
        self.assertEqual(len(signed_extra(RECT, t, 3)), 4)
        self.assertIn("mode", integer_minimum(RECT, t, recipes))
        t = 10001990922
        recipes = list(minimum_recipes(RECT, t, 5))
        witness = integer_minimum(RECT, t, recipes)["terms"]
        self.assertEqual(replay(RECT, witness), bits(RECT, t))

    @unittest.skipUnless(shutil.which("g++"), "C++17 subset oracle")
    def test_rectangular_oracle(self):
        self.assertEqual(oracle([(RECT, 10001720585), (RECT, 10001978130),
                                 (RECT, 9968329361)]), [(6, 5616), (6, 1280), (3, 3)])
        report = census(((2, 3, 4), (2, 4, 3)))
        self.assertEqual(report["234"]["labeled"], dict(signed=131092, free_only=432))
        self.assertEqual(report["243"]["labeled"], dict(signed=152211, free_only=1296))


if __name__ == "__main__":
    unittest.main()
