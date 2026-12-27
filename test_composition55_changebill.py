"""Rebill the actual trajectories and the switching addresses."""

import json
import unittest

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.changebill import IX, M, V, data, rates


class Bills(unittest.TestCase):
    def setUp(self):
        self.s = json.loads((ARCHIVE / "changebill.json").read_text())

    def test_bill(self):
        for p in self.s["panels"] + self.s["shift"]:
            t, u, s, w = p["prices"]
            costs = rates(w)
            for x, y, *plans in p["rows"]:
                opts = plans[:4] + ([plans[-1][-1]] if plans[-1] else [])
                for idx, (v, ids, ties) in enumerate(opts):
                    rows = [p["paths"][i] for i in ids]
                    self.assertEqual(
                        ties, [i for i, r in enumerate(rows) if r[-1] == v]
                    )
                    self.assertEqual(v, max(r[-1] for r in rows))
                    if idx != 1:
                        self.assertEqual(len({r[0] for r in rows}), 1)
                    if idx == 0:
                        self.assertEqual(len({r[1] for r in rows}), 1)
                    if idx == 3:
                        self.assertEqual(rows[0][1], rows[1][1])
                    if idx in (1, 2):
                        self.assertEqual(rows[1][1], rows[3][1])
                    for j, (q, r, z, fee, gross) in enumerate(rows):
                        bill = fee
                        at = [x, y]
                        change = [0, 0]
                        for loc, price, scale in [
                            (q, M["early"], t),
                            (r, M["early"], u),
                            (z, M["late"][j % 2], 4),
                        ]:
                            a, b, h = V[loc]
                            self.assertNotEqual(a, b)
                            move = [k for k in (0, 1) if at[k] != V[loc][k]]
                            self.assertLessEqual(len(move), 1)
                            for k in move:
                                bill += scale * price[at[k]][V[loc][k]]
                                if not change[k]:
                                    bill += int(costs[at[k]]) * s
                                change[k] += 1
                                at[k] = V[loc][k]
                            self.assertEqual(
                                h, int(change[0] > 0) + 2 * int(change[1] > 0)
                            )
                        self.assertEqual(bill, gross)
                        self.assertTrue(set(M["requirements"][j]) <= set(at))
                        if p["rule"] == "locked":
                            self.assertEqual(change[0], 0)
                        if p["rule"] == "survive":
                            self.assertEqual(min(change), 0)
                        if p["rule"] == "replace":
                            self.assertLessEqual(change[0], 1)

    def test_edges(self):
        for dual in (False, True):
            U, _ = data("replace", 1, 2, 1, dual)
            i = IX[3, 12, 0]
            lo, hi = 1, 22 if dual else 16
            for half in range(50):
                T, B, C, S = (U[j][i] for j in (1, 3, 4, 5))
                total = min(max(c * 2, x * 2 + half) for c, x in zip(C, S))
                self.assertEqual(
                    total < min(B * 2, T * 2 + half), 2 * lo < half < 2 * hi
                )
