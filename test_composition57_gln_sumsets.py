import unittest

from composition.lvii_pilot.gln import sumsets as s


class Sumsets(unittest.TestCase):
    def test_packing_witnesses(self):
        record = s.seven()
        for case in record["cases"]:
            for cert in case["certificates"]:
                rules = []
                for b, j in zip(
                    case["representative"], cert["orientations"], strict=True
                ):
                    pair = s.pairings(sum(1 << i for i in b))[j]
                    rules.append(s.row(pair))
                v = tuple(
                    sum(
                        (1 if j > 0 else -1) * rules[abs(j) - 1][i]
                        for j in cert["signed_rows"]
                    )
                    for i in range(7)
                )
                self.assertEqual(v, cert["relation"])
                self.assertIn(
                    sorted(abs(x) for x in v if x),
                    [[1, 1], [2, 2], [3, 3], [4, 4], [1, 1, 2]],
                )

    def test_progressions(self):
        self.assertEqual(s.labels([0, 1, 3], 7), [0, 1, 2, 3, 4, 6])
        with self.assertRaises(AssertionError):
            s.labels([0, 1, 2], 7)

    def test_full_list_collision(self):
        c = s.collision(547, [0, 1, 3], [0, 2, 9, 11, 12])
        self.assertLessEqual(c["rank"], 60)
        self.assertNotEqual(c["left"], c["right"])
