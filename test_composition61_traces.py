"""Small independent checks on the twenty-scroll support certificate."""

import unittest
from math import comb

from composition.sixtyone import traces


class TraceTest(unittest.TestCase):
    def test_poles(self):
        for d in (2, 4):
            self.assertEqual(len(list(traces.terms(d))), comb(d + 4, 4))
        data = traces.counts(19, traces.SHIFT)
        self.assertEqual((data["cost"], data["full"]), (372, 10660))
        self.assertEqual(data["kept"], 10389)
        self.assertEqual(sum(data["forbidden"]), 271)

    def test_budget(self):
        cap = 10 * (traces.dim(19) + traces.dim(18) - 30) - comb(10, 2) * 12
        self.assertEqual(cap, 10380)
        for t, slack in [(34, -39), (35, 9), (36, 56)]:
            data = traces.counts(19, (32, 32, 32, 32, t))
            self.assertEqual(data["kept"] - cap, slack)

    def test_a_pair_is_not_two(self):
        q = traces.scrolls()
        a = traces.finite_block(q[0] + q[1], 9)
        b = traces.finite_block(q[0] + q[2], 9)
        self.assertEqual(traces.restrictions([a, a])[-1], 9)
        self.assertEqual(traces.restrictions([a, b])[-1], 18)


if __name__ == "__main__":
    unittest.main()
