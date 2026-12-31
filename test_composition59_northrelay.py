"""Read the displayed services as nested schedules, independent of order."""

from unittest import TestCase

from composition.fiftynine.ringshift import branches, mask
from composition.fiftyseven.movement import read


class TestNorthRelay(TestCase):
    def test_schedule(self):
        N = read("ringshift", 59)["north"]
        R = read("northrelay", 59)
        for k, r in zip((0, 3), R, strict=True):
            rows = N[k]["rows"]
            D = {tuple(F): m for _, F, _, m in rows}
            A = sorted(D)
            counts = []
            for d, (tried, kept, history, groups) in enumerate(r["depths"], 1):
                self.assertEqual(len(history), d)
                self.assertLessEqual(len(groups), kept)
                self.assertLessEqual(kept, tried)
                self.assertEqual(history[-1], len(groups))
                self.assertTrue(
                    all(x <= y for x, y in zip(counts, history[:-1], strict=True))
                )
                counts.append(len(groups))
                for i, F in enumerate(A):
                    witness = next(w for w, x in groups if x >> i & 1)
                    self.assertTrue(D[F] >> witness[0][0] & 1)
                    S = [F]
                    for addrs in witness:
                        self.assertEqual(len(addrs), len(S))
                        for y, j in zip(S, addrs, strict=True):
                            if mask(y):
                                self.assertTrue(mask(y) >> j & 1)
                            else:
                                self.assertEqual(j, 15)
                        S = [
                            B
                            for G, j in zip(S, addrs, strict=True)
                            for B in branches(G, j)
                        ]
            self.assertEqual(counts[0], 2)
            d, e, seen, plan = r["nested"]
            self.assertGreaterEqual(d, counts[1])
            self.assertGreaterEqual(e, counts[2])
            self.assertEqual({w[0][0] for w, _ in plan}, {7, 12})
            self.assertEqual(len({tuple(w[1]) + (w[0][0],) for w, _ in plan}), d)
            self.assertEqual(len(plan), e)
            self.assertGreater(seen, 0)
            self.assertTrue(
                all(any(x >> i & 1 for _, x in plan) for i in range(len(A)))
            )
            self.assertEqual(counts, [2, 7, 13 if k == 0 else 16])
            self.assertEqual([d, e], counts[1:])
            from collections import Counter

            groups = Counter((h[0][0], *h[1]) for h, _ in plan)
            self.assertEqual(max(groups.values()), 3)
            self.assertEqual(Counter(i for i, j, t in groups), {7: 3, 12: 4})
            if not k:
                stars = [
                    (F, i)
                    for F in A
                    for i in (7, 12)
                    if D[F] >> i & 1 and all(x >> i & 1 for x in F)
                ]
                self.assertEqual(
                    set(stars),
                    {((160, 2176), 7), ((4128, 5120), 12), ((4608, 20480), 12)},
                )
                self.assertTrue(all(D[F] == 1 << i for F, i in stars))
            self.assertGreaterEqual(r["concealed"][0], N[k]["blind"][0])
