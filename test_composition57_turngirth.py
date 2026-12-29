import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
from math import prod

from composition.fiftyseven import _turnmatrix as tm
from composition.fiftyseven import turncube as c
from composition.fiftyseven import turngirth as g
from composition.fortyseven.common import past


class TurnGirth(unittest.TestCase):
    def test_short(self):
        self.assertEqual(g.early(), [[6, 5, 96], [7, 60, 960]])
        r = past(57, "turncube")[0]
        self.assertEqual(r["counts"]["0.2.0"], 64)
        self.assertEqual(r["counts"]["1.2.rows"], 240)
        expected = past(57, "turngirth")
        self.assertEqual(expected["composite"], g.nonrectangular())
        self.assertEqual(expected["rectangles"], g.largecells())
        for r, v, k, q in expected["parity"]:
            self.assertEqual((v, Q(k), Q(q)), (2 ** (r - 1), Q(-1, 2**r), Q(-1, 4**r)))

    def test_first_triples(self):
        for a, b in g.full_tests():
            self.assertEqual(b["binary"].get("111", 0), 0)
            self.assertEqual(b["binary"]["000"], 14)
            self.assertEqual(len(b["binary"]), 7)
            self.assertEqual(Q(b["third"]), Q(-1, 64))
            if a["population"] == 48:
                self.assertEqual(Q(a["third"]), Q(-1, 144))
                self.assertEqual(a["zero"], 2)

    def test_factorial_powers(self):
        V = (1, 2, 3)
        E = [((i, i % 3 + 1, k, k), 1) for i in V for k in range(4) if (i, k) != (3, 3)]
        E.extend([((3, 0, 3, 3), 1), ((0, 1, 3, 3), 1)])
        table = tm.labelled(tuple(E), V, lambda x, y: x)
        # One rectangular count at each vertex, matching the first two
        # incoming labels to the first two exits. Combine table entries.
        D, G, I, O = table
        I = {i: Counter({0: 2, 1: 2}) for i in V}
        O = {i: Counter({0: 2, 1: 2}) for i in V}
        G = {
            k: Counter({(0, 0): sum(v[i, j] for i, j in product((0, 1), repeat=2))})
            for k, v in G.items()
        }
        sites = {i: (0, 0) for i in V}
        loops = {1: 3, 2: 4, 3: 2}
        trials = Counter()
        for P in product(permutations(range(4)), repeat=3):
            x = 0
            for j in range(1, 5):
                x = P[2][P[1][P[0][x]]]
                if not x:
                    break
            if j == 4:
                trials[tuple(sum(p[i] < 2 for i in range(2)) for p in P)] += 1
        self.assertEqual(trials.total(), 3456)
        for r in product(range(3), repeat=3):
            raw = Q(
                sum(
                    n * prod(tm.falling(u, m) for u, m in zip(t, r, strict=True))
                    for t, n in trials.items()
                ),
                trials.total(),
            )
            orders = dict(zip(V, r, strict=True))
            for exposed in (False, True):
                s = 1
                if exposed:
                    for i, m in orders.items():
                        # Direct count of uniform weak compositions.
                        v = [
                            t
                            for t in product(range(loops[i] + 1), repeat=4)
                            if sum(t) == loops[i]
                        ]
                        s *= Q(sum(all(t[:m]) for t in v), len(v))
                self.assertEqual(
                    tm.moments((D, G, I, O), sites, orders, loops, exposed), s * raw
                )

    def test_physical_exposure(self):
        for a, b in g.full_tests():
            for d in [a, b]:
                T = d["active"]
                E = tm.edges(d["input"], T if d["frozen"] else None)
                L = tm.labels(E, T, d["mode"])
                measurements = dict(zip(T, d["choices"], strict=True))
                for r in product((0, 1), repeat=3):
                    count = sum(
                        n
                        for row, n in d["binary"].items()
                        if all(u == "1" or not m for u, m in zip(row, r, strict=True))
                    )
                    law = tm.moments(
                        L,
                        measurements,
                        dict(zip(T, r, strict=True)),
                        dict.fromkeys(T, 1),
                    )
                    self.assertEqual(law, Q(count, d["population"]))
                self.assertTrue(list(c.law(L, T)))


if __name__ == "__main__":
    unittest.main()
