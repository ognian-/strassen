from collections import Counter
from itertools import product
from random import Random
from unittest import TestCase

from composition.fiftyfour.common import old, past
from composition.fiftyfour.quotes4 import direct, prices, summary
from composition.fortyeight.fold import intersections


class Inspection(TestCase):
    def test_change(self):
        D = past(54, "quotes4")
        self.assertTrue(all(k[-1] == "unsat" for k in past(54, "quotecaps")))
        for i, Q in enumerate(D["pilots"]):
            X, Y, r, f = Q[:4]
            T = summary(X + [X[0]], Y + [0], r, f)
            self.assertEqual(Q[6:10], [list(T[6]), *T[7:10]])
            if i:
                self.assertEqual(Q[8].index(min(Q[8])), i + 1)
                self.assertEqual(Q[8].count(min(Q[8])), 1)
                self.assertLess(Q[-1][0], Q[7])
        self.assertEqual(D["pilots"][1][9], [19, 20, 20])

    def test_random(self):
        gen = Random(550)
        for n in range(1, 9):
            for _ in range(10):
                Z = [tuple(gen.randrange(21) for j in range(3)) for i in range(n)]
                f = gen.randrange(3)
                best, options = prices(Z, f)
                self.assertEqual(best, direct(Z, f)[0])
                self.assertEqual(
                    min(u for u in options[:3] if u is not None),
                    direct(Z, f, mode="double")[0],
                )


class Folding(TestCase):
    def test_local(self):
        C = past(24, "dispatch")["cells"]
        D = past(54, "fibrecost")
        self.assertEqual(
            Counter(t[2] for t in D["groups"]), {1: 65, 2: 28, 3: 12, 4: 23}
        )
        self.assertEqual(len(D["safe"]), 35)
        self.assertEqual(D["old"][-1], [[], 0, 128, 477])
        for V, blocks, v, skip in D["groups"]:
            for miss in range(4):
                limit = v - 1
                valid = any(
                    all(
                        all(
                            intersections(
                                [
                                    x | e
                                    for i, x in enumerate(V)
                                    if group[i] == j
                                    and (
                                        i != miss
                                        or miss
                                        and (miss == 3 or not e or e != (x & 258))
                                    )
                                ],
                                C,
                            )
                        )
                        for j in range(limit)
                        for e in (0, 2, 256)
                    )
                    for group in product(range(limit), repeat=4)
                    if len(set(group[:miss] + group[miss + 1 :])) == limit
                )
                self.assertEqual(valid, skip[miss][1] < v)

    def test_transfers(self):
        cells = past(54, "fibrecost")
        for d, o in zip(past(54, "redirect"), old("holes")):
            self.assertEqual(d["case"], o["case"])
            self.assertEqual(len(o["control"]), 2)
            self.assertEqual(len(d["fixed"][2]), 4)
            self.assertEqual(d["extra"][1], [[], 0, 128, 512])
            self.assertEqual([x[0] for x in d["drop"]], cells["safe"])
            for x, i, b, m, r, t in d["drop"]:
                self.assertEqual(r, [[], 0, 128, 511])
                if x != d["merged"][1]:
                    self.assertEqual((len(m), b), (2, int(x != d["merged"][0])))
                    self.assertEqual(t[0], [])
                else:
                    self.assertEqual((len(m), b), (0, 0))
