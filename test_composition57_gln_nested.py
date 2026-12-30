from unittest import TestCase

from composition.lvii_pilot.gln import nested as n


class TestPositive(TestCase):
    def test_constant(self):
        x = [[[1, 2], [-1, 0]]]
        self.assertIsNone(n.correct(x))
        self.assertEqual(n.correct(x, False), [[[0, 1], [0, 1]]])
        self.assertEqual(n.correct([[[3]]]), [[[3]]])
        self.assertIsNone(n.correct([[[-1]]]))

    def test_first_failure(self):
        base, scaled, p, q = n.obstacle(6, 3)
        self.assertEqual((p, q), (2, 3))
        self.assertEqual(list(map(sum, base[0])), [3, 6, 6, 5])
        self.assertEqual(n.data(scaled), tuple(2 * t for t in n.data(base)))
        with self.assertRaises(ValueError):
            n.correct(base)
        with self.assertRaises(ValueError):
            n.obstacle(8, 4)

    def test_joint_orbits(self):
        x = [[[1] * 5, [-1] * 5], [[-1] * 5, [1] * 5]]
        self.assertIsNone(n.correct([x[0]]))
        self.assertEqual(n.correct(x), n.make(5, 1, 2))

    def test_nested_corrections(self):
        x = n.make(8, 6, 3, 2)
        for t in range(8):
            for a, b, d in [(0, 2, 2), (1, 5, 4), (2, 6, 4)]:
                x[0][a][t] += 7 * (t % d - 1)
                x[0][b][t] -= 7 * (t % d - 1)
                x[1][a][t] -= 7 * (t % d - 1)
                x[1][b][t] += 7 * (t % d - 1)
        self.assertEqual(n.data(x), n.data(n.make(8, 6, 3, 2)))
        self.assertIsNotNone(n.correct(x))

    def test_small(self):
        counts = n.compare(2, 2, 1, 3)
        self.assertGreater(counts["inputs"], 10)
        self.assertGreater(counts["infeasible_ranked"], 0)
