import unittest
from fractions import Fraction
from itertools import product

from composition.fiftyseven import hexrange as hx
from composition.fiftyseven import ninecuts as cut
from composition.fortyseven.common import past
from composition.liv_pilot.punctures import cells


class NineCuts(unittest.TestCase):
    def test_tessellation(self):
        for m, boxes, bills in past(57, "ninecuts")["range"]:
            self.assertEqual(cut.verify(m, boxes), bills)
            if m not in (2, 3, 7, 9, 36, 40):
                continue
            points = [(x - y, y, -x) for (x, y), *_ in cells(m)]
            for box, price in zip(boxes, bills, strict=True):
                count = sum(
                    all(
                        -3 * b < v < 3 * (m - a)
                        for v, (a, b) in zip(z, box, strict=True)
                    )
                    for z in points
                )
                self.assertEqual(price, count)

    def test_crossing_edges(self):
        for m in range(3, 10):
            for s in range(1, m - 1):
                for t in range(s + 1, m):
                    cases = cut.shapes(m, s, t)
                    for h, l in product(range(s + 1, m + 2), range(s + 1)):
                        if h - l > m:
                            continue
                        a, b = cases[int(h <= t)]
                        edge = [(h, s, l), (h, s + 1, l)]
                        self.assertTrue(
                            all(
                                all(i - min(z) <= j for i, j in zip(z, a, strict=True))
                                for z in edge
                            )
                            or all(
                                all(max(z) - i <= j for i, j in zip(z, b, strict=True))
                                for z in edge
                            )
                        )

    def test_area_formula(self):
        for m, s, t in [(3, 1, 2), (7, 3, 4), (10, 4, 8), (41, *cut.threshold(41)[:2])]:
            for a, b in cut.shapes(m, s, t):
                area = 0
                for (x, y), *_ in cells(m):
                    v = (x, y, 0)
                    area += all(
                        i - min(v) < 3 * j for i, j in zip(v, a, strict=True)
                    ) or all(max(v) - i < 3 * j for i, j in zip(v, b, strict=True))
                self.assertEqual(area, cut.cut_cost(a, b))
        cuts = past(57, "ninecuts")["crossings"]
        self.assertEqual([x[0] for x in cuts], list(range(41, 553)))
        self.assertTrue(all(max(cost) <= 3 * m * m for m, s, t, cost in cuts))

    def test_grid_witnesses(self):
        for row in past(57, "hexrange")["grids"]:
            h = row["h"]
            centers, requests = hx.board(h)
            self.assertEqual(row["centers"], list(map(list, centers)))
            for trial in row["tests"][1:]:
                self.assertEqual(
                    trial["charges"],
                    hx.verify(h, requests, trial["omit"], trial["k"], trial["masks"]),
                )
            self.assertEqual(row["tests"][0]["masks"], [])
        info = hx.limits()
        self.assertEqual(info["margin"], Fraction(3, 112))
        h = info["from"]
        self.assertLess(
            36 * 6 * (Fraction(2, h) + Fraction(1, h * h)), info["central_deficit"]
        )

    def test_four_panels_by_set_unions(self):
        # A different proof on the 19 requests. Enumerate every feasible
        # two-panel union. Test the complements with a single lookup.
        _, masks = hx.board(2)
        possible = {0: 0}
        for j, s in enumerate(masks):
            possible.update(
                {
                    t | 1 << j: a | s
                    for t, a in possible.items()
                    if (a | s).bit_count() <= 48
                }
            )
        self.assertEqual(
            [sum(u.bit_count() == k for u in possible) for k in range(6)],
            [1, 19, 171, 389, 308, 48],
        )
        both = {a | b for a in possible for b in possible}
        full = (1 << 19) - 1
        self.assertFalse(any((full ^ t) in both for t in both))
        self.assertTrue(
            all(any(((full ^ t) & ~(1 << j)) in both for t in both) for j in range(19))
        )


if __name__ == "__main__":
    unittest.main()
