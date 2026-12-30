from unittest import TestCase

from composition.lvii_pilot.gln import segre as s


class SegreTests(TestCase):
    def test_graph(self):
        self.assertEqual(len(s.P), 6)
        self.assertEqual(s.incidence()["integral_graph"], [2, 4, 4, 4, 12])

    def test_geometry(self):
        x, y, r = s.check(s.EXAMPLES[1])
        self.assertEqual(x, (-524, 41, 484, 344, -169, -176))
        self.assertEqual(tuple(r), (1, 24, -24, 12, -4, 3))
        self.assertEqual(s.quartic(y), 0)

    def test_exceptional(self):
        t = s.chart((2, 3, -1, 1, -1))
        x = s.additive(t)
        self.assertEqual(len(set(s.branch(t)[0])) < 6, True)
        self.assertEqual(s.normal_quartic(s.polar(x)), (0,) * 6)
        self.assertTrue(s.certificate(-6, -4, -2))
