"""Independent address, orientation and calibration checks."""

import unittest
from collections import Counter
from itertools import product

from composition.fortyseven.common import past
from composition.sixty.bridgewalk import sign_tables


class PivotTests(unittest.TestCase):
    def test_signed_cuts(self):
        d = past(62, "pivotturn")
        self.assertEqual(len(d["returns"]), 24)
        self.assertTrue(all(x[-1] == [[1, 1, 2], [1, 1, 2]] for x in d["returns"]))
        self.assertEqual(d["diagonal"], [[-2, 2, -2, 2]] * 2)
        self.assertEqual(len(d["small"]), 2)
        for residues in d["cuts"]:
            self.assertEqual(len(residues), 14)
            self.assertLessEqual(max(sum(bool(x) for x in v) for v in residues), 2)
        old = past(60, "lieproducts")["public"]["example"]["integral_three"]
        self.assertEqual(
            {1}, {max(row["terms"][i] for row in old["read"]) for i in range(10)}
        )
        for i, j in product(range(4), repeat=2):
            t = sum(a[i] * b[j] for a, b in zip(d["left"], d["right"], strict=True))
            self.assertEqual(
                t,
                sum(a[i] * b[j] for a, b in zip(old["x"], old["y"], strict=True))
                + int(i == j) * d["diagonal"][0][i],
            )

    def test_late_grade(self):
        d = past(62, "pivotgrade")
        self.assertEqual(len(d["heights"]), 21)
        self.assertEqual(len(d["constant"]), 84)
        self.assertEqual(max(len(set(q[-1])) for q in d["constant"]), 2)
        self.assertEqual([x[-1] for x in d["available"]], [4] * 12)
        _, _, _, tree, tapes = d["timed"][0]
        self.assertEqual(len(tapes), 21)
        for i, tape in enumerate(tapes):
            self.assertTrue(any(x[-1] for x in tape))
            self.assertLessEqual(len(tape), 5)
            node = tree
            for b, k, x in tape:
                self.assertEqual(node[:2], [b, k])
                node = node[2 + bool(x)]
            self.assertEqual(node, i)
            for grades in product([-1, 1], repeat=len(tape)):
                self.assertLessEqual(
                    len({(g, t[0]) for g, t in zip(grades, tape, strict=True)}), 4
                )

    def test_address_partition(self):
        d = past(62, "pivotspare")
        self.assertEqual([x[1] for x in d["split"]], [44, 24, 23])
        self.assertTrue(all(not r[-2].get("single") and r[-1] for r in d["parts"]))
        board = past(61, "pivotmixed")["masks"]
        left, right = sign_tables()
        costs = Counter()
        for n, s, _, _, checks, evidence in d["mixed"]:
            if "partition" not in evidence:
                costs[s, 1 if "single" in evidence else 2] += 1
                continue
            denom, slots = evidence["partition"]
            costs[s, len(slots)] += 1
            L, R = board[n]["groups"]
            check = next(t for t in board[n]["tests"] if t[0] == s)
            a, b, c = next(t for t in R if t[:2] == check[1])
            allocated = {
                16 * i + j for p, q, _ in R for i, j in product(right[p], right[q])
            }
            self.assertTrue(all(k not in allocated for k, w in slots))
            for u, v, h in L:

                def shadow(t, u=u, v=v, h=h):
                    return sum(
                        x * (-1) ** ((t & (16 * i + j)).bit_count())
                        for (i, j), x in zip(product(left[u], left[v]), h, strict=True)
                    )

                original = sum(
                    x * shadow(16 * i + j)
                    for (i, j), x in zip(product(right[a], right[b]), c, strict=True)
                )
                self.assertEqual(
                    4 * sum(w * shadow(k) for k, w in slots), denom * original
                )
        self.assertEqual(
            costs, {(0, 2): 28, (1, 1): 1, (1, 3): 14, (1, 4): 3, (1, 5): 1}
        )
        self.assertEqual(
            next(x for x in d["mixed"] if x[:2] == [21, 1])[-2], {"pair_trials": 231}
        )

    def test_hidden_clock(self):
        d = past(62, "pivotjet")
        self.assertEqual(
            [x[:2] for x in d["witnesses"]], [["-2*I", "9"], ["I", "3"], ["-2", "9"]]
        )
        for _, _, r, rows in d["witnesses"]:
            self.assertTrue(any(x != "0" for x in r))
            for a, b, _ in rows:
                self.assertNotEqual(a[3], b[3])
        self.assertEqual(len({str([y[2] for y in t[3]]) for t in d["witnesses"]}), 1)
