"""Campaign V regression checks, including independent integer and set oracles."""

import json
import os
from itertools import permutations, product
from math import prod
from pathlib import Path
from unittest import TestCase, skipUnless

from composition import (
    cancellation,
    eml,
    exchanges,
    execution,
    marked_frames,
    noncut,
    ownership,
    prime_search as ps,
    residuals,
)
from composition.geometry import evaluate, multiply, operation
from composition.lift import coefficients
from composition.obstruction import replay
from composition.panels import bits
from composition.shared import Circuit
from composition.route_words import inverse, magnus

ART = Path(__file__).parent / "artifacts" / "campaign5"


def saved(panel):
    return json.loads((ART / (panel + ".json")).read_text())


class MatrixTests(TestCase):
    def test_two_legs(self):
        self.assertEqual(marked_frames.compare_pairs(), {0: 405, 1: 108, 4: 162})
        for i in range(3):
            result = marked_frames.binary_pair(i, 9, 9)
            self.assertEqual(len(result), 1)
            self.assertEqual(evaluate((4,) * 3, next(iter(result))), multiply(2))

    def test_invalid_frame(self):
        shape = (3,) * 3
        t = operation(shape, max)
        for marks in ((1, 1), (1, 2, 3)):
            self.assertEqual(marked_frames.forced(shape, t, 3, 0, marks)[0], "invalid")
        with self.assertRaises(ValueError):
            marked_frames.forced(shape, t, 3, 0, (17,))

    def test_noncut(self):
        data = noncut.exclusion()
        self.assertEqual(data["cuts"], [4, 4, 4])
        self.assertEqual(len(data["minima"]), 8)
        self.assertEqual(sum(r["first"] for r in data["minima"]), 96)
        self.assertEqual(data["probe"]["target"], 12)
        self.assertTrue(all(prod(v) % 8 == 0 for _, v in data["probe"]["divisors"]))
        target = bits(noncut.SHAPE, data["tensor"])
        self.assertEqual(replay(noncut.SHAPE, data["signed"]), target)
        for row in data["minima"]:
            _, at = noncut.second_error(noncut.SHAPE, row["recipe"], target)
            for x in range(row["first"]):
                for atom in at(x):
                    self.assertEqual(
                        prod(
                            sum(a * b for a, b in zip(u, v))
                            for u, v in zip(atom, data["probe"]["forms"])
                        )
                        % 8,
                        0,
                    )

    def test_signing(self):
        case = noncut.sign_triangle()
        self.assertFalse(case["certificate"]["proved"])
        errors = case["errors"]
        self.assertEqual(sum(x * x for x in errors.values()), 24)
        for i in range(3):
            self.assertEqual(sum(errors.get(i * 81 + j * 9, 0) for j in range(3)), 0)
            for j in range(3):
                self.assertEqual(errors.get(i * 81 + j * 9, 0), -errors.get(j * 81 + i * 9, 0))

    def test_graph(self):
        vertices, edges, polygons, words = exchanges.boundaries()
        self.assertEqual((len(vertices), len(edges)), (24, 36))
        self.assertEqual(sorted(len(w) - 1 for w in polygons), [4] * 6 + [6] * 8)
        self.assertEqual(len(vertices) - len(edges) + len(words), 2)
        for w in words:
            self.assertEqual(magnus(w + inverse(w), 3), {(): 1})
        self.assertEqual(exchanges.independent()[1], 16)

    def test_all_saved_products(self):
        for name, base in saved("compiler").items():
            for record in [base, *base["winners"]]:
                stages = record["stages"]
                self.assertEqual(sum(row["after"] for row in stages), record["costs"][1])
                self.assertEqual(len(stages[0]["outputs"]), 26 if name == "block26" else 23)
                for x, y in product(range(9), repeat=2):
                    a, b = (tuple(int(i == j) for i in range(9)) for j in (x, y))
                    out = cancellation.execute(stages, a, b)
                    self.assertEqual(
                        out,
                        tuple(int(x % 3 == y // 3 and k == 3 * (x // 3) + y % 3) for k in range(9)),
                    )

    def test_live_circuits(self):
        row = saved("compiler")["oh-kim-moon"]
        for rec in (row, row["winners"][0]):
            self.assertEqual(rec["stages"][2]["after"], 31)
            for axis, stage in enumerate(rec["stages"]):
                gates = tuple(map(tuple, stage["gates"]))
                c = Circuit(len(gates), gates, tuple(stage["outputs"]))
                wires = tuple(map(tuple, stage["wires"]))
                rows = tuple(
                    tuple(a * (1 if i > 0 else -1) for a in wires[abs(i) - 1]) for i in c.outputs
                )
                self.assertEqual(tuple(cancellation.trace(c, rows)), wires)
                values = tuple(range(1, 24))
                if axis == 2:
                    with self.assertRaises(ValueError):
                        c.verify(rows)
                    adj = c.transpose(9)
                    cancellation.trace(adj, tuple(zip(*rows)))
                    self.assertEqual(len(adj.gates), 31)
                    # A second, scalar output replay.
                    read = [0, *values]
                    for i, j in adj.gates:
                        read.append(sum((1 if x > 0 else -1) * read[abs(x)] for x in (i, j)))
                    self.assertEqual(
                        [(1 if i > 0 else -1) * read[abs(i)] for i in adj.outputs],
                        [sum(x * y for x, y in zip(col, values)) for col in zip(*rows)],
                    )

    @skipUnless(os.getenv("COMPOSITION_CACHE"), "needs pinned corpus")
    def test_pairs_on_hosts(self):
        from composition.recovery import sources, SHAPE, TARGET

        for name, scheme in sources(os.environ["COMPOSITION_CACHE"]):
            host = tuple(g.factors for g in scheme.terms)
            for win in saved("compiler")[name]["winners"]:
                new = list(host)
                for i, term in zip(win["slots"], win["replacement"]):
                    new[i] = tuple(map(tuple, term))
                self.assertEqual(coefficients(SHAPE, new), TARGET)
                for rows, stage in zip(zip(*new), win["stages"]):
                    self.assertEqual(cancellation.compile_rows(rows)[0].lower, len(stage["gates"]))


class PrimeTests(TestCase):
    def test_masks(self):
        for rows, expected in (((7, 1, 2, 4), 4), ((3, 5, 6, 0), 3)):
            masks = [sum((r >> i & 1) << j for j, r in enumerate(rows)) for i in range(3)]
            result = ownership.measures(4, masks)
            self.assertEqual(result["layers"][:3], [4, 6, 3])
            self.assertEqual(4 - result["h"][0], expected)
            for order in permutations(range(3)):
                assigned = ownership.owners(masks, order)
                self.assertEqual(sum(a.bit_count() for a in assigned), expected)
                for j, r in enumerate(rows):
                    self.assertEqual(
                        next((i for i in order if r >> i & 1), None),
                        next((i for i, a in enumerate(assigned) if a >> j & 1), None),
                    )

    def test_inventory(self):
        # Two labelled occurrences of the same colour remain distinguishable.
        counts = ownership.inventory([(2, 1), (1, 2), (0, 0)])
        self.assertEqual(counts[1, 1], 4)
        self.assertEqual(counts[2, 0], 1)
        self.assertEqual(counts[0, 0], 3)
        for example in ownership.pilot()["examples"].values():
            self.assertEqual(
                [sum(n for v, n in example["inventory"] if sum(v) == j) for j in range(5)],
                example["layers"],
            )

    def test_shared_schedule(self):
        masks = (6, 3, 5, 7, 8)
        work = (3, 9, 33, 23, 9)

        def brute(order):
            cost = 0
            for j in range(6):
                paid = 0
                for i in order:
                    paid |= work[i]
                    if masks[i] >> j & 1:
                        break
                cost += paid.bit_count()
            return cost, order

        actual = ownership.schedule(6, masks, work)
        self.assertEqual((actual["cost"], actual["order"]), min(map(brute, permutations(range(5)))))
        with self.assertRaises(ValueError):
            ownership.schedule(3, masks)
        self.assertEqual(ownership.schedule(2, ())["remaining"], 2)

    def test_complete_period(self):
        d = ownership.pilot()
        self.assertEqual(
            (d["active"], d["classes"], d["oracle"], d["gram_only"]), (144, 126, 18899, 18901)
        )
        self.assertEqual(d["examples"][603]["gram"], d["examples"][813]["gram"])
        for c in (603, 813):
            row = d["examples"][c]
            order = [(3, 5, 7, 11)[j] for j in row["optimal"]["order"]]
            self.assertEqual(order, [3, 5, 11, 7] if c == 603 else [3, 5, 7, 11])
            self.assertEqual(row["ties"], 1)

    def test_orbits(self):
        for coeff in (ps.DRESS, ps.EULER, (1, -2, 4, 3)):
            for sign, step, t in product((1, -1), (1, -1), (-42, 7, 9)):
                moved = ps.differences(
                    [sign * ps.newton(coeff, t + step * i) for i in range(len(coeff))]
                )
                self.assertEqual(ps.canonical(coeff), ps.canonical(moved))
        self.assertEqual(
            list(ps.walk(ps.DRESS, -42, 186)), [ps.direct(ps.DRESS, i) for i in range(-42, 144)]
        )

    def test_equality_guard(self):
        vals = [0, 1, -1, 2, -3, 4, 41, 82]
        self.assertEqual(ps.eligible_masks(vals, [2, 3, 41]), (160, 0, 128))
        self.assertEqual(ps.verify(vals, ps.sieve(10))[0], [3, 4, 6])
        with self.assertRaises(ValueError):
            ps.screens("quadratic", 1, [41])
        for start in range(40, 44):
            masks = ps.screens("quadratic", start, [3, 5, 7, 11])
            for c in (1, 41, 83):
                self.assertEqual(
                    ps.eligible_masks(
                        [x * x + x + c for x in range(start, start + 64)], [3, 5, 7, 11]
                    ),
                    tuple(m[c % p] for p, _, m in masks),
                )

    def test_frozen_labels(self):
        p = saved("primes")["polynomials"]["contests"]
        for contest in p:
            name, start = contest["name"], contest["start"]
            for method, row in contest["methods"].items():
                self.assertEqual(ps.plan(name, start, method)[:8], row["chosen"])
                hits = ps.execute(name, start, row["chosen"])
                self.assertEqual(sum(len(x) for x, _ in hits), row["hits"])
        self.assertEqual(sum(c["methods"]["union"]["distinct"] for c in p if c["held_out"]), 656)

    def test_eml(self):
        g = eml.Graph()
        x, y = g.load("x"), g.load("y")
        expr = (x + y, x - y, x * y)
        target, ids = g.lower()
        info = g.compare([expr[-1].index])["eml"]
        self.assertEqual((info["expanded"], info["shared"]), (361, 79))
        for a, b in product((-0.5, 0, 0.2), repeat=2):
            values = target.run(dict(x=a, y=b))
            for z, expected in zip(expr, (a + b, a - b, a * b)):
                self.assertAlmostEqual(values[ids[z.index]], expected)

    def test_prefix(self):
        runs = execution.counting()["runs"]
        self.assertEqual(runs[10]["incremental_early"]["products"], 56)
        self.assertEqual(runs[10]["willans"]["value"], 29)
        self.assertEqual(runs[10]["modular_early"]["peak_bits"], 10)
        self.assertEqual(execution.arithmetic(ps.DRESS, 16)["verification"]["hits"], 52)

    def test_jsww(self):
        for small in (True, False):
            row = residuals.almost(small)
            self.assertTrue(all(x >= 0 for x in row))
            self.assertEqual(
                [i + 1 for i, q in enumerate(residuals.constraints(row)) if q], [5 if small else 11]
            )
        p = residuals.panel()
        self.assertEqual(p["minimum_f"], 17)
        self.assertEqual(p["populations"]["mixture"]["costs"]["optimal"], 262)
        for entry in p["populations"].values():
            self.assertEqual(entry["accepted"], 0)
            self.assertEqual(entry["costs"]["optimal"], min(entry["costs"].values()))
