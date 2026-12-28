"""Direct residue and legal route checks for the two-reading assessment."""

import unittest
from itertools import product

import numpy as np

from composition.fiftyfive import ulamodd
from composition.lvi_pilot import quotients


class QuotientChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = quotients.run()
        sites, _ = ulamodd.incidence(5)
        _, _, H = ulamodd.orbit_matrix(5, sites)
        V = np.array(H * ulamodd.basis(5), dtype=np.int64)
        cls.X = V @ np.array(cls.data["coordinates_to_ulamodd"])
        cls.sites = sites
        cls.rows = {k: np.array(v["row"]) for k, v in cls.data["menu"].items()}

    def test_residues(self):
        for pair, smith in self.data["pairs"].items():
            A = np.array(self.data["planar"] + [self.rows[k].tolist() for k in pair])
            exceptional = any(set(pair) <= set(g) for g in ("ABG", "CDH", "EF"))
            self.assertEqual(smith, [1, 1, 6, 12 if exceptional else 6])
            for n, expected in [
                (2, 4),
                (4, 8 if exceptional else 4),
                (8, 8 if exceptional else 4),
                (3, 9),
                (5, 1),
            ]:
                grid = np.array(list(product(range(n), repeat=4)))
                self.assertEqual(
                    np.sum(np.all((grid @ A.T) % n == 0, axis=1)), expected
                )

    def test_transport(self):
        offsets = ulamodd.offset_map(5)
        hit_cache = {}

        def hits(order):
            if order not in hit_cache:
                found = set()
                for shift in range(10):
                    active = order[shift:] + order[:shift]
                    positions = {x: i for i, x in enumerate(active)}
                    coeff = [
                        offsets[tuple(sorted(positions[x] for x in t))]
                        for t in self.sites
                    ]
                    row = coeff @ self.X
                    for k, v in self.rows.items():
                        if np.array_equal(row, 256 * v) or np.array_equal(
                            row, -256 * v
                        ):
                            found.add(k)
                hit_cache[order] = found
            return hit_cache[order]

        for cap, tables in self.data["routes"].items():
            for pair, plans in tables.items():
                for kind, word in plans.items():
                    order = list(range(10))
                    found = set()
                    for i in word:
                        order[i : i + 2] = order[i : i + 2][::-1]
                        self.assertLessEqual(
                            sum(
                                a > b
                                for j, a in enumerate(order)
                                for b in order[j + 1 :]
                            ),
                            int(cap),
                        )
                        found.update(hits(tuple(order)))
                    self.assertLessEqual(set(pair), found)
                    if kind == "closed":
                        self.assertEqual(order, list(range(10)))
            self.assertEqual(len(tables["EF"]["open"]), 14 - int(cap))
            self.assertEqual(len(tables["EF"]["closed"]), 14)

    def test_pair_costs(self):
        tables = self.data["routes"]["4"]

        def cost(name):
            return tuple(len(tables[name][kind]) for kind in ("open", "closed"))

        self.assertEqual(
            [cost(x) for x in ("AB", "CD", "EF")], [(2, 4), (6, 10), (10, 14)]
        )
        fast = [cost(x) for x in tables if self.data["pairs"][x][-1] == 6]
        self.assertEqual(tuple(map(min, zip(*fast))), (3, 6))
        self.assertEqual(cost("AC"), (3, 6))

    def test_shear(self):
        # One order-four block on each side, point quotient and killed elements.
        def level(j):
            return list(product(range(min(4, 2**j)), range(0, 4, max(1, 4 // 2**j))))

        def up(x, j):
            return (2 * x[0] % min(4, 2 ** (j + 1)), x[1])

        def down(x, j):
            return (x[0] % min(4, 2 ** (j - 1)), 2 * x[1] % 4)

        def shear(x, j):
            return (x[0], (x[1] + 2 ** (3 - j) * x[0]) % 4)

        for j in (1, 2, 3):
            self.assertEqual(set(level(j)), {shear(x, j) for x in level(j)})
            for x in level(j):
                if j < 3:
                    self.assertEqual(up(shear(x, j), j), shear(up(x, j), j + 1))
                if j > 1:
                    self.assertEqual(down(shear(x, j), j), shear(down(x, j), j - 1))
        self.assertEqual(shear((1, 0), 2), (1, 2))
        self.assertEqual(
            {down(down(x, 4), 3) for x in level(4)}, {(x, 0) for x in range(4)}
        )
