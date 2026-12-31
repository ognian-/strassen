import unittest

from composition.fiftynine import ninetransfer as n


class Nine(unittest.TestCase):
    def test_local(self):
        R = n.panel()
        self.assertEqual(n.rank([v[:5] for v in R[:4]]), 4)
        self.assertEqual(n.rank([[v[i] for i in [0, 5, 6, 7, 8, 9]] for v in R[4:]]), 5)
        self.assertTrue(all(sum(v) == 3 for v in R))

    def test_global(self):
        D = n.old(59, "ninetransfer")
        self.assertEqual(D["lists"]["ordered"][1], 10)
        self.assertEqual(sum(z for k, m, z in D["lists"]["cases"] if m or k > 8), 198)
        self.assertEqual(sum(z for k, z in D["control"]), 703 * 4)
