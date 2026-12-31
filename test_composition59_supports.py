"""Support-only calibration on the Galois proof substitutions."""

from collections import Counter
from itertools import combinations, permutations
from unittest import TestCase

from composition.fiftynine import _supports as support

DATA = support.load(support.OUT / "supports.json")
PAIRS = list(combinations(range(6), 2))
PENTAGON = (0, 1, 5, 3, 2)


def capacity(menu):
    count = Counter(
        {int(k): v[0] for k, v in DATA["other"].items() if menu == 0 or int(k) & 21}
    )
    if menu < 2:
        count.update(DATA["hidden"].values())
    return count


def different(mask, x, y):
    return (mask >> x ^ mask >> y) & 1


def variation(i, cycle):
    return sum(
        different(i, x, y) for x, y in zip(cycle, cycle[1:] + cycle[:1], strict=True)
    )


def ask(menu, d):
    e = min(d, [122, 10, 10][menu])
    h = min(d - e, [2, 2, 1][menu])
    i = max(0, h - 1)
    j = min(d - e - h, 2 if menu == 0 else 0)
    return {
        60: (d + 1) // 2 - i,
        51: d // 2 - j,
        48: (d + 1) // 2 - (h - i),
        58: d - e - j,
        21: min(10, e),
        42: max(0, e - 10),
        16: d - e - h - j,
        31: h - i,
        19: i,
        34: j,
        59: j,
    }


class TestSupports(TestCase):
    def test_tables(self):
        for j, key in enumerate(support.ORDER):
            count = capacity(0)
            self.assertEqual(
                sum(v for i, v in count.items() if i >> j & 1),
                DATA["files"][key]["count"],
            )
        diff = DATA["comparison"]
        self.assertEqual(diff["different"], [support.graft.USE])
        self.assertIn(support.graft.USE, DATA["direct"][support.graft.ROOT])
        self.assertEqual(diff["common"] + diff["dropped"], 379954)
        self.assertEqual(diff["common"] + diff["new"], 379969)
        self.assertEqual(DATA["edit_added"], [support.graft.REDUCED])

    def test_cycles(self):
        for menu in range(3):
            cuts = capacity(menu)
            self.assertFalse(
                any(
                    all(variation(i, (0, *order)) <= 2 for i in cuts)
                    for order in permutations(range(1, 6))
                )
            )
            self.assertTrue(all(variation(i, PENTAGON) <= 2 for i in cuts))
        orders = [
            order
            for order in permutations(range(6), 5)
            if order[0] == min(order)
            and order[1] < order[-1]
            and all(variation(i, order) <= 2 for i in capacity(0))
        ]
        self.assertEqual(orders, [PENTAGON, (0, 2, 3, 5, 4)])

    def test_all_distances(self):
        for menu, (limit, maximum) in enumerate([(126, 204), (12, 90), (11, 90)]):
            available = capacity(menu)
            self.assertEqual(
                sum(v for i, v in available.items() if different(i, 0, 1)), maximum
            )
            self.assertEqual(
                sum(
                    v
                    for i, v in available.items()
                    if different(i, 4, 5) and variation(i, PENTAGON)
                ),
                limit,
            )
            for d in range(1, maximum + 1):
                queries = ask(menu, d)
                self.assertTrue(all(0 <= q <= available[i] for i, q in queries.items()))
                self.assertEqual(
                    sum(queries.values()), (5 * d + 1) // 2 + max(0, d - limit)
                )
                for x, y in PAIRS:
                    self.assertGreaterEqual(
                        sum(q * different(i, x, y) for i, q in queries.items()), d
                    )

    def test_small_optima(self):
        import json

        self.assertEqual(json.loads(json.dumps(support.prices(DATA))), DATA["prices"])
        for v in DATA["prices"].values():
            for task, cost in [
                ("client", [2, 3, 5]),
                ("edit", [1, 2, 3]),
                ("joint", [3, 5, 8]),
            ]:
                self.assertEqual([len(x["labels"]) for x in v[task]], cost)
