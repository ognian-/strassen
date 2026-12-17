"""Independent finite controls for all three lines of Campaign IV."""
from collections import Counter
from itertools import combinations, product
import os
import unittest

from composition.cycles import graphs, transport
from composition.geometry import basis, multiply, unfold
from composition.higher import exclusion, factor_jet, jump, tables
from composition.jets import check_map, controls, marked_map, profile
from composition.lift import binary, coefficients, support
from composition.marks import comparisons, minimum_rows
from composition.obstruction import replay, representatives
from composition.optimize import _install
from composition.panels import bits
from composition.planes import PlaneStats, minimum_spaces
from composition.recovery import SHAPE, TARGET, sources
from composition.search import minimum_recipes
from composition.second import second_error
from composition.shared import Circuit, compile_host, compile_stage, interval
from composition.shared_edits import _cost_set, competitive, panels, signings, window

CACHE = os.environ.get("COMPOSITION_CACHE")


class MarkedTests(unittest.TestCase):
    def test_maps(self):
        for power, cutoff in ((2, 27), (3, 81)):
            for u, v in product((0, 1, 2, 3, 9, 27, 81, -27), repeat=2):
                change = marked_map(u, v, power)
                self.assertEqual(change is not None, (v-u) % cutoff == 0)
                if change:
                    self.assertTrue(check_map(u, v, change, power, 2*power, 3, 6))
                    self.assertFalse(check_map(u, v+1, change, power, power, 3, 2))
        self.assertEqual(profile(3, 2, 0)["exponents"], profile(3, 2, 27)["exponents"])
        self.assertEqual(profile(3, 3, 27)["exponents"], [2, 3, 3])
        self.assertEqual(profile(3, 3, 0)["exponents"], [2, 3, 4])
        self.assertFalse(check_map(1, 2, ([0], [0]), 2, 2, 1, 3, scale=2))
        control = controls()
        self.assertEqual(control["moments"], [[[0, 0], [0, 0]], [[-3, 0], [0, 3]]])
        self.assertEqual(control["join"]["kernel"], 17)
        image = control["join"]["top_image"]
        self.assertNotEqual(image, list(range(27)))
        self.assertEqual([image[i] for i in image], list(range(27)))

    def test_union(self):
        target = (0, 0, 0, 0, 0, 1, 1, 0, 0)
        arcs = graphs((3, 3, 1), [(1, 2, 1), (2, 1, 1)], target)
        self.assertIn((2, 0), arcs[0])
        b = [{(1, 2), (2, 1), (0, 2), (2, 0)}]
        diagram = transport(arcs, b)[0]
        self.assertEqual(diagram["union"], ((1, 2),))
        self.assertFalse(diagram["before"]["columns"])
        self.assertFalse(diagram["after"]["columns"])
        self.assertEqual(transport([arcs[0] | b[0]], b)[0]["before"]["columns"], [(1,)])
        with self.assertRaises(ValueError):
            graphs((2, 3, 1), [], [0]*6)
        with self.assertRaises(ValueError):
            minimum_rows([frozenset()])

    def test_certificates_and_replay(self):
        data = comparisons(CACHE)
        rows = data["two"]
        self.assertEqual(len(rows), 36)
        self.assertEqual([sum(r["exact"][k] for r in rows) for k in range(3)], [872, 288, 288])
        self.assertEqual([sum(r["mod4"][k] for r in rows) for k in range(3)], [3136, 304, 288])
        self.assertEqual([(r["cycles"], r["proof"]["degree_checks"]) for r in rows
                          if r["proof"]["gap"]], [(3, 11)]*2)
        self.assertEqual(len(data["common_rows"]), 10)
        self.assertEqual(data["common_extra"], 3)
        self.assertEqual(data["identifications"], {0: 648, 1: 104, 2: 64, 3: 48})
        self.assertEqual(data["timing"]["ordered"][0]["updates"], 163744)
        if CACHE:
            oh = data["three"]["oh-kim-moon"]
            self.assertEqual((oh["extra"], oh["cycles"], oh["proof"]["gap"]), (64, 6, 0))
            self.assertEqual(sorted(len(r["rows"]) for r in data["three"].values()),
                             [0, 2, 2, 2, 3])


