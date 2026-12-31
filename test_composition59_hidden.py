"""Independent verification of damage partitions, dates and recomposed clocks."""

import json
from itertools import product
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine._conceal import price
from composition.fiftynine._units import population
from composition.fiftynine.blind import E, mul, power
from composition.fiftynine.shortmark import histories
from composition.fiftynine.together import masks


def data(s):
    return json.loads((ARCHIVE / (s + ".json")).read_text())


def original(w):
    names = {}
    rows = []
    for x in population():
        seq = []
        for i in range(9):
            c = E
            for j, y in enumerate(x, 1):
                if i != j:
                    c = mul(c, power(y, w[j - 1]))
            seq.append(names.setdefault(c, len(names)))
        rows.append(seq)
    return np.array(rows, dtype=np.int32).T


class TestUnknown(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.L, cls.R = histories(population())

    def test_calendar(self):
        retuned = data("retune")
        self.assertEqual([r["cost"] for r in retuned], [15, 12, 22, 18])
        for r in retuned:
            self.assertEqual(sum(r["weight"]), r["cost"])
            self.assertEqual(len(r["partition"]), r["names"])
            self.assertEqual(
                sorted(x for g in r["partition"] for x in g), list(range(9))
            )
            Y = original(r["weight"])
            for G in r["partition"]:
                for i, j in product(G, repeat=2):
                    H = (Y[i][self.L] != Y[j][self.R]) @ (1 << np.arange(30))
                    ok = np.logical_or.reduce([(H & m) == m for m in masks()])
                    self.assertTrue(ok.all())
            for b in r["proof"]:
                for _, _, k, D in b:
                    self.assertIn(k, range(len(self.L)))
                    self.assertTrue(all(any(m >> d & 1 for d in D) for m in masks()))
                bins = price([(i, j, v) for i, j, v, _ in b])
                self.assertTrue(bins is None or len(bins) > r["names"])

    def test_first_losses(self):
        rows = data("markdates")
        self.assertEqual(len(rows), 11)
        self.assertEqual(
            [[p[:2] for p in r["any"]["bills"][1:]] for r in rows[:7]],
            [
                [[6, 2], [15, 3]],
                [[15, 3]],
                [[5, 2], [18, 3]],
                [[15, 3]],
                [[2, 2], [3, None]],
                [],
                [[15, 2]],
            ],
        )
        for i, r in enumerate(rows):
            self.assertEqual(bool(r["full"]["first"]), i == 4)
            Y = original(r["weight"])
            for t, k, j, v, h, D in r["any"]["first"]:
                z = sum(
                    (1 << l)
                    for l, (x, y) in enumerate(zip(self.L[v], self.R[v], strict=True))
                    if Y[k, x] != Y[j, y]
                )
                self.assertEqual(h, z)
                self.assertEqual(max(D), t)
                self.assertTrue(all(any(m >> (u - 1) & 1 for u in D) for m in masks()))
                self.assertFalse(any(h >> (u - 1) & 1 for u in D))
                q = (1 << (t - 1)) - 1
                self.assertTrue(any((m & q & ~h) == 0 for m in masks()))

    def test_vectors(self):
        records = data("hiddenmark") + [data("markedweight")["hidden"]]
        for a in records:
            Y = original(a["weights"])
            conflicts = []
            for i in range(9):
                for j in range(i, 9):
                    K = Y[i, :, None] == Y[j, None, :]
                    np.fill_diagonal(K, False)
                    if K.any():
                        conflicts.append([i, j, np.argwhere(K)[0].tolist()])
            self.assertEqual(a["vectors"]["conflicts"], conflicts)
        last = records[-1]
        self.assertEqual(
            [len(last[k]["partition"]) for k in ("vectors", "all", "early")], [8, 2, 1]
        )
        self.assertEqual([len(r["all"]["partition"]) for r in records[:4]], [3] * 4)

    def test_prefix_rates(self):
        tabs = data("tickprices")
        self.assertEqual(len(tabs), 18)
        for t, r in tabs:
            self.assertIn(t, range(3))
            self.assertLessEqual(len(r["partition"]), r["names"])
            self.assertEqual(
                r["cost"], (16 if r["names"] == 1 else 14) if r["low"] else 8
            )
            self.assertEqual(sum(r["weight"]), r["cost"])
