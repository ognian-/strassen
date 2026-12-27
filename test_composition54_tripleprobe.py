"""Cross-check LIV triangle coverage with the original horizontal-ray winding."""

import json
import unittest
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import _tripleprobe_geometry as geo
from composition.fiftyfour import _tripleprobe_timing as timing
from composition.fiftyfour import tripleprobe as panel
from composition.liv_pilot import flows


@cache
def ray(points, site):
    x, y, d = site
    return flows.winding(tuple((u * d, v * d) for u, v in points), (2 * x, 2 * y))


class Triples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charts = json.loads((ARCHIVE / "tripleprobe.json").read_text())["charts"]
        cls.census = panel.census()

    def test_installed(self):
        for mode, rows in self.census.items():
            for key, summary in self.charts[mode].items():
                for j, case in enumerate(summary["pilot"]):
                    counts = Counter()
                    with_mark = set()
                    for r in rows.values():
                        available = tuple(v for i, v in enumerate(r.five, 1) if i != j)
                        side = (
                            r.edges if key == "edges" else (r.full[0][0], r.full[1][0])
                        )
                        if key == "full":
                            side = side + (flows.area2(r.path),)
                        counts[r.public, side, available] += 1
                        with_mark.add((r.public, side, r.field, r.controls[-1]))
                    self.assertEqual(len(with_mark), 5984)
                    self.assertEqual(
                        sorted(Counter(counts.values()).items()),
                        list(map(tuple, case["sizes"])),
                    )
                    self.assertEqual(case["controls"][0][0], 5984)
                    self.assertLessEqual(
                        case["timing"]["after"][3][1], case["timing"]["before"][3][1]
                    )
                    if key == "edges":
                        self.assertEqual(case["pairs"], 0)

    def test_coverage(self):
        for mode, experiments in json.loads(geo.CERTIFICATES.read_text()).items():
            rows = self.census[mode]
            lines = geo.supports(r.path for r in rows.values())
            for key, proof in experiments.items():
                families = defaultdict(list)
                for r in rows.values():
                    families[r.public, getattr(r, key)].append(r)
                pairs = [
                    (u.path, v.path)
                    for g in families.values()
                    for u, v in combinations(g, 2)
                    if u.field != v.field
                ]
                result = geo.verify(mode, key, rows, pairs, lines)
                self.assertEqual(result, self.charts[mode][key]["installation"])
                for demand, name in enumerate(("normal", "spare"), 1):
                    sites = list(map(tuple, proof[name]))
                    self.assertEqual(
                        min(
                            sum(ray(u, p) != ray(v, p) for p in sites) for u, v in pairs
                        ),
                        demand,
                    )

    def test_timing(self):
        # The first test separates histories 0 and 1 while leaving 2 and 3 together.
        required = ((0, 1), (2, 3))
        actions = ((1, 2, 12), (4, 11))
        self.assertEqual(timing.fixed_cost(required, actions), 2)
        self.assertEqual(timing.tree_cost(4, required, actions, 1), (2, 6, 2, 8, 4, 14))
        rates = self.charts["previous"]["full"]["pilot"][0]["timing"]
        self.assertEqual(rates["before"][3], [2128, 1835, 1868, 7408])
        self.assertEqual(rates["after"][3], [640, 640, 640, 2560])

    def test_outside_board(self):
        a, b = (flows.chart((1, i, 45)) for i in (3, 9))
        self.assertEqual(
            flows.lags(flows.velocities(a)), flows.lags(flows.velocities(b))
        )
        self.assertEqual((flows.area2(a), flows.area2(b)), (0, 0))
        self.assertTrue(a[1][0] > 0 and b[1][0] > 0)
        self.assertNotEqual(
            panel.mark("previous", *a[1:]), panel.mark("previous", *b[1:])
        )
        # Include square corners, changes of shell and inherited heading ties.
        for n in (33, 45, 47, 63, 80, 81, 82, 121, 167, 251):
            seen = set()
            for a0 in (1, 3, 9, 25):
                for i in range(a0, n + 1):
                    public = (
                        a0,
                        flows.radius(flows.point(i - a0 + 1)),
                        flows.radius(flows.point(n - i + 1)),
                    )
                    for mode, z in panel.paths(a0, i, n):
                        u, v = flows.velocities(z)
                        lags = flows.lags((u, v))
                        power = (lags[0][0], lags[1][0])
                        field = z if flows.area2(z) else ()
                        mark = panel.mark(mode, u, z[-1])
                        observation = public, mode, power, field, mark
                        self.assertNotIn(observation, seen)
                        seen.add(observation)
                        if mode in ("absolute", "first", "line"):
                            test = public, mode, lags, mark
                            self.assertNotIn(test, seen)
                            seen.add(test)
                        if mode == "first":
                            test = public, mode, power, field
                            self.assertNotIn(test, seen)
                            seen.add(test)


if __name__ == "__main__":
    unittest.main()
