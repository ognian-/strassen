"""Rebuild deployments directly from the saved cubic and replay labelled cuts."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import prod
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fortysix.compiler import graph, plan


class Patches(TestCase):
    @classmethod
    def setUpClass(cls):
        panel = cls.panel = past(54, "maskreplay")
        cls.slots = {j: 1 << i for i, row in enumerate(panel["axes"]) for j in row}
        coeff = {tuple(s): v for s, v in panel["coefficients"]}
        forbid = {j: bad for j, _, _, bad in panel["packets"]}
        words = {(): 0}
        for row in panel["axes"]:
            for w, bits in list(words.items()):
                for j in row:
                    if not bits & forbid[j]:
                        words[w + (j,)] = bits | 1 << j
        cls.family = defaultdict(list)
        cls.price = {}
        for w in words:
            cls.price[w] = panel["control"]["base"] + sum(
                coeff.get(t, 0) for d in (1, 2, 3) for t in combinations(w, d)
            )
            cls.family[sum(cls.slots[j] for j in w)].append(w)

    def test_population(self):
        data = self.panel
        group = next(
            g
            for g in past(54, "patchclosure")["groups"]
            if g["group"] == data["component"]
        )
        setting = next(s for s in group["settings"] if s["marked"] == data["marks"])
        self.assertEqual(len(self.price), 72270)
        self.assertEqual(len(self.family), 412)
        mult = {j: n for j, n, _, _ in data["packets"]}
        ties = {j: n for j, _, n, _ in data["packets"]}
        self.assertEqual(
            sum(prod(mult[j] for j in w) for w in self.price), setting["sum"]
        )
        self.assertEqual(
            sum(
                sum(prod(ties[j] for j in w) for w in self.best(m)) for m in self.family
            ),
            13383,
        )
        for word, charge in data["control"]["full_prefixes"]:
            self.assertEqual(self.price.get(tuple(sorted(word))), charge)

    def best(self, m):
        low = min(self.price[w] for w in self.family[m])
        return [w for w in self.family[m] if self.price[w] == low]

    def project(self, w, m):
        return tuple(j for j in w if self.slots[j] & m)

    def test_open_cutoffs(self):
        floors = {m: self.price[self.best(m)[0]] for m in self.family}
        one = all_wins = 0
        for m in self.family:
            wins = self.best(m)
            debts = {
                a: [self.price[self.project(w, a)] - floor for w in wins]
                for a, floor in floors.items()
                if not a & ~m
            }
            if m == 504:
                self.assertEqual(min(debts[288]), 1)
            one = max(one, min(map(max, zip(*debts.values()))))
            all_wins = max(all_wins, max(map(max, debts.values())))
        self.assertEqual((one, all_wins), (1, 4))

    def test_pin_and_replay(self):
        forced = (6, 11, 23)
        outcomes = [
            (self.price[v], self.price[x])
            for x in self.family[296]
            if (v := tuple(sorted(x + forced))) in self.price
        ]
        self.assertEqual(min(self.price[x] for x in self.family[296]), 44)
        self.assertEqual(min(outcomes), (53, 52))
        self.assertIn((60, 44), outcomes)
        costs = []
        for x in ((8, 19), (11, 16)):
            costs.append(
                {
                    s: self.price[w] - self.price[x]
                    for w in self.price
                    if x[0] in w and x[1] in w
                    for s in [tuple(j for j in w if j not in x)]
                }
            )
        left, right = costs
        self.assertEqual(left.keys(), right.keys())
        self.assertEqual(max(right[s] - left[s] for s in left), 44)
        self.assertIn((31, 59), self.price)
        self.assertNotIn((32, 59), self.price)

    def test_unsafe_local_prices(self):
        def row(x):
            out = {}
            for m, words in self.family.items():
                values = [
                    self.price[t]
                    for w in words
                    if (t := tuple(sorted(x + w))) in self.price
                ]
                if values:
                    out[m] = min(values)
            return out

        left, right = row((8, 15, 61)), row((7, 15, 59))
        self.assertEqual(left.keys(), right.keys())
        self.assertTrue(all(left[m] == right[m] for m in left if m.bit_count() <= 1))
        self.assertEqual([left[34], right[34], left[33], right[33]], [47, 48, 52, 51])
        left, right = row((10, 59)), row((9, 61))
        self.assertEqual(left.keys(), right.keys())
        self.assertTrue(all(left[m] == right[m] for m in left if m.bit_count() <= 2))
        self.assertEqual([left[11], right[11]], [48, 49])


class GateAndFold(TestCase):
    def test_cuts(self):
        data = past(54, "maskreplay")["compiler"]
        full, live, edges, value = graph(plan(past(45, "third")["cases"][1874][1:]))
        menus = []
        for prefix, expect in zip(data["prefixes"], data["masks"]):
            s = full
            for i in prefix:
                s = dict(edges(s))[i]
            self.assertEqual(s, expect)
            menus.append(
                {
                    i: max(0, len(live(t)) - 14) + max(0, len(live(t)) - 15)
                    for i, t in edges(s)
                    if value(t)[2] < 999
                }
            )
        self.assertEqual(*menus)
        self.assertEqual(menus[0][19], 5)
        self.assertEqual(
            [20 in dict(edges(dict(edges(m))[19])) for m in data["masks"]],
            [False, True],
        )

    def test_resets(self):
        cells = past(24, "dispatch")["cells"]

        @cache
        def worst(x, y):
            price = any(not c[x] & c[y] for c in cells)
            bits = 511 ^ (x | y)
            return price + max(
                (worst(x + b, y + b) for b in (1 << i for i in range(9)) if bits & b),
                default=0,
            )

        masks = [i for i in range(512) if i & 258 == 258]
        self.assertEqual(max(worst(x, y) for x, y in combinations(masks, 2)), 6)
        x, y, path, ids = past(54, "maskreplay")["folds"]["witness"]
        self.assertTrue(all(c[x] & c[y] for c in cells))
        for b, i in zip(path, ids[1:]):
            self.assertFalse((x | y) & b)
            x, y = x | b, y | b
            self.assertFalse(cells[i][x] & cells[i][y])
        self.assertEqual((x | 2, y | 2), (x, y))
