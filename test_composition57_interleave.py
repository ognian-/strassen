from itertools import product
from unittest import TestCase

from composition.fiftyseven import interleave as p
from composition.fortyseven.common import past


class Delay(TestCase):
    def test_trace(self):
        self.assertEqual(p.trace((1, 5, 1, 7)), p.trace((7, 5, 1, 1)))
        self.assertNotEqual(p.trace((0, 8, 0)), p.trace((0, 0, 8)))
        self.assertNotEqual(p.trace((0, 15, 0)), p.trace((0, 0, 15)))

    def test_advertised(self):
        d = past(57, "interleave")
        self.assertEqual([a["k"] for a in d["attained"]], [4, 18, 22, 32])
        for a in d["attained"]:
            self.assertEqual(a["Q"][: a["k"]], a["Z"][: a["k"]])
            self.assertEqual(a["Q"][: a["k"]], a["robust"][: a["k"]])
        self.assertEqual([r[0] for r in d["trials"] if not r[5]], [19, 23, 11])
        self.assertEqual(d["trials"][2][-1], [[3, 6]])

    def test_brute(self):
        for alpha in ((28, 32), (4, 4, 18, 22, 32), (4, 10, 18, 22, 32)):
            for n in range(1, 6):
                for e in range(n + 1):
                    best = max(
                        33 * e + sum(alpha[j] for j in c)
                        for c in product(range(len(alpha)), repeat=n - e)
                        if sum(c) <= e
                    )
                    self.assertEqual(best, p.latest(n, e, alpha))

    def test_odd_expenditure(self):
        for n in range(1, 109):
            self.assertEqual(p.last(n, (28, 32)), (4 * n + 8) // 9)
            for x in (4, 10):
                self.assertEqual(
                    p.last(n, (4, x, 18, 22, 32)), (7 * n + 8) // 9 + (n % 18 == 9)
                )
        self.assertEqual(p.latest(9, 7, (4, 10, 18, 22, 32)), 285)

    def test_diagonal(self):
        d = past(57, "erased")
        for a in d["ends"]:
            i, word, *_ = a["costs"][0]
            self.assertEqual((i, len(word)), (-1, 2))
        for n in range(1, 7):
            diagonal = (1 << n) - 1
            self.assertEqual(sum((diagonal >> i) & 1 for i in range(n)), n)
            for x in range(1 << n):
                if x != diagonal:
                    self.assertTrue(diagonal & ~x)
