"""Literal mandatory neighbors, with all legal choices of added singles."""

import unittest
from functools import cache
from itertools import combinations, permutations, product
from math import factorial

from composition.fortyseven.common import past


def families(m, dispersed):
    # Square brackets below designate slot indices in the actual calendar.
    # Triple names 0..m-1, pair names m..2m-1, long names -1 and -2.
    if dispersed:
        assigns = (
            p
            for p in permutations(range(2 * m), m)
            if all(i < v for i, v in enumerate(p))
        )
    else:
        assigns = (
            [2 * i + b for i, b in zip(p, sides, strict=True)]
            for p in permutations(range(m))
            for sides in product(range(2), repeat=m)
        )
    for assign in assigns:
        slots = [None] * (2 * m)
        for t, i in enumerate(assign):
            slots[i] = t
        free = iter(range(m, 2 * m))
        slots = [next(free) if a is None else a for a in slots]
        order = []
        targets = []
        if dispersed:
            for i in range(m):
                targets.append(len(order))
                order.extend((i, slots[i]))
            for i in range(m):
                order.extend((slots[i], slots[m + i]))
            order.extend(slots[m:])
            order += [-1, -2] * 4
        else:
            order = [*range(m), -1]
            for i in range(m):
                x, y = slots[2 * i : 2 * i + 2]
                targets.append(len(order))
                order.extend((x, y, x, y))
            order += [-2, -1] * 3 + [-2]
        yield order, targets


class TestCalendarDecision(unittest.TestCase):
    def test_orders_and_supplements(self):
        price = {tuple(x): v for x, v in past(56, "firstfour")["prices"]}
        price[1, 1, 1, 0] = past(59, "ballotfive")["calendar"]["three"]

        @cache
        def plans(m, i, j):
            names = [
                (k, h, r)
                for k, r in enumerate([3] * m + [2] * m + [4, 4])
                for h in range(r - 1)
            ]
            best, winners = 0, []
            other = [v for v in range(len(names)) if v not in (i, j)]
            for d in (i, j):
                for n in range(4):
                    for extra in combinations(other, n):
                        rows = {}
                        for e in [i, j, *extra]:
                            k, h, r = names[e]
                            rows.setdefault(k, [0] * r)[h] = 2 if e == d else 1
                        val = sum(price[tuple(s)] for s in rows.values())
                        if val > best:
                            best, winners = val, []
                        if val == best:
                            winners.append((d, *extra))
            return best, winners

        for m in (1, 2, 3):
            for scattered in (False, True):
                old, quotes, orders, outputs = set(), set(), set(), set()
                for word, targets in families(m, scattered):
                    pos = {k: [] for k in range(-2, 2 * m)}
                    for a, k in enumerate(word):
                        pos[k].append(a)
                    self.assertEqual(
                        list(map(len, pos.values())), [4, 4] + [3] * m + [2] * m
                    )
                    allowed = [a for k in [*range(2 * m), -2, -1] for a in pos[k][:-1]]
                    self.assertTrue(all(pos[k][1] > pos[k][0] + 1 for k in range(m)))
                    old.add(
                        (
                            tuple(sorted(allowed)),
                            tuple(pos[k][0] for k in range(m)),
                            tuple(pos[-2]),
                            tuple(pos[-1]),
                        )
                    )
                    costs, choices, result = [], [], []
                    for i in sorted(allowed):
                        if i + 1 not in allowed:
                            continue
                        q, opt = plans(m, allowed.index(i), allowed.index(i + 1))
                        costs.append(q)
                        if i in targets:
                            self.assertEqual(q, 2654 if scattered else 2399)
                            self.assertEqual(len(opt), 1)
                            d, *extras = [allowed[j] for j in opt[0]]
                            choices.append(d)
                            result.append((d, *sorted(extras)))
                    outputs.add(tuple(result))
                    orders.add(tuple(choices))
                    quotes.add(tuple(costs))
                self.assertEqual((len(old), len(quotes)), (1, 1))
                self.assertEqual(len(orders), 1 if scattered else 2**m)
                self.assertEqual(
                    len(outputs), m**m if scattered else 2**m * factorial(m)
                )
