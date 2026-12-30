"""Cross-check suffixes, complete labelled clocks, and signed returns."""

import unittest
from itertools import product

from composition.fiftyeight.weightname import E, U, mul, population
from composition.fortyseven.common import past


class TestWalk(unittest.TestCase):
    def test_distance(self):
        for h, _, rows in past(58, "walk"):
            for p, q, paths in rows:
                if not paths:
                    continue
                self.assertEqual(len({word[:p] for word in paths}), 1)
                self.assertEqual(len({word[:q] for word in paths}), 2)
                for word, client in zip(paths, [3, 4, 7], strict=True):
                    self.assertEqual(len(word), 6 * h - 3)
                    for i, c in enumerate(word, 1):
                        self.assertIn(
                            c, "." if not i % 2 else ".ABD" if i % 3 else ".CD"
                        )
                    for d in range(1, 8):
                        if d & client:
                            self.assertGreaterEqual(
                                sum(
                                    (d & z).bit_count() % 2 * word.count(c)
                                    for z, c in zip([1, 2, 3, 7], "ABCD", strict=True)
                                ),
                                h,
                            )

    def test_labels(self):
        src = past(58, "weightname")
        self.assertEqual(src["distinct"], 371)
        points = population()
        for key, total in [("sparse", 17), ("positive", 21)]:
            weights = src[key]["weights"]
            self.assertEqual(sum(weights), total)
            hits = set()
            for v in points:
                x = E
                for a, k in zip(v, weights, strict=True):
                    for _ in range(k):
                        x = mul(a, x)
                hits.add(x)
            self.assertEqual(len(hits), 371)
            self.assertEqual(src[key]["excluded"][-1][0], total - 1)
        self.assertEqual(len(U), 8)

    def test_dates(self):
        data = past(58, "lastbit")
        self.assertEqual(
            sorted(data["masks"]), past(58, "weightname")["profile"]["gaps"]
        )
        for h, t, price, _, _ in data["deadlines"]:
            for q in (0, 1, 7):
                bound = t + q * 30
                need = h + 19 * q

                def can(t, skip, need=need):
                    return (
                        min(
                            sum((v >> (i % 30)) & 1 for i in range(t) if i + 1 != skip)
                            for v in data["masks"]
                        )
                        >= need
                    )

                self.assertFalse(can(bound - 1, 0))
                self.assertTrue(can(bound, 16 if price < t else 0))
                self.assertEqual(can(bound, 16), bound < 16 or price < t)

    def test_marked(self):
        for row in past(58, "visits"):
            u, v = row["orders"]
            self.assertEqual([u[0], u[2], u[1], *u[3:]], v)
            _, a, b, x, y = row["tuple"]
            self.assertNotEqual(x, y)
            for s, z in [(a, x), (b, y)]:
                self.assertEqual(sum(s[:2]) // 510510, z)
                self.assertFalse(sum(s) % 510510)
            for w in row["scalar"]:
                left = list(range(7))
                for i in w["crossings"]:
                    left[i], left[i + 1] = left[i + 1], left[i]
                self.assertEqual(left[1 : w["date"]], w["positions"])
                self.assertEqual(w["inverse"], [-i for i in reversed(w["crossings"])])
                heights = []
                for order in [u, v]:
                    heights.append([0] * w["date"])
                    rad = [2, 3, 5, 7, 11, 13, 17]
                    for point in product(*(range(1, p) for p in rad)):
                        s = [i * (510510 // p) for i, p in zip(point, rad, strict=True)]
                        if s[0] - s[1] != 85085:
                            continue
                        steps = [(s[j] - s[(j + 1) % 7]) % 510510 for j in order]
                        heights[-1][
                            sum(steps[i] for i in left[: w["date"]]) // 510510
                        ] += 1
                self.assertEqual(
                    max(abs(x - y) for x, y in zip(*heights, strict=True)), w["gap"]
                )
