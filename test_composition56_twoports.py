"""Recompute the signed veto and placement census on a small exact tree."""

from itertools import combinations_with_replacement
from unittest import TestCase

from composition.fiftyfour._boxes import ALL, OBS, arrays, physical, single
from composition.fiftyfour.common import past
from composition.fiftysix.twoports import tree


class Ports(TestCase):
    def test_examples(self):
        env = arrays()
        data = past(56, "twoports")
        self.assertEqual(len(data), 20)
        for r in data.values():
            for value, (_, omit, a, b, word) in r["vetoes"].items():
                self.assertEqual(len(omit), 2)
                self.assertIn(value, OBS)
                self.assertLessEqual(len(word), 3)
                self.assertNotEqual(
                    physical(single(env, a), word, value),
                    physical(single(env, b), word, value),
                )

    def test_placements(self):
        # A prescribed comb is the only one with a cheap path.
        old = past(55, "reeval")["programs"]
        data = past(56, "twoports")
        for tag, q in data.items():
            for panel, r in zip(q["plans"], old[tag]["plans"], strict=True):
                self.assertEqual(
                    [x and x[:2] for x in panel[:2]], [x and x[:2] for x in r]
                )
                if panel[1]:
                    self.assertLessEqual(panel[2][0], panel[1][0])
        allowed = {s for s in range(1, ALL) if s & (s - 1) == 0 or not s & (s + 1)}
        weights = {
            s: [
                ((19 * s + 11 * j) % 7 if s in allowed else 100, list(range(j)))
                for j in range(3)
            ]
            for s in range(1, ALL)
        }
        ans = tree(weights)

        def price(plan):
            return max(weights[j][plan.count(j)][0] for j in allowed)

        for k, r in enumerate(ans):
            plans = [
                price(z)
                for i in range(k + 1)
                for z in combinations_with_replacement(allowed, i)
            ]
            self.assertEqual(r[:2], [min(plans), plans.count(min(plans))])

    def test_distinct(self):
        from composition.fiftyfour._chart import parts

        # Drop the count budget altogether while allowing at most one per edge.
        for tag, g in (("quadratic", 88), ("D2", 87)):
            menu = past(55, "reeval")["programs"][tag]["regions"]
            for j in (0, 1, 2, 3):
                witness = {7: g} if j else {5: g, 122: 37}
                split = (
                    {1, 6, 2, 4, 7, 8, 16, 32, 64, 96, 112, 120}
                    if j
                    else {1, 4, 5, 2, 8, 16, 32, 64, 96, 112, 120, 122}
                )
                ask = 0
                least = {}
                for s in range(1, ALL + 1):
                    next_cost = min(
                        (max(least[x], least[y]) for x, y in parts(s)), default=0
                    )
                    if s == ALL:
                        least[s] = next_cost
                        continue
                    options = {m: p for m, p, _, k in menu[s - 1] if k >> j & 1}
                    least[s] = max(next_cost, min(options.values(), default=10**6))
                    if s in split:
                        ask = max(ask, options[witness.get(s, -1)])
                self.assertEqual(ask, least[ALL])
                self.assertEqual(ask, 56 if j else 53)

    def test_menu(self):
        from collections import Counter

        old = past(55, "reeval")
        counts = Counter()
        improve = [0, 0]
        self.assertEqual(sum(m != q for m, s, q in old["class_counts"]), 63)
        for tag, r in past(56, "twoports").items():
            self.assertEqual(r["plans"][1:], r["plans"][1:2] * 3)
            for (j, m), n in r["counts"]:
                self.assertIn(m, (1, 15))
                counts[j, m] += n
            for i, L in enumerate(r["plans"][:2]):
                improve[i] += L[2][0] < L[1][0]
        self.assertEqual(improve, [19, 20])
        self.assertEqual(counts[2, 15], 158670)
        self.assertEqual(counts[2, 1], 40161)
        for key, row in past(55, "orderbank").items():
            tag = {"15": "quadratic", "16": "D2"}[key]
            G = {
                o[1]
                for v in row["bank"].values()
                for p in v["results"][-1][1]
                for o in p[2]
            }
            region = old["programs"][tag]["regions"]
            edge = Counter(o[0] for s in region for o in s if o[0] in G)
            self.assertEqual(dict(edge), {87: 32} if key == "16" else {})
