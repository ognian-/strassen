"""Check the local algebra, dimension counts and the independent pencils control."""

import unittest

import sympy as sp

from composition.sixtytwo.pencils import chart, ellipse


class SurfaceTests(unittest.TestCase):
    def test_base_maps(self):
        actual = ellipse()["candidates"]
        self.assertEqual(
            [
                x["change"]
                for x in actual
                if x["additive_pair"] and x["width_classes"][0] != 1
            ],
            ["49/t"],
        )

    def test_global_loss(self):
        source = chart()
        self.assertEqual(source["prefix_dimensions"][1].index(0), 6)
        maps = [sp.Matrix(t) for t in source["changed"]]
        self.assertTrue(all(x.det() == 1 for x in maps))
        self.assertEqual(sp.prod(maps), sp.eye(2))
        self.assertNotEqual(maps[1], maps[5])
        self.assertEqual(maps[0], maps[4])

    def test_critical_projection(self):
        # Local incident branches y=u^2 and the dual branch with parameter v.
        # h=(u-v)^2+v^(j+1) has a critical algebra of length j.
        u, v = sp.symbols("u v")
        for j in range(1, 12):
            h = (u - v) ** 2 + v ** (j + 1)
            g = sp.groebner([sp.diff(h, u), sp.diff(h, v)], v, u)
            self.assertEqual(g.reduce(v - u)[1], 0)
            for x in [v, u]:
                self.assertEqual(g.reduce(x**j)[1], 0)
                self.assertNotEqual(g.reduce(x ** (j - 1))[1], 0)
            self.assertEqual(h.subs(v, u), u ** (j + 1))

    def test_forced_rank(self):
        for d, minimum in [(3, 41), (7, 45)]:
            feasible = []
            for n in range(91):
                for rank in range(9):
                    if (n > 18 and rank < 7) or (n > 36 and rank < 8):
                        continue
                    if 54 - n <= 21 // d - 2 + 16 - rank:
                        feasible.append(n)
            self.assertEqual(min(feasible), minimum)
