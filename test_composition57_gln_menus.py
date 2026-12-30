import unittest

from composition.lvii_pilot.gln import menus as g


class Menus(unittest.TestCase):
    def test_one_tag_for_all_fibres(self):
        z = g.local(3, [1, 2, 1], 2)
        self.assertEqual(z["options"], 19)
        self.assertEqual(z["failures"], [list(range(9)), list(range(9, 18))])
        self.assertEqual(z["recovered_cells"], 54)

    def test_fixed(self):
        for r in range(1, 5):
            z = g.fixed(2, [1] * (r - 1) + [2])
            self.assertEqual((z["rows"], z["changed_cells"]), (r + 1, 2**r))
            self.assertEqual(len(z["recovered"]), 2)

    def test_group_cost(self):
        z = g.whole(2, [2, 2])
        self.assertEqual((z["global_options"], z["local_options"]), (5, 7))
        for group in ("D8", "Q8"):
            z = g.whole(group, [1, 1])
            self.assertEqual((z["global_options"], z["recovered_cells"]), (3, 64))
