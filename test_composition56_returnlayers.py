"""Cross-check exact first-return supports, windings and integral obstructions."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest import TestCase

from sympy import Poly, cyclotomic_poly, symbols

from composition.fiftysix import returnlayers as rl

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/returnlayers.json").read_text()
)


class TestReturns(TestCase):
    def test_only_incidence(self):
        # Forget numerical time labels after making the table on R_60.
        full, layers = rl.polygons(60)
        names = [n for n in layers if full[n] <= full[60]][::-1]
        point_to_name = {x: j for j, n in enumerate(names) for x in layers[n]}
        relation = {}
        for i, j in product(range(len(names)), repeat=2):
            hits = rl.plus(layers[names[i]], layers[names[j]])
            outputs = {point_to_name[x] for x in hits}
            self.assertEqual(hits, set().union(*(layers[names[h]] for h in outputs)))
            relation[i, j] = outputs
        root = point_to_name[0]
        for i in range(len(names)):
            twice = relation[i, i]
            closure = twice.union(*(relation[i, j] for j in twice))
            self.assertEqual(
                closure,
                {j for j in range(len(names)) if full[names[j]] <= full[names[i]]},
            )
            if i != root:
                self.assertEqual(twice <= {root, i}, names[i] in {2, 3, 5})

    def test_graph(self):
        board = DATA["board"]
        self.assertEqual(board["levels"]["64"], [2016, 145, 102])
        # Reference only, independent of cyclotomic resultants.
        prime = [n for n in range(2, 65) if all(n % d for d in range(2, n))]
        full, layers = rl.polygons(64)
        expected = []
        for a in full:
            self.assertEqual(rl.additive(layers[a]), full[a])
            for b in range(a + 1, 65):
                for p in prime:
                    c = a * p
                    while c < b:
                        c *= p
                    if c == b:
                        expected.append([a, b, p ** len(layers[a]), int(b == a * p)])
        self.assertEqual(board["edges"], expected)
        self.assertEqual(
            rl.reduction({(1, 2), (2, 3), (3, 4), (1, 4)})[0], {(1, 2), (2, 3), (3, 4)}
        )
        self.assertEqual(board["without_two_through_four"], [[1, 3], [1, 4]])

    def test_triangle(self):
        _, e = rl.polygons(15)
        outputs = Counter((x + y) % 1 for x, y in product(e[6], e[10]))
        self.assertEqual(outputs, Counter(e[15]))
        self.assertEqual(DATA["circuits"]["triangle"], [[4, 4], [3, 1], [1, 3]])

    def test_marked_pentagon(self):
        # Build the closed walks from independent vertex phases.
        labels = (2, 3, 5, 7, 11)
        phases = [[Fraction(j, p) for j in range(1, p)] for p in labels]
        rows = [Counter() for _ in range(3)]
        cuts = {str(n): [0, 0] for n in [15, 35, 77, 22]}
        for v in product(*phases):
            x = [(a - b) % 1 for a, b in zip(v, v[1:] + v[:1])]
            w = sum(x)
            self.assertEqual(w.denominator, 1)
            rows[0][w] += 1
            rows[1 if x[0] < Fraction(1, 2) else 2][w] += 1
            if x[0] < Fraction(1, 2):
                for k, step in zip(cuts, x[1:]):
                    cuts[k][int(x[0] + step >= 1)] += 1
        self.assertEqual(
            [[r[j] for j in range(1, 5)] for r in rows], DATA["circuits"]["pentagon"]
        )
        self.assertEqual(cuts, DATA["circuits"]["marked_prefix"])

    def test_incidence(self):
        t = symbols("t")
        for p in [2, 3, 5, 7]:
            for d in range(5):
                self.assertEqual(
                    rl.local_count(p, d),
                    sum(sum(xs) % p == 0 for xs in product(range(1, p), repeat=d)),
                )
            for k in range(3, 5):
                layers = [Poly(cyclotomic_poly(p**i, t), t) for i in range(1, k)]
                total = Poly(1, t)
                for f in layers:
                    total *= f
                self.assertEqual(total.eval(1), p ** (k - 1))
                for f in layers:
                    self.assertEqual(total.exquo(f).eval(1), p ** (k - 2))
        self.assertEqual(rl.gluing()["joint_smith"], [1, 1, 2, 4])
