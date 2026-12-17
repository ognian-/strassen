"""Independent checks for Gadget Composition II. Run with python -B -m unittest."""
from collections import defaultdict
from itertools import combinations, product
import os
import shutil
import unittest

from composition import witt
from composition.census import ATOMS, SHAPE, census, certificate, orbit, outcome
from composition.controls import arithmetic, middle_four, ternary_cut
from composition.geometry import multiply
from composition.lift import lift
from composition.obstruction import (digit, reconstruct, replay,
                                     representatives, witt_error)
from composition.panels import bits, deep, matched, matrix
from composition.planes import PlaneStats, plane_keys
from composition.search import complete, minimum, minimum_recipes


class PlaneTests(unittest.TestCase):
    def test_sparse_third_coset_and_count_pruning(self):
        for sizes in product(range(3), repeat=5):
            buckets = {i+1: [0]*n for i, n in enumerate(sizes) if n}
            for need in range(2, 7):
                got = list(plane_keys(buckets, need, PlaneStats()))
                expected = {frozenset((a, b, a ^ b)) for a, b in combinations(buckets, 2)
                            if sum(len(buckets.get(k, ())) for k in (a, b, a ^ b)) >= need}
                self.assertEqual(len(got), len(expected))
                self.assertEqual({frozenset(triple) for triple in got}, expected)

    def test_every_minimum_basis_by_pair_join(self):
        # Use the literal coefficient convention and no quotient geometry
        # in the reference enumeration. Rank is checked by the C++ oracle.
        words = [sum(1 << (9*i + 3*j + k) for i, j, k in product(range(3), repeat=3)
                     if (a >> i) & (b >> j) & (c >> k) & 1) for a, b, c in ATOMS]
        pairs = defaultdict(list)
        for i, j in combinations(range(len(words)), 2):
            pairs[words[i] ^ words[j]].append((i, j))
        seen = set()
        reps = entries = 0
        for code in range(3**9):
            t = sum(1 << (3*i + code//3**i % 3) for i in range(9))
            if t in seen:
                continue
            seen.update(orbit(t))
            reps += 1
            # Every table in this panel has rank at most five. The sole
            # constant-table orbit has rank one, with a unique factorization.
            if t in words:
                self.assertEqual(list(minimum_recipes(SHAPE, t, 3)), [(ATOMS[words.index(t)],)])
                entries += 1
                continue
            expected = set()
            for i, j in pairs.get(t, ()):
                expected.add((ATOMS[i], ATOMS[j]))
            if not expected:
                for i, word in enumerate(words):
                    for j, k in pairs.get(t ^ word, ()):
                        if i < j:
                            expected.add((ATOMS[i], ATOMS[j], ATOMS[k]))
            if not expected:
                for i, j in combinations(range(len(words)), 2):
                    for a, b in pairs.get(t ^ words[i] ^ words[j], ()):
                        if j < a:
                            expected.add((ATOMS[i], ATOMS[j], ATOMS[a], ATOMS[b]))
            if not expected:
                for i, j, k in combinations(range(len(words)), 3):
                    rest = t ^ words[i] ^ words[j] ^ words[k]
                    for a, b in pairs.get(rest, ()):
                        if k < a:
                            expected.add((ATOMS[i], ATOMS[j], ATOMS[k], ATOMS[a], ATOMS[b]))
            self.assertTrue(expected)
            got = list(minimum_recipes(SHAPE, t, len(next(iter(expected)))))
            self.assertEqual(len(got), len(expected))
            self.assertEqual(set(got), expected)
            entries += len(got)
        self.assertEqual((len(seen), reps, entries), (19683, 139, 3176))

    def test_dictionary_at_minimum(self):
        t = 19441825
        got = list(minimum_recipes(SHAPE, t, 5))
        self.assertEqual(len(got), 55)
        self.assertEqual(complete(SHAPE, t, 5, dictionary=got[-1]), got[-1])
        self.assertIsNone(complete(SHAPE, t, 5, dictionary=got[-1][1:]))

    def test_budget_and_dependent_fallback(self):
        self.assertEqual(list(minimum_recipes((1,)*3, 0, 2)), [()])
        self.assertEqual(list(minimum_recipes(SHAPE, 19441825, 4)), [])
        with self.assertRaises(ValueError):
            list(minimum_recipes(SHAPE, 19441825, 6))
        with self.assertRaises(ValueError):
            complete(SHAPE, 1, 2, max_slack=3)
        atoms = ((1, 1, 1), (2, 1, 1), (4, 1, 1))
        self.assertEqual(set(complete((3, 1, 1), 7, 3, cap=1)), set(atoms))
        self.assertEqual(set(complete((3, 1, 1), 7, 3, dictionary=atoms)), set(atoms))

    def test_seven_products(self):
        shape, target = (4,)*3, multiply(2)
        recipe, trace = minimum(shape, target)
        self.assertEqual(len(recipe), 7)
        self.assertEqual(trace[6].candidates, 0)
        self.assertEqual(trace[6].planes.spanning_planes, 0)
        self.assertEqual(trace[7].candidates, 3375)
        self.assertIsNotNone(lift(shape, recipe, bits(shape, target)))

    def test_matched(self):
        report = matched()
        self.assertEqual(len(report), 15)
        self.assertEqual(sum(row[2]["found"] for row in report.values()), 8)
        self.assertEqual(sum(row[1]["candidates"] for row in report.values()), 50625)
        self.assertEqual(sum(row[2]["planes"]["plane_rank_tests"] for row in report.values()), 1627)

    def test_strassen_orbit(self):
        report = matrix()
        self.assertEqual(report["first_terms_by_completions"], {0: 3123, 1: 252})
        self.assertEqual(report["jacobian_ranks"], {"61/19": 4, "61/23": 24, "61/25": 8})

    def test_blind(self):
        cache = os.getenv("COMPOSITION_CACHE")
        report = deep(cache)
        self.assertEqual(report["block26"]["counts"]["different"], 13)
        self.assertEqual(sum(r["counts"]["installed"] for r in report.values()),
                         101 if cache else 25)
        for row in report.values():
            self.assertEqual(row["search"]["bases"], row["counts"]["installed"])


class ArithmeticTests(unittest.TestCase):
    def test_laws(self):
        report = arithmetic()
        self.assertEqual(sum(r["pairs_per_mark"] for r in report["marked"].values()), 3123)
        self.assertEqual(sum(r["monomials"] for r in report["marked"].values()), 2377)
        self.assertEqual(report["ghost_sizes"], {2: [2, 3, 8, 40], 3: [2, 4, 24, 640]})
        for p, r in report["marked"].items():
            self.assertEqual(r["copies"], dict(shared=(1, 0), independent=(1, 1)))
            self.assertEqual(r["paired"], [dict(class_vector=(0, 0), lifts=p*p),
                                           dict(class_vector=(p-1, 0), lifts=0)])
        self.assertEqual(report["strassen"]["free"]["ranks"], (61, 61))
        self.assertEqual(report["strassen"]["fixed"]["ranks"], (19, 19))
        for row in report["cyclic"]:
            self.assertEqual(row["free"]["ranks"], (24, 24))
            self.assertEqual(row["fixed"]["ranks"], (19, 20))

    def test_polynomial_and_split_controls(self):
        for p in (2, 3, 5, 7):
            self.assertEqual(len({witt.section(p, i) for i in range(p*p)}), p*p)
            for m in range(p):
                total = (0, 0)
                for _ in range(p):
                    total = witt.add(p, total, (1, 0), m)
                self.assertEqual(total, (0, m))
            self.assertTrue(all(pow(x, p, p) == x for x in range(p)))
            self.assertNotEqual(pow(1+p, p, p*p), 1+p)
            # Derivative in the dual-number direction.
            self.assertEqual(witt.derive(p, [{(0,): 1}], {(p,): 1, (1,): -1}), {(0,): p-1})
            self.assertEqual(witt.delta(p, p*p) % (p*p), p)
        self.assertEqual(witt.delta(2, witt.delta(3, 2)), -3)
        self.assertEqual(witt.delta(3, witt.delta(2, 2)), 0)
        for p in (0, 1, 4, 9):
            with self.assertRaises(ValueError):
                witt.ghost_addition(p, 2)

    def test_kernel_by_exhaustion_and_odd_prime(self):
        shape = (1, 1, 2)
        terms = (((1,), (-1,), (2, 0)),)
        for p in (3, 5):
            for s in (1, 2):
                step = p**s
                target = (-2+step, 2*step)
                result = digit(shape, terms, target, p, precision=s)
                if s == 1:
                    self.assertEqual(witt_error(shape, terms, target, p), (1, 2))
                self.assertEqual(result.ranks, (2, 2))
                solutions = set()
                for h in product(range(p), repeat=4):
                    a, b, c, d = h
                    scale = (1+step*a)*(-1+step*b)
                    if ((scale*(2+step*c)-target[0]) % (step*p) == 0
                            and (scale*step*d-target[1]) % (step*p) == 0):
                        solutions.add(h)
                parameterized = {tuple((result.correction.get(j, 0) +
                                  sum(x*v.get(j, 0) for x, v in zip(weights, result.kernel))) % p
                                 for j in range(4))
                                 for weights in product(range(p), repeat=2)}
                self.assertEqual(parameterized, solutions)
                blocked = digit(shape, terms, target, p, precision=s, fixed=True)
                self.assertEqual(blocked.ranks, (1, 2))
                blocked.dual.clear()
                self.assertFalse(blocked.verify(shape, terms, target))

    def test_negative_and_positive_certificates(self):
        t = 19440292
        recipes = list(minimum_recipes(SHAPE, t, 4))
        labels = [outcome(t, recipe) for recipe in recipes]
        self.assertCountEqual(labels, ["blocked"]*2+["signed"]*3+["free_only"]*3)
        recipe = recipes[labels.index("blocked")]
        terms = representatives(SHAPE, recipe)
        target = bits(SHAPE, t)
        base = digit(SHAPE, terms, target)
        self.assertIsNotNone(base.dual)
        for j in range(len(base.slots)):
            moved = base.change(terms, {j: 1})
            changed = digit(SHAPE, moved, target)
            self.assertEqual(changed.residual, base.residual)
            self.assertEqual(changed.rhs.keys() ^ base.rhs.keys(), base.columns[j].keys())
        self.assertEqual(replay(SHAPE, middle_four()), bits(SHAPE, 19441828))
        self.assertEqual(ternary_cut(19440265)["inside"], 2)
        self.assertEqual(ternary_cut(22102794)["best_line"], 3)

    def test_reconstruction_and_invalid_inputs(self):
        t = 19441825
        recipe = ((2, 3, 5), (3, 2, 5), (3, 5, 3), (5, 6, 3), (7, 7, 2))
        target = bits(SHAPE, t)
        forced = representatives(SHAPE, recipe)
        first = digit(SHAPE, forced, target)
        second = digit(SHAPE, first.change(forced, first.correction), target, precision=2)
        self.assertIsNotNone(second.dual)
        self.assertIsNone(reconstruct(SHAPE, recipe, target, attempts=1))
        self.assertGreater(certificate(t, recipe, 1)[1], 1)
        self.assertIsNotNone(certificate(t, recipe))
        with self.assertRaises(ValueError):
            digit(SHAPE, forced, bits(SHAPE, 0))
        with self.assertRaises(ValueError):
            digit(SHAPE, forced, target, precision=0)
        with self.assertRaises(ValueError):
            digit(SHAPE, forced, target, order=[0])
        with self.assertRaises(ValueError):
            digit(SHAPE, middle_four(), bits(SHAPE, 19441828), fixed=True)

    def test_fixed_digit_does_not_imply_signs_for_general_targets(self):
        shape, recipe = (1, 1, 1), ((1, 1, 1),)
        checked = digit(shape, representatives(shape, recipe), (3,), fixed=True)
        self.assertIsNone(checked.dual)
        self.assertIsNone(lift(shape, recipe, (3,)))

    @unittest.skipUnless(shutil.which("g++"), "C++17 table oracle")
    def test_census(self):
        report = census()
        self.assertEqual(report["representatives"], 139)
        self.assertEqual(report["presentations"], 3176)
        self.assertEqual(report["selected"], dict(signed=19065, free_only=582, blocked=36))
        self.assertEqual(report["all_presentations"], dict(signed=437307, free_only=21204,
                                                           blocked=432))
        self.assertEqual(report["exact"], dict(signed=437307, integer_unsigned=21060,
                                               localized_only=144, blocked=432))
        self.assertEqual(report["binary_integer_signed"], {
            "1/1/1": 3, "2/2/2": 252, "3/3/3": 3846, "3/4/4": 36,
            "4/4/4": 12978, "4/4/5": 108, "4/5/5": 12, "5/5/5": 2448})
        self.assertEqual(set(report["exceptions"]), {19440265, 19441828, 22102794})


if __name__ == "__main__":
    unittest.main()
