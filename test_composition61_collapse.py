"""Independent finite checks for the degeneration and membrane comparisons."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, prod
from pathlib import Path

from composition.sixtyone import collapse_kummer
from composition.sixtyone import collapse_overlap as over
from composition.sixtyone import collapse_ranks as rank


def artifact():
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign61/collapse.json").read_text()
    )


def multiply(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)


class Moving(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = artifact()
        cls.rows = {x["m"]: x for x in cls.data["rank_and_braid"]["branches"]}

    def test_strata(self):
        for j in range(7):
            c = [100 + j, -106] + [1] * 6
            omitted = Counter(
                8 - len(I)
                for n in range(1, 9)
                for I in combinations(range(8), n)
                if sum(c[i] for i in I) == 0
            )
            self.assertEqual(omitted, {j: comb(6, j)})
            for m, row in self.rows.items():
                self.assertEqual(
                    row["masses"][j], comb(6, j) * m ** (7 - j) * (m - 1) ** j
                )
                self.assertEqual(
                    row["betti5"][j],
                    6 - row["smooth"] - row["masses"][j] + row["primitive"][j],
                )
        a = self.rows[2]
        self.assertEqual(
            [a[x] for x in ("Y", "Z", "smooth", "clusters", "central_primitive")],
            [188, -176, -1632, 1458, 366],
        )
        self.assertEqual(a["vanishing"], [127, 369, 450, 315, 120, 24, 2])
        for m, row in self.rows.items():
            # Direct coefficient formula for the smooth Fermat hypersurface
            self.assertEqual(row["Y"], 6 + ((1 - 2 * m) ** 6 - 1) // (2 * m))
            self.assertEqual(
                row["jump"], m * (2 * m - 1) ** 6 + (m - 1) ** 2 * (row["Y"] - row["Z"])
            )

    def test_color_sectors(self):
        # Independent labeled counts on one fixed set. No sorting into representatives.
        for m in (2, 3, 4, 5):
            for j in range(4):
                total = 0
                for word in product(range(1, m), repeat=2 * j):
                    if (sum(word) - j * m) % (2 * m):
                        continue
                    counts = Counter(word)
                    if any(x % 2 for x in counts.values()):
                        continue
                    total += prod(
                        comb(x, x // 2) - comb(x, x // 2 - 1) for x in counts.values()
                    )
                self.assertEqual(total * comb(6, 2 * j), self.rows[m]["primitive"][j])
            self.assertEqual(
                self.rows[m]["interpolation"]["residual"], self.rows[m]["primitive"]
            )
        self.assertEqual(
            [self.rows[8][s][3] for s in ("primitive", "hodge_33", "rational_hodge")],
            [575, 515, 455],
        )

    def test_integral_slots(self):
        from sympy import ZZ, Matrix
        from sympy.matrices.normalforms import smith_normal_form

        for row in self.data["rank_and_braid"]["lattices"]:
            j = row["j"]
            # Use explicit restricted sign words with zero at each missing coordinate.
            diagrams = [
                p for T in combinations(range(6), 2 * j) for p in rank.matchings(T)
            ]
            nodes = set()
            for v in product((-1, 0, 1), repeat=6):
                if v.count(0) == j:
                    nodes.add(
                        tuple(
                            prod(v[b] - v[a] if v[a] * v[b] == 0 else 0 for a, b in p)
                            for p in diagrams
                        )
                    )
            diag = smith_normal_form(Matrix(sorted(nodes)), domain=ZZ).diagonal()
            self.assertEqual(Counter(str(abs(d)) for d in diag), row["elementary"])
        self.assertEqual(self.data["deletion"]["gram_smith"], [2, 6, 6, 6, 12])

    def test_grid(self):
        for v in self.data["grid"]:
            m = v["m"]
            self.assertEqual(v["slots"], m**7)
            self.assertEqual(
                v["marked"], sum(sum(k) > 0 for k in product(range(m), repeat=7))
            )
            if m % 2 == 0:
                self.assertEqual(v["normal_half_order"], 2)
            for step, amount in v["flow_l1"].items():
                self.assertEqual(
                    amount, 3 * (m - 1) * m**7 // 2 - m * (m - 1) * int(step)
                )

    def test_braid(self):
        a, b = (1, 1, 0, 1), (1, 0, -1, 1)
        g = {
            "x": multiply(a, a),
            "y": multiply(b, b),
            "X": (1, -2, 0, 1),
            "Y": (1, 0, 2, 1),
        }

        def det(word):
            m = (1, 0, 0, 1)
            for letter in word:
                m = multiply(m, g[letter])
            return abs(2 - m[0] - m[3])

        table = self.data["rank_and_braid"]["braid"]
        for suffix, pair in table["answers"].items():
            self.assertEqual(pair, [det("xy" + suffix), det("yx" + suffix)])
            self.assertEqual(pair[0] == pair[1], len(suffix) < 2)
        self.assertEqual(table["pairing"], -128)
        self.assertEqual(table["edges"], 384)

    def test_panels(self):
        d = self.data["deletion"]
        successful = []
        for mask in range(1024):
            rows = [r for i, r in enumerate(d["rows"]) if mask >> i & 1]
            if rank.modular_rank(rows, 2) == 5:
                successful.append(mask)
        self.assertEqual(len(successful), 533)
        costs = self.data["pricing"]["fixed"]
        self.assertEqual(costs[:9], [5, 6, 9, 10, 14, 16, 19, 20, 24])
        self.assertEqual(costs[-1], 320)
        self.assertEqual(self.data["pricing"]["number_minimal_hits"], 15)
        for name, maximal, plans in d["prices"]:
            self.assertEqual(len(maximal), 30, name)
            self.assertEqual([p[1] for p in plans], [162, 15, 10])
            for lost, (n, _, layout) in enumerate(plans):
                indices = [k for k, h in enumerate(layout) for _ in range(h)]
                self.assertEqual(len(indices), n)
                for keep in combinations(indices, n - lost):
                    self.assertIn(sum(1 << j for j in set(keep)), successful)

    def test_moving_chains(self):
        data = self.data["contact"]
        self.assertEqual(
            Q(data["sphere"][-1]["fixed"]) - Q(data["sphere"][0]["fixed"]), 2
        )
        for sample in data["sphere"]:
            c = Q(sample["moving"])
            # Integrate the translated density in u=1-t.
            w = 1 - c
            self.assertEqual(
                Q(sample["cap"]), Q(15, 8) * (4 * w**3 / 3 - w**4 + w**5 / 5)
            )
        for m, _, a, b in data["circle"]:
            self.assertEqual(Q(a) - Q(b), m)
        self.assertEqual(
            self.data["smoothings"]["components"], [-540, 200, 376, 376, -540]
        )
        self.assertEqual(
            {q[2] for q in self.data["smoothings"]["corrections"]}, {-2846088}
        )
        for row in self.data["pencil"]:
            m = row["m"]
            self.assertEqual([x["bought"] for x in row["named"]], [m, m, m, 2 * m - 1])
            self.assertEqual(row["hidden"]["bought"], 2 * m - 1)
            self.assertNotEqual(row["outside_norm"], 0)

    def test_charts(self):
        for row in self.data["overlaps"]:
            n = len(row["charts"])
            self.assertEqual(Q(row["top"]), Q((-1) ** comb(n, 2), n + 1))
            sign = (-1) ** (n + 1)
            self.assertEqual(Q(row["active"][0][2][-1]), sign * Q(row["top"]))
        for k in range(1, 4):
            for n in range(1, k + 1):
                for i in range(k + 1):
                    j = k + n - 1 - i
                    if 0 <= j <= k:
                        for a in combinations(range(k + 1), i + 1):
                            for b in combinations(range(k + 1), j + 1):
                                over.compare(k, tuple(range(3, 3 + n)), a, b)

    def test_kummer(self):
        self.assertEqual(collapse_kummer.bounds(), self.data["bounds"])
        self.assertEqual(len(self.data["kummer"]["rational_checks"]), 11)
        # Exact value at the historical complex parameter, in Gaussian rationals.
        x = Q(1, 16)
        self.assertEqual([4 / x, 8 / x**2], self.data["kummer"]["L3_I"])
        self.assertEqual(collapse_kummer.check(), self.data["kummer"])


if __name__ == "__main__":
    unittest.main()
