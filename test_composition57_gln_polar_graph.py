from unittest import TestCase

from composition.lvii_pilot.gln import polar_graph as g


class PolarGraphTests(TestCase):
    def test_graph(self):
        d = g.graph()
        self.assertEqual(d["infinity_after_12"]["prym"], [4, 4, 4, 4, 24])
        self.assertEqual(d["infinity_after_12"]["ordered"], [2, 2, 2, 2, 12])
        self.assertEqual(d["zero"]["plane"], [1] * 6 + [6] * 4)

    def test_mixed(self):
        d = g.inner_data()
        self.assertEqual(d["pair_counts"], {"-6": 90, "-2": 180, "2": 360})
        self.assertEqual(d["two_marked"], [1] * 8 + [5])
        self.assertEqual(d["ordinary_star"], [1] * 4)
        self.assertEqual(d["decoder"][-1], 10)

    def test_base_changes(self):
        d = g.tame()
        self.assertEqual(
            [r["degree"] for r in d],
            [[0, 0], [0, 5], [8, 0], [12, 5], [8, 13], [20, 13]],
        )
        self.assertEqual([sum(r["conductor"]) for r in d], [38, 33, 30, 21, 17, 5])
