"""LVI. Recount rank and ordinary chart masses and execute each decision tree."""

from collections import Counter
from fractions import Fraction as Q
from unittest import TestCase

from composition.fiftyfour.common import past


class RankQuestion(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = past(56, "rankflag")

    def test_population(self):
        ordinary = [0] * 128
        linear = Counter()
        for h, n in self.data["masses"]:
            ordinary[sum((v > 0) << j for j, v in enumerate(h))] += n
            linear[h[0], h[1], h[3]] += n
        self.assertEqual(ordinary, past(54, "chartmasks")["exact"])
        # Projectors with fixed kernel have 2^(r(4-r)) complements. The kernels
        # must contain 15, with 1,7,7,1 choices in the quotient.
        count = [4096 - 177, 1, 7 * 8, 7 * 16, 8]
        self.assertEqual(len(linear), 125)
        for (u, v, w), n in linear.items():
            self.assertEqual(n, count[u] * count[v] * count[w])

    def test_execute(self):
        for fs, pieces, trees in self.data["rules"]:
            for fee, p, t, controls, plan in trees:
                probes = bits = 0
                for h, n in self.data["masses"]:
                    passed = set()
                    k = len(plan) - 1
                    while type(k) is int:
                        j, b, yes, no = plan[k]
                        if b:
                            self.assertIn(b, fs)
                            self.assertIn(j, passed)
                            bits += n
                            k = yes if (1 << h[j]) & (2 * b) else no
                        else:
                            probes += n
                            if h[j]:
                                passed.add(j)
                                k = yes
                            else:
                                k = no
                    self.assertEqual(k, 0 not in h)
                self.assertEqual((probes, bits), (p, t))
                self.assertEqual(
                    p + Q(fee) * t, min(a + Q(fee) * b for a, b, _ in pieces)
                )
                if fee == "1/16":
                    self.assertEqual(
                        controls, [[4267, 0], [4912, 0], [4288, 0], [4888, 0]]
                    )

    def test_prices(self):
        D = {tuple(fs): ps for fs, ps, _ in self.data["rules"]}
        self.assertEqual(D[1,], past(55, "paidflag")["frontier"])
        self.assertEqual(D[5,], [[71823655907, 0, "0"]])
        points = {Q(r) for L in D.values() for _, _, r in L}
        points |= {Q(3729, 10116242)}
        for z in sorted(points):
            bills = {fs: min(p + z * t for p, t, _ in L) for fs, L in D.items()}
            choice = (1, 3) if z >= Q(3729, 10116242) else (1, 6)
            self.assertEqual(bills[choice], min(bills.values()))
            self.assertEqual(bills[choice] < bills[1,], z < Q(1140, 36797))
