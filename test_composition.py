"""Finite differential, negative and integration tests for the first campaign."""
from collections import Counter, deque
from itertools import combinations, product
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from composition.__main__ import examples, strassen_checks
from composition.geometry import (atom_mask, basis, evaluate, indices, multiply, operation,
                                  profile, shared_input, split_matrix, unfold)
from composition.hosts import prerequisites
from composition.lift import coefficients, lift, support
from composition.recovery import deletion_panel, descend, install, sources
from composition.search import complete, lower_bound_recipes, tight_recipes


def brute_atom(shape, term):
    a, b, c = shape
    return sum(1 << ((i*b + j)*c + k) for i, j, k in product(range(a), range(b), range(c))
               if term[0] >> i & term[1] >> j & term[2] >> k & 1)


def distances(shape, atoms):
    words = [brute_atom(shape, atom) for atom in atoms]
    queue = deque([0])
    result = {0: 0}
    while queue:
        s = queue.popleft()
        for word in words:
            if word ^ s not in result:
                result[word ^ s] = result[s]+1
                queue.append(word ^ s)
    return result


class BinaryTests(unittest.TestCase):
    def test_all_tiny_tensors(self):
        shape = (2, 2, 2)
        atoms = list(product(range(1, 4), repeat=3))
        for allowed in (None, atoms[::3], atoms[1::4]):
            d = distances(shape, allowed or atoms)
            for t in range(256):
                p = profile(shape, t)
                if t not in d:
                    self.assertIsNone(complete(shape, t, 3, dictionary=allowed))
                    continue
                self.assertLessEqual(p.lower, d[t])
                solution = complete(shape, t, d[t], dictionary=allowed)
                self.assertIsNotNone(solution)
                self.assertEqual(len(solution), d[t])
                self.assertEqual(evaluate(shape, solution), t)
                if allowed is not None:
                    self.assertTrue(set(solution) <= set(allowed))
                if d[t]:
                    self.assertIsNone(complete(shape, t, d[t]-1, dictionary=allowed))

    def test_all_bound_bases(self):
        shape = (2, 2, 2)
        atoms = list(product(range(1, 4), repeat=3))
        by_tensor = {}
        for k in range(4):
            for recipe in combinations(atoms, k):
                t = evaluate(shape, recipe)
                by_tensor.setdefault((t, k), set()).add(recipe)
        for t in range(256):
            p = profile(shape, t)
            if p.lower <= max(p.ranks) + 1:
                found = list(lower_bound_recipes(shape, t))
                self.assertEqual(len(found), len(set(found)))
                self.assertEqual(set(found), by_tensor.get((t, p.lower), set()))

    def test_positive_slack_can_require_dependent_allowed_rows(self):
        shape = (2, 1, 1)
        self.assertIsNone(complete(shape, 3, 1, cap=1))
        self.assertEqual(set(complete(shape, 3, 2, cap=1)), {(1,1,1), (2,1,1)})
        # The retained coordinates of an unrestricted projection can violate
        # a whole-triple restriction even when both outside terms are legal.
        self.assertEqual(set(complete(shape, 1, 2, dictionary=[(2,1,1), (3,1,1)])),
                         {(2,1,1), (3,1,1)})
        with self.assertRaises(ValueError):
            list(tight_recipes(shape, 3, 2))

    def test_cyclic_axes_and_repeated_input(self):
        shape = (2, 3, 4)
        g = (2, 5, 11)
        t = brute_atom(shape, g)
        self.assertEqual(atom_mask(shape, g), t)
        self.assertEqual(tuple(len(basis(rows)) for rows in unfold(shape, t)), (1,1,1))
        self.assertEqual(complete(shape, t, 1), (g,))
        f = operation(shape, lambda i,j: i+j)
        out = (4, 2, 3)
        h = operation(out, lambda u,i: (u-i) % 3)
        self.assertEqual(shared_input((shape, f), (out, h)),
                         ((2,3,3), operation((2,3,3), lambda i,j: j)))
        with self.assertRaises(ValueError):
            shared_input((shape, f), (shape, f))
        self.assertEqual(profile((3,2,1), 1).histograms[0], (3,4))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            list(indices(-1))
        with self.assertRaises(ValueError):
            split_matrix(1, 0)
        with self.assertRaises(ValueError):
            multiply(-1)
        for g in [(0,1,1), (4,1,1), (True,2,2)]:
            with self.assertRaises(ValueError):
                complete((2,2,2), 0, 0, dictionary=[g])
        for x in (-1, 256):
            with self.assertRaises(ValueError):
                complete((2,2,2), x, 1)
        with self.assertRaises(ValueError):
            complete((1,1,1), 0, -1)

    def test_histograms_under_shear(self):
        shape = (3, 3, 3)
        t = operation(shape, lambda i, j: abs(i-j))
        terms = [(1 << i, 1 << j, 1 << abs(i-j))
                 for i, j in product(range(3), repeat=2)]
        for axis in range(3):
            sheared = []
            for term in terms:
                v = list(term)
                v[axis] ^= (v[axis] & 1) << 1
                sheared.append(tuple(v))
            u = evaluate(shape, sheared)
            self.assertNotEqual(t, u)
            self.assertEqual(profile(shape, t), profile(shape, u))

    def test_product_and_nonproduct_examples(self):
        panel = examples()
        self.assertEqual({name: row["rank"] for name, row in panel.items()}, {
            "convolution_2_2": 3, "convolution_2_3": 5, "convolution_3_3": 6,
            "truncated_2": 3, "truncated_3": 5, "cyclic_3": 4,
            "distance": 5, "shared": 4, "bitwise_meet": 4, "matmul_2": 7,
        })
        mm = panel["matmul_2"]
        self.assertEqual(multiply(2), 0x8400008421000021)
        self.assertEqual([mm["ordering"][x]["span_tests"] for x in ("weight","mass","moments")],
                         [205,3,1])
        self.assertTrue(mm["signed"])
        self.assertTrue(all(x.bit_count() <= 2 for g in mm["cap_two"] for x in g))

    def test_all_second_moves(self):
        report = strassen_checks()
        self.assertEqual(report["passing_first"], 216)
        self.assertEqual((report["seconds"], report["successful"]), (3374, 6))
        self.assertEqual(Counter((s, q, b) for s,q,_,b in report["best_tie"]),
                         {(102,258,True): 3, (102,266,False): 3})


