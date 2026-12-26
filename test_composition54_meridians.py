"""Independent checks for colored meridians, twists, and cyclic readings."""

from itertools import product
from unittest import TestCase

from composition.fiftyfour.basingaudit import act, conjugate
from composition.fiftyfour.basingmoves import example
from composition.fiftyfour.common import past
from composition.fiftyfour.eighthreturns import KEYS, readings, three
from composition.fiftyfour.stemcolors import shared
from composition.fiftyfour.steminvariants import SIX, K, L, coordinates, signal
from composition.fiftythree._rings import diff, forget, material, parts, reading, trace
from composition.fiftythree.rootmarks import cycle
from composition.route_words import commutator


class MeridianCosts(TestCase):
    def test_equal_orbits(self):
        p = past(54, "eighthreturns")["same"]
        a, b = map(tuple, p["transported"])
        U, V, W = readings(a)
        R, S, T = readings(b)
        self.assertEqual(U, R)
        self.assertNotEqual(V, S)
        self.assertNotEqual(W, T)
        for x, y in zip((U, V, W), (R, S, T), strict=True):
            self.assertEqual(forget(x), forget(y))
        self.assertEqual(len(p["stabilized"]), 8)
        self.assertEqual(
            [z[2][1] for z in past(54, "eighthreturns")["gap"]["cases"]], [22, 14]
        )

    def test_actual_words(self):
        x, y = example()
        data = past(54, "basingmoves")
        a, b = data["crossings"]["two"][0][2:]
        q, r = act(x, a[-1])[0], act(y, b[-1])[0]
        self.assertEqual(forget(reading(q, 7)), forget(reading(r, 7)))
        self.assertEqual(shared(diff(q, r, 7), {4, 5}), 6)
        self.assertEqual([len(s[2]) for s in data["crossings"]["one"]], [11, 13])
        self.assertEqual(len(data["turns"]["steps"]), 7)
        self.assertEqual(len(data["crossings"]["pure"][2]), 14)
        self.assertEqual(a[1] * b[1], 30)
        self.assertEqual(three(q), (8, -4, 8))
        self.assertEqual(three(r), (0, 0, 0))

    def test_composite_changes(self):
        a, b = material((1, 2, 0), [(5, 6), (5, 5, 6, 6), ()], True)
        d = parts(a)[0]
        u, v = coordinates(forget(trace(d, d)), SIX)
        self.assertEqual(2 * v, u)
        q, r = conjugate(a, 0, 3, -2), conjugate(b, 5, 0, 3)
        f = forget(diff(q, r, 7))
        self.assertEqual(f.get(L, 0) - f.get(K, 0), -forget(diff(a, b, 7))[K])
        self.assertEqual(forget(signal())[K], -1)
        p = past(54, "stemchoice")["torsion"]
        self.assertEqual(p["periods"], [48, 12])
        self.assertTrue(all(x % 8 == 0 for x in p["steps"]))
        self.assertEqual(p["target"] % 8, 4)
        self.assertEqual(past(54, "stemcolors")["named3"]["turns"], [18, 3, 4])

    def test_extrapolation(self):
        w = commutator((1,) * 4, commutator((2,), (3,)))
        for x, y in ((1, 0), (2, 0), (2, 1), (0, 2)):
            w = conjugate(w, x, y, -1)
        self.assertEqual(three(w), (0, 240, 0))
        for w in product((0, 1), repeat=5):
            if sum(w) < 2:
                continue
            p = cycle(w)
            g = w.index(1) + w[::-1].index(1) + 1
            q = 2 * (len(w) - g) - sum(w) + 1
            a, b = material(p, [()] * 5, True)
            self.assertFalse(b)
            self.assertEqual(
                coordinates(forget(reading(a, 8)), KEYS), (4 * q, -2 * q, 4 * q)
            )
