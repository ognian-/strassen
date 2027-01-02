"""Cross-check the sharp prices, thresholds and admissible witnesses."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven.movement import read


def panel(x):
    return read("movement_" + x, 66)


class Durable(TestCase):
    def test_paid(self):
        for r, q, c in panel("receipt"):
            self.assertIn(r, (2, 6))
            self.assertEqual(c, 2647868282 if q in (0, 4) else 0)
        x = panel("pause")
        self.assertEqual(x["lower"][0], 460800)
        k, b, t, v, (l, d, a, _, *u) = x["interleaving"]
        self.assertEqual((k, b, l, d, t % 16, a % 16), (6, 29, 5, 25, 8, 8))
        self.assertEqual(v[: t // 16] + v[t // 16 + 1 :], u)
        self.assertEqual(v[t // 16] >> 4, u[a // 16] >> 4)

    def test_gate(self):
        from composition.sixtyone.movement_nineteen import RIVALS, C

        for w, a, b, tmp in panel("gate"):
            self.assertEqual([len(x[2]) for x in tmp], [0, 48])
            l, r = tmp
            self.assertEqual(l[0][:10], r[0][:10])
            j = RIVALS.index((a, b))
            self.assertEqual(len({t[j] for t in C}), 7)
            for x in r[2]:
                self.assertEqual(len({C[q][j] for q in w[-4:] + x}), 7)
        data = panel("book")
        v = {}
        for prefix, actions, tail, bits in data["cover"]:
            m = len({j for i, j in actions})
            self.assertEqual(bits, (m + sum(1 << j for j in tail) - 1).bit_length())
            v[tuple(prefix)] = m
        self.assertEqual((v[(2, 11)], v[(10, 11)], data["price"]), (64, 28, 9))
        r = panel("gap")["prices"]
        self.assertEqual(len(r), 9)
        self.assertTrue(all(x[6] == 350001 and x[3] > x[5] and not y for x, y in r))

    def test_losses(self):
        R = panel("losses")
        self.assertEqual((R["ordinary"], len(R["results"])), (644, 6))
        bad = Counter(
            (i, str(c)) for i, tests in R["results"] for j, c, p in tests if p is None
        )
        self.assertEqual(bad, {(7717535748, "adaptive"): 5, (7717535748, "[3]"): 5})
        self.assertEqual(
            {j: p for j, p in panel("rescue")},
            {j: 487 for j in [1418, 1419, 1420, 1426, 1428, 1429]},
        )

    def test_cross(self):
        D = panel("cross")
        self.assertEqual(
            [sum(v) for v in zip(*(z[3] for z in D["charges"]))], [0, 0, 24799]
        )
        self.assertEqual(
            [sum(v[i] for v in D["exterior"]) for i in (1, 2)], [152100, 49276]
        )
        self.assertEqual(sum(m for g, a, b, m in D["order"]), 2**18)
        self.assertIn([52, 126513, 107127, 1024], D["order"])
        self.assertIn([50, 126513, 0, 2048], D["order"])
        self.assertEqual(
            [v[2] for v in panel("turn")["data"]],
            [2, 2, 4, 6, 10, 20, 2, 2, 4, 5, 9, 16],
        )

    def test_strip(self):
        from composition.sixtysix.movement_edge import cells, image

        R = panel("edge")
        U = Q(R["sup"])
        L, x, w = R["minimum"]
        lo = cells(Q(L))
        self.assertEqual(Q(L), image(Q(x), w))
        W = R["chart"]
        self.assertEqual(
            (len(W), len({z[4] for z in W}), len(R["forced"])), (47, 33, 33)
        )
        for i, j, a, b, w, _, _, rank in W:
            self.assertTrue(rank)
            self.assertGreater(image(Q(a), w), lo[j][0])
            self.assertLessEqual(image(Q(b), w), lo[j][1])
        self.assertEqual(Q(W[-1][3]), U)
        self.assertEqual(Q(W[35][3]), Q(x))

    def test_power(self):
        R = panel("sensor")
        for date, rows in R["checks"]:
            maxima = [v[3][-1][0] for v in rows]
            self.assertEqual(
                maxima,
                [
                    x[date - 1]
                    for x in (
                        [7, 4, 2, 1, 1, 1],
                        [7, 4, 2, 2, 1, 1],
                        [3, 2, 1, 1, 1, 1],
                        [3, 2, 1, 2, 1, 1],
                    )
                ],
            )
            for v in rows[:2]:
                self.assertTrue(v[3][-1][0] == 1 or v[4])
        z = 0
        all_ = set()
        for i in range(512):
            all_.add(z)
            z = (729 * z + 91) % 512
        self.assertEqual((len(all_), z), (512, 0))

    def test_physical(self):
        W = read("waves_cut", 66)
        self.assertEqual(len(W["cuts"]), 40)
        self.assertTrue(all(z[4] is not None and z[6] == 2 for z in W["cuts"]))
        H = Counter()
        for x, y, cells, hist in W["actions"]:
            self.assertEqual(cells, 8)
            for k, g, c, *_ in hist:
                self.assertLessEqual(k, g)
                H[g] += c
        self.assertEqual(H, {0: 1726, 1: 174, 2: 23, 3: 20, 4: 1})
        C = read("waves_exact", 61)["groups"][0]
        steps = read("waves_product", 62)["cuts"]

        def ok(word):
            pair = (4, 2)
            for z in word:
                pair = [steps[z][i] for i in pair]
            return all("1" in C[v]["codes"][0] for v in pair)

        self.assertFalse(
            any(ok(w) for n in range(4) for w in product((0, 1), repeat=n))
        )
        self.assertTrue(ok([1, 0, 0, 1]))
