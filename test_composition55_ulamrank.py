"""Cross-check matching ranks directly on subpopulations and sample grids."""

import json
from itertools import combinations, pairwise
from math import comb
from unittest import TestCase

from sympy import GF, Matrix
from sympy.polys.matrices import DomainMatrix

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import ulamrank as u


def incidence(d, M=None):
    """Eliminate all matching coordinates by using the lower marginal equations."""
    n = len(d)
    m = n // 2
    subsets = list(combinations(range(n), m))
    lower = Matrix(
        [
            [int(set(s) <= set(t)) for t in subsets]
            for s in combinations(range(n), m - 1)
        ]
    )
    weights = [sum(d[i] for i in t) for t in subsets]
    if M:
        weights = [w % M for w in weights]
    pulses = Matrix([[int(w == k) for w in weights] for k in sorted(set(weights))])
    return lower, pulses


class TestMatchingRank(TestCase):
    def test_population(self):
        for m in (2, 3, 4):
            for d in (
                list(range(2 * m)),
                [2 * j for j in range(2 * m - 1)] + [4 * m - 3],
                u.tag_sites(m, tuple(range(2 * m - 5))),
            ):
                lower, pulses = incidence(d)
                R = (
                    DomainMatrix.from_Matrix(lower.col_join(pulses)).rank()
                    - DomainMatrix.from_Matrix(lower).rank()
                )
                self.assertEqual(R, DomainMatrix.from_Matrix(u.matrix(d)).rank())

    def test_primitive_prefix(self):
        for m in (3, 4):
            d = list(range(2 * m))
            lower, pulses = incidence(d)
            null = (
                DomainMatrix.from_Matrix(lower.col_join(pulses))
                .nullspace()
                .to_Matrix()
                .tolist()
            )
            self.assertEqual(len(null), comb(2 * m, m) // (m + 1) - comb(m, 2) - 1)
            for x in null:
                self.assertEqual(sum(x), 0)

    def test_modular(self):
        for m in (2, 3, 4, 5):
            R = 1 + comb(m, 2)
            for M in range(2 * R, m * m + 2):
                A = DomainMatrix.from_Matrix(u.matrix(range(2 * m), M))
                for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
                    self.assertEqual(
                        R - A.convert_to(GF(p)).rank(), u.modular_loss(m, M, p)
                    )

    def test_sparse(self):
        report = json.loads((ARCHIVE / "ulamrank.json").read_text())
        for m in (3, 4, 5):
            row = report["arbitrary"][str(m)]
            self.assertEqual(len(row["by_size"]), m - 1)
            d = row["integral_offsets"]
            self.assertEqual(
                [i for i, x in enumerate(d) if x != row["step"] * i],
                row["by_size"][-1]["first_integral"],
            )
            self.assertTrue(all(b - a >= row["step"] // 2 for a, b in pairwise(d)))
            lower, pulses = incidence(d)
            self.assertEqual(
                DomainMatrix.from_Matrix(lower.col_join(pulses)).rank(), comb(2 * m, m)
            )

    def test_blind_frequencies(self):
        import mpmath as mp

        report = json.loads((ARCHIVE / "ulamfreq.json").read_text())
        self.assertTrue(all(sorted(row) == list(range(4)) for row in report["hidden"]))
        with mp.workdps(26):
            for source in ("fixed", "2048", "3072"):
                row = report[source]
                for i, j in enumerate(row["indices"]):
                    g = mp.mpf(row["roots"][str(j)])
                    h = mp.mpf(row["roots"][str(j + 1)])
                    self.assertLess(g, h)
                    if source != "fixed":
                        self.assertGreater(
                            g, mp.pi * (i + 1) * (mp.mpf(source) + mp.mpf("127.5")) / 4
                        )
                    for q, name in enumerate(
                        ("zero", "quarter", "mid", "threequarter")
                    ):
                        self.assertLess(
                            abs(g + q * (h - g) / 4 - mp.mpf(row["panels"][name][i])),
                            mp.mpf("1e-18"),
                        )
                    if i in (0, 7):
                        self.assertLess(abs(mp.zeta(mp.mpc(0.5, g))), mp.mpf("1e-16"))
