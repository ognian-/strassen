"""A full-cap test using only bit projections of the physical portfolios."""

import json
import unittest
from itertools import permutations
from pathlib import Path

from composition.fiftynine.addressjets import old
from composition.sixty.calibrationsjets import prune, signal

BASE = Path(__file__).parent / "artifacts" / "campaign60"


class Prices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = json.loads((BASE / "calibrationsjets.json").read_text())

    def test_mobile(self):
        W = old(57, "wirecycle")
        A = [
            [
                (m, m ^ (1 << j), 0, 1, r)
                for m, d, r, _ in W["records"]
                if d == 6
                for j in range(14, 39)
                if m & (1 << j)
            ]
        ]
        A.extend(z["portfolio"] for z in old(57, "wirebills") if z["portfolio"])
        B = [[u for u in g if not u[2]] for g in A]
        C = []
        for g in B:
            best = min(t[3:] for t in g)
            C.append([t for t in g if t[3:] == best])
        for name, family, total in [
            ("direct", A, 74),
            ("single", B, 68),
            ("best", C, 18),
        ]:
            W = self.R["prefixes"][name]["prices"]
            self.assertEqual(len(W), total)
            D = [{(m, m & b) for m, b, *_ in g} for g in family]
            for p, _, cost, _, table in W:
                P = sum(1 << j for j in p)
                bad = 0
                for G in D:
                    first = {}
                    varying = {}
                    for m, b in G:
                        r = m & P
                        if (r ^ P).bit_count() > 2:
                            continue
                        delta = first.setdefault(r, b) ^ b
                        varying[r] = varying.get(r, 0) | delta
                    for r, value in varying.items():
                        bad |= r & ~value
                for cap, (one, two, limit) in enumerate(table, 1):
                    self.assertEqual(bool(one[-1]), cap >= cost)
                    self.assertEqual(two, limit)
                full = (1 << (1 << len(p))) - 1
                local = sum(1 << i for i, j in enumerate(p) if bad & (1 << j))
                self.assertEqual(
                    two, [0 if local & b else full for b in range(len(two))]
                )

    def test_actual_switches(self):
        self.assertEqual(
            self.R["signals"]["viable"],
            [
                [1, 3, [0, 1], 416],
                [2, 4, [0, 1, 8], 384],
                [2, 4, [0, 8], 32],
                [3, 4, [0, 1, 8], 384],
                [3, 4, [0, 8], 32],
            ],
        )
        t = [[0, 0], [1, 0], [1, 1], [0, 1]]
        a = [3, 0, 9, 2]
        b = [4, 5, 0, 0]
        self.assertEqual(
            signal(t, a, b, 1, 2, 1),
            prune(
                [
                    (a[i], max(b[j], b[k]), a[h])
                    for i in range(4)
                    for j in range(4)
                    if t[i][0] != t[j][0]
                    for k in range(4)
                    if t[i][0] != t[k][0] and t[i][1] == t[k][1]
                    for h in range(4)
                    if t[j][0] != t[h][0] and t[j][1] == t[h][1]
                ]
            ),
        )

    def test_bans(self):
        M = old(58, "calibrations_decoder")["survey"]["overlap"]
        order = sorted(
            (
                (sum(M[i][c] for i, c in enumerate(p)), p)
                for p in permutations(range(7))
            ),
            reverse=True,
        )
        for k, (best, a, b, p, m, q) in enumerate(self.R["banks"]["joint"]):
            self.assertEqual(m.bit_count(), k)
            self.assertEqual(best, min(a, b))
            self.assertIn((a, tuple(p)), order)
            self.assertEqual(
                (b, tuple(q)),
                next(
                    (v, z)
                    for v, z in order
                    if all(z[i] != p[i] for i in range(7) if m >> i & 1)
                ),
            )
        self.assertEqual(
            [x[0] for x in self.R["banks"]["joint"]],
            [390, 279, 276, 226, 204, 204, 204, 204],
        )
