from itertools import product
from unittest import TestCase

from composition.fiftyseven import allstart as a, response as r
from composition.fortyseven.common import past


class Context(TestCase):
    def test_schedules(self):
        z = past(57, "allstart")
        lookup = a.classifier(z["table"])
        for j, D in enumerate(past(57, "response")):
            A, B = D["sides"]
            M = D["benefits"]
            for x, y in product(range(len(M)), range(len(M[0]))):
                i, u, v = lookup(list(zip(A["names"][x], B["names"][y], strict=True)))
                self.assertEqual((i, v - u), (j, M[x][y]))
            for k, P in enumerate(D["pricing"]):
                for w, x, y in P["example"]:
                    p = (P["test"], w) if k else (w, P["test"])
                    self.assertEqual(lookup(list(zip(*p, strict=True))), (j, x, y))
                self.assertEqual(
                    sum(n * f for n, f in P["histogram"]), sum(D["sides"][k]["counts"])
                )

    def test_minimal_probes(self):
        for j, (D, F) in enumerate(
            zip(past(57, "response"), past(57, "reread"), strict=True)
        ):
            M = D["benefits"]
            for i, (x, y) in enumerate(F["triangle"]):
                self.assertEqual(M[x][y], 1)
                self.assertFalse(any(M[x][b] for _, b in F["triangle"][i + 1 :]))
            self.assertEqual(len(F["triangle"]), D["rectangles"]["minimum"])
            for side, P in enumerate((M, list(zip(*M, strict=True)))):
                probes = D["sides"][side]["probes"]
                for i, row in enumerate(P):
                    t = probes["tree"]
                    while type(t) is list:
                        t = t[1 + row[t[0]]]
                    self.assertEqual(t, i)
                H = F["probes"][side]
                for h, n, tests in H["prices"]:
                    self.assertEqual(n, len(tests))
                    for i, row in enumerate(P):
                        for other in P[:i]:
                            self.assertGreaterEqual(
                                sum(row[v] != other[v] for v in tests), h
                            )
                self.assertEqual(probes["minimum"], H["prices"][0][1])
                self.assertIn(probes["adaptive"], ((5, 4), (3, 3))[j])

    def test_nonconstant_classes(self):
        P = r.Trie()
        one = P.node([(0, -1), (1025, -2)])
        two = P.node([(0, -2), (1025, -1)])
        self.assertEqual(r.separator(P, one, two), ([0], 1, 2))
