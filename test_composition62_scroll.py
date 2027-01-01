"""Independent arithmetic and transfer checks for the LXII physical carriers."""

import json
import unittest
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

HERE = Path(__file__).parent / "artifacts/campaign62"


def data(s):
    return json.loads((HERE / f"scroll_{s}.json").read_text())


A = (19, 7, 13, 10, 28, 22)
V = {t: tuple(t * x % 33 for x in A) for t in range(1, 33) if t % 3 and t % 11}


def floors(b, v):
    return sum((x + y) // 33 for x, y in zip(b, v, strict=True))


class TestScroll(unittest.TestCase):
    def test_orders(self):
        d = data("tube")
        self.assertEqual(d["actual_powers"], [6, 21, 56])
        self.assertEqual(
            [r[1] for r in d["late"]], [12] * 4 + [6] * 5 + [4] * 4 + [3] * 5
        )
        for k, n, b, t, j, h in d["late"]:
            self.assertEqual(sum(b), k)
            self.assertEqual(sum(j), n - 1)
            self.assertEqual(sum(h), 60 - (k - 33) * n)
            for i, x in enumerate(b):
                self.assertEqual(n * x + h[i] + V[t][i], 32 + 33 * j[i])
            for l in range(1, n):
                self.assertTrue(
                    all(floors([l * x for x in b], v) >= l for v in V.values())
                )

    def test_layers(self):
        a = data("peel")
        self.assertEqual([len(x) * 5 for x in a["rounds"]], [75, 110, 25, 20])
        self.assertEqual(len(a["left"]), 21)
        d = a["tail"]
        self.assertEqual([b for b, _ in d["fixed"]], [[0, 14, 7, 8, 5, 0]])
        for r, n, tests in d["layers"]:
            self.assertEqual(sum(c for t, c in tests), comb(38 - r, 4))
            self.assertLess(n * (34 - r), 33)
        for b, w in d["axis"]:
            if w is None:
                self.assertEqual(b, [0, 0, 0, 2, 32, 0])
            else:
                n, t = w
                self.assertLess(floors([n * x for x in b], V[t]), n)
                self.assertLess(n * (36 - b[4]), 33)

    def test_oriented_five_cycle(self):
        v, e, h = data("peel")["tail"]["mixed"]
        self.assertIn(tuple(v), V.values())
        self.assertEqual(floors(e, v), 4)
        self.assertEqual(sum(h), 55)
        # Test all 32 support patterns without using the sufficiency inequality.
        # Each active position can be used up to five times, with total at most five.
        failures = set()
        for c in product(range(6), repeat=5):
            n = sum(c)
            if n > 5:
                continue
            b = [32 * x + 2 * c[(i + 1) % 5] for i, x in enumerate(c)] + [0]
            if any(floors(b, v) < n for v in V.values()):
                self.assertEqual(n, 5)
                failures.add(frozenset(i for i, x in enumerate(c) if x))
        for mask in product(range(2), repeat=5):
            support = {i for i, x in enumerate(mask) if x}
            clash = any(i in support and (i + 1) % 5 in support for i in range(5))
            self.assertEqual(any(f <= support for f in failures), clash)

    def test_clocks(self):
        d = data("clocks")
        self.assertEqual(len(d["proper_subsets"]), 62)
        self.assertNotIn(0, d["proper_subsets"])
        for k, h, (s, m) in d["zero_crossing_control"]:
            hist = [Fraction(x) for x in h]
            self.assertEqual(sum(hist), 33)
            self.assertEqual(sum(i * x for i, x in enumerate(hist)), 99)
            self.assertLess(hist[3], 33)
            self.assertEqual(tuple(x % 33 for x in m), A)
            self.assertEqual(sum(m), 66)
            q = (k - 3, 3 - k, 2, -2, 1, -1)
            self.assertTrue(
                all(x + Fraction(s) * y > 0 for x, y in zip(m, q, strict=True))
            )

    def test_linear(self):
        d = data("linear")
        c = d["census"]
        self.assertEqual(len(c) * 330, 12540)
        self.assertEqual([j for j, (_, v, _) in enumerate(c) if 0 in v], [13])
        self.assertTrue(all(c[13][2][0]))
        self.assertEqual(d["control"], [[], [], []])
        self.assertEqual(d["known"][0], [112, 156, 100, 322, 54, 1])

    def test_quadratic_prices(self):
        x = [16, -8, 4, -2, 1]
        y = [x[-i:] + x[:-i] + [0] for i in range(5)]
        gradient = [
            [
                min(2 * r, s + t)
                for r, s, t in zip(y[i], y[(i + 1) % 5], y[(i + 2) % 5], strict=True)
            ]
            for i in range(5)
        ] + [[0, 0, 0, 0, 0, 22]]
        costs = [
            22 - sum(min(a, b) for a, b in zip(gradient[0], g, strict=True))
            for g in gradient
        ]
        self.assertEqual(costs, [33, 63, 57, 57, 63, 43])
        cyclic = {
            tuple(k for k in range(5) if 2 * v[k] + v[k - 1 if k else 4] == 66)
            for v in V.values()
            if v[5] == 11
        }
        self.assertEqual(len(cyclic), 10)
        self.assertEqual({len(k) for k in cyclic}, {3})

    def test_real_basis(self):
        d = data("paired")
        for sign, k, bonus, det, p in d["stable"]:
            self.assertEqual((sign, bonus, det), ((-1) ** (1 + k), 23, 1))
            self.assertEqual(p[5:], [(-x) % 3 for x in p[4::-1]])
        self.assertEqual([r[-1] for r in d["full_intersection"]], [14, -27, -23])
        for _, v, _, x, y in d["tangents"][:2]:
            self.assertTrue(min(x + y) > 60)
            self.assertGreaterEqual(sum(v), 160)

    def test_omissions(self):
        d = data("omission")
        self.assertEqual(d["first"], [[387, 0, 3585, 3564], 17])
        self.assertTrue(
            all(max(r[1] for r in p["surplus_395"]) < 0 for p in d["trials"])
        )
        at392, at395 = d["design"]
        self.assertEqual(at392[0]["kept"], 12697)
        self.assertTrue(all(s > 22 for _, _, _, s in at392[1][:2]))
        self.assertEqual(at395[1][-1][-1], -109)
        p = d["nonzero_pairs"]
        self.assertEqual((p["count"], p["worst"][0]), (528, 4))
        self.assertEqual(p["best"][0] - comb(p["degrees"][22] + 4, 4), 154)


if __name__ == "__main__":
    unittest.main()
