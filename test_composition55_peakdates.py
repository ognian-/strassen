"""Cross-check full peak certificates and compare both solvers on short routes."""

import unittest
from collections import Counter

from composition.fiftyfive import longdates
from composition.fiftyfive.peakdates import replay
from composition.fiftyfour._borrow import Routes
from composition.fiftyfour._dates import read, shortest
from composition.fiftythree.owners import sources
from composition.fortyseven.common import past


def physical(B, moves):
    q = B.P[:]
    ratings = []
    for h, v in moves:
        assert v not in q
        q[h] = v
        owns = set()
        records = []
        for t, x in enumerate(q):
            a = B.H[x]
            today = {k for k in range(a.bit_length()) if a >> k & 1}
            added = today - owns
            owns.update(today)
            assert t + len(added) <= 83
            records.append(added)
        assert not B.initial & ~sum(1 << j for j in owns)
        w = next(j for j, r in enumerate(records) if 73 in r)
        price = sum(max(len(r) - 1, 0) for r in records)
        ratings.append([h, v, price, max(records[w]) == 73, w])
    return q, ratings


class TestShortPrices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        P, L = sources()
        cls.cal = [Routes(P, F) for F in L]
        cls.z = past(55, "peakdates")

    def test_first_reduction(self):
        for B, r in zip(self.cal, self.z, strict=True):
            (i, j, a, b), (s, X), (u, Y) = r["first"]
            self.assertEqual((i, j, s, u), (7, 60, 96, 95))
            Q = B.P[:]
            Q[i] = a
            self.assertIsNone(read(Q, B.H, B.initial))
            Q = B.P[:]
            Q[i], Q[j] = a, b
            for path in (X, Y):
                q, records = physical(B, [v[:2] for v in path])
                self.assertEqual(q, Q)
                self.assertEqual(records, path)
            self.assertEqual(Y[0][:2], [60, 17592722915328])

    def test_first_transpositions(self):
        for B in self.cal:
            for i, j in [(19, 65), (20, 60)]:
                t = B.table(i, j)
                self.assertEqual(
                    [shortest(t, limit=b)[0][-2, -1] for b in (95, 96)], [4, 3]
                )

    def test_cut_against_borrow(self):
        # The general solver is given a useless initial price bound of 224.
        cases = []
        for B, r in zip(self.cal, self.z, strict=True):
            digits = sorted(B.unused)
            rows = []
            for (k, d, b, p, v), (i, j, path) in r["samples"]:
                q = B.P[:]
                for h, x, *_ in path:
                    q[h] = x

                def token(h, q=q, B=B, digits=digits):
                    x = q[h]
                    return B.P.index(x) if x in B.P else 83 + digits.index(B.H[x])

                rows.append(([i, j, token(i), token(j), d, b, 224], p, 0, [[0, -1, 0]]))
            cases.append(rows)
        answers = longdates.native(
            [longdates.payload(B, r) for B, r in zip(self.cal, cases, strict=True)]
        )
        for g, rows in enumerate(cases):
            for t, (r, p, *_) in enumerate(rows):
                q, h, y, _, *path = next(answers)
                self.assertEqual((q, h, y, len(path)), (g, t, p, 2 * r[4]))
        self.assertIsNone(next(answers, None))

    def test_witnesses(self):
        for g, (B, z) in enumerate(zip(self.cal, past(55, "longdates"), strict=True)):
            self.assertEqual(sum(m for _, m in z["fees"]), [14478307, 14485095][g])
            self.assertEqual(sum(m for _, m in z["owner"]), [364, 112740][g])
            for (kind, d, b, peak), (i, j, trace) in z["examples"]:
                q, records = physical(B, [v[:2] for v in trace])
                self.assertEqual(records, trace)
                self.assertEqual([u for u in range(83) if q[u] != B.P[u]], [i, j])
                self.assertEqual(len(trace), d)
                self.assertEqual(max(t[2] for t in trace), peak)
                self.assertEqual(trace[-1][2], b)

    def test_route_prices(self):
        for g, (B, z) in enumerate(zip(self.cal, past(55, "longdates"), strict=True)):
            fees = Counter()
            for code, (r, m, free, orders, path, _) in zip(
                z["codes"], longdates.instances(B, self.z[g], g), strict=True
            ):
                _i, _j, a, b, d, lo, hi = r
                p = ord(code) - 65 + 95
                self.assertTrue(lo <= p <= hi)
                fees[(a < 83) + (b < 83), d, lo, p] += m
                if path:
                    self.assertEqual(replay(B, path)[0], hi)
            self.assertEqual(
                fees, Counter({tuple(k): v for k, v in z["fees"] if k[1] >= 5})
            )
