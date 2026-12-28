import unittest

from gmpy2 import mpq as Q

from composition.fiftyfive.clockwall import quote as old
from composition.fiftyfour._clockopt import EPS
from composition.fiftyfour._drift import jobs
from composition.fiftysix.twoscales import CAPS, R8, adverse, onset, prev, quote, row


class IndependentPrices(unittest.TestCase):
    def test_strict(self):
        z = Q("239912/497303")
        d = onset(z, 0)
        self.assertTrue(2 * EPS < d < 3 * EPS)
        self.assertEqual(quote(532468, d), prev(z, 532468))
        self.assertEqual(quote(532468, d - EPS / 10**5), z)

    def test_old(self):
        for n in CAPS:
            self.assertEqual(quote(n, EPS, EPS), old(n, (8, 9)))
            self.assertEqual(quote(n, EPS), old(n, (8, 20)))
            self.assertEqual(quote(n, 0, EPS), old(n, (9, 20)))

    def test_physical(self):
        V = jobs()[1]
        z = Q("239912/497303")
        a = onset(z, 0)
        h = adverse(z, a)
        B = [x + h * y for x, y, _ in V]
        A = [
            abs(B[i] + z * h * c * (1 - a * int(i == 8)))
            for i, (_, _, c) in enumerate(V)
        ]
        self.assertEqual(A[9], A[10])
        self.assertEqual(
            sorted(A)[-5] * max(map(abs, B)), sorted(map(abs, B))[-5] * max(A)
        )

    def test_coincident(self):
        for n in CAPS:
            block = row(n)["8"][4]
            for (p, q), (r, s), u in block[1][::47]:
                h = Q(q + r, 2 * 10**24)
                self.assertLess(h, R8)
                self.assertEqual(quote(n, h), Q(u))
                self.assertEqual(quote(n, h, EPS), Q(u))
