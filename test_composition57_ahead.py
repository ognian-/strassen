import unittest
from itertools import product

from composition.fiftyfive.turnboard import board
from composition.fiftyseven import aheadjoint, aheadsplit
from composition.fortyseven.common import past


class Preview(unittest.TestCase):
    def test_derivation(self):
        D = past(57, "aheadsplit")
        self.assertEqual(len(D["available"]), 17)
        self.assertEqual([x["cost"] for x in D["new"]], [1431, 1431])
        self.assertEqual(max(map(int, D["obstruction"]["triangle_free"])), 11)
        for t, m in product(range(32), range(1, 26)):

            def b(x, k):
                return ((5 * x - 1) * k + 4) // 5

            tariff = b(38, t * m) + b(38 - t, b(38, m))
            self.assertEqual(aheadsplit.tariff(t, m + 25), tariff + 189**2)
            self.assertGreaterEqual(tariff, aheadsplit.tariff(30, m))

    def test_direct_centres(self):
        J, _, words, _ = aheadjoint.book()
        support = {x: i for i, x in enumerate(J)}
        lists = [tuple(support[x] for x in t if x in support) for t in board()[0]]
        lists = sorted(set(lists) - {()})
        self.assertEqual(set(words.values()), set(range(1430)))
        self.assertEqual(set(words), set(product(range(92), repeat=2)))
        # Require distinct names on every actual pair of disclosed lists.
        for A, B in product(lists, repeat=2):
            self.assertEqual(len({words[x, y] for x in A for y in B}), len(A) * len(B))

    def test_neither_order(self):
        A = past(57, "aheadjoint")
        J, G, W, _ = aheadjoint.book()
        q, pairs, second = A["joint"]
        for k, items in enumerate((pairs, second)):
            x, y = items
            self.assertEqual(W[tuple(x)], q)
            self.assertEqual(W[tuple(y)], q)
            self.assertNotEqual(x[k], y[k])
            self.assertTrue(G[J[x[k]]] >> J[y[k]] & 1)
        self.assertEqual(sum(r["deficit"] for r in A["parts"]), 29)
        self.assertEqual(A["parts"][-1]["orientation"]["late-late"], 36)

    def test_category_is_not_a_legal_merge(self):
        # The folded letters are distinguished by a centre whenever
        # adjacent. Faulty identification of an adjacent pair must fail.
        J, G, W, _ = aheadjoint.book()
        a, b = aheadjoint.INDEX[:2]
        i = next(x for x in aheadjoint.INDEX if G[J[a]] >> J[x] & 1)
        W[a, b] = W[i, b]
        with self.assertRaises(AssertionError):
            aheadjoint.audit(J, G, W)
