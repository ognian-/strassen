"""Small independent checks on the live-price and transfer receipts."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import exp
from pathlib import Path

ROOT = Path(__file__).parent / "artifacts"


def load(stem):
    return json.loads((ROOT / (stem + ".json")).read_text())


def archive(stem):
    return load("campaign62/renewal_" + stem)


class LivePrices(unittest.TestCase):
    def test_control(self):
        from composition.sixtytwo.renewal_drift import L, winner

        entries = archive("drift")
        self.assertEqual(
            [r["precision"] for r in entries],
            [
                [16, 16, 12],
                [None, 16, 16],
                [15, None, 15],
                [23, 23, 19],
                [None, 20, 20],
                [20, None, 20],
            ],
        )
        for r in entries:
            margin, p, w, plans = winner(r["ppm"], *r["precision"])
            self.assertEqual(Q(r["win"]), margin)
            self.assertGreater(margin, 0)
            self.assertLessEqual(Q(r["upper"]), 0)
            self.assertTrue(0 < p < 1 and 0 < w < 1)
            (u, _), (v, _) = r["plans"]
            self.assertEqual(
                [w * Q(a) + (1 - w) * Q(b) for a, b in zip(u, v, strict=True)],
                [L.V1 + margin] * 2,
            )
            for _, (x, y, z, mode, *t) in plans:
                i, j, k = r["precision"]
                for value, cap in zip(
                    [x, y, z, *t],
                    [i, i, j] + ([k, k] if mode == "renew" else [j]),
                    strict=True,
                ):
                    if cap is not None:
                        self.assertEqual((Q(value) * 2**cap).denominator, 1)

    def test_phase_prices(self):
        for board in archive("marks"):
            p = board["p"]
            gains = range(1, p)
            saved = 0
            for row in board["arms"]:
                ratios = row["both"] + row["mixed"]
                orders = [next(i for i in gains if pow(x, i, p) == 1) for x in ratios]
                parts = {k & -k for k in orders}
                early, late, live, blind = row["plans"]
                self.assertEqual(live[0] == 1, len(parts) == 1 and 1 not in parts)
                self.assertEqual(blind is None, p - 1 in row["both"])
                if p - 1 in row["mixed"] and blind is not None:
                    self.assertGreaterEqual(min(blind[1]), blind[0])
                saved += live[0] < min(early[0], late[0])
                for mode, plan in enumerate(row["plans"]):
                    if not plan:
                        self.assertNotEqual(mode, 2)
                        continue
                    w, v = plan
                    self.assertEqual(len(v), p - 1)
                    if mode == 0:
                        self.assertTrue(max(v) < w)
                    if mode == 1:
                        self.assertTrue(min(v) >= w)
                    if mode == 3:
                        self.assertEqual(v, v[::-1])
                    for j, c in enumerate(v, 1):
                        for r in row["both"]:
                            self.assertNotEqual(c, v[j * r % p - 1])
                        for r in row["mixed"]:
                            self.assertNotEqual(c, min(w, v[j * r % p - 1]))
            self.assertEqual(saved, 10 if p == 13 else 14)
            if p == 17:
                for a, x, y in [(3, 2, 3), (5, 6, 3)]:
                    e, l, *_rest = board["arms"][a - 1]["plans"]
                    self.assertEqual((e[0], l[0]), (x, y))

    def test_renewal_calendar(self):
        t = archive("live")
        a = t["green"]
        self.assertEqual(a["price"], 26)
        self.assertEqual(Q(a["minimum"]), Q(1, 72))
        self.assertTrue(Q(1, 2**26) < Q(a["epsilon"]) < Q(1, 2**25))
        self.assertEqual(a["clip"][0][2:], a["clip"][1][2:])
        x = t["flags"]["erased"]
        self.assertAlmostEqual((1 + x) * exp(-x), 1 / 9)
        self.assertTrue(
            all(
                b is None and d > 0.10 and z > 0.10
                for i, b, c, d, z in t["flags"]["stopping"]
            )
        )
        for row, diff in zip(t["calendar"], [22, 18, 30, 4], strict=True):
            self.assertEqual(row[1][1] - row[0][1], diff)
            for k, (_, price, requests) in enumerate(row):
                self.assertEqual(len(requests), 6)
                for wants, middle in requests:
                    self.assertEqual(bool(wants), k == 0 and middle == 2)

    def test_scale(self):
        out = archive("band")
        self.assertEqual(len(out), 12)
        for k, r, method, bill, y, off, c in out:
            self.assertEqual(method, "mixed" if r <= 20 else "fresh")
            self.assertAlmostEqual(2 * y, off)
            self.assertTrue(0 < bill <= 1 and abs(c - 0.5) < 0.026)

    def test_late_reader(self):
        D = load("campaign60/clients")
        lookup = {s: int(x) for x, (c, v) in D["columns"].items() for s in v} | D[
            "special"
        ]
        for i, b in enumerate(archive("clients")):
            for z, name, (common, *split) in b["typed"] + b["memberships"]:
                if name is not None:
                    self.assertEqual(lookup[name], z)
                else:
                    self.assertEqual(len(common), [4, 1][i])
                self.assertEqual(len(common), max(map(len, split)))
                self.assertEqual(0, min(map(len, split)))
                for side, plan in enumerate([common, *split], -1):
                    panel = b["opening"] + plan
                    self.assertEqual(len({n for n, k in panel}), len(panel))
                    self.assertNotIn(name, [n for n, k in panel])
                    for n, k in panel:
                        self.assertEqual(lookup[n], k)
                    for x, y in combinations(range(8), 2):
                        if (z >> x ^ z >> y) & 1 or side != -1 and side != (z >> x & 1):
                            continue
                        self.assertGreaterEqual(
                            sum((k >> x ^ k >> y) & 1 for n, k in panel), 3
                        )
            self.assertEqual(min(len(v[0]) for k, n, v in b["memberships"]), [2, 0][i])
