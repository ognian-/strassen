"""Cross-check rooted prices using literal words, alternate states and cut costs."""

import json
from collections import defaultdict
from itertools import pairwise, product
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.inbank import forced, lookup, tree


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/inbank.json").read_text())


class RootPrices(TestCase):
    def test_leaves(self):
        for n in range(1, 11):
            by = defaultdict(list)
            for w in product((0, 1), repeat=n):
                b = 0
                x = 0
                for i, odd in enumerate(w):
                    if odd:
                        b = 3 * b + 2**i
                        x += 1
                by[n, x, b % 3**x].append(b)
            for key, vals in by.items():
                v, names, z, routes = tree(key)
                self.assertEqual((names, z), (len(vals), max(vals)))
                for bits, replay in routes:
                    self.assertLess(replay, v)
                    self.assertEqual(lookup(key, int("1" + bits, 2)), (replay, z))

    def test_replacement(self):
        rows = [
            ((0, 0, i), [(b, g, 1, 1)])
            for i, (b, g) in enumerate([(3, 7), (4, 7), (5, 9), (6, 15)])
        ]
        hist = []
        for cap in range(19):
            wins = defaultdict(list)
            for mask in product((0, 1), repeat=len(rows)):
                picks = [row for row, yes in zip(rows, mask) if yes]
                if sum(t[0][0] for _, t in picks) <= cap:
                    wins[sum(t[0][1] for _, t in picks)].append({z for z, _ in picks})
            top = max(wins)
            groups = wins[top]
            hist.append(
                (top, len(groups), set.union(*groups), set.intersection(*groups))
            )
        self.assertEqual(
            forced(rows, 18),
            [
                [i, x[0], y[0], x[1], y[1], sorted(x[3] - y[2])]
                for i, (x, y) in enumerate(pairwise(hist))
                if x[3] - y[2]
            ],
        )

    def test_prices(self):
        d = data()
        self.assertEqual(d["base"], [6103, 57344, 2217629])
        for a, b, c in zip(*(p["compare"] for p in d["banks"])):
            self.assertLessEqual(c["train"][-1], min(a["train"][-1], b["train"][-1]))
            cap = c["cap"]
            self.assertLessEqual(c["used"] + 512, cap)
        for t in (d["new"], *d["thresholds"]):
            first = t[9][0][2]
            for i, bits, v in t[9]:
                self.assertEqual(bits, 2 * i * t[5])
                if i <= 3:
                    self.assertEqual(v, first - sum(y[0] for y in t[10][:i]))
