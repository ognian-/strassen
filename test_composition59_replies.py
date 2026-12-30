"""Replay all exposed trees with direct hidden state propagation."""

import json
import unittest
from fractions import Fraction as Q

from composition.campaign59 import ARCHIVE
from composition.lix_pilot.tetrahedral import transition


def count(tree, sign, d):
    def go(t, n, w):
        if not n:
            return (sum(w) if t == ("+" if sign == 1 else "-") else 0), 0
        cut, new, left, right = t
        if new:
            w = [sum(w) // 5] * 5
        win = restart = 0
        for bit, child in enumerate((left, right)):
            a = [
                v * (min(d, (5 - i) * cut) if bit else max(0, d - (5 - i) * cut))
                for i, v in enumerate(w)
            ]
            b = [
                sum(v * transition(sign, i, j) for i, v in enumerate(a))
                for j in range(5)
            ]
            u, v = go(child, n - 1, b)
            win += u
            restart += v
        return win, sum(w) * (20 * d) ** n if new else restart

    n = 0
    t = tree
    while isinstance(t, list):
        n += 1
        t = t[2]
    return go(tree, n, [1] * 5)


def check_batches(tree, sizes):
    if not sizes:
        return
    nodes = [tree]
    for _ in range(sizes[0]):
        assert len({n[0] for n in nodes}) == 1
        nodes = [c for node in nodes for c in node[2:]]
    for n in nodes:
        check_batches(n, sizes[1:])


class Replies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ARCHIVE / "replies.json").read_text())

    def certify(self, v, d):
        p, r = Q(v["prior"]), Q(v["mix"])
        a, b = v["trees"]
        target = Q(v["guarantee"]) * v["scale"]
        for x, y, t in (a, b):
            self.assertEqual(p * x + (1 - p) * y, target)
            self.assertEqual([x, y], [count(t, s, d)[0] for s in (1, -1)])
        for i in (0, 1):
            self.assertEqual(a[i] * r + (1 - r) * b[i], target)

    def test_batch(self):
        for k, v in self.data.items():
            if k.isnumeric():
                for x, y, t in v["trees"]:
                    check_batches(t, list(map(int, k)))
            if k not in ("threshold", "support", "equipment"):
                self.certify(v, 60)

    def test_prices(self):
        def f(k):
            return Q(self.data[k]["guarantee"])

        self.assertEqual(f("4"), f("31"))
        self.assertTrue(
            f("paid")
            < f("planned")
            < f("4")
            < f("22")
            < f("13")
            < f("112")
            < f("choice")
        )
        self.assertEqual(f("112"), f("1111"))
        self.assertEqual(f("1111"), f("two"))
        self.assertEqual(self.data["1111"]["bayes"], self.data["choice"]["bayes"])

    def test_fee(self):
        p = Q(self.data["1111"]["prior"])
        v = Q(self.data["1111"]["guarantee"])
        for fee, diff, charge, tree in self.data["threshold"]["steps"]:
            a, b, c, d = map(Q, tree[:4])
            scale = 5 * 1200**4
            for s, x, y in [(1, a, c), (-1, b, d)]:
                self.assertEqual(count(tree[-1], s, 60), (x * scale, y * scale))
            self.assertEqual(p * a + (1 - p) * b - v, Q(diff))
            self.assertEqual(p * c + (1 - p) * d, Q(charge))
            self.assertEqual(Q(diff), Q(charge) * Q(self.data["threshold"]["fee"]))

    def test_grid(self):
        for row in self.data["equipment"]:
            for name in ("higher", "lower"):
                self.certify(
                    row[name], 2 ** (row["power"] * (row["bits"] - (name == "lower")))
                )
            self.assertLess(
                Q(row["lower"]["guarantee"]), Q(self.data["4"]["guarantee"])
            )
            self.assertGreater(
                Q(row["higher"]["guarantee"]), Q(self.data["4"]["guarantee"])
            )

    def test_randomness(self):
        self.assertEqual(
            [a[:2] for a in self.data["support"][-1]],
            [["", [30]], ["1", [30]], ["11", [12, 30]]],
        )
        self.assertEqual(Q(self.data["1111"]["mix"]).denominator % 5, 0)
        self.assertEqual(Q(9, 10) ** 2 * 2, Q(81, 50))
