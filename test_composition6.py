"""Independent witness replay and finite checks for all eleven Campaign VI lines."""

import json
import os
from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from unittest import TestCase

from composition.campaign6 import ARCHIVE
from composition.cancellation import execute, orient
from composition.geometry import atom_mask, basis, indices, outer, span
from composition.lift import coefficients, support
from composition.ownership import measures, schedule
from composition.recovery import SHAPE, TARGET
from composition.residuals import graph
from composition.six import (
    boxes,
    contact,
    geometry,
    matrix,
    overlap,
    steiner,
    transfer,
    walsh,
    yields,
)


def saved(panel):
    return json.loads((ARCHIVE / (panel + ".json")).read_text())


def recover(stages):
    def vectors(stage):
        for ref in stage["outputs"]:
            yield tuple(x if ref > 0 else -x for x in stage["wires"][abs(ref) - 1])

    return tuple(zip(*map(vectors, stages)))


class MatrixTests(TestCase):
    def test_all_stored_circuits(self):
        units = [tuple(int(i == j) for j in range(9)) for i in range(9)]
        hosts = saved("compiler")
        self.assertEqual([x["best"] for x in hosts.values()], [71, 62, 70, 66])
        self.assertEqual(sum(sum(r["second"].values()) for r in hosts.values()), 177)
        for row in hosts.values():
            base = recover(row["original"])
            for edit in row["winners"]:
                terms = list(base)
                for j, t in zip(edit["slots"], edit["replacement"]):
                    terms[j] = tuple(map(tuple, t))
                self.assertEqual(recover(edit["stages"]), tuple(terms))
                self.assertEqual(overlap.cost(edit["stages"]), row["best"])
            for stages in [row["original"]] + [r["stages"] for r in row["winners"]]:
                self.assertEqual(coefficients(SHAPE, recover(stages)), TARGET)
                observed = tuple(
                    x for a, b in product(units, repeat=2) for x in execute(stages, a, b)
                )
                self.assertEqual(observed, TARGET)

    def test_matrix_catalogues(self):
        ledger = saved("matrix")
        count = 0
        for name, host in saved("compiler").items():
            terms = recover(host["original"])
            axes = tuple(zip(*map(support, terms)))
            for m, points in enumerate(ledger[name]["companions"]):
                rows = matrix.companions(axes, m)
                self.assertEqual(len(basis(rows)), 23)
                for word in points:
                    value = 0
                    for j in indices(word):
                        value ^= rows[j]
                    self.assertEqual(matrix.matrix_rank(value, 9), 1)
            for k, row in ledger[name]["windows"].items():
                self.assertEqual(sum(row["counts"].values()), comb(23, int(k)))
                count += sum(row["counts"].values())
                for case in row["examples"]:
                    slots = case["slots"]
                    trial = [len(basis(axis[i] for i in slots)) for axis in axes]
                    self.assertEqual(trial, case["ranks"])
                    self.assertLess(max(trial), int(k))
        self.assertEqual(count, 3523784)

    def test_cancellation(self):
        # Exhaustively close the 40-letter signed ternary model on four inputs.
        allowed = {orient(x) for x in product((-1, 0, 1), repeat=4) if any(x)}
        rows = tuple(tuple((-1) ** ((i & j).bit_count()) for i in range(4)) for j in range(4))
        exact = overlap.solve(rows, extra=allowed)
        self.assertEqual(len(exact["gates"]), 8)
        self.assertEqual(exact["alphabet"], 40)
        # Reprice the Smirnov example with two successive cancellations.
        rows = tuple(zip(*recover(saved("compiler")["smirnov"]["original"])))[1]
        stage = overlap.solve(rows)
        self.assertEqual((stage["core"], len(stage["gates"]), stage["successive"]), (17, 16, 2))

    def test_binary_tower_certificate(self):
        # Exhaust the small companion spaces without using the minimum solver.
        data = saved("contact")["tower"]
        tensor = sum((v % 2) << i for i, v in enumerate(data["base"]))
        self.assertEqual(tensor, data["tensor"])
        rows = [(tensor >> (16 * i)) & 65535 for i in range(4)]
        self.assertEqual(len(basis(rows)), 4)
        cut = set(span(rows))
        points = {outer(a, b, 4) for a, b in product(range(1, 16), repeat=2)}
        self.assertLess(len(basis(points & cut)), 4)
        possible = set()
        for v in points - cut:
            extended = cut | {v ^ w for w in cut}
            for cols in combinations(sorted(points & extended), 5):
                if len(basis(cols)) == 5:
                    possible.add(cols)
        witnesses = set()
        for recipe in data["minima"]:
            witness = 0
            derivative = []
            for g in recipe:
                witness ^= atom_mask((4, 4, 4), tuple(g))
                for axis, j in product(range(3), range(4)):
                    f = g.copy()
                    f[axis] = 1 << j
                    derivative.append(atom_mask((4, 4, 4), tuple(f)))
            self.assertEqual(witness, tensor)
            self.assertEqual(len(basis(derivative)), 48)
            witnesses.add(tuple(sorted(outer(b, c, 4) for a, b, c in recipe)))
        self.assertEqual(len(possible), 3)
        self.assertEqual(witnesses, possible)

    def test_lift(self):
        data = contact.tower()
        self.assertEqual(data["checked"], 768)
        self.assertEqual(data["sizes"], [[4**j] * 3 for j in range(5)])
        for m in range(1, 9):
            goal = tuple(t + ((1 << m) if i == 6 else 0) for i, t in enumerate(data["base"]))
            self.assertEqual(contact.contraction(goal, data["probe"]), -(1 << m))
        natural = saved("contact")["natural"]
        self.assertEqual(len(natural["failures"]), 17)
        self.assertEqual(sum(bool(x["probe"]) for x in natural["failures"]), 13)