class ArithmeticTests(unittest.TestCase):
    def test_jump_family(self):
        for m in range(1, 6):
            case = jump(m)
            self.assertEqual(case["determinant"], 2**m)
            self.assertEqual(len(case["modular"]), 2**m + 4)
            self.assertEqual(len(case["signed"]), 2**m + 5)
            s, target = case["shape"], case["target"]
            errors = [x-y for x, y in zip(target, coefficients(s, case["modular"]))]
            self.assertEqual(set(errors), {0, 2**m, -2**m})
            self.assertEqual(coefficients(s, case["signed"]), target)

    def test_determinant(self):
        data = exclusion()
        s, t = data["shape"], data["target"]
        self.assertEqual(len(basis(unfold(s, binary(t))[0])), 8)
        self.assertEqual(abs(data["determinant"]), 4)
        self.assertEqual(coefficients(s, data["signed"]), t)
        self.assertEqual([x % 4 for x in coefficients(s, data["mod4"])], list(t))
        q = data["families"]["free"]
        self.assertEqual((q["first"], q["image"], q["constant"], q["roots"]),
                         (4096, 1, 3, 0))
        start = representatives(s, data["recipe"])
        end = data["mod4"]
        jet = factor_jet(s, start, end)
        for t in (-2, -1, 0, 1, 2):
            terms = [tuple(tuple(x+t*(y-x) for x, y in zip(v, w))
                           for v, w in zip(g, h)) for g, h in zip(start, end)]
            self.assertEqual(replay(s, terms),
                             tuple(sum(x*t**i for i, x in enumerate(col)) for col in zip(*jet)))

    def test_five_symbols(self):
        sample = tables()
        c = sample["counts"]
        self.assertEqual((c["selected"], c["free_first"], c["free_roots"]), (143, 15192, 8777))
        self.assertEqual((c["signed"], c["integer"], c["localized"]), (119, 18, 6))
        self.assertEqual((c["fixed_roots"], c["signs_roots"]), (155, 154))
        for r in sample["records"]:
            self.assertEqual(replay((4, 4, 5), r["witness"]), bits((4, 4, 5), r["tensor"]))
        row = next(r for r in sample["records"] if r["trial"] == 453)
        shape = (4, 4, 5)
        target = bits(shape, row["tensor"])
        q, at = second_error(shape, row["recipe"], target, signs=True)
        self.assertEqual([q.value(i) for i in range(4)], [0, 0, 0, 1 << 67])
        terms = list(at(3))
        a, b, c = terms[3]
        terms[3] = a, b, c[:2]+(-3,)+c[3:]
        self.assertEqual(replay(shape, terms), target)


def dag_oracle():
    """Forward closure with no target pruning. Compute every attainable gate set."""
    vectors = list(product((-1, 0, 1), repeat=3))
    forms = [v for v in vectors if sum(map(abs, v)) > 1 and next(x for x in v if x) > 0]
    units = [v for v in vectors if sum(map(abs, v)) == 1 and 1 in v]
    attainable = {0}
    for mask in range(1 << len(forms)):
        if mask not in attainable:
            continue
        have = units + [v for i, v in enumerate(forms) if mask >> i & 1]
        for x, y in combinations(have, 2):
            if any(a*b for a, b in zip(x, y)):
                continue
            for sign in (-1, 1):
                z = tuple(a+sign*b for a, b in zip(x, y))
                if z not in forms:
                    z = tuple(-a for a in z)
                attainable.add(mask | (1 << forms.index(z)))
    for demand in range(1, 1 << len(forms)):
        rows = tuple(v for i, v in enumerate(forms) if demand >> i & 1)
        yield rows, min(x.bit_count() for x in attainable if x & demand == demand)


