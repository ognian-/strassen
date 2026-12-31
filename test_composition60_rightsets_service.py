"""Reconstruct calendar decisions, all installations and repayment on each schedule."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftyseven.rightsets import read
from composition.sixty.rightsets_service import floor_cost, replay


class Service(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign60/rightsets_service.json"
            ).read_text()
        )

    def test_calendar(self):
        D = self.data["execution"]
        self.assertEqual(D["prices"], [[2, 22], [3, 27], [4, 5], [5, 1]])
        self.assertEqual(
            [x[1:] for x in D["shared"]], [[122, 389, 444], [114, 444, 444]]
        )
        self.assertEqual(len(D["rows"]), 110)
        for i, j, cost, word, load, bills, probes in D["rows"]:
            self.assertEqual(
                cost, 2 if i >= 9 and j >= 13 else 3 if j >= 10 else 4 if j >= 8 else 5
            )
            self.assertEqual(load, replay(i, j, word)[0])
            self.assertEqual(len(probes), 18)
            for h, m, (a, b, r) in probes:
                self.assertIn(a, (h, i, j, 35 - m))
                self.assertLess(a, b)
                self.assertTrue(all((word[x - 6] ^ r).bit_count() <= 1 for x in (a, b)))
            self.assertEqual(max(load), cost + 1)
            self.assertEqual(bills[-1][0], cost)
        # Couple the two supports even for noncanonical centre choices.
        for v in range(32):
            if v.bit_count() not in (3, 4):
                continue
            u = 31 ^ v
            R = {
                x
                for x in range(32)
                if x & u == u and (u.bit_count() == 2 or (x & v).bit_count() % 2)
            }
            T = {x ^ u for x in R}
            self.assertEqual((len(R), len(T)), (8, 8))
            for x in range(32):
                B = {x, x ^ 1, x ^ 2, x ^ 4, x ^ 8, x ^ 16}
                if min(x.bit_count(), (x ^ v).bit_count()) >= 3:
                    self.assertEqual(len(B & R), 4)
                if not B & R:
                    self.assertGreaterEqual(len(B & T), 4)

    def test_banks(self):
        from composition.fiftysix.oneslot import repeat

        D = self.data["fold"]
        self.assertEqual(len(D["schedules"]), 378)
        self.assertEqual(len({tuple(map(tuple, L)) for p, L in D["schedules"]}), 378)
        self.assertEqual(len(D["core"]), 221)
        self.assertEqual(sum(v > 1 for row in D["widths"] for v in row), 28)
        self.assertEqual(
            D["multiplicity"], [floor_cost(14, 14, k) for k in range(1, 29)]
        )
        for p, L in D["schedules"]:
            G = D["core"] + [v for j, (_, v) in enumerate(D["roots"]) if j not in p]
            for j, (r, c) in enumerate(L, 221):
                self.assertEqual(G[j][0] | 258, G[min(r, c)][-1])
                self.assertEqual(max(r, c), j)
            if p in ([0, 1], [9, 17], [26, 27]):
                H = D["fixed"] + [
                    [r if t == 2 else c if t == 256 else j for t in D["letters"]]
                    for j, (r, c) in enumerate(L, 221)
                ]
                self.assertTrue(repeat(G, H, read("dispatch", 24)["cells"])[0])
        for a, b in combinations(range(15), 2):
            for k in range(1, a + b + 1):
                m = a + b - k
                values = [s for s in range(m + 1) if s <= a and m - s <= b]
                self.assertEqual(
                    floor_cost(a, b, k), max(values) + max(m - s for s in values)
                )

    def test_stop(self):
        A = self.data["steering"]["accounts"]
        for c, name, cap, P, tape, T in A:
            for x, B, quote in ((cap, P, True), (tape, T, False)):
                for after, g, Z, rows in B:
                    self.assertEqual(
                        x,
                        max(
                            4 + ((4 if c else 1) if quote else v[2]) - v[3]
                            for _, checks, *_ in rows
                            for v in checks
                        ),
                    )
                    self.assertEqual(g, max(0, -min(m for _, _, m, *_ in rows)))
                    self.assertEqual(sum(k for k, *_ in rows), 144)
                    for _, checks, m, lock, s, low, _ in rows:
                        self.assertEqual(m, checks[-1][-1] - after * lock)
                        self.assertGreaterEqual(low, 0)
                        for _, w, q, b, r, e in checks:
                            self.assertEqual(b + r - q - 2 * min(w, 2), e)
                            self.assertEqual(w < 2, r > 0)
        self.assertEqual(A[0][3][0][2]["success"], 14688)
        self.assertEqual(
            [A[j][k][1][1] for j in (12, 13) for k in (3, 5)], [13, 12, 4, 4]
        )
