from unittest import TestCase

from composition.lvii_pilot.gln import modtwo as m


class ModTwoTests(TestCase):
    def test_equivariant(self):
        d = m.primitive()
        self.assertEqual(d["pfaffian_zero"], 16)
        self.assertEqual(len(set(d["image_matching"])), 15)
        self.assertEqual(m.companion(m.V), m.V)

    def test_types(self):
        table = m.cycle_table()
        self.assertEqual(len(table), 11)
        self.assertEqual(table["11112"]["outer"], "222")
        self.assertEqual(table["11112"]["fixed"], [3, 2])
        self.assertEqual(table["1113"]["outer"], "33")
        self.assertEqual(table["1113"]["a"], table["33"]["b"])
        self.assertNotEqual(table["1113"]["a"], table["33"]["a"])

    def test_subgroups(self):
        c = m.census()
        self.assertEqual(sum(c["counts"].values()), 1455)
        self.assertEqual(c["counts"]["cyclic_only_4"], 30)
        self.assertEqual(c["counts"]["cyclic_only_8"], 45)

    def test_twists(self):
        e = m.example()
        self.assertEqual(e["rational_ranks"], [2, 1])
        self.assertIn([17, 4, -8], e["traces"])
