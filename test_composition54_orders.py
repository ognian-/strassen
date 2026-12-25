"""Offset schedules, exact decoder costs, erasure and calendar constraints."""

import json
import unittest
from fractions import Fraction as Q
from itertools import permutations

import numpy as np

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import _addresses as ad
from composition.fiftyfour import accuracy, backup, service
from composition.liv_pilot import inverse


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Schedules(unittest.TestCase):
    def test_calendar(self):
        for result in saved("orders")["tables"]:
            for policy in ("open", "frozen"):
                data = result[policy]
                p = data["p"]
                O, X = ad.route(p, ad.menu(p, policy))
                # Direct window check without the batch-change shortcut.
                paid = set()
                for H in O:
                    if policy == "frozen":
                        self.assertEqual(set(H[:p]), set(range(p)))
                    s = H * 2
                    for i in range(2 * p):
                        y = sum(1 << j for j in s[i : i + p])
                        paid.add(min(y, (1 << (2 * p)) - 1 - y))
                self.assertEqual(len(paid), len(X))
                self.assertEqual(len(O), data["orders"])
                self.assertEqual(len(X), len(ad.panel(p)[0]))
                if p <= 5:
                    rows = inverse.reconstruct(p, X)
                    self.assertEqual(inverse.bounds(rows)["sup"], data["factor"])
                else:
                    R, _ = ad.inverse(p, X)
                    i = data["address"]
                    self.assertEqual(int(R[i] @ np.sign(R[i])), data["factor"])
                    for j in range(p):
                        A = i & ~(1 << [k for k in range(2 * p) if i >> k & 1][j])
                        self.assertFalse(
                            sum(
                                R[A | 1 << k] for k in range(2 * p) if not A >> k & 1
                            ).any()
                        )

    def test_ranks(self):
        for p in (3, 4, 5):
            _, H, masks = ad.panel(p)
            h = (1 << p) - 1
            q, _bound = ad.cuts(p)
            for i, _, r, _, _ in q:
                X = [x for x in masks if (int(x) & h).bit_count() <= i]
                self.assertEqual(np.linalg.matrix_rank(H[X]), r)
        self.assertEqual([ad.cuts(p)[1] for p in range(3, 8)], [2, 5, 13, 36, 98])

    def test_median(self):
        for p in (3, 4):
            _O, X = ad.route(p, ad.menu(p, "open"))
            R, _ = ad.inverse(p, X)
            B = ad.panel(p)[2]
            U = list(map(int, B[: len(B) // 2]))
            D = sorted([(j, int(sum(abs(R[j])))) for j in U], key=lambda q: -q[1])
            for i in U:
                (e, _), (g, _), _ = accuracy.price(R, D, i, int(abs(R).max()))
                expected = 0
                for j in U:
                    a = R[j].tolist()
                    b = R[i].tolist()
                    options = {Q(0)} | {Q(u, v) for u, v in zip(a, b) if v}
                    val = min(
                        abs(t) + sum(abs(u - t * v) for u, v in zip(a, b))
                        for t in options
                    )
                    expected = max(expected, val)
                self.assertEqual((e, g), (expected, expected))
        self.assertEqual(saved("accuracy")[-1]["rational"][-1][1], "3389/3")

    def test_erasure(self):
        for p in [3, 4]:
            B = saved("orders")["small"][str(p)]
            for tag in ("short_backup", "quick_backup"):
                C = B[tag]
                for i, x in enumerate(C["addresses"]):
                    Q0 = C["addresses"].copy()
                    del Q0[i]
                    rows = inverse.reconstruct(p, Q0)
                    self.assertEqual(set(map(abs, rows[x].values())), {1})
                    self.assertEqual(len(rows[x]), len(Q0))
        data = saved("backup")
        self.assertEqual([t["extra"] for t in data], [2, 3, 5, 6, 5])
        self.assertEqual([t["one"]["integral"] for t in data], [25, 30, 0, 0, 305])

    def test_circle(self):
        # Exhaust the six physical labels without reducing by rotation.
        p = 3
        base = [0, 1, 2, 3, 4, 5]
        for Y in [(7, 14), (7, 14, 28), (7, 11, 13)]:
            sig, patterns = service.views(Y, p)
            A = []
            for w in permutations(base):
                windows = ad.observe(w)
                if set(Y) <= {v for x in windows for v in (x, x ^ 63)}:
                    A.append(tuple(sig[i] for i in w))
            self.assertCountEqual(set(A), patterns)

    def test_ideals(self):
        # This failure would disappear if testing only parity.
        self.assertFalse(backup.sufficient(np.array([[3, 1], [9, 1]]), [0, 1]))
        self.assertTrue(backup.sufficient(np.array([[3, 1], [2, 1]]), [0, 1]))
        p = 7
        O, X = ad.route(p, ad.menu(p, "open"))
        R, _ = ad.inverse(p, X)
        data = saved("service")
        self.assertEqual((data["binary"], data["integral"], data["two"]), (92, 28, 19))
        for h, A, _, _, V in data["all"]:
            self.assertTrue(backup.sufficient(R, A))
            self.assertEqual(
                h, int(np.count_nonzero((abs(R[A]) == 1).sum(axis=0) == 0))
            )
            if V:
                self.assertEqual(backup.prove(p, R, O[-1], V), h)
        self.assertEqual([z[0] for z in data["frontier"]], [25, 31])
        self.assertEqual(backup.prove(p, R, O[-1], data["unit"]["plan"]), 0)
