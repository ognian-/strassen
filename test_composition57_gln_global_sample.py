import unittest

from composition.lvii_pilot.gln import global_sample as g


class GlobalSample(unittest.TestCase):
    def test_boundary_menu(self):
        for ordered, cells in [(True, 18), (False, 6)]:
            p = g.boundary(3, 1, 1, 2, ordered)
            self.assertEqual(p["recovered_cells"], cells)
            self.assertEqual(p["mandatory_options"], 9)
            self.assertEqual(p["fibres"][1]["failed"], [4, 5, 6, 7])
            self.assertEqual(len(set(p["orders"])), 9)

    def test_fixed_repetitions(self):
        self.assertEqual(g.fixed(5, 2, 3)["changed"], 5)
        self.assertEqual(g.fixed(17, 4, 1)["changed"], 17)

    def test_multiplicities_and_collision(self):
        row = {(0, 0): 0, (1, 0): 3}
        first = [0, 0, 1, 1]
        tag = g.classify(first, row, 7)
        self.assertEqual(g.decode(tag, [0, 0, 4, 4], 7), {0: [0, 0], 3: [1, 1]})
        self.assertIsNone(g.classify([0, 3], row, 7))

    def test_each_code(self):
        for d in range(2, 11):
            a, b = g.code(d, False)
            mark = g.marks(a, b, 1 << (d + 1))
            self.assertEqual(len(set(mark.values())), d * (d + 1) // 2)
            a, b = g.code(d, True)
            mark = g.marks(a, b, d * d)
            self.assertEqual(len(set(mark.values())), d * d)