class LiftingTests(unittest.TestCase):
    def test_all_signs_against_brute_force(self):
        shape = (2,2,1)
        for recipe in [((3,3,1),), ((3,3,1),(3,3,1)), ((3,1,1),(1,3,1))]:
            options = []
            for atom in recipe:
                options.append(list(product(*[
                    list(product(*[(-1,1) if m >> i & 1 else (0,) for i in range(d)]))
                    for m,d in zip(atom,shape)])))
            attainable = {coefficients(shape, terms) for terms in product(*options)}
            for target in product(range(-2,3), repeat=4):
                result = lift(shape, recipe, target)
                self.assertEqual(result is not None, target in attainable)
                if result is not None:
                    self.assertEqual(tuple(map(support, result)), recipe)
                    self.assertEqual(coefficients(shape, result), target)

    def test_cyclic_integer_gap(self):
        shape = (3,3,3)
        t = operation(shape, lambda i,j: (i+j) % 3)
        target = tuple(t >> i & 1 for i in range(27))
        recipes = list(lower_bound_recipes(shape,t))
        self.assertEqual(len(recipes), 3)
        self.assertTrue(all(lift(shape, r, target) is None for r in recipes))
        five = ((1,3,3),(3,5,6),(5,6,5),(7,3,3),(7,7,7))
        self.assertEqual(coefficients(shape, lift(shape, five, target)), target)

    def test_install_checks_actual_occurrences(self):
        e = (1,)+(0,)*8
        minus = (-1,)+(0,)*8
        a, neg = (e,e,e), (e,e,minus)
        self.assertEqual(install((a,), ((0,a),), ((minus,e,minus),), frozenset()),
                         ((minus,e,minus),))
        for consumed, new, protected in [
            (((0,neg),), (neg,), set()), (((0,a),), (neg,), set()),
            (((0,a),), (a,), {0}), (((0,a),(0,a)), (a,a), set()),
        ]:
            with self.assertRaises(ValueError):
                install((a,), consumed, new, protected)

    def test_order_and_multiplicity(self):
        from types import SimpleNamespace
        def step(before, after):
            return SimpleNamespace(required_terms=before, produced_terms=after)
        cycle = [step("a","b"),step("b","a")]
        self.assertCountEqual(prerequisites(cycle, ()), [Counter("a"),Counter("b")])
        self.assertEqual(prerequisites(cycle, "a"), [Counter()])
        self.assertEqual(prerequisites([step("aa","a")], "a"), [Counter("a")])

    def test_side_three_offline(self):
        name, source = next(sources())
        self.assertEqual(name, "block26")
        for counts in deletion_panel(source, (1,2,5)).values():
            self.assertEqual(counts["trials"], counts["signed"])
        result = descend(source)[0]
        self.assertEqual(result["accepted"], 3393)
        self.assertEqual(result["improvable_windows"], 0)

    @unittest.skipUnless(os.getenv("COMPOSITION_CACHE"), "optional offline JKU cache")
    def test_classic(self):
        panels = {}
        for name, source in sources(os.environ["COMPOSITION_CACHE"]):
            if name == "block26":
                continue
            sizes = deletion_panel(source)
            self.assertEqual(sum(r["signed"] for r in sizes.values()), 2070)
            panels[name] = descend(source)
        self.assertEqual(len(panels), 4)
        cbh = panels["courtois-bard-hulme"]
        self.assertEqual([(x["before"], x["after"]) for x in cbh], [(107,102),(102,102)])
        self.assertEqual(cbh[0]["best"]["slots"], (8,19))
        self.assertEqual(panels["laderman"][0]["changeable_windows"], 0)

    @unittest.skipUnless(os.getenv("COMPOSITION_HOSTS") == "1", "slow Plan 29 replay")
    def test_archived_hosts(self):
        from composition.hosts import replay
        result = replay()
        self.assertEqual(result["incidence_checks"], 12356)
        for name, count in (("basis",8),("direct",12),("selectors",70)):
            self.assertEqual(result[name]["signed_equalities"], count)
            self.assertEqual(result[name]["blocked_by_source"], count)
            self.assertEqual(result[name]["complete_routes"], 0)
        self.assertEqual(result["selector_matches"], 0)
        self.assertEqual(result["selectors"]["distinct_minimal_requirements"], 14)
        choices = result["selectors"]["alternatives"]
        self.assertEqual(len(choices), 1)
        trial, options = next(iter(choices.items()))
        self.assertTrue(trial.startswith("dc56932e42ebae4"))
        self.assertEqual([[w[:7] for w, n in rows] for rows in options],
                         [["274745f", "48efe04"], ["48efe04", "df69b5f"]])


@unittest.skipUnless(shutil.which("g++"), "C++17 compiler unavailable")
class ExhaustiveTableTests(unittest.TestCase):
    def test_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "tables"
            code = Path(__file__).parent / "composition" / "tables.cpp"
            subprocess.run(["g++", "-std=c++17", "-O3", str(code), "-o", str(binary)], check=True)
            data = subprocess.check_output([str(binary)], text=True)
        self.assertEqual(data.splitlines(), [
            "rank 1  3", "rank 2  252", "rank 3  3882", "rank 4  13098", "rank 5  2448",
            "weight  first 5883  every 5811", "weight,-gram  first 7827  every 7539",
            "mass  first 19683  every 19251", "mass,squares  first 19683  every 19251",
        ])
