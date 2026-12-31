"""Independent prefix, product and interval calculations on the service schedules."""

import json
import unittest
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, log2, prod

from composition.fiftynine import _power538 as rate
from composition.fiftynine import tapes
from composition.fortyseven.common import past


class Schedules(unittest.TestCase):
    def test_prefixes(self):
        programs = tapes.o.jobs()[-1].splitlines()[-2:]
        schedules = json.loads(tapes.CHOICES.read_text())
        for data, p, plans in zip(past(59, "tapes"), programs, schedules, strict=True):
            tape = list(map(int, p.split()[1:]))
            paths = data["scripts"]
            self.assertEqual(len(paths), {130: 276, 412: 369}[len(tape)])
            raw = [tuple(tape[:j] + w) for client, j, w in paths]
            for t, mark, width in data["costs"]:
                self.assertEqual(mark.bit_count(), width)
                classes = defaultdict(set)
                for i, (k, j, w) in enumerate(paths):
                    if (mark >> k) & 1:
                        classes[raw[i][:t]].add(k)
                self.assertEqual(max(map(len, classes.values())), 1)
                for plan, costs in zip(plans, data["schedules"], strict=True):
                    self.assertEqual([paths[i][0] for i in plan], list(range(64)))
                    self.assertEqual(
                        len({raw[i][:t] for i in plan}), width + dict(costs).get(t, 0)
                    )

    def test_incidence(self):
        a, b = past(59, "tapes")
        self.assertEqual(
            a["schedules"], [[[44, 1]], [[39, 1], [41, 1], [42, 1], [43, 1]]]
        )
        self.assertEqual(b["schedules"], [[]])
        via = defaultdict(set)
        for i, k in a["routes"]:
            via[a["scripts"][i][0]].add(tuple(k))
        bills = set()
        for v in product(*via.values()):
            bills.add(tuple(len(set(bit)) for bit in zip(*v, strict=True)))
        self.assertEqual(
            {
                x
                for x in bills
                if not any(
                    all(a <= b for a, b in zip(y, x, strict=True)) for y in bills - {x}
                )
            },
            {(1, 2, 6), (2, 2, 3)},
        )
        totals = [
            1280,
            2**61 + 1536,
            2**60 + 768,
            2**61 + 1536,
            2**61 + 1536,
            2**61 - 384,
        ]
        for t, expected in enumerate(totals, 38):
            r = a["pairs"][str(t)]
            c = r["census"]
            self.assertEqual(sum(c["failed"]), expected)
            self.assertEqual(c["failed"][:4], [0, 0, 0, 4])
            self.assertEqual(c["example"], [3, [25, 41, 46], [[1, 3], [2, 2]]])
            self.assertEqual(len(r["all"]), 1 if t in (38, 40) else 2)


class Products(unittest.TestCase):
    def test_small(self):
        data = past(59, "products538")
        for n, b in enumerate(data["joint"][:3], 1):
            values = range(1, 2**n)
            for m, price, ties, menu in b:

                def cost(s, n=n):
                    answer = 0
                    for y in product((1, 2, 3), repeat=n):
                        total = prod(y)
                        valid = [
                            q
                            for q in s
                            if all(y[j] > 1 or not (q >> j & 1) for j in range(n))
                        ]
                        answer += total // max(
                            prod(y[j] for j in range(n) if (q >> j & 1)) for q in valid
                        )
                    return answer

                trials = [cost([0, *s]) for s in combinations(values, m - 1)]
                self.assertEqual(
                    (min(trials), trials.count(price), cost(menu)), (price, ties, price)
                )
        self.assertEqual(
            [s[1] for s in data["joint"][2]], [216, 90, 57, 45, 36, 33, 30, 27]
        )

    def test_fixed(self):
        for m, k, price, [lengths] in past(59, "products538")["fixed"]:
            self.assertLess(Q(5, 6) ** k, Q(7, 12 * 6 ** (m - 2)))
            dist = []
            for l in lengths:
                counts = [(1, 6**l - 5**l)]
                for b in range(l + 1):
                    v = 2**b * 3 ** (l - b)
                    counts.append((v, v * comb(l, b)))
                dist.append(counts)
            total = sum(
                prod(c for r, c in z) // max(r for r, c in z) for z in product(*dist)
            )
            self.assertEqual(Q(total, 6 ** sum(lengths)), Q(price))

    def test_bounds(self):
        evidence = past(59, "products538")
        self.assertEqual(rate.lower(), evidence["lower_margin"])
        self.assertEqual(rate.lower(), 28045)
        self.assertGreater(rate.LOW, log2(3) - 2 / 3)
        before = Q(0)
        for a, b, *col in evidence["upper"]:
            self.assertEqual(before, Q(a))
            self.assertTrue(rate.witness(Q(a), Q(b), list(map(Q, col))))
            before = Q(b)
        self.assertEqual(before, 2)
        self.assertEqual(len(evidence["upper"]), 32)
        self.assertEqual(
            list(map(Q, evidence["rate"])), [Q("0.925968448"), Q("0.925968450")]
        )