class SharingTests(unittest.TestCase):
    def test_all_three_letter_dags(self):
        count = 0
        for rows, optimum in dag_oracle():
            count += 1
            g = compile_stage(rows)
            self.assertEqual((g.lower, len(g.gates)), (optimum, optimum))
            capped = compile_stage(rows, limit=1)
            self.assertLessEqual(capped.lower, optimum)
            self.assertGreaterEqual(len(capped.gates), optimum)
            if all(map(any, zip(*rows))):
                transposed = g.transpose(3).verify(tuple(zip(*rows)))
                self.assertEqual(len(transposed.gates), optimum+len(rows)-3)
        self.assertEqual(count, 1023)
        with self.assertRaises(ValueError):
            Circuit(1, ((1, 1),), (3,)).verify(((1, 1),))
        with self.assertRaises(ValueError):
            Circuit(1, ((1, 2),), (-3,)).verify(((1, 1),))
        self.assertEqual(len(compile_stage(((1, 1, 0), (1, 1, 1))).gates), 2)
        self.assertEqual(len(compile_stage(((1, -1, 0), (1, 1, 1))).gates), 3)

    def test_competitive_bases(self):
        for shape, t, k in [((3,)*3, 19441825, 5), ((3,)*3, 19440292, 4),
                            ((4,)*3, multiply(2), 7), ((2, 3, 1), 35, 2)]:
            full = list(minimum_recipes(shape, t, k))
            self.assertTrue(full)
            paid = _cost_set(full[0][:2])
            for cutoff in (4, 9, 13, 30):
                actual = [r for info in minimum_spaces(shape, t, k, PlaneStats())
                          for r in competitive(*info, paid, lambda: cutoff)]
                expected = [r for r in full if (_cost_set(r) | paid).bit_count() < cutoff]
                self.assertCountEqual(expected, actual)
            if t == multiply(2):
                self.assertEqual(sum(len(list(signings(shape, r, bits(shape, t))))
                                     for r in full), 288)

    def test_signs_against_literal_enumeration(self):
        shape, t = (2, 3, 1), 35
        target = bits(shape, t)
        for r in minimum_recipes(shape, t, 2):
            choices = []
            for term in representatives(shape, r):
                legs = []
                for leg, vec in enumerate(term):
                    options = [(-1, 1) if x else (0,) for x in vec]
                    legs.append([v for v in product(*options)
                                 if leg == 2 or v[vec.index(1)] == 1])
                choices.append(list(product(*legs)))
            brute = [g for g in product(*choices) if coefficients(shape, g) == target]
            self.assertCountEqual(brute, signings(shape, r, target))

    def test_block_window(self):
        scheme = next(sources())[1]
        host = tuple(g.factors for g in scheme.terms)
        slots = tuple(range(8))
        result = window(scheme, host, slots)
        self.assertEqual(result["prior"]["upper"], 34)
        changed = _install(host, slots, result["replacement"])
        self.assertEqual(interval(compile_host(changed)), (33, 33))
        self.assertEqual(changed[8:], host[8:])
        self.assertEqual(coefficients(SHAPE, changed), TARGET)
        self.assertEqual(result["marks"], (0, 0))

    @unittest.skipUnless(CACHE, "verified Campaign I corpus")
    def test_profitable_pairs(self):
        cases = {"courtois-bard-hulme": ((8, 19), (1, 3, 5, 6, 8, 15, 17, 19, 20), 77, 75),
                 "oh-kim-moon": ((2, 7), (21, 22, 0, 1, 2, 3, 4, 5, 6, 7), 74, 73)}
        for name, scheme in sources(CACHE):
            if name not in cases:
                continue
            pair, slots, old, new = cases[name]
            host = tuple(g.factors for g in scheme.terms)
            self.assertEqual(interval(compile_host(host)), (old, old))
            data = window(scheme, host, slots)
            kept = set(map(support, host))
            replacement = tuple(g for g in data["replacement"] if support(g) not in kept)
            trial = _install(host, pair, replacement)
            self.assertEqual(interval(compile_host(trial)), (new, new))
            for diagram in data["whole"]:
                self.assertEqual(diagram["before"], diagram["after"])

    @unittest.skipUnless(CACHE and os.getenv("COMPOSITION_SHARED"), "full shared window panel")
    def test_full_windows(self):
        data = panels(CACHE)
        for name, result in data.items():
            for panel in ("cyclic", "selected", "six"):
                for w in result[panel]["edits"]:
                    self.assertEqual(w["marks"][0], w["marks"][1])
                    self.assertEqual(w["optimum"]["lower"], w["optimum"]["upper"])
        for key, expected in (("cyclic", (101, 69, 2, 4, 26, 16)),
                              ("selected", (60, 32, 8, 6, 14, 3)),
                              ("six", (511, 14, 0, 0, 497, 305))):
            counts = sum((v[key]["counts"] for v in data.values()), Counter())
            self.assertEqual(tuple(counts[x] for x in ("windows", "unique", "cheaper", "tie",
                                                       "dearer", "reranked")), expected)


if __name__ == "__main__":
    unittest.main()
