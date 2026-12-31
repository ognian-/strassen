import unittest

from composition.fiftynine.spiralangles import read


class Angular(unittest.TestCase):
    def test_purchases(self):
        D = read("spiralangles", 59)
        self.assertEqual(len(D["fresh"]), 4)
        for t in D["policy"]:
            for i, (k, r, tree, held) in enumerate(t):
                self.assertTrue(all(0 <= c <= b and d <= b for a, b, c, d, e in held))
                if i >= 2:
                    self.assertGreaterEqual(t[i - 2][2]["cost"], tree["cost"])
                if r:
                    self.assertGreaterEqual(t[i - 1][2]["cost"], tree["cost"])

    def test_graph(self):
        D = read("spiralangles", 59)
        self.assertEqual(len(D["closures"]), 10)
        self.assertTrue(any(q[1] for i, r, p, q in D["closures"]))
