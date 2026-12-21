"""Finite controls and independent branch replay for the piecewise RDIC assessment."""

import json
import unittest
from itertools import product
from math import comb
from pathlib import Path

from composition import piecewise_rdic_pilot as pilot
from composition.twentyeight import rdic
from composition.twentyseven import rdic as base

EVIDENCE = Path(__file__).parent / "artifacts/campaign29/piecewise_rdic_pilot.json"


class Assessment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(EVIDENCE.read_text())

    def test_occurrences(self):
        v = self.data["original"]
        self.assertEqual(v, pilot.original())
        self.assertEqual((len(v["paths"]), sum(v["paths"])), (6, 0))
        # Two ordered draws from the five-point grid give a triangular histogram.
        count = sum(n * n for n in (1, 2, 3, 4, 5, 4, 3, 2, 1))
        self.assertEqual((v["flat"], v["curved"]), (count, 625 - count))

    def test_pascal(self):
        for d, name, expected in [
            (2, "binomial", (2108, 32, 32)),
            (4, "multinomial", (806614, 18852, 8794)),
        ]:
            rows = self.data[name]
            self.assertEqual(rows, json.loads(json.dumps(pilot.pascal(d, 64))))
            for prime in (2, 3, 5, 7, 11, 13):
                self.assertEqual(
                    sum(n for (p, a, b), n in rows if prime == p), comb(64, d)
                )
            self.assertTrue(
                all(a >= b >= 0 and (a == b or p <= d) for (p, a, b), n in rows)
            )
            self.assertEqual(
                tuple(
                    sum(n for (p, a, b), n in rows if check(a, b))
                    for check in (
                        lambda a, b: a > 0,
                        lambda a, b: a > b,
                        lambda a, b: a > b == 0,
                    )
                ),
                expected,
            )
        # Three copies of the parent of size one and one parent of size three.
        child = comb(6, 3) * 6
        small, large = comb(5, 3) * 2, comb(5, 2) * 6
        self.assertEqual(child, 3 * small + large)
        self.assertEqual(pilot.valuations(child, 3) - pilot.valuations(small, 3), 1)
        self.assertEqual(pilot.valuations(child, 3) - pilot.valuations(large, 3), 0)

    def test_composition(self):
        actions = [pilot.Profile(t, c) for t in range(5) for c in range(t + 1)]
        for x, y, z in product(actions, repeat=3):
            self.assertEqual(x.then(y).then(z), x.then(y.then(z)))
            self.assertEqual(x.then(y).at(z.need), x.at(y.at(z.need)))
            self.assertEqual(
                x.need + y.need - x.then(y).need, min(y.need, x.need - x.spent)
            )
        distinct = {tuple(f.at(s) for s in (0, 5)) for f in actions}
        self.assertEqual(len(actions), len(distinct))
        for x, y in product(actions, repeat=2):
            low, high = sorted((x.spent, y.spent))
            for budget in range(max(x.need, y.need), 8):
                for reserve in range(10):
                    self.assertEqual(
                        (x.at(reserve) <= budget) != (y.at(reserve) <= budget),
                        budget - high < reserve <= budget - low,
                    )

    def test_counts(self):
        q = self.data["probes"]["physical"]["counts"]
        for key, total, price, observed, ties, broken, cross, reversal in [
            ("no_no", 169140, 1005, 28, 39, 21, 246, 236),
            ("mixed", 42303, 187, 26, 59, 28, 478, 130),
        ]:
            v = q[key]
            self.assertEqual(sum(t for k, t in v.items() if k.endswith("_need")), total)
            self.assertEqual(v["same_fee_different_need"], price)
            self.assertEqual(v["entry_only_equal_fee"], observed)
            self.assertEqual(v["different_fee_same_need"], ties)
            self.assertEqual(v["entry_tie_broken"], broken)
            self.assertEqual(v["cross"], cross)
            self.assertEqual(v["reversal"], reversal)
        roles = self.data["probes"]["roles"]["counts"]
        self.assertEqual(sum(v["reversal"] for v in roles.values()), 358)

    def test_witnesses(self):
        # Direct fee calculation. At every step explicitly pay for the opposite
        # branch to finish, independently of the pilot's path composition.
        source = rdic.get("rdic", rdic.XXV)
        pred = base.old.masks(source["keys"])
        prior = rdic.get("rdic", rdic.XXVI)
        roots = {
            (i, k)
            for p, t in product(range(2), range(4))
            for i, k, *_ in base.parse(source, prior, p, t)
        }
        splits, opt = base.engine(pred)

        def walk(k, r, actions):
            spent = required = 0
            for mask, yes in actions:
                self.assertFalse(base.terminal(k))
                x = mask & k[0]
                self.assertIn(x, dict(splits(k[0])))
                spent += 1 + x.bit_count() + 3 * sum(bool(x & p) for p in pred[:6])
                u, v = base.children(k, x)
                other = v if yes else u
                required = max(required, spent + opt(other, r - (1 - yes))[0])
                k = u if yes else v
                r -= yes
            return k, r, max(required, spent + opt(k, r)[0]), spent

        for mode, group in self.data["probes"].items():
            for kind, w in group["witnesses"].items():
                with self.subTest(mode=mode, kind=kind):
                    i, root, *prefix = w["prefix"]
                    self.assertIn((i, tuple(root)), roots)
                    self.assertEqual(w["triple"], i if mode == "physical" else -1)
                    k, r, h, bill = walk(tuple(root), 1, [(x, a) for x, a, c in prefix])
                    self.assertLessEqual(h, 65)
                    self.assertEqual(sum(c for x, a, c in prefix), bill)
                    self.assertEqual(
                        (list(k), r, 65 - bill), (w["state"], w["credits"], w["budget"])
                    )
                    self.assertIn(w["budget"], w["attained"])
                    for j, order in enumerate([w["probes"], w["probes"][::-1]]):
                        end, credits, t, c = walk(k, r, order)
                        self.assertEqual(list(end), w["endpoint"])
                        self.assertEqual([t, c], w["profiles"][j])
                        self.assertEqual(opt(end, credits)[0], w["default"])
                        self.assertEqual(
                            walk(end, credits, w["suffix"])[2], w["reserve"]
                        )
                        self.assertEqual(
                            walk(k, r, order + w["suffix"])[2], w["required"][j]
                        )
                    a, b = w["required"]
                    self.assertTrue(min(a, b) <= w["budget"] < max(a, b))
                    if kind.endswith("reversal"):
                        x, y = w["profiles"]
                        self.assertLess((x[0] - y[0]) * (a - b), 0)


if __name__ == "__main__":
    unittest.main()
