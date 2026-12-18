"""Cross-check the Campaign VII parsimony pilot independently of the score formulas."""

import json
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition import parsimony as p
from composition.six.steiner import normalize

REPORT = Path(__file__).parent / "artifacts" / "campaign7" / "parsimony_pilot.json"


class ParsimonyTests(TestCase):
    def test_change_polynomials(self):
        for t in (((0, 1), (2, 3)), (((0, 1), 2), 3)):
            splits = p.clades(t)[:-1]
            direct = [[0] * (len(splits) + 1) for _ in range(8)]
            for subset in range(1 << len(splits)):
                mask = 0
                for j, s in enumerate(splits):
                    if subset >> j & 1:
                        mask ^= s
                direct[normalize(4, mask)][subset.bit_count()] += 1
            self.assertEqual(p.change_polynomials(4, splits), list(map(tuple, direct)))
            for x, row in enumerate(direct):
                cost = next(j for j, c in enumerate(row) if c)
                self.assertEqual(p.fitch(t, x)[1], cost)
                self.assertEqual(p.path_cost(t, 0, x), cost)

    def test_between_patterns(self):
        self.assertEqual(p.path_cost(p.BALANCED, 0, 3), 1)
        self.assertEqual(p.path_cost(p.BALANCED, 1, 2), 2)
        for t in (((0, 1), (2, 3)), (((0, 1), 2), 3)):
            edges = p.graph(4, p.clades(t)[:-1])
            for i in range(8):
                self.assertEqual([p.path_cost(t, i, j) for j in range(8)], p.distances(edges, i))

    def test_walsh_ranking(self):
        values = list(range(16))
        space = (0, 5, 8, 13)
        self.assertEqual(
            p.correlate(space, values), [sum(values[x ^ r] for r in space) for x in values]
        )
        report = json.loads(REPORT.read_text())["dense"]
        a = p.pilot(p.BALANCED, p.automorphisms(8))
        self.assertEqual(json.loads(json.dumps(a)), report["balanced"])
        self.assertEqual(a["near"]["prices"], {12: 4})
        self.assertEqual(a["best"]["profile"], a["peer"]["profile"])
        self.assertEqual((a["best"]["moves"], a["peer"]["moves"]), (12, 14))
        self.assertEqual(report["comb"]["near"]["prices"], {"15": 30, "16": 70})

    def test_patch_costs(self):
        # Directly choose the internal state and count all one-unit corrections.
        for k in range(2, 6):
            for row in product((-1, 0, 1), repeat=k):
                costs = p.patch_scores([row], tuple(range(k)))
                for z, gain in enumerate(costs):
                    signs = [(-1) ** ((2 * z >> j) & 1) for j in range(k)]
                    best = min(
                        abs(a) + sum(abs(x - a * y) for x, y in zip(row, signs)) for a in (-1, 0, 1)
                    )
                    self.assertEqual(gain, 1 - k + sum(map(abs, row)) - best)

    def test_matrix_programs(self):
        actual = p.matrix()
        self.assertEqual(json.loads(json.dumps(actual)), json.loads(REPORT.read_text())["matrix"])
        host = actual["oh-kim-moon"]
        self.assertEqual(
            (host["base"], host["positive"], host["pairs"], host["after"]), (130, 100, 89, 88)
        )
        self.assertGreater(host["after"], host["vi"])