class WalshTests(TestCase):
    def test_trees(self):
        self.assertEqual(steiner.search(8)["prices"][19], 4)
        self.assertEqual(steiner.search(8)["orbits"], 20)
        # Brute force connected vertex sets as an independent four-leaf oracle.
        graph = steiner.graph(4)
        for targets, p, z, size in steiner.classes(4)[2]:

            def connected(v):
                reached = {0}
                for _ in v:
                    reached |= {j for i in reached for j in graph[i] if j in v}
                return set(targets) <= reached

            count = next(
                k for k in range(8) if any(connected(v) for v in combinations(range(1, 8), k))
            )
            self.assertEqual(count, len(steiner.tree(graph, targets)))

    def test_full_matrices(self):
        for blocks in walsh.tilings(4):
            walsh.build(blocks, (1, 3, 2, 0)).check()
        for name, charged in (("half", 384), ("integer", 496), ("sussman", 384), ("ar", 431)):
            p = walsh.build(((name, 3),) * 2)
            p.check()
            self.assertEqual(p.ledger()["charged"], charged)
        p = walsh.build((("half", 3),) * 3)
        p.check()
        self.assertEqual(p.ledger()["charged"], 4352)
        with self.assertRaises(ArithmeticError):
            walsh.build((("half", 3),)).execute([1] + [0] * 7)

    def test_half_band_recursion(self):
        for d in range(2, 7):
            n = 1 << d
            for scale in (False, True):
                p = walsh.family(d, scale)
                p.check()
                self.assertEqual(p.ledger()["adds"], (3 * d + 1) * n // 4)
                if not scale:
                    self.assertEqual(p.ledger()["with_fma"], p.ledger()["adds"])
                if scale and not d % 2:
                    self.assertEqual(p.ledger()["charged"], (7 * d + 2) * n // 8 + n)

    def test_subset_and_increment(self):
        row = saved("boxes")["trials"][0]
        host = recover(saved("compiler")[row["host"]]["original"])
        new = boxes.panel([host[i] for i in row["slots"]], Counter())
        for key in (
            "lower",
            "local",
            "best",
            "independent",
            "max_only",
            "changed",
            "score",
            "lower_after",
        ):
            self.assertEqual(row[key], new[key])
        self.assertLess(new["changed"], new["best"])
        self.assertLess(new["local"], new["best"])
        self.assertLessEqual(new["lower"], new["local"])
        self.assertEqual(new["best"], min(o["distinct"] for o in new["orders"]))

    def test_all_axis_orders(self):
        x = [i - 2 for i in range(729)]
        asks = list(product(((0,), (1,), (0, 1)), repeat=3))
        y = boxes.direct(x, asks)
        for order in permutations(range(3)):
            plan = boxes.Plan(asks, order)
            self.assertEqual(plan.execute(x), y)
            self.assertEqual(len(plan.ops), 56)
            c = boxes.Joint(x, order)
            self.assertEqual(list(map(c.get, asks)), y)
            self.assertEqual(c.adds, 4**3 - 2**3)
            c.change([0] * 729)
            self.assertFalse(any(any(r) for r in map(c.get, asks)))


class GeometryTests(TestCase):
    def test_pascal(self):
        data = saved("geometry")["pascal"]
        self.assertEqual(data["summary"]["faces"]["classes"], 3876)
        a, b = data["controls"]
        self.assertEqual(a["pairs"], b["pairs"])
        self.assertFalse(set(map(tuple, a["orders"])) & set(map(tuple, b["orders"])))
        for row in (a, b):
            masks = geometry.masks(row["rows"])
            report = measures(6, masks)
            restored = geometry.invert(report["intersections"])
            self.assertEqual(restored, [row["rows"].count(i) for i in range(16)])
            self.assertEqual(row["best"], schedule(6, masks)["cost"])

    def test_relations(self):
        result = geometry.exchange(os.getenv("COMPOSITION_WORK2"))
        self.assertEqual([row["free_rank"] for row in result["tile"].values()], [7, 5, 0])
        self.assertTrue(result["tile"][8]["nonzero_degree_two"])
        self.assertFalse(any(result["tile"][16]["images"]))

    def test_angles(self):
        for w in geometry.walsh_angles():
            for a in w["squared"].values():
                self.assertTrue(all(x * 9 == 1 for x in a.values()))
        row = saved("geometry")["matrix"][0]

        def cycle(key):
            return {tuple(e): v for e, v in row[key]}

        sample = geometry.observe(row["alpha"], row["beta"], row["common"], cycle("z"), cycle("w"))
        self.assertEqual(str(sample["squared"][9][8]), row["squared"]["9"]["8"])
        self.assertNotEqual(sample["squared"][9][8], sample["squared"][18][8])


class ArithmeticTests(TestCase):
    def test_masks_and_graphs(self):
        row, cs = yields.panel(5, 16, None, Counter())
        self.assertEqual(row["fixed"], {1: 137, 3: 68, 5: 34, 15: 17})
        self.assertEqual(row["selected"]["union"]["hits"], 166)
        data = yields.arithmetic(5, 16, cs)
        self.assertEqual(data["totals"]["eml"], dict(repeated=9376, state=5368))
        self.assertEqual(yields.transform((("half", 3),))["scales"], {-1: 1, 1: 8})

    def test_weighted_subsets(self):
        g, roots, _ = graph()
        rows = transfer.population(51, n=10)
        masks, work, prices = transfer.compile_batch(g, roots, rows)
        roots = roots[:5]
        batch = masks[:5], work[:5], prices
        exact = transfer.optimize(batch, "width")
        best = min(
            sum(transfer.lazy(g, roots, row, p)[3] for row in rows) for p in permutations(range(5))
        )
        self.assertEqual(exact["cost"], best)
        self.assertEqual(exact["transitions"], 80)

    def test_fresh_batches(self):
        seen = set()
        for report in saved("transfer"):
            rows = transfer.population(report["seed"], report["width"], exclude=seen)
            self.assertFalse(seen.intersection(rows))
            seen.update(rows)
            costs = report["costs"]
            if "trained_width" in costs:
                self.assertLess(costs["trained_width"]["width"], costs["trained_unit"]["width"])
                self.assertLessEqual(costs["width"]["width"], costs["trained_width"]["width"])
        self.assertEqual(len(seen), 640)
