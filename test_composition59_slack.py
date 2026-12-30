"""The complete ternary lists, their installation and the small-slice tests."""

import itertools
import unittest
from collections import Counter
from decimal import Decimal as D
from decimal import localcontext
from math import comb

from composition.fiftynine.parity import colors
from composition.fortyseven.common import past


def list_test(n, words):
    # Every demand excludes a single colour. Store all 3^n possible losses.
    universe = (1 << (3**n)) - 1
    for w in words:
        hit = 1
        for i, a in enumerate(w):
            hit = sum(hit << (j * 3**i) for j in range(3) if j != a)
        universe &= ~hit
    return universe == 0


class Slack(unittest.TestCase):
    def test_graph(self):
        for k, r in enumerate(past(59, "parity")["graphs"], 1):
            adj = r["graph"]
            for i, m in enumerate(adj):
                self.assertEqual(
                    m, sum(1 << j for j, q in enumerate(adj) if q >> i & 1)
                )
                self.assertFalse(m >> i & 1)
            words = list(colors(adj))
            self.assertTrue(list_test(k, words))
            self.assertEqual(len(words), r["colors"])
            self.assertLessEqual(r["capacity"], 2 * 6**k - 4**k)
            self.assertEqual(r["scaled"][0], 2 * 3**k - 2**k)
            self.assertEqual(r["scaled"][-1], len(words) * 2**k)
            self.assertEqual(sorted(r["scaled"], reverse=True), r["scaled"])

    def test_any_small_graph(self):
        for n in range(1, 6):
            edges = list(itertools.combinations(range(n), 2))
            freq = Counter()
            for b in range(1 << len(edges)):
                adj = [0] * n
                for j, (x, y) in enumerate(edges):
                    if b >> j & 1:
                        adj[x] |= 1 << y
                        adj[y] |= 1 << x
                bank = list(colors(adj))
                self.assertTrue(list_test(n, bank))
                freq[len(bank)] += 1
            self.assertEqual(
                sum(m * k for m, k in freq.items()) * 2**n,
                (2 * 3**n - 2**n) * 2 ** len(edges),
            )

    def test_actual_orders(self):
        r = past(59, "parity")
        sites = set("abcdefghi")
        radii = ("adg", "beh", "cfi")
        lines = ["abc", "def", "ghi", "aei", "afh", "bdi", "bfg", "cdh", "ceg"]
        asks = lines + ["".join(v) for t in radii for v in itertools.combinations(t, 2)]
        hits = [[] for _ in asks]
        for t, p, c, js in r["words"]:
            self.assertTrue(set(p) <= sites - set(t))
            self.assertNotIn(t, lines)
            self.assertIn(p, radii[:2])
            self.assertEqual(
                [j for j, s in enumerate(asks) if len(set(s) & set(t)) >= 2], js
            )
            for j in js:
                hits[j].append(c)
        self.assertTrue(all(len(v) == len(set(v)) == 2 for v in hits))
        self.assertEqual([next(iter({0, 1, 2} - set(z))) for z in hits], r["forbidden"])
        for n in range(1, 4):
            graph = r["graphs"][n - 1]
            covered = set()
            for col in colors(graph["graph"]):
                for pp in itertools.product(
                    *[[v[3] for v in r["words"] if v[2] == j] for j in col]
                ):
                    covered.update(itertools.product(*pp))
            self.assertEqual(len(covered), 18**n)

    def test_physical_gaps(self):
        with localcontext() as c:
            c.prec = 42
            w = D(9) ** (D(1) / 3)
            delta = D(9) / 1000
            log2 = lambda x: D(x).ln() / D(2).ln()
            mu = log2(w) / 2
            # Recalculate allowing fewer than six M's and unused opportunities.
            best = mu
            for m in range(7):
                for k in range(m + 1):
                    a = m - k
                    b = min(9, 2 * k)
                    p = w ** (9 - a) * (9 * delta) ** a * delta**b * (w / 4) ** (9 - b)
                    best = min(best, log2(p) / 18)
            loss = max(mu - best, (mu - log2(delta)) / 2)
            val = log2(18 / (6 * w + 9 * delta)) + mu - 6 * loss / 465
            self.assertGreater(val, 1)
            self.assertAlmostEqual(
                float(val), past(59, "slack")["pappus"]["bits_floor"]
            )

    def test_excess(self):
        for n, k, i, _ in past(59, "planes")["type_cost"]:
            row = [3**j * comb(n - j, k - j) for j in range(k + 1)]
            self.assertEqual(row[i], max(row))
            self.assertLessEqual(abs(i - (3 * k - n) / 2), 1)
