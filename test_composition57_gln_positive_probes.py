import unittest

from composition.lvii_pilot.gln import positive_probes as z


class Seeds(unittest.TestCase):
    def test_five(self):
        for k in (0, 1, 2, 3):
            a = z.check((5, 5), 0, k)
            self.assertEqual(a["changed_base"], [1, 1])
            self.assertEqual(a["changed"], [6] * 4)

    def test_cubic(self):
        self.assertEqual(z.check((4, 9), 1, 1)["changed"], [12] * 4)

    def test_wrong_sign(self):
        pairs = z.inputs((3, 6))
        a = pairs[0][0]
        a[0] = z.add(a[0], z.E)
        with self.assertRaises(AssertionError):
            z.G.compare(pairs)
