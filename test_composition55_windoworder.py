"""Brute force controls for serial calendars using job names and actual reads."""

import unittest

from composition.fiftyfive._windows import Space, cost, expiry, windows
from composition.fiftyfive.windoworder import layout
from composition.fiftyfour._clauses import serve, unpack_words
from composition.fiftyfour.overlap import audit
from composition.fiftythree._expiry import PAY, actual, physical
from composition.fortyseven.common import past
from composition.thirtytwo.returns import solve


def moves(w, Q):
    a, b, r = w
    return [
        s
        for s in Q
        if all(
            (a <= j <= b and a <= z <= b and abs(z - j) <= r) or (j == z)
            for j, z in enumerate(s)
        )
    ]


class WindowOrder(unittest.TestCase):
    def test_composition(self):
        for n in range(2, 6):
            H = Space(n)
            rank = {v: i for i, v in enumerate(H.states)}
            for pair in windows(n):
                for a, b in (pair, pair[::-1]):
                    F = moves(a, H.states)
                    G = moves(b, H.states)
                    for early in (False, True):
                        q = {
                            tuple(y[i] for i in x)
                            for x in F
                            for y in G
                            if not (
                                early
                                and (n > 2 and x[0] > x[2] or n > 4 and x[0] > x[4])
                            )
                        }
                        self.assertEqual(
                            H.serial(a, b, early), sum(1 << rank[s] for s in q)
                        )

    def test_physical(self):
        H = Space(4)
        left = 65
        W = ((0, 3, 1), (1, 2, 1))
        M = [H.simultaneous(*W), H.serial(*W, False), H.serial(*W[::-1], False)]
        T = past(55, "windoworder")
        v = next(r for r in T["groups"] if r[4] == [[65, 68, 1], [66, 67, 1]])
        _, ids, kind, probes, *_ = T["triples"][v[1]]
        self.assertEqual(kind, "!")
        for idx, m in enumerate(M):
            panels = [
                actual(layout(left, s)) for i, s in enumerate(H.states) if m >> i & 1
            ]
            for code, count, request in probes:
                ok = False
                for rows in panels:
                    try:
                        order = serve(rows, request)
                    except AssertionError:
                        continue
                    charged = sum(
                        1 << (i + j)
                        for i, j in PAY
                        if rows[i][0] > abs(rows[order[j]][1]) - 8
                    )
                    self.assertFalse(request & charged)
                    ok = True
                self.assertEqual(ok, bool(code >> idx & 1))
                failures = unpack_words(T["decisions"][ids[idx]][0], 4)
                self.assertEqual(ok, any(not (request & q) for q in failures))

    def test_paid(self):
        _, _, _, peak, pool = physical()
        for start, state in [
            (57, (2, 0, 1)),
            (65, (3, 0, 2, 1)),
            (54, (3, 4, 0, 5, 2, 1)),
            (66, (2, 3, 4, 0, 1, 6, 5)),
        ]:
            rows = actual(layout(start, state))
            k = expiry(tuple(abs(v) - 17 for t, v in rows))
            for c, b in zip((2, 3), cost(k)):
                bill, path, _ = solve(rows, pool, peak + c - 2)
                self.assertEqual(bill, b)
                self.assertEqual(audit(rows, path, c)[0], b)
