from unittest import TestCase

from composition.lvii_pilot.gln import adaptive as a


class TestAdaptive(TestCase):
    def test_exact(self):
        for k in range(15):
            for r in range(1, 4):
                self.assertEqual(a.cover(k, r)[0], a.formula(k, r))
        self.assertNotIn(6, a.cover(27, 3)[1])
        self.assertIn(9, a.cover(27, 3)[1])
        self.assertEqual(a.direct(2, 1), 1)

    def test_mixed(self):
        f = a.mixed()
        self.assertEqual(len(f["first"]), 6)
        self.assertEqual(len(f["second"]), 6)

    def test_totients(self):
        self.assertEqual(a.cover(10, 1)[0], 32)
        self.assertEqual(a.cover(10, 2)[0], 22)
        self.assertEqual(a.cover(10, 10)[0], 1)
