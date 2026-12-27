"""Cross-check accounting, simultaneous edits and optimal policy counts."""

import unittest
from collections import Counter
from itertools import accumulate, combinations, product

from composition.fiftyfive import cachegroups, countstops, crossedits
from composition.fortyseven.common import past


class TestRemainingWork(unittest.TestCase):
    def test_projected_and_literal(self):
        a = ("u", 5, 6, 4, 0, ((2, 6), (3, 5)))
        b = ("v", 1, 2, 4, 1, ((5, 2),))
        c = ("u", 5, 1, 4, 0, ((2, 6), (3, 5)))
        paid = cachegroups.charge
        self.assertEqual(paid([a, b, c], "u", True, 2), [20, 2, 5, 4, 3, 1, 5, 0, 3])
        self.assertEqual(paid([a, b, c], "u", True, 1), [33, 2, 10, 4, 6, 0, 0, 1, 3])
        self.assertEqual(paid([a, b, c], "u", False, 2), [21, 2, 0, 2, 6, 0, 0, 0, 6])
        with self.assertRaises(AssertionError):
            paid([a, c[:-1] + (((2, 6), (3, 4)),)], "u", True, None)

    def test_ledger(self):
        rows = past(55, "cachegroups")
        for r in rows:
            for n, ttl, bills, _ in r["expiry"]:
                for total, learn, buy, read, write, hits, saved, expiry, peak in bills:
                    self.assertEqual(learn, n * r["profile"][2])
                    self.assertEqual(
                        total, n * r["profile"][3] + learn + buy + read + write - saved
                    )
                    self.assertGreaterEqual(saved, 2 * hits)
                    self.assertLessEqual(peak, write)
                    if ttl == 0:
                        self.assertEqual(hits, 0)
        new = rows[-12:]
        self.assertEqual(sum(r["expiry"][4][2][1][6] for r in new), 18350)
        self.assertTrue(all(r["budgets"][0] < min(r["budgets"][1:]) for r in new))
        self.assertTrue(
            all(4 * r["profile"][3] > r["expiry"][14][2][1][0] for r in new)
        )

    def test_physical(self):
        z = past(55, "crossedits")
        self.assertEqual(sum(x * y for x, y in combinations(z["size"], 2)), 13593942404)
        self.assertEqual(sum(dict(t[5][3][0]).get(0, 0) for t in z["pairs"]), 6250)
        for i, j, overlap, single, _, allmoves, example in z["pairs"]:
            self.assertEqual(overlap, 0)
            self.assertTrue(all(row[1][0] >= 3 for row in single))
            dist, x, y = allmoves[3][1]
            if dist:
                continue
            trees = []
            for h, (k, e), label in zip((i, j), example, (x, y), strict=True):
                gen = (
                    crossedits.swaps,
                    crossedits.nni,
                    crossedits.regraft,
                    crossedits.branch,
                    lambda t: crossedits.branch(t, False),
                )[k]
                tree = next(t for w, t in gen(crossedits.FOREST[h]) if list(w) == e)
                trees.append(tree)
                self.assertEqual(crossedits.direct(tree, crossedits.panel()), label)
            self.assertNotEqual(*trees)
            self.assertEqual(x & crossedits.JOINT, y & crossedits.JOINT)

    def test_pilots(self):
        r = past(55, "repairreads")
        rows = [int(s, 16) for s in r["dual"]]
        for j, s in enumerate(rows):
            self.assertGreaterEqual(s.bit_count(), [2, 3, 3, 2, 1][j])
        saved = Counter(sum(s >> j & 1 for s in rows) for j in range(r["questions"]))
        self.assertEqual(sum((n - 1) * v for n, v in saved.items() if n > 1), 2)
        q = sum(1 << j for j in dict(r["agenda"])[4294983684])
        self.assertEqual(q.bit_count(), 8)
        self.assertEqual([(s & q).bit_count() for s in rows], [2, 3, 3, 2, 0])
        b = sum(1 << j for j in r["blind"])
        self.assertTrue(
            all(
                (s & b).bit_count() >= n
                for s, n in zip(rows, [2, 3, 3, 2, 1], strict=True)
            )
        )
        self.assertEqual(b.bit_count(), 19)
        self.assertEqual(len(r["agenda"]), 650)

    def test_small_tactics(self):
        for h in range(2, 7):
            for word in product((1, 2), repeat=h - 1):
                P = list(accumulate(word, initial=0))
                best, rows = countstops.minima(P, h)
                fees = Counter()
                for k in range(h):
                    for orders in product(*(range(i, h) for i in range(h - 1))):
                        cap = 0
                        for i, j in combinations(range(h), 2):
                            start = k if k <= i else 0
                            restart = orders[i] if orders[i] <= j else start
                            cap = max(cap, P[i] - P[start] + P[j] - P[restart])
                        fees[cap, k] += 1
                self.assertEqual(best, min(fees)[0])
                self.assertEqual(
                    {k: n for k, n, *_ in rows},
                    {k: n for (c, k), n in fees.items() if c == best},
                )

    def test_many_optima_more_forced(self):
        word = [28, 18, 45, 4, 11, 7, 5]
        value, policies = countstops.minima(list(accumulate(word, initial=0)), 8)
        self.assertEqual(value, 74)
        self.assertEqual(
            policies,
            [[2, 192, 1, [2, 1, 6, 2, 2, 2, 2]], [3, 240, 2, [2, 1, 1, 5, 4, 3, 2]]],
        )
