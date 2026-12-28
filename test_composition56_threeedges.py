"""Independent complementary-minor checks and literal graph response tests."""

import unittest
from fractions import Fraction
from itertools import combinations

from sympy import Matrix, eye

from composition.fiftyfour.common import past
from composition.fiftysix.threeedges import cliques


class Measures(unittest.TestCase):
    def test_graph(self):
        for n in range(1, 6):
            edges = list(combinations(range(n), 2))
            for mask in range(1 << len(edges)):
                pairs = {
                    i: {
                        j
                        for j in range(n)
                        if j != i and mask >> edges.index(tuple(sorted((i, j)))) & 1
                    }
                    for i in range(n)
                }
                G = {i: dict.fromkeys(v, 1) for i, v in pairs.items()}
                want = []
                for b in range(1, 1 << n):
                    S = {i for i in range(n) if b >> i & 1}
                    if all((i in S) == (S - {i} <= pairs[i]) for i in range(n)):
                        want.append(tuple(sorted(S)))
                self.assertEqual(sorted(want), sorted(cliques(G, range(n), 1)))

    def test_raw(self):
        data = past(56, "threeedges")["switch"]
        fees = []
        for path, J, readings in data["models"]:
            P = Matrix(6, 6, list(map(Fraction, J))).inv() - eye(6)
            D = eye(6) + P.inv()
            row = list(map(Fraction, readings))
            for t in range(1, 64):
                bits = [i for i in range(6) if t >> i & 1]
                rest = [i for i in range(6) if not t >> i & 1]
                self.assertEqual(row[t - 1], D.extract(bits, bits).det())
                self.assertEqual(
                    row[t - 1], D.det() * D.inv().extract(rest, rest).det()
                )
            fees.append(row)
        f, g = fees
        for n, L in data["differences"].items():
            self.assertEqual(
                [
                    i
                    for i in range(1, 64)
                    if i.bit_count() == int(n) and f[i - 1] != g[i - 1]
                ],
                L,
            )

    def test_all_panels(self):
        x = past(56, "threeedges")
        self.assertEqual(x["fixed"], [0] * 5 + [72])
        self.assertEqual(len(x["LP"]), 6)
        self.assertEqual(
            sum(r for n, r in x["cliques"]), sum(r for n, r in x["query_types"])
        )
