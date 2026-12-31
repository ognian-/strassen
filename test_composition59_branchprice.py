import unittest
from collections import Counter

from composition.fiftynine import branchprice as b
from composition.fiftynine.addressjets import old


class Branch(unittest.TestCase):
    def test_late(self):
        pay = Counter()
        for word in ("0" * 58, "1" * 58, ("0001" * 15)[:58]):
            b.check(word, 6, pay)
        self.assertEqual(
            set(pay),
            set(b.product(("chain", "partial", "full", "final", "pair"), range(2))),
        )
        self.assertTrue(all(pay[k, 0] == pay[k, 1] for k, h in pay))

    def test_chain(self):
        for cap in range(4, 20):
            k = 2
            n = 0
            for i in range(1, 20):
                self.assertLessEqual(5 * i - 2 * (n + 1), 4)
                n += k
                k = min(2 * k, cap)

    def test_record(self):
        self.assertEqual(b.run(), old(59, "branchprice"))
