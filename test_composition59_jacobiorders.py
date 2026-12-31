"""Audit total edits on the exact named arrivals and the tariff threshold."""

import json
import unittest
from pathlib import Path

from composition.fiftyseven.rightsets_marks import branch, cash, instance, options


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/jacobiorders.json"
            ).read_text()
        )

    def test_flag_threshold(self):
        for j, costs in self.data["flags"]:
            it = iter(costs)
            for p in (17, 23, 100):
                A = (2 * j + 1) * p
                B = 25 * (j + 1)
                for k in (0, 1):
                    for step in (0, 1, 2, 25):
                        W = A - B + step
                        if W < 9:
                            continue
                        rx = B + (W + 1 if k == 0 else 10)
                        ry = B + (8 if k == 0 else W)
                        h = next(it)
                        self.assertGreaterEqual(
                            h, max(min(A + 22, rx), min(A + 20, ry))
                        )
                        self.assertLessEqual(h, min(A + 22, max(rx, ry)))
                        third = max(
                            A + 20,
                            (j + 1) * (p + 9) + rx - B - 1,
                            2 * p + 39 if j == 1 else 0,
                        )
                        self.assertEqual(h, min(A + 22, max(rx, ry), third))
            self.assertIsNone(next(it, None))

    def test_intermediate_duel(self):
        for j, p, X, Y, h in self.data["threshold"]:
            A = (2 * j + 1) * p
            third = max(A + 20, (j + 1) * (p + 9) + X, 2 * p + 39 if j == 1 else 0)
            self.assertEqual(h, min(A + 22, 25 * (j + 1) + max(X + 1, Y), third))
        self.assertEqual(
            [v - (2 * j + 1) * p for j, p, X, Y, v in self.data["threshold"]],
            [22] * 5 + [20, 20, 21, 22, 22] * 8,
        )

    def test_edit_proof(self):
        records = self.data["charge"]
        states, bit, done, _ = instance(1)
        S = (1 << len(states)) - 1
        for z, j in ((516, 1), (129, 0)):
            S = branch(states, S, z, bit)[1][j]
        V = branch(states, branch(states, S, 768, bit)[1][1], 556, bit)[1][1]
        self.assertEqual(len(records["pairs"]), 14)
        for group in records["solutions"]:
            for (cap, M, E, W), total, proof, floor in group:
                self.assertGreaterEqual(floor, E)
                self.assertEqual(total, floor)
                self.assertIsNotNone(proof)
                a, _b, _y, K, u, l, _A, arms = proof
                self.assertEqual(W, len({u, l} - {0}))
                self.assertTrue(not u or not l or l in (4, u))
                fees = [0, 0]

                def play(
                    s, stage, row, h, w, c, d, used, slot=0, context=(proof, fees, cap)
                ):
                    proof, fees, cap = context
                    a, b, y, K, u, l, A, arms = proof
                    if stage == 2 and (done(s, 2) or done(s, 3)):
                        self.assertEqual(row[0], -2)
                        for j in (0, 1):
                            play(s, j, row[1 + j], h, w, c, d, used)
                        return
                    if stage < 2 and done(s, stage):
                        self.assertEqual(row, 0)
                        return
                    z, k, *rest = row
                    self.assertTrue(d > 0)
                    r = bool(z & used)
                    t, m, e, _, nc, nd = options(z, w, c, d, r, d, bit, k, 0)
                    live, children = branch(states, s, z, bit)
                    if slot:
                        x = (516, 129, a, b)[slot - 1]
                        self.assertTrue(cash(z, x, live, bit))
                        t += (x ^ z).bit_count() - z.bit_count()
                    fees[0] += m.bit_count()
                    fees[1] += e
                    self.assertLessEqual(h + t, cap)
                    if s == V:
                        self.assertEqual(d, 1)
                        self.assertEqual(y, z)
                        rest = [[-2, 0, 0]] * len(children)
                    for g, j in zip(children, rest, strict=True):
                        next_slot = 0
                        if j == -1:
                            if d == 3:
                                self.assertEqual(g, A)
                                j = [b, K[1], *arms[1]]
                                next_slot = u
                            else:
                                self.assertEqual(g, V)
                                j = [y, K[2]]
                                next_slot = l
                        play(
                            g,
                            stage,
                            j,
                            h + t,
                            k,
                            nc,
                            nd,
                            z if r else used | z,
                            next_slot,
                        )

                play(S, 2, [a, K[0], *arms[0]], 5, 0, 0, 3, 516 | 129)
                self.assertEqual(fees, [M, total])
