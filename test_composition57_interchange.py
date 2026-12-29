from math import comb
from unittest import TestCase

from composition.fiftyseven import interchange as t
from composition.fortyseven.common import past


class Paths(TestCase):
    def test_diagonal(self):
        D = past(57, "interchange")
        self.assertEqual(len(D["symbolic"]), 216)
        self.assertEqual(t.path(1, 0), [((0, 0), (1, 0))])
        for a, b, c, ac, left, right, loose in D["symbolic"]:
            u, v, w = [len(t.units(i)) for i in [a, b, c]]
            self.assertEqual(ac, u * (v * w**b) ** a)
            self.assertEqual(left, u * w**a * v * w**b)
            self.assertEqual(right, w * u**c * v**c)
            self.assertEqual(loose, right * w)
        one = D["positive"][0]
        self.assertEqual(one["names"], [4, 2])
        self.assertEqual(one["gate"], [[1, 1, 0], [1, 2, 4], [2, 1, 2], [2, 2, 0]])
        self.assertEqual(one["first_change"], [[4, 2]])
        self.assertEqual([r["copies"] for r in D["positive"][2:4]], [[2, 16], [16, 2]])
        for r in D["positive"]:
            c, a, b = r["size"]
            self.assertEqual(r["moves"][1], comb(c, 2) * a * b)

    def test_addresses(self):
        for v in past(57, "interchange")["visit"]:
            self.assertEqual(
                set(range(1, 32)) - {r[0] for r in v["separating"]}, {7, 14, 19, 26}
            )
            self.assertTrue(all(u != w for u, w in v["conditional"]))
            self.assertTrue(all(u == w for u, w in v["sign"]))
            self.assertEqual(v["all_dates"][-1][1], 4)
