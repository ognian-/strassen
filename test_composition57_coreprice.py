import unittest
from collections import Counter
from fractions import Fraction
from itertools import permutations, product

from composition.fiftyseven import _threeprices as t
from composition.fiftyseven import coregraph as cg
from composition.fiftyseven import coreprice, sevenplus
from composition.fortyseven.common import past


class CorePrice(unittest.TestCase):
    def test_patterns(self):
        # Independent coverage test on all 4^6 words.
        d = Counter()
        for z in t.words():
            reach = set()
            for a in range(6):
                for s in (-1, 1):
                    for p in permutations((1, 2, 3)):
                        q = (0, *p)
                        reach.add(tuple(q[z[(a + s * k) % 6]] for k in range(6)))
            self.assertEqual(z, min(reach))
            d.update(reach)
        self.assertEqual(len(t.words()), 95)
        self.assertEqual(d, Counter(product(range(4), repeat=6)))

    def test_edges(self):
        graph = past(57, "coregraph")[0]
        self.assertEqual(len(graph["details"]), 101)
        self.assertEqual(sum(r[1] for r in graph["details"]), 1074)
        self.assertEqual(graph["edges"], 5532)
        D = graph["graph"]
        t.geometry(D)
        codes, images = cg.transport()
        self.assertEqual(len(codes), 216)
        for r in images:
            for i, M in enumerate(D):
                self.assertEqual(D[r[i]], sum(1 << r[j] for j in t.bits(M)))

    def test_integer_separation(self):
        archive = past(57, "coreprice")
        self.assertEqual(archive["minimum"], 110)
        self.assertEqual(archive["triples"], 10272)
        a = [r for p in archive["cases"].values() for r in p]
        self.assertEqual(len(a), 124)
        self.assertEqual(sum(k for _, _, k, _ in a), 60086)
        self.assertTrue(all(Fraction(s) > 109 for _, _, k, s in a if k))
        self.assertEqual(sum(t[1] for t in a), 97)
        z = (1, 1, 2, 2, 3, 3)
        w = dict(coreprice.cases())["112233"]
        graph = past(57, "coregraph")[0]
        images = cg.transport()[1]
        args = (
            z,
            graph["graph"],
            coreprice.demands(graph["details"], images),
            list(t.stabilizer(z, images)),
        )
        self.assertEqual(coreprice.certify(*args, w), archive["cases"]["112233"])
        w[-1][1][0] = [0, 1, 2]
        with self.assertRaises(AssertionError):
            coreprice.certify(*args, w)

    def test_upper(self):
        p = past(57, "sevenplus")
        self.assertEqual(p["panels"], sevenplus.proposal())
        self.assertEqual([len(set(x)) for x in p["panels"]], [110] * 3)
        self.assertEqual(p["based"], p["both"])
        self.assertEqual(p["both"]["tables"], [64065628, 10092364, 2717146, 0])
        self.assertEqual(sum(p["free"]["walks"]), 399072960)
        self.assertEqual(p["free"]["walks"][-1], 0)


if __name__ == "__main__":
    unittest.main()
