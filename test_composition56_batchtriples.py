"""Independent weighted obstruction, feedback and cache tests for LVI."""

import unittest
from itertools import accumulate, product

from composition.fiftysix.batchtriples import adaptive, replay
from composition.fiftysix.cacheflip import cost
from composition.fiftysix.chargedcuts import schedules
from composition.fortyseven.common import past


class TreeTests(unittest.TestCase):
    def test_exact_separator_weights(self):
        z = past(56, "batchtriples")["batch"]
        active = sum(1 << j for j in z["order"])
        self.assertEqual(active.bit_count(), 17)
        totals = [0] * 1669
        rhs = 0
        for w, need, q in z["rows"]:
            mask = int(q, 16)
            self.assertGreaterEqual((active & mask).bit_count(), need)
            rhs += w * need
            for j in range(len(totals)):
                if mask >> j & 1:
                    totals[j] += w
        self.assertLess(sum(sorted(totals, reverse=True)[:16]), rhs)
        self.assertEqual(rhs, 41079)
        self.assertEqual(sorted(totals, reverse=True)[:2], [3994, 3794])

    def test_feedback(self):
        V = [(0, 0, 1), (1, 15, 1), (2, 51, 1)]
        self.assertIsNone(adaptive(V, range(6), 4)[0])
        decision, _ = adaptive(V, range(6), 5)
        self.assertIsNotNone(decision)
        _, record = replay(V, decision)
        self.assertTrue(all(k <= 5 for k, v in record))
        for label, s, _ in V:
            for j in range(-1, 6):
                h = decision
                while isinstance(h, list):
                    i, a, b = h
                    h = b if bool(s >> i & 1) != (i == j) else a
                self.assertEqual(h, label)

    def test_reuse(self):
        z = past(56, "boundaryflip")
        prior = past(55, "boundarydraws")
        report = past(56, "cacheflip")["cases"]
        for a, b, v in zip(prior, z, report, strict=True):
            self.assertEqual(a["start"], b["start"])
            self.assertEqual(
                sum(
                    u != w
                    for u, w in zip(
                        "".join(a["words"]), "".join(b["words"]), strict=True
                    )
                ),
                1,
            )
            for cold, warm in zip(v["charts"][0], v["charts"][1], strict=True):
                self.assertEqual(
                    cold[0] - warm[0], warm[11] + cold[7] - warm[7] - warm[8] - warm[9]
                )
        self.assertEqual(sum(r["charts"][1][2][-1] for r in report), 510)

        # Keep key and catalogue length but alter one tie's multiplicity.
        def tape(n):
            return {1: [(3, 2, 7, 6, (0, ((5, n),)))]}, {(1, 3): ((5, n), (6, 2))}, 0

        warm = cost(tape(1), tape(1), (2, True), "carry")
        cold = cost(tape(1), tape(2), (2, True), "carry")
        self.assertEqual(warm[-4:], [1, 2, 1, 0])
        self.assertEqual(cold[-4:], [0, 0, 1, 1])

    def test_replacement(self):
        # Enumerate both interruptions directly, with either zero
        # or one candidate erased, independently of the interval test.
        for costs in product((1, 2), repeat=5):
            p = list(accumulate(costs, initial=0))
            h = len(p)
            a, b, *_ = schedules(p, h)
            values = []
            for k in range(h):
                branches = []
                for i in range(h - 1):
                    u = k if k <= i else 0
                    pay = []
                    for t in range(i, h):
                        pay.append(
                            max(
                                p[i] - p[u] + p[j] - p[t if t <= j else u]
                                for j in range(i + 1, h)
                            )
                        )
                    branches.append(sorted(pay)[:2])
                values.append(list(map(max, zip(*branches, strict=True))))
            self.assertEqual([a, b], list(map(min, zip(*values, strict=True))))
