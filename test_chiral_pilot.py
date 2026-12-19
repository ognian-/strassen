"""Independent controls for the Campaign XIX assessment."""

import json
from itertools import combinations, permutations, product
from math import comb
from unittest import TestCase

from composition import chiral_pilot as p
from composition.parsimony import clades


def execute(order, rows):
    """Stop on the first failure. Charge each record only on its first use."""
    cost = 0
    for f, u, c in rows:
        for i in order:
            if u >> i & 1:
                cost += c
                break
            if f >> i & 1:
                break
    return cost


def residues(labels, rows):
    total = 0
    for f, u, c in rows:
        r = p.matrix(f, u, labels[0])
        for i in labels[1:]:
            r = p.bracket(r, p.matrix(f, u, i))
        total += c * r[1]
    return total


class ChiralTests(TestCase):
    def test_archive(self):
        saved = json.loads((p.ARCHIVE / "campaign19/chiral_pilot.json").read_text())
        self.assertEqual(p.run(), saved)
        self.assertEqual(
            [saved["trade"][k]["difference_5_11"] for k in ("unit", "nodes")], [-2, -31]
        )
        self.assertEqual(len(saved["batches"]), 18)

    def test_products_swaps_and_poles(self):
        # Include passes, a failed owner, shared nodes, and zeros.
        rows = [(f, u, (f * 19 + u * 5) % 13) for f in range(16) for u in range(1, 16)]
        a = p.coefficients(4, rows)
        z = p.upper(a)
        prices = {}
        for order in permutations(range(4)):
            total = 0
            for f, u, c in rows:
                value = (1, 0, 1)
                for i in order:
                    value = p.multiply(value, p.matrix(f, u, i))
                total += c * value[1]
            prices[order] = total
            self.assertEqual(total, execute(order, rows))
            for k in range(3):
                i, j = order[k : k + 2]
                flipped = order[:k] + (j, i) + order[k + 2 :]
                change = 0
                for n in range(k + 1):
                    for extra in combinations(order[:k], n):
                        labels = (i, j) + extra
                        d = sum(1 << label for label in labels)
                        value = residues(labels, rows)
                        self.assertEqual(value, z[i][d] - z[j][d])
                        change += (-1) ** n * value
                self.assertEqual(total - execute(flipped, rows), change)
                prefix = sum(1 << label for label in order[:k])
                self.assertEqual(p.projected_residue(rows, i, j, absent=prefix), change)
        base, packet = p.pack_local(4, rows)
        self.assertEqual(list(p.unpack(packet)), list(p.differences(a)))
        result = p.solve(p.reconstruct(4, p.unpack(packet), False), base)
        best = min(prices.values())
        winners = [q for q, v in prices.items() if v == best]
        self.assertEqual(result, dict(cost=best, order=list(min(winners)), ties=len(winners)))

    def test_jacobi_and_factorization_over_slots(self):
        for f, u in product(range(8), range(1, 8)):
            a, b, c = [p.matrix(f, u, i) for i in range(3)]
            jacobi = [
                p.bracket(p.bracket(x, y), z) for x, y, z in [(a, b, c), (b, c, a), (c, a, b)]
            ]
            self.assertEqual(list(map(sum, zip(*jacobi, strict=True))), [0, 0, 0])
            self.assertEqual(p.bracket(p.bracket(a, b), p.bracket(b, c)), (0, 0, 0))
            self.assertEqual(p.multiply(a, a), a)
            # Four insertion slots can carry only three different tests.
            self.assertEqual(p.bracket(jacobi[0], a), jacobi[0])

    def test_complementary_currents(self):
        rows = [(f, u, f + 2 * u) for f in range(16) for u in range(1, 16)]
        for i, j in permutations(range(4), 2):
            for mask in range(16):
                want = sum(
                    c * (((u >> i) & 1) - ((u >> j) & 1))
                    for f, u, c in rows
                    if (f | u) == mask and mask >> i & 1 and mask >> j & 1
                )
                self.assertEqual(p.projected_residue(rows, i, j, mask, 15 ^ mask), want)
            self.assertEqual(p.projected_residue(rows, i, j, 1, 1), 0)

    def test_unrestricted_inversion(self):
        # Every basis vector including ones outside the batch family.
        for m in range(1, 6):
            n = m * (1 << (m - 1)) - (1 << m) + 1
            for k in range(n):
                unit = [int(i == k) for i in range(n)]
                a = p.reconstruct(m, unit, True)
                self.assertEqual(list(p.differences(p.upper(a))), unit)
                self.assertEqual(p.reference_cost(a), 0)
            base, packet = p.pack_local(m, [(0, 1, 7)])
            plan = p.solve(p.reconstruct(m, p.unpack(packet), False), base)
            self.assertEqual((plan["cost"], plan["order"]), (7, list(range(m))))
        with self.assertRaises(ValueError):
            p.reconstruct(2, [1, 2], True)

    def test_moments_and_koszul_sign(self):
        failures = [0, 1, 1, 2, 4, 5, 7, 9, 13, 14]
        rows = [(f, 1 << i, 1) for f in failures for i in range(4)]
        for order in permutations(range(4)):
            for d in range(2, 5):
                s = order[:d]
                m = [
                    sum(all(f >> i & 1 for i in s if i != omit) for f in failures) for omit in s[:2]
                ]
                self.assertEqual(residues(s, rows), m[0] - m[1])
        for u, v in product(range(-2, 3), repeat=2):
            h = (u, v, 0)
            self.assertEqual([p.bracket(h, e)[1] for e in ((1, 0, 0), (0, 1, 0))], [-v, u])

    def test_rotations(self):
        for d in range(3, 9):
            r = p.geometry(d)
            self.assertEqual(r["trees"], comb(2 * d - 2, d - 1) // d)
            self.assertEqual(r["changed_edges"], (d - 2) * (1 << (d - 3)))
            self.assertEqual(r["comb_grafts"], (d - 2) * (1 << (d - 2)))
        self.assertEqual([p.geometry(5)[k] for k in ("squares", "pentagons")], [3, 6])

    def test_walsh_edges(self):
        # Reconstruct the changed clades from the raw trees, without matrix units.
        trees = p.planar(0, 8)
        where = {t: i for i, t in enumerate(trees)}

        def delta(i, k):
            x, y = set(clades(trees[i])) ^ set(clades(trees[k]))
            return x ^ y

        costs = json.loads((p.ARCHIVE / "campaign7/geometry.json").read_text())["rotations"]
        edges = [(i, where[u]) for i, t in enumerate(trees) for u in p.rotations(t) if i < where[u]]
        self.assertEqual(
            {delta(i, k) for i, k in edges},
            {
                ((1 << j) - (1 << i)) ^ ((1 << h) - (1 << k))
                for i, j, k, h in combinations(range(9), 4)
            },
        )
        result = p.walsh()
        self.assertEqual(result["unequal_cost_collisions"], 758)
        r = result["screens"]["either"]
        for i, k in edges:
            if costs["fixed"][i] != costs["fixed"][k] or costs["best"][i] != costs["best"][k]:
                self.assertTrue(any((q & delta(i, k)).bit_count() % 2 for q in r["probes"]))
