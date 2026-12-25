"""Independent accounting and causal counterexamples for partial steering."""

from collections import Counter
from unittest import TestCase

from composition.fiftyfour._steer import C, P, Reader
from composition.fiftyfour.common import old, past
from composition.fiftyfour.partial import series, union
from composition.fiftyfour.recharge import Carry


class TestSteering(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.series = past(54, "steertapes")["series"]
        cls.out = past(54, "partial")["results"]

    def test_exact(self):
        for m in (4, 8, 16, 24, 48):
            sizes = [m]
            while sizes[-1] > 1:
                sizes.append((sizes[-1] + 1) // 2)
            self.assertEqual(P(m), sum(sizes))
            self.assertEqual(union(m, range(m)), sum(sizes))
            for w in range(49):
                self.assertEqual(sum(min(w, k) for k in sizes), C(m, w))

    def test_stop(self):
        # Reconstruct the default rule using disjoint address ranges and
        # exact dyadic union sizes, without maintaining partial trees.
        base = old("reentry")
        for j, (Z, (K, tot, opt, fees, proof, results)) in enumerate(
            zip(self.series, self.out, strict=True)
        ):
            E, A = series(Z)
            self.assertEqual(len(E), K)
            self.assertEqual(len(A), 144)
            if j < 6:
                self.assertEqual(tot, sum(r[7] for r in base[j][2]))
            for row, report in zip(E, proof, strict=True):
                installed = set()
                z = 48
                x = 0
                debt = 0
                for t, ((writes, V), R) in enumerate(zip(row, report, strict=True)):
                    w = len(writes)
                    hits = min(z, 48, w) if installed else 0
                    z -= hits
                    if w and (not z or hits == 48):
                        installed.clear()
                    keep = set()
                    cost = []
                    for b in installed:
                        S = set(writes) & set(range(b * 8, b * 8 + 8))
                        if 1 + sum(min(len(S), n) for n in (1, 2, 4, 8)) <= 8:
                            keep.add(b)
                            cost.append(
                                len({(v // 2**k, k) for v in S for k in range(4)})
                            )
                    q = 42 - w - sum(min(w, n) for n in (48, 24, 12, 6, 3, 2, 1))
                    buy = z >= 7 and q > 0 and x == 7 and len(keep) < 6
                    x = 0 if buy else min(7, max(0, x + q))
                    reward = 7 * len(keep) - sum(cost)
                    z += reward - 7 * int(buy)
                    debt += hits + 7 * int(buy) - reward
                    self.assertEqual(
                        R[:5],
                        [
                            hits,
                            48 - 8 * (len(keep) + int(buy)),
                            sum(cost),
                            len(keep),
                            int(buy),
                        ],
                    )
                    installed = keep
                    if buy:
                        installed.add(min(set(range(6)) - keep))
                    self.assertEqual(R[9], debt)
                    self.assertEqual(R[11], 15 * len(keep))
                    self.assertEqual(debt + z, 48)
                    self.assertGreaterEqual(z, 0)
                    self.assertLessEqual(R[-1], 48 * (t + 1) + debt)
            self.assertEqual(len(results), 120)
            self.assertEqual(sum(proof[k][-1][-2] for k in A), opt)
            self.assertEqual(sum(proof[k][-1][-1] for k in A), fees[1][1])
            for (m, A0, _, mode), r in results:
                gross, total, (peak, *_), live, dirt, waste, *_something = r
                self.assertLessEqual(peak, A0)
                self.assertLessEqual(live, (48 // m) * P(m))
                self.assertLessEqual(dirt, 48)
                self.assertEqual(gross, 836352 + total[9])
                self.assertEqual(gross, sum(total[:4]) + P(m) * total[4])
                if mode != "after":
                    self.assertEqual(waste, 0)
                self.assertEqual(total[11], P(m) * (total[4] - total[5]))
                self.assertEqual(total[9], total[0] + total[7] - total[8])

    def test_sharp(self):
        for i, k, a, b, *_ in past(54, "steertapes")["tight"]:
            self.assertTrue(0 < i < 48)
            self.assertEqual((k, a[9], b[9]), (41, 7, 48))
            self.assertEqual(b[6], 41)
            self.assertEqual(b[11], 0)
        V = bytes(range(48))
        for A in range(7, 56):
            s = Reader(8, A)
            for _ in range(2):
                s.serve([], V)
            self.assertTrue(s.built)
            self.assertEqual(s.serve([1] * max(1, A - 7), V)[9], A)

    def test_copy(self):
        # A paid final retained answer can be read even with empty reserve.
        v = bytes(range(48))
        for A, k in [(0, 0), (1, 47)]:
            s = Carry("only-private", 48, A)
            s.move((), v)
            s.move((), v)
            self.assertEqual(s.reserve, k)
        s = Carry("public", 48, 0)
        s.move((), v)
        s.move((), v)
        self.assertEqual(s.reserve, 47)
        totals = {}
        for seed, rows in past(54, "recharge"):
            self.assertIn(seed, [54061, 54062])
            self.assertEqual(len(rows), 8)
            for _, _, n, profiles in rows:
                self.assertEqual(len(profiles), 11)
                for name, limit, t, P0 in profiles:
                    self.assertEqual(n, len(P0))
                    self.assertEqual(t["visits"], 144 * 121)
                    self.assertLessEqual(t["peak"], 48)
                    self.assertEqual(sum(h[1] * h[0] for h in P0), t["bill"])
                    self.assertEqual(t["balance"] + t["bill"], 144 * 122 * 48)
                    totals.setdefault((name, limit), Counter()).update(t)
        self.assertEqual(totals["public", 7]["resumed"], 436)
        self.assertEqual(totals["private", 48]["resumed"], 144)
