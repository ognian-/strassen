import unittest

from composition.lvii_pilot.gln import jumps as j


class Jumps(unittest.TestCase):
    def test_blind(self):
        for off in (0, 24):
            self.assertIsNone(j.prices(set(range(off, off + 24)))[24])
        self.assertEqual(j.prices(set(j.FULL))[24], 7)
        self.assertEqual(j.set_failure(), [0, 20, 24, 39])

    def test_odd(self):
        for n, t, p, panel in j.designs():
            self.assertEqual(n, len(panel))
            self.assertTrue(all(j.prices(set(panel), v)[24 + v] <= p for v in j.VERT))
            if n == 25 and t == 1:
                self.assertEqual(max(j.all_missing(panel, 1)), 37)

    def test_filter(self):
        self.assertEqual(sum(1 for _ in j.matching(12)), 1666)
        for t, row in enumerate(j.systems(7)):
            self.assertFalse(j.hit(row, [], 2))
            self.assertTrue(j.hit(row, [z for z, _ in j.NEAR[t]][:2], 1))
