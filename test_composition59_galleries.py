import unittest
from itertools import product

from composition.fiftynine import galleries as g


class Galleries(unittest.TestCase):
    def test_shells(self):
        for r, edges, triangles, pairs in ((1, 35, 21, 42), (2, 343, 231, 525)):
            a = g.diamonds(r)
            self.assertEqual((a["edges"], a["triangles"]), (edges, triangles))
            self.assertEqual(a["different"], {"(1, 1)": pairs})
            self.assertEqual(a["outside_for_distinct"], 0)
            self.assertEqual(a["backtracks"]["(3, 1)"], 7 * 4 ** (r - 1))
            self.assertEqual(a["backtracks"]["(1, 3)"], 7 * 4 ** (r - 1))
        self.assertEqual(g.diamonds()["entries"], {"(2, True)": 28, "(-2, True)": 28})

    def test_signs(self):
        a = g.cocycles()
        self.assertEqual(
            (a["tables"], a["imaginary_square_ok"], a["impostors"]), (1024, 16, 112)
        )
        self.assertEqual(
            g.alpha(1, 2) * g.alpha(3, 4) - g.alpha(2, 4) * g.alpha(1, 6), 2
        )
        for x, y, z in product(range(8), repeat=3):
            c = lambda a, b: -1 if a & 1 and b & 2 else 1
            self.assertEqual(c(x, y) * c(x ^ y, z), c(x, y ^ z) * c(y, z))

    def test_swaps(self):
        for a, b, joint, separate in g.interchange()["diagonal_and_separate"]:
            self.assertEqual(joint - separate, a * b)
        for x, y, first, second in g.interchange()["koszul"]:
            self.assertEqual(first, -second)
