"""Independent endpoint games, physical null tests and prices for LXII."""

import unittest
from fractions import Fraction as Q
from functools import cache

from composition.fiftynine.gocstep import I, purchase, response
from composition.sixty.renewgalleries import (
    demand,
    gallery,
    positive,
    probe,
    roots,
    sub,
)
from composition.sixty.renewmotion import BANK
from composition.sixtyone.calibrations import old
from composition.sixtyone.displacedtilt import HIGH
from composition.sixtytwo.displacedcost import old_data
from composition.sixtytwo.displacedphase import condition


def direct(m, t, p, word, pause):
    # Work in the absolute chamber, using all lifts with matrix-valued labels.
    group = gallery(m)
    signs = (-1, 1)
    target = {(k, s): demand(m, h, s * t) for k, h in enumerate(group) for s in signs}
    values = {
        (j, k, s): probe(a, *BANK[j]) for (k, s), a in target.items() for j in (1, 2)
    }

    def sees(x, y):
        a, b = sub(y, x)
        if p:
            return not (a + b * min(roots(m, p))) % p
        return not positive(m, (-a, -b)) and not positive(m, (a - 500, b))

    # Every closed interval clique fits the right endpoint of some leftmost centre.
    windows = {
        (j, x): frozenset((k, s) for k, s in target if sees(x, values[j, k, s]))
        for j in (1, 2)
        for x in set(values.values())
    }

    @cache
    def before(H, n):
        if len({target[i, s] for i, k, s, r in H}) <= 1:
            return True
        if n == len(word):
            return False
        j = word[n]
        poss = {windows[j, values[j, k, s]] for i, k, s, r in H}
        for window in poss:
            origins = [h for h in H if (h[1], h[2]) in window]
            for d in (-1, 1, 0) if pause else (-1, 1):
                nextH = {
                    (i, (k + d * (-1) ** k) % (2 * m), s, r) for i, k, s, r in origins
                }
                if d:
                    nextH.update((i, k, s, 0) for i, k, s, r in origins if r)
                if before(frozenset(nextH), n + 1):
                    break
            else:
                return False
        return True

    success = before(frozenset((i, i, s, 1) for i, s in target), 0)
    before.cache_clear()
    return success


class Readback(unittest.TestCase):
    def test_words(self):
        data = old(62, "displaced")
        self.assertEqual(data["full"][0], 4)
        self.assertEqual([x[0] for x in data["full"][1:]], [5, 4, 5, 4])
        self.assertEqual(len(data["clients"]), 12)
        for m, t, p, _, counts in data["clients"]:
            self.assertEqual(counts, [24, 8])
            for w in data["words"]:
                self.assertTrue(direct(m, t, p, w[0], len(w[0]) == 4))
        self.assertFalse(direct(5, 11, 0, (1, 1, 1, 1), True))

    def test_threshold(self):
        t = HIGH**2
        e = Q("1e-6")
        z = Q("6.1e-8")
        self.assertLess(Q(1, 2) - (e - Q("2e-35") - Q("4e-24")) / (4 * t), z)
        self.assertLess(
            Q("1.415") ** 2 * z, (Q(".00036") - 4 * (4 * z + Q("5e-8"))) ** 2
        )
        self.assertLess(Q(".00036") * Q("1.001") ** 2 + 16 * e, Q(".0004"))
        self.assertLess(max(old(61, "displacedtilt")["checks"]["gain_milli"]), 63392)

    def test_grid(self):
        # The null identities are polynomials of degree at most two.
        for w in (0, 1, 2):
            D = list(response((w, -2, 2, -w)))
            for z in purchase(I, I) + D:
                f = z[0] - z[6] + w * z[2]
                g = z[1] + z[3] - z[7] + (1 - w) * z[5]
                h = z[8] - z[12] - z[14] + (w - 1) * z[10]
                v = z[9] - z[15] + w * z[11]
                self.assertEqual(
                    (z[2] + z[4], z[11] + z[13], f + h, g + v, f - g, f + v), (0,) * 6
                )
            private = [[-z[2], z[5], -z[10], z[13]] for z in D]
            self.assertEqual(
                private, [[2 * int(i == j) for j in range(4)] for i in range(4)]
            )
        self.assertEqual(
            [x[2:] for x in old(62, "displacedgrid")],
            [[305, 406], [50, 406], [54, 406]],
        )

    def test_prices(self):
        oldbank = old(61, "displaced49")
        banks = old(62, "displacedcost")["banks"]
        for i, row in enumerate(oldbank["fixed"] + [oldbank["variable"]]):
            b = banks[i]
            ordinary, c, inner = old_data(i)
            self.assertEqual(c, (3, -1, 4, 2, 1, 2, 1))
            self.assertIn((0, 0, 1, 0, 1, 0, 0), ordinary)
            self.assertEqual(
                [max(map(abs, a)) for a in zip(*inner, strict=True)], b["max"]
            )
            self.assertGreater(b["lower"], 100)
            for name, j in [("mixed", 3), ("separated", 4)]:
                costs = [Q(x[0]) for x in b[name]]
                self.assertEqual(costs[0], max(Q(x[0]) for x in row[j]["prices"]))
                self.assertEqual(costs, sorted(costs, reverse=True))
                self.assertGreater(costs[-1], b["lower"])
            self.assertEqual(b["mixed"][-1][0], b["separated"][-1][0])

    def test_late_sign(self):
        before = set()
        for row, chart in zip(
            old(62, "displacedphase"), old(61, "displacedphase"), strict=True
        ):
            self.assertLess(62821, Q(row["lower"]))
            self.assertLess(Q(row["upper"]), 62822)
            self.assertLess(Q(row["early"][1]), 140805)
            before.add(row["early"][0])
            self.assertEqual(chart["reports"]["localone"][1][0][1], row["target"])
            for _, reading in [
                (row["upper"], row["measured"]),
                (row["early"][1], row["early"][2]),
            ]:
                self.assertLess((reading[0] + 10**6), row["target"] * 10**8)
            _, v = chart["designs"]["localone"]["b"]
            self.assertGreater(condition(Q(v), Q(0)), 250000)
        self.assertEqual(len(before), 1)


if __name__ == "__main__":
    unittest.main()
