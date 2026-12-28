"""Recompute the middle of word 538 with explicit named pair balances."""

import json
import unittest
from collections import Counter

from composition.fiftyfive import pricecut as lv
from composition.fiftyfour import _signed as sign
from composition.fiftysix import ledgercut as current


class TestLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, cls.params, cls.old = current.instance()
        cls.W = json.loads((current.HERE / "_paid538.json").read_text())

    def test_middle_and_replay(self):
        W = self.W
        self.assertEqual(len(W), 130)
        self.assertTrue(sign.ledger(W[:65]))
        self.assertEqual(
            sign.ledger(W[:65]), {k: -v for k, v in sign.ledger(W[65:]).items()}
        )
        live, _, fixed = self.params
        key = lv.advance(fixed, 0, frozenset(live), ())
        slots = sign.history(*self.params, W)["slots"]
        for q, (k, h, d) in zip(W, slots, strict=True):
            self.assertEqual(key, (k, frozenset(h), tuple(d)))
            key = lv.take(fixed, key, q)
        self.assertEqual(
            key, (16, frozenset(sign.history(*self.params, self.old)["terminal"]), ())
        )

    def test_three_extensions(self):
        paid = json.loads(lv.FILE.read_text())
        self.assertEqual(
            lv.labels(self.W) - lv.labels(self.old),
            lv.labels(paid["new"]) - lv.labels(self.old),
        )
        self.assertLessEqual(lv.labels(self.W), lv.dictionary(self.old))
        fees = {(x, y): f for x, y, f in paid["limited1"]}
        scale = [
            2 - (1 if n == 2 else -1) * fees.get((a, b), 0)
            for _, n, a, b, _ in map(sign.normalize, self.W)
        ]
        self.assertEqual(sum(scale), 260)
        self.assertLess(min(scale), 0)

    def test_unsigned_relaxation(self):
        # The old 24-join endpoint test forgets the pair obligation.
        nominal = sign.source()[538]
        self.assertTrue(sign.ledger(nominal))
        self.assertEqual(Counter(q[1] for q in nominal), {1: 24, 2: 24})
        self.assertLessEqual(lv.labels(nominal), lv.dictionary(self.old))
        stock = lambda u: sign.history(*self.params, u)["terminal"]
        self.assertEqual(stock(nominal), stock(self.W))

    def test_exterior(self):
        def replace(x, u):
            v = list(sign.F[sign.factor(x, 1) + 81 * (x >> 21)])
            if not v[2]:
                return x
            self.assertFalse(v[abs(u) - 1])
            v[abs(u) - 1] = v[2] * (1 if u > 0 else -1)
            v[2] = 0
            idx = sign.FI[tuple(v)]
            return (
                (x & ((sign.NEG - 1) ^ (127 << 7)))
                | (idx % 81) << 7
                | (idx // 81) << 21
            )

        old = {x for q in self.old for x in q[2:]}
        expected = sign.history(*self.params, self.old)["terminal"]
        for u in (-9, -8, -7, -5, 5, 7, 8, 9):
            w = [[i, n, *(replace(x, u) for x in xs)] for i, n, *xs in self.W]
            self.assertEqual(len({x for q in w for x in q[2:]} - old), 16)
            self.assertEqual(
                lv.labels(self.W) - lv.labels(self.old) - lv.labels(w),
                {(2867513, 2872889, 2867385)},
            )
            self.assertEqual(sign.ledger(w), {})
            self.assertEqual(sign.history(*self.params, w)["terminal"], expected)
