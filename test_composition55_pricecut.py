"""Cross-check word 538 with independent subset, vocabulary and fee controls."""

import json
import unittest
from collections import Counter

from composition.fiftyfive import pricecut as q
from composition.fiftyfour import _signed as s
from composition.fortyseven.common import past


class PriceCut(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = s.from_inputs(past(54, "stock")["inputs"], 538)
        cls.S = json.loads(q.FILE.read_text())
        data = json.loads(s.FILE.read_text())
        cls.J = [s.decode(data["pairs"], *t) for t in data["subsequences"]["538"]]

    def test_signed_prices_cancel(self):
        tariff = {(a, b): v for a, b, v in self.S["price"]}
        self.assertEqual(Counter(tariff.values()), {-1: 485, 1: 412})
        for word in [self.J, *[self.S[k] for k in ("new", "reordered", "insert")]]:
            charges = []
            for _, n, a, b, u in map(s.normalize, word):
                charges.append(1 + tariff.get((a, b), 0) * (1 if n == 2 else -1))
            self.assertTrue(set(charges) <= {0, 1, 2})
            self.assertEqual(sum(charges), len(word))
            self.assertFalse(s.ledger(word))

    def test_all_sums(self):
        old = q.labels(self.J)
        full = q.dictionary(self.J)
        self.assertEqual((len(old), len(full)), (161, 310))
        self.assertEqual(
            sorted(q.labels(self.S["new"]) - old),
            [
                (771641, 2867513, 2873145),
                (775993, 2867513, 2868793),
                (2867513, 2872889, 2867385),
            ],
        )
        for p in full:
            self.assertIn(s.axis(*p), range(3))

    def test_one_step_and_skip(self):
        W = self.S["new"]
        dates = s.history(*self.params, W)["slots"]
        *_, T = self.params

        def state(slot):
            i, live, d = slot
            return i, frozenset(live), tuple(d)

        for j in range(len(W) - 1):
            self.assertEqual(q.take(T, state(dates[j]), W[j]), state(dates[j + 1]))
        # An identical reversible excursion may be dropped in full.
        first = s.label(*W[1][1:])
        x, y, u = first
        self.assertEqual(W[1][1], 1)
        V = W[:2] + [[W[1][0], 2, x, y, u], W[1]] + W[2:]
        s.history(*self.params, V)
        self.assertLessEqual(q.delete(self.params, V, True)[-1], len(W) // 2)
