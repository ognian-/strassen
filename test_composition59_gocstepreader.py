"""Replay each marked program under every single substitution on eight graphs."""

import unittest
from itertools import combinations

from composition.fiftyseven.choicesbase import past


class ProgramChecks(unittest.TestCase):
    def test_bad_reply(self):
        old = [
            q for _, _, _, panel in past(58, "observations")["exchange"] for q in panel
        ]
        for (h, q, rows, T, cost, tariff), Q in zip(
            past(59, "gocstepreader"), old, strict=True
        ):
            _count, d, f, answers, ids, A, U, sign = T
            self.assertEqual(len(set(map(tuple, rows))), 8)
            self.assertGreaterEqual(len(f), len(Q["fixed"]))
            self.assertGreaterEqual(d, Q["depth"])
            self.assertEqual(len(set(ids)), len(ids))
            self.assertEqual(len(set(f)), len(f))
            for i, j in combinations(range(8), 2):
                if (sign >> i ^ sign >> j) & 1:
                    self.assertGreaterEqual(
                        sum(
                            u != v for u, v in zip(answers[i], answers[j], strict=True)
                        ),
                        3,
                    )
            book = {(a, b, c): j for a, b, c, j in U}
            path_depth = 0
            for i, row in enumerate(A):
                for k, zone in enumerate(zip(*A, strict=True)):
                    for t in (None, *set(zone)):
                        errors = [0] * 8
                        used = 0
                        while True:
                            claims = {
                                sign >> j & 1 for j, e in enumerate(errors) if e < 2
                            }
                            if len(claims) == 1:
                                self.assertEqual(claims, {sign >> i & 1})
                                break
                            a, b = [
                                sum(1 << j for j, e in enumerate(errors) if e == level)
                                for level in (0, 1)
                            ]
                            p = book[a, b, used]
                            self.assertFalse(used >> p & 1)
                            used |= 1 << p
                            received = t if p == k else row[p]
                            errors = [
                                e + (r[p] != received)
                                for r, e in zip(A, errors, strict=True)
                            ]
                        path_depth = max(path_depth, used.bit_count())
            self.assertEqual(path_depth, d)
            bits, survey, load, per = cost
            self.assertEqual(load, (bits + 23) // 24 + 32 * len(ids))
            self.assertEqual(per, d * (10 + len(U).bit_length()))
            for gain, a, b in tariff:
                if gain > 0:
                    self.assertEqual(
                        [(t * survey + load) // gain + 1 for t in (1, 8)], [a, b]
                    )
                else:
                    self.assertEqual((a, b), (None, None))
