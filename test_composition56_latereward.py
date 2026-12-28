"""Recompute the late destination obligation using the underlying cost histogram."""

import unittest
from itertools import product

from composition.fiftyfive.savedbit import archive
from composition.fortyseven.common import past


class LateReward(unittest.TestCase):
    def test_triples(self):
        z = past(56, "latereward")
        data, _ = archive()
        actions = {
            t[0].removesuffix("-de-novo"): t[-1][0] for lane in data for t in lane
        }
        flat = [x for q in z["triples"] for x in q]
        self.assertEqual(len(set(flat)), 18)
        for group in z["triples"]:
            self.assertEqual(
                [actions[y][3] + actions[y][5] for y in group], [17, 19, 21]
            )
            self.assertEqual([actions[y][-1][1] for y in group], [14, 16, 18])

    def test_fees(self):
        z = past(56, "latereward")
        for t in (*z["pooled"], *(r for g in z["cohorts"] for r in g[1:])):
            for reward, _, gross, perfect, net, by_group in t["r"]:
                self.assertEqual(net, perfect - (t["H"] if reward == 10 else 0))
                self.assertEqual(gross, perfect - (t["gap"] if reward == 10 else 0))
                for n, _, common, best, _, delta in by_group:
                    self.assertLessEqual(delta, 0)
                    self.assertEqual(delta, best - common - n)
        self.assertEqual(z["pooled"][0]["cross"], 33)
        self.assertEqual(z["pooled"][-1]["cross"], 21)

    def test_small(self):
        # Even unrestricted arbitrary first partitions cannot lower the
        # six disjoint-triple charges. Enumerate these small assignments.
        words = list(product((0, 1), repeat=2))
        costs = [17, 19, 21]

        def mistakes(c, u):
            return sum(
                max(g, 0) - g * b for g, b in zip((18 - c, 20 - c), u, strict=True)
            )

        minimum = min(
            sum(mistakes(c, rule[q]) for c, q in zip(costs, labels, strict=True))
            for rule in product(words, repeat=2)
            for labels in product(range(2), repeat=3)
        )
        self.assertEqual(minimum, 1)
        v = past(56, "rewardlower")
        for row in v.values():
            self.assertEqual(row[:2], [6, 97])
            self.assertTrue(all(x >= 97 - k for k, x in enumerate(row[2])))
            for uses, fee, net in row[3]:
                self.assertEqual(net, min(6 * uses, 97 * fee))
