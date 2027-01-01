"""One physical mask calendar, scored against remaining errors and old pilots."""

import json
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from unittest import TestCase


def read(ref):
    return json.loads(
        (Path(__file__).parent / "artifacts" / ("campaign" + ref + ".json")).read_text()
    )


class TestRenewal(TestCase):
    def test_answers(self):
        from composition.sixtyfour.renewal import target

        clients = read("64/renewal")["clients"]
        raw = read("60/clients")
        names = {n: int(k) for k, (w, v) in raw["columns"].items() for n in v}
        names.update(raw["special"])
        for old, T in zip(read("63/renewal_clients"), clients, strict=True):
            receipts = old["opening"]
            initial = {n for n, _ in receipts}
            for y, price, S, replies, common in T:
                masks = dict(S)
                self.assertFalse(initial & set(masks.values()))
                for k, v in S:
                    self.assertEqual(names[v], k)
                candidates = {}
                for j in range(8):
                    word = sum((k >> j & 1) << i for i, (n, k) in enumerate(receipts))
                    if (word ^ y).bit_count() <= 1:
                        candidates[j] = int(word == y)
                actual = {}
                for q, (j, a) in product(masks, candidates.items()):
                    c = target(q, (q >> j) & 1)
                    actual.setdefault(c, {})[j] = a
                self.assertEqual(set(actual), {t[0] for t in replies})
                for k, Z, plan in replies:
                    self.assertEqual(actual[k], dict(Z))
                    self.assertEqual(len(plan), price)
                    for h, n in plan:
                        self.assertEqual(names[n], h)
                        self.assertNotIn(n, initial | set(masks.values()))
                    seen = set()
                    for i, err in Z:
                        code = sum((m >> i & 1) << j for j, (m, v) in enumerate(plan))
                        ball = {code}
                        if err:
                            ball.update(code ^ (1 << j) for j in range(price))
                        self.assertFalse(ball & seen)
                        seen.update(ball)
                if y == 19:
                    self.assertFalse(common)
                    self.assertTrue({34, 64, 128} <= set(masks))
                    self.assertFalse(
                        any(
                            all((m >> i ^ m >> j) & 1 for m in masks)
                            for i, j in combinations(candidates, 2)
                        )
                    )

    def test_dates(self):
        data = read("64/renewal")
        words = data["clocks"]
        self.assertEqual(sum(bool(y) for w, y, z in words), 72)
        self.assertEqual(len(words), 252)
        for w, y, z in words:
            self.assertEqual(z, [w.index("b")])
            v = w.replace("c", "")
            self.assertEqual(bool(y), v[0] == "b" or v[-1] == "b")
        self.assertIn([17, 11, 0, 0, 4], data["calibration"])
        self.assertIn([17, 11, 0, 1, 5], data["calibration"])
        self.assertIn([17, 11, 1, 0, None], data["calibration"])

    def test_loss(self):
        U = read("64/renewal")["green"]
        self.assertEqual(U["boards"], [108] * 16)
        G = set()
        for row in U["collision"]:
            g, rho, c = map(Q, row)
            self.assertTrue(Q(1, 2) <= g <= 1)
            self.assertEqual(g * rho, Q(1, 8))
            self.assertEqual(g if not c else c * g * (1 - rho), Q(1, 2))
            G.add(g)
        self.assertEqual(len(G), 3)
