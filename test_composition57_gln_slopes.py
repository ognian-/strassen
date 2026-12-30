from unittest import TestCase

from composition.lvii_pilot.gln import slopes as s


class PanelTests(TestCase):
    def test_graph(self):
        self.assertEqual(s.graph_rank([(0, 1), (1, 2), (2, 0)]), 3)
        self.assertEqual(s.graph_rank([(0, 1), (1, 2), (2, 3), (3, 0)]), 3)
        self.assertEqual(
            s.graph_rank([(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]), 6
        )
        self.assertEqual(s.graph_rank([]), 0)

    def test_admissions(self):
        h = s.incidence()
        self.assertEqual(
            sum(m.bit_count() == 5 and n == 0 for m, n in enumerate(h)), 162
        )
        self.assertEqual(len(s.fixed(s.read_test(h))), 9)
        self.assertEqual(abs(s.slope_certificate()["minor"]), 31720)
