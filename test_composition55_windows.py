"""Independent checks for windows, corrupted advice and held-out bills."""

import unittest
from functools import lru_cache
from itertools import product

from composition.fiftythree.permits import charge
from composition.fortyseven.common import past


class TestWindows(unittest.TestCase):
    def test_decisions(self):
        games = past(55, "windowplay")
        seen = set()
        for cohort, panel in [("old", 54), ("new", 55)]:
            data = past(panel, "windowsamples" if panel == 55 else "strides")
            for (step, rows, held), (stride, results) in zip(
                data, games[cohort], strict=True
            ):
                prev = 15
                self.assertEqual(step, stride)
                for row, h, d in zip(rows, held, results["decisions"], strict=True):
                    name, i, margin, read, stop, a, switch, extra, loss, saving = d
                    self.assertNotIn(name, seen)
                    seen.add(name)
                    self.assertEqual(name, row["seed"])
                    x, y = row["batches"][i][2:4]
                    self.assertEqual(margin, y - x)
                    self.assertEqual(stop, read and margin >= 601)
                    if read:
                        self.assertTrue(11 <= i <= 16)
                        self.assertEqual(extra, y if stop else x)
                    else:
                        self.assertEqual(extra, 0)
                    self.assertEqual(switch, int(a != prev))
                    prev = a
                    cost = charge(row, a)[0] + 1 + switch
                    self.assertEqual(
                        [loss, saving], [cost - min(h[-1]), h[-1][9] - cost]
                    )
        self.assertEqual(len(seen), 240)
        self.assertEqual(sum(r[-1] > 0 for r in games["collisions"]), 12)

    def test_error_codes(self):
        z = past(55, "windowerrors")
        self.assertEqual(z["isolated_four"], [[0, 70], [4, 1260], [8, 945]])
        self.assertEqual([x[2] for x in z["isolated_two"]], [8, 10, 6, 10])
        for (lo, hi), *codes in z["codes"]:
            for index, (n, words, shared) in enumerate(codes):
                # Search for a working reading directly for every
                # received word, including every possible bit error.
                supports = [set() for _ in range(1 << n)]
                for d, b in enumerate(words, 6):
                    for j in [0, *[1 << i for i in range(n)]]:
                        supports[b ^ j].add(d)
                self.assertEqual(sum(len(x) > 1 for x in supports), shared)
                for r, X in enumerate(supports):
                    if len(X) < 2:
                        continue
                    self.assertTrue(not index % 2 or r not in words)
                    self.assertTrue(
                        any(
                            len({d <= j for d in X}) == len(X)
                            and (index < 2 or min(X) >= j)
                            for j in range(lo, hi + 1)
                        )
                    )
                low = (
                    lo <= 13 and hi >= 10
                    if index < 2
                    else hi - lo >= 4 and lo <= 9 - 2 * (index % 2)
                )
                self.assertEqual(n, 6 if low else 7)

    def test_covers(self):
        z = past(55, "windowcost")
        W = [r[-1] for r in past(54, "dateadvice")["instances"]]
        absent = {
            1 << j: sum(1 << x for x in range(8192) if not (x >> j) & 1)
            for j in range(13)
        }
        large = sum(1 << s for s in range(8192) if s.bit_count() >= 12)
        for name, (all13, any12) in z["models"].items():
            current, tariff = name.split("_")
            scales = {"bit": 0, "one": 1, "all": 64, "free": 0}

            @lru_cache(None)
            def legal(j, bound, current=current, tariff=tariff, scales=scales):
                # Compute left and right posterior masks separately.
                def sides(first):
                    result = set()
                    for a in range(max(j, 6) if current == "current" else 6, 19):
                        fee = int(tariff != "free" and a != 15)
                        if j:
                            fee += int(tariff == "bit") + scales[tariff] * (
                                8 if first else 55
                            ) * int(a > j)
                        result.add(
                            sum(
                                1 << d
                                for d, row in enumerate(W)
                                if (d + 6 <= j) == first and row[a - 6] + fee <= bound
                            )
                        )
                    return result

                return {x | y for x, y in product(sides(True), sides(False))}

            @lru_cache(None)
            def minimum(masks):
                # Bit s says whether subset s is coverable at this round.
                covered = 1
                out = [99, 99]
                for i in range(14):
                    if covered & large:
                        out[1] = min(i, out[1])
                    if covered >> 8191:
                        out[0] = i
                        break
                    later = covered
                    for mask in masks:
                        z = covered
                        while mask:
                            b = mask & -mask
                            z |= (z & absent[b]) << b
                            mask -= b
                        later |= z
                    if later == covered:
                        break
                    covered = later
                return out

            for drop, (summary, fees) in enumerate([all13, any12]):
                for q in (2, 7):
                    target = summary[q - 1]
                    for w, c in zip(z["windows"], fees, strict=True):
                        a, b = w
                        for t in [c[q - 1], c[q - 1] - 1]:
                            opts = frozenset().union(
                                *(legal(j, t) for j in [0, *range(a, b + 1)])
                            )
                            self.assertEqual(minimum(opts)[drop] <= q, t == c[q - 1])
                        self.assertTrue(b - a + 1 < target[2] or c[q - 1] == target[0])
                        self.assertTrue(b - a + 1 >= target[1] or c[q - 1] != target[0])
