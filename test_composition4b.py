"""Exact controls for Pascal composition, route attachments and angular predictions."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
import os
import unittest

from composition import frames, grafts, route_words, steering
from composition.gamma_geometry import GammaLaw, comparison, permuted_pair
from composition.geometry import multiply
from composition.pascal_routes import flow, gamma_pairing, rising, skew
from composition.recovery import sources
from composition.search import minimum_recipes

CACHE = os.environ.get("COMPOSITION_CACHE")
EVIDENCE = os.environ.get("COMPOSITION_WORK2")


class Composition(unittest.TestCase):
    def test_inverse_frames(self):
        known = list(minimum_recipes((4,)*3, multiply(2), 7))
        self.assertEqual(len(known), 36)
        for recipe in known:
            self.assertEqual(frames.extend(recipe[:4]), recipe)
            for atom in recipe:
                self.assertEqual(frames.from_frame(frames.frame(atom)), recipe)
        self.assertIsNone(frames.extend([known[0][0], known[1][0]]))
        self.assertIsNone(frames.extend([known[0][0]]*2))
        with self.assertRaises(ValueError):
            frames.extend([])
        self.assertEqual(frames.verify()["seeds"], 252)
        self.assertIsNone(frames.frame((1, 1, 2)))
        self.assertIsNone(frames.frame((9, 9, 6)))
        self.assertIsNone(frames.frame((1, 1, 9)))

    def test_heights(self):
        for d in range(1, 6):
            w = tuple(1 << i for i in range(d))
            for word in product(range(3), repeat=d):
                self.assertEqual(grafts.decode(grafts.endpoint(3, word, w), d), word)
        with self.assertRaises(ValueError):
            grafts.decode((1, 1, 1), 2)
        for w in product(range(1, 7), repeat=3):
            if sum(w) < 7:
                self.assertLess(len({grafts.endpoint(2, x, w)
                                     for x in product(range(2), repeat=3)}), 8)

    def test_graft(self):
        panel = grafts.graft_panel()
        self.assertEqual(dict(panel["counts"]), dict(tested=3136, square=872, ordered=288,
                         top_cycles=288, radial=872, matrix=428, tagged=288))
        self.assertEqual([x["height"] for x in panel["pentagon"]], [2, 3, 4, 15])
        self.assertTrue(panel["cycle"]["coefficients"])
        outer = grafts.Operation(2, 3, {((0, 0, 1), 0): 2, ((1, 1, 0), 1): -1})
        inner = grafts.Operation(2, 2, {((0, 1), 0): 3, ((1, 1), 1): 2})
        summed = Counter()
        for i in range(outer.arity):
            summed.update(outer.graft(i, inner).fold())
        self.assertEqual(dict(summed), grafts.derivative(outer.fold(), inner.fold()))
        self.assertEqual(outer.graft(1, inner).graft(2, inner),
                         outer.graft(1, inner.graft(1, inner)))
        with self.assertRaises(ValueError):
            outer.graft(0, grafts.matmul())


def direct(law, z, w, h):
    """Expand all component monomials without conditioning on X."""
    n = law.n
    a, b, c = law.alpha, law.beta, law.common
    shapes = tuple(x-y for x, y in zip(a, c))+tuple(x-y for x, y in zip(b, c))+c
    poly = Counter({(): 1})
    for cycle in (z, w):
        new = Counter()
        for (i, j), value in skew(cycle).items():
            for x, y in product((i, 2*n+i), (n+j, 2*n+j)):
                for word, coeff in poly.items():
                    new[tuple(sorted((*word, x, y)))] += coeff*value
        poly = new
    for _ in range(2*h-4):
        new = Counter()
        for word, value in poly.items():
            for x in range(n):
                for i in (x, 2*n+x):
                    new[tuple(sorted((*word, i)))] += value
        poly = new
    return sum(c*prod(rising(shapes[i], r) for i, r in Counter(word).items())
               for word, c in poly.items())


class GammaTests(unittest.TestCase):
    def test_direct_moments(self):
        z, w = flow((0, 1, 2)), flow((1, 3, 2))
        for law in (GammaLaw((1, 2, 3, 1), (2, 4, 2, 1), (F(1, 2), 0, 2, 1)),
                    GammaLaw((1, 2, 3, 1), (2, 4, 2, 1))):
            for h in (2, 3):
                self.assertEqual(law.pair(z, w, h), direct(law, z, w, h))
                self.assertEqual(law.pair(z, w, h), law.pair(w, z, h))
            if any(law.common):
                with self.assertRaises(ValueError):
                    law.pair(z, w, normalized=True)
        for h in (2, 4, 8):
            for a in (F(1, 2), 2):
                model = GammaLaw([a]*4, [a]*4)
                for norm in (True, False):
                    self.assertEqual(model.pair(z, w, h, norm),
                                     gamma_pairing(z, w, 4, a, h, normalized=norm))
        self.assertEqual(GammaLaw([1]*4, [1]*4, [1]*4).pair(z, z, 7), 0)
        symmetric = GammaLaw([2]*4, [3]*4, [1]*4)
        self.assertEqual(symmetric.degree_terms(z, z), (24, 0, 6))
        self.assertEqual(symmetric.degree_terms(z, w), (-8, 0, -2))
        self.assertEqual(permuted_pair(z, z, [1]*4, range(4), 1), 0)
        with self.assertRaises(ValueError):
            GammaLaw([1, 1], [1, 1], [2, 0])

    def test_dimension_extension(self):
        z = flow((0, 1, 2))
        old = GammaLaw([1, 2, 3], [3, 1, 2], [1, 0, 1])
        new = GammaLaw([1, 2, 3, 4], [3, 1, 2, 3], [1, 0, 1, 0])
        self.assertEqual(old.degree_terms(z, z), new.degree_terms(z, z))
        self.assertEqual(new.pair(z, z), old.pair(z, z))
        self.assertGreater(new.pair(z, z, 4), old.pair(z, z, 4))

    def test_angle_changes(self):
        rows = comparison()
        for stage in ("before", "after"):
            self.assertEqual(rows["iid"][stage]["changed"], 0)
            self.assertEqual(rows["unequal"][stage]["changed"], 0)
            self.assertEqual(rows["shared"][stage]["changed"], 91)
        self.assertEqual(rows["shared"]["before"]["coefficients"], (F(171, 8), F(33, 8), F(1, 4)))
        self.assertEqual(rows["normalized_mixture"], [F(1, 24), F(17, 240), F(1, 10)])


class PathTests(unittest.TestCase):
    def test_paths(self):
        rows = route_words.compare(EVIDENCE)
        self.assertEqual([p["transport"] for p in rows["paths"]][:4], [561, 519, 49, 100])
        self.assertEqual([s["native_faces"] for s in rows["spheres"]], [54]*4+[216])
        self.assertEqual(len(rows["relations"]), 6)
        self.assertTrue(all(r["minimum"] == 3 for r in rows["relations"]))
        self.assertEqual(rows["deep"]["minimum"], 7)
        self.assertEqual(len(rows["deep"]["choices"]), 8)
        self.assertEqual(len(rows["deep"]["sites"]), 8)
        word = rows["deep"]["word"]
        self.assertEqual(route_words.magnus(word, 3), {(): 1})
        self.assertEqual(route_words.magnus(word+route_words.inverse(word), 5), {(): 1})
        self.assertEqual(route_words.lifted_path(word), (route_words.ZERO, {}))

    def test_deck_direction(self):
        a = (1, 5, -1, -5)
        end, chain = route_words.lifted_path(a)
        self.assertEqual(end, route_words.ZERO)
        self.assertEqual(chain, {((1, 0, 0, 0), (4,)): 1, (route_words.ZERO, (4,)): -1})
        for i, j in combinations(range(4), 2):
            c = {(route_words.ZERO, (i, j)): 1}
            self.assertEqual(route_words.boundary(route_words.subdivide(c)),
                             route_words.subdivide(route_words.boundary(c)))


class PredictionTests(unittest.TestCase):
    def test_ties_and_tangent(self):
        r = steering.ranking([(True, dict(x=1)), (False, dict(x=0)), (False, dict(x=1))])
        self.assertEqual(r["scores"]["x"], dict(auc=F(3, 4), top=(1, 2)))
        u, v, w = (1, 0), (0, 1), (1, -1)
        self.assertEqual(steering.angles((u, u, u), (v, u, u))[3], 1)
        self.assertEqual(steering.angles((u, u, u), (v, v, w))[3], 0)
        self.assertEqual(steering.angles((u, u, u), (w, w, w))[3], F(1, 2))
        self.assertEqual(steering.cosine2(w, u, True), F(1, 3))

    def test_tangent_planes(self):
        # Frobenius overlap from actual orthogonal bases on the two rank-one cones.
        def orthogonal(term):
            for slot in range(-1, 3):
                factors = [v if i != slot else (-v[1], v[0]) for i, v in enumerate(term)]
                yield tuple(prod(word) for word in product(*factors))

        u, v, w = (1, 0), (0, 1), (1, -1)
        for g in product((u, v, w), repeat=3):
            h = (u, w, v)
            direct = sum(steering.cosine2(a, b) for a in orthogonal(g) for b in orthogonal(h))
            self.assertEqual(steering.angles(g, h)[5], direct)

    def test_pairs(self):
        rows = steering.completion()["pairs"]
        self.assertEqual((rows["total"], rows["positives"]), (31626, 756))
        self.assertEqual(rows["scores"]["moment2"]["top"], (324, 324))
        self.assertEqual(rows["scores"]["frame"]["auc"], 1)

    @unittest.skipUnless(CACHE, "verified Campaign I corpus")
    def test_flips(self):
        rows = steering.flip_panel(CACHE)
        self.assertEqual(sum(r["ranking"]["total"] for r in rows.values()), 238)
        self.assertEqual([(t["pair"], t["saving"]) for r in rows.values() for t in r["records"]
                          if t["saving"] > 0], [((8, 19), 2), ((2, 7), 1)])
        name = "oh-kim-moon"
        trial = next(x for x in rows[name]["records"] if x["saving"] == 1)
        # Match the slot assignment printed in the Campaign IV report.
        a = next(t for t in trial["replacement"] if sum(map(abs, t[1])) == 1)
        host = dict(sources(CACHE))[name].terms
        self.assertEqual(steering.cosine2(host[2].factors[0], host[12].factors[0]), F(1, 4))
        self.assertEqual(steering.cosine2(a[0], host[12].factors[0]), 1)
        self.assertEqual(steering.cosine2(a[1], host[19].factors[1]), 1)

    @unittest.skipUnless(CACHE, "verified Campaign I corpus")
    def test_second(self):
        rows = steering.second_panel(CACHE)
        self.assertEqual(sum(r["ranking"]["total"] for r in rows.values()), 177)
        self.assertEqual(sum(r["ranking"]["positives"] for r in rows.values()), 4)
        self.assertEqual(rows["oh-kim-moon"]["ranking"]["scores"]["align"]["auc"], F(55, 56))

    @unittest.skipUnless(os.getenv("COMPOSITION_PREDICTION"), "full lift prediction panel")
    def test_lifts(self):
        rows = steering.lift_panel()
        self.assertEqual([(r["total"], r["positives"]) for r in rows.values()],
                         [(5616, 4492), (1280, 1056), (114, 92), (29, 27), (143, 119)])
