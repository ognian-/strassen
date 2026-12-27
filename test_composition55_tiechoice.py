"""Check the policy certificates without replaying the large physical census."""

import unittest
from itertools import product

import numpy as np

from composition.fiftyfive._paidnames import MOVABLE
from composition.fiftyfive.namedwork import matrices, tariff
from composition.fiftyfive.tiechoice import readings
from composition.fortyseven.common import past


class TestTieChoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.allnames = past(55, "tiechambers")
        cls.z = past(55, "tiechoice")
        cls.paid = past(55, "namedwork")

    def test_graph(self):
        z = self.z
        proof = z["proof"]
        self.assertEqual(self.allnames["overlap"], [371, 1271, 1936])
        self.assertEqual(len(proof["slots"]), 2307)
        self.assertEqual(len(proof["roots"]), 56)
        self.assertEqual(z["coverage"], [9503, 82, 3])
        panels = {}
        for index, names, signature in z["examples"]:
            self.assertEqual(sorted(names), MOVABLE)
            keys = dict(zip(MOVABLE, names, strict=True))
            values = {}
            for i, branch in enumerate(proof["graph"], 1000):
                path = dict(zip(branch[::2], branch[1::2], strict=True))
                target = path[min(path, key=lambda q: keys.get(q, q))]
                values[i] = values[target] if target >= 1000 else target
            self.assertEqual(signature, [values[k] for k in proof["roots"]])
            panels[index] = signature
        c, a, b = map(panels.get, z["panel"])
        self.assertTrue(all(min(u, v) == 0 for u, v in zip(a, b, strict=True)))
        self.assertEqual(sum(c[w] for w in proof["slots"]), 484)

    def test_receipts(self):
        z = self.z
        tests, A = readings([r[0] for r in self.allnames["records"] if r[3] < r[4]])
        self.assertEqual(tests, z["readings"])
        depth, tree = z["answers"]["adaptive"]
        width, mask, leaf = z["answers"]["fixed"]
        self.assertEqual((depth, width, mask.bit_count()), (4, 6, 6))
        groups = dict(leaf)
        catalog = dict(z["maximal"])
        for j, t in enumerate(z["proof"]["slots"]):
            node = tree
            d = 0
            while len(node) > 1:
                d += 1
                node = node[1 if A[node[0], j] else 2]
            self.assertLessEqual(d, depth)
            answer = sum(1 << k for k in range(len(tests)) if A[k, j])
            for w in (node[0], groups[answer & mask]):
                self.assertIn(w, catalog)
                self.assertTrue(w >> t & 1)

    def test_lower(self):
        Q = self.z["answers"]["obligations"]

        def hit(pending, h):
            if not pending:
                return True
            if not h:
                return False
            v = pending[0]
            while v:
                b = v & -v
                v ^= b
                if hit([q for q in pending if not q & b], h - 1):
                    return True
            return False

        self.assertFalse(hit(Q, 5))
        self.assertTrue(hit(Q, 6))

    def test_monetary(self):
        p = self.paid
        for label, (work, reads, bills, optimal, loss, harm, buy) in p[
            "actions"
        ].items():
            self.assertEqual(sum(buy), 116820)
            self.assertEqual(sum(harm), loss)
            self.assertEqual(sum(bills[:2]), loss + p["joint"])
            if label.startswith("paid"):
                cost = int(label[4:])
                actual = {c: v[3] for c, v, _ in p["paid"]}[cost]
                self.assertEqual(actual, sum(work[:2]) + reads + cost * sum(bills[:2]))
        self.assertEqual(p["actions"]["paid1000"][-1][0], 6345)
        self.assertEqual(p["actions"]["reported"][4], 1473179)

    def test_small(self):
        A = np.array([[1] * 5, [0, 1, 1, 0, 1], [1, 1, 0, 0, 1], [0, 0, 1, 1, 0]])
        S = np.array([[3, 4], [4, 2], [6, 3], [8, 6], [1, 2]])
        w = np.array([[2, 1], [7, 2], [1, 3], [4, 6], [2, 1]])
        pair = [matrices(A, x) for x in (np.ones((len(S), 1), dtype=np.int64), S, w)]
        pair[0] = pair[0][0]
        for rate in (1, 9):
            actions = S * rate + w
            table = {}
            for i, j, k in product(range(len(A)), repeat=3):
                score = (
                    len(S) * int(i > 0)
                    + A[i].sum() * int(j > 0)
                    + (1 - A[i]).sum() * int(k > 0)
                )
                for flag, q in [(A[i], j), (1 - A[i], k)]:
                    for side in [A[q], 1 - A[q]]:
                        score += actions[(flag & side) > 0].sum(0).min()
                table[i, j, k] = score
            self.assertEqual(
                tariff(pair, S, w, rate)[:4],
                [
                    table[0, 0, 0],
                    min(table[i, 0, 0] for i in range(len(A))),
                    min(table[i, j, j] for i, j in product(range(len(A)), repeat=2)),
                    min(table.values()),
                ],
            )
