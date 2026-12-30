import unittest

from composition.lvii_pilot.gln import probe_cycles as z


class LayerCosts(unittest.TestCase):
    def test_baseline(self):
        p = [{z.X: -1, z.O: 1}, {z.X: 1, z.O: -1}]
        self.assertEqual(z.price(p), 2)
        self.assertEqual(z.span_price(p, p[::-1]), 0)

    def test_displacement(self):
        self.assertFalse(z.consistent(7, 3, [0, 1, 2]))
        self.assertFalse(z.consistent(5, 2, [0, 1, 2, 3, 4]))

    def test_edges(self):
        for d in [3, 5, 7]:
            for rho in range(d):
                e = z.edges(d, rho)
                self.assertEqual(len(set(e)), 2 * d)
                self.assertEqual({((-j) % d, (-i) % d) for i, j in e}, set(e))
                self.assertEqual(any(i == j for i, j in e), rho in [1, d - 1])

    def test_triple(self):
        a = z.test_offset(3, 0)
        self.assertEqual((a["words"], a["offset_supports"]), (6, 7))
