"""Campaign R. Rebuild the 11 records, then test cross-domain deductions."""

from fractions import Fraction as Q
from itertools import product
import json
from math import comb, factorial
import unittest

from composition import campaignR, frontier
from composition.retrospective import (
    analytic,
    coherence,
    dimension,
    history,
    metric,
    moments,
    observations,
    topology,
    trees,
)


def record(name):
    return json.loads((campaignR.ARCHIVE / (name + ".json")).read_text())


class Retrospective(unittest.TestCase):
    def test_all_records(self):
        self.assertEqual(
            set(campaignR.PANELS), {p.stem for p in campaignR.ARCHIVE.glob("*.json")}
        )
        for name in campaignR.PANELS:
            with self.subTest(panel=name):
                self.assertEqual(
                    campaignR.serialize(name),
                    (campaignR.ARCHIVE / (name + ".json")).read_text(),
                )

    def test_trail(self):
        trail = history.run()
        self.assertEqual(len(trail), 52)
        self.assertTrue(all(v[-1].startswith("campaign47.md#") for v in trail.values()))
        self.assertEqual(
            [x[0] for x in frontier.check() if x[0].startswith("campaignR")],
            ["campaignR_plan.md", "campaignR.md"],
        )
        for suffix in ("", "_plan"):
            self.assertEqual(
                frontier.identifiers(frontier.ROOT / f"campaignR{suffix}.md"),
                set(trail),
            )

    def test_pentagon(self):
        out = coherence.pentagon(13)
        self.assertEqual(out["counts"]["pentagon"], 432)
        self.assertEqual(out["counts"]["with_first"], 0)
        q = record("coherence")["quotient"]
        self.assertEqual(min(q["fixed_tests"].values()), 18)
        self.assertEqual(len(q["first"]["pentagon"]["long"]), 4)
        with self.assertRaises(ValueError):
            coherence.pentagon(4)

    def test_contexts(self):
        c = record("cuts")["compiler"]
        self.assertEqual(c["states"] - c["languages"], 1751)
        self.assertEqual(c["rows"][2]["price_conflicts"], 20)
        self.assertEqual(c["rows"][-1]["groups"], c["languages"])
        for _, _, gate, left, right in c["bad"]:
            self.assertIn(gate, right)
            self.assertNotIn(gate, left)

    def test_sparse_marked_inverse(self):
        for m in (1, 2, 3, 5):
            for b in range(4):
                p = {
                    tuple(m * v + m - 1 for v in a): (-1) ** i * (i + 1)
                    for i, a in enumerate(moments.simplex(3, b))
                }
                self.assertEqual(moments.recover(moments.observe(p, 3, b, m), m), p)
                self.assertEqual(moments.cutoff(b, m), m ** (b + 1) * factorial(b + 1))
        self.assertEqual(moments.recover(moments.observe({}, 2, 1)), {})
        with self.assertRaises(ValueError):
            moments.observe({(1,): 1}, 1, 2, 0)

    def test_walsh_residue_inverse(self):
        p = {(0, 3): 2, (1, 0): -4, (4, 2): 7, (1, 1): 11}
        rows = moments.observe(p, 2, 2, 2)
        for beta in moments.simplex(2, 2):
            signed = [
                sum(
                    c * (-1) ** (x * i + y * j) * x ** beta[0] * y ** beta[1]
                    for (x, y), c in p.items()
                )
                for i, j in product(range(2), repeat=2)
            ]
            self.assertEqual(
                observations.walsh(signed),
                [4 * rows[a][beta] for a in product(range(2), repeat=2)],
            )

    def test_mellin_to_motion(self):
        a = (Q(3, 4), Q(4, 3))
        p = {(0, 0): 3, (2, 1): 2, (0, 3): -1}
        for m, b in ((1, 3), (2, 1)):
            symbol = analytic.mellin(p, a)
            rows = moments.observe(analytic.invert(symbol, a), 2, b, m)
            self.assertEqual(moments.recover(rows, m), p)
        self.assertEqual(analytic.invert({}, a), {})
        with self.assertRaises(ValueError):
            analytic.mellin(p, (1, 0))

    def test_marker_shift(self):
        a = Q(5, 2)
        for k in range(6):
            lhs = analytic.mellin({(k + 1,): 1}, (a,))
            rhs = moments.multiply(
                {(0,): 1, (1,): -1 / a}, analytic.mellin({(k,): 1}, (a + 1,))
            )
            self.assertEqual(lhs, rhs)

    def test_trees(self):
        obj = record("trees")
        self.assertEqual(
            [d["sizes"] for d in obj["first"]],
            [[4, 5], [8, 8], [9, 9], [12, 12], [13, 13]],
        )
        self.assertEqual(obj["binary"]["leaves"], 11)
        self.assertEqual(obj["arrivals"]["histograms"], [4, 8, 18])
        self.assertEqual(obj["arrivals"]["paths"], [4, 8, 20])
        self.assertEqual(trees.obstruction(8, 4)["vertices"], 162)
        self.assertEqual(trees.marked_binary(4)["checks"][-1]["leaves"], 80)

    def test_work2(self):
        t = topology.work()
        self.assertEqual(
            t["panels"]["contracted"]["betti"], [comb(14, k) for k in range(15)]
        )
        self.assertEqual(len(t["panels"]["edge"]["maximum"]), 12)
        self.assertEqual(t["panels"]["vertex"]["betti"], [1, 14])
        self.assertEqual(topology.heat((0, 2, 1), Q(1, 3))["squared_area"], "5/9")

    def test_radius(self):
        a, b = dimension.shrink(Q(1, 2))
        c, d = dimension.shrink(Q(1, 4))
        self.assertLess(Q("0.02905397069"), c - b * b)
        self.assertLess(d - a * a, Q("0.02905397071"))
        self.assertEqual(dimension.kernel(Q(1), Q(3)), (1, 3))

    def test_fans(self):
        for boundary in ([1.0, 2.0, 3.0], [0.05, 0.5, 7.0, 0.1], [2.0] * 9):
            u, h = metric.evolve(boundary, 300)
            self.assertLess(abs(h), 1e-8)
            f, slope = metric.star(boundary, u)
            self.assertLess(slope, len(boundary))
            self.assertGreater(slope, 0)
        with self.assertRaises(ValueError):
            metric.star([1, 0, 1], 0)

    def test_gadgets(self):
        data = record("gadgets")
        self.assertEqual(data["signatures"], 360)
        self.assertEqual([x[2] for x in data["per_support"]], [8] * 36)
        self.assertEqual(sum(a * b for a, b in data["sizes"]), 872)
