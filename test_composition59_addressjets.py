import unittest

from composition.fiftynine import addressjets as a


class Recourse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = a.old(59, "addressjets")

    def test_walks(self):
        for d, e in [(1, 3), (2, 4), (3, 4)]:
            L = [r for r in self.data["sales"] if r[:2] == [d, e]]
            self.assertEqual(sum(r[6] for r in L), 416)
            self.assertTrue(all(r[5] is None for r in L))
            if e == 4:
                for p in ([1, 0, 1], [0, 1, 0]):
                    self.assertEqual(sum(r[6] for r in L if p in r[4]), 16)
        sample = a.old(58, "calibrations_decisions")["dated"][25]
        self.assertEqual(
            [[k[0][3][0] for k in r] for r in sample],
            [[23, 23], [22, 23], [12, 23], [11, 23]],
        )

    def test_declarations(self):
        for (z, w), n in zip(self.data["wire"].items(), [74, 68, 18]):
            self.assertEqual(len(w["records"]), n)
            for P, c, (h, g, o, t), (j, k, d, u) in w["records"]:
                self.assertGreater(h, 1)
                self.assertGreaterEqual(j, h)
                self.assertEqual(d, c)
                self.assertFalse(any(t >> i & 1 and i not in P for i in range(39)))

    def test_swaps(self):
        x = self.data["marked"]
        self.assertEqual(min(b[0] for i, j, b in x["two"]), 272)
        self.assertEqual(x["disjoint"][0], 36)
        b, m, p, q = x["fair"]
        self.assertEqual([b, m], [204, 218])
        W = a.old(58, "calibrations_decoder")["survey"]["overlap"]
        for fee, perm in [(m, p), (b, q)]:
            self.assertEqual(sum(W[i][j] for i, j in enumerate(perm)), fee)
            self.assertEqual(sum(W[perm.index(j)][j] for j in range(7)), fee)
        self.assertFalse(any(i == j for i, j in zip(p, q)))
