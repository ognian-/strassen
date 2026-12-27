"""Shift tests by direct address sampling and complex wave determinants."""

import json
from itertools import combinations
from math import prod
from unittest import TestCase

import mpmath as mp
import numpy as np
from sympy import GF, Matrix, isprime
from sympy.polys.matrices import DomainMatrix

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import ulamshift as u


class Shift(TestCase):
    def test_cells(self):
        p = u.primes(130000)
        for k in (54, 55, 56):
            r = 3 * k
            for c in (1, 2):
                counts = u.populations(r, r, c, p)
                for name, d in u.changes(k).items():
                    eligible = set()
                    exact = [0] * 20
                    for j in range(1, 2 * k + 1):
                        labels = [
                            (2 * r - 1) ** 2
                            + c
                            + j
                            - 1
                            + 4 * k * i
                            + (d if i == 5 else 0)
                            for i in range(6)
                        ]
                        active = tuple(i for i, x in enumerate(labels) if isprime(x))
                        if len(active) == 3:
                            exact[u.S.index(active)] += 1
                        eligible.update(
                            u.S.index(t)
                            for t in combinations(
                                [i for i, x in enumerate(labels) if x % 2 and x % 3], 3
                            )
                        )
                    self.assertEqual(
                        list(counts[name]), [(k % 3, tuple(sorted(eligible)))]
                    )
                    self.assertEqual(exact, next(iter(counts[name].values())).tolist())

    def test_lower_bound(self):
        data = json.loads((ARCHIVE / "ulamshift.json").read_text())
        for row in data["menus"]:
            I = row["support"]
            for mode, A in (("pairs", u.D[:, I]), ("with_offsets", u.B[:, I])):
                ranks = [
                    DomainMatrix.from_Matrix(A).convert_to(GF(p)).rank() for p in (2, 3)
                ]
                for key in ("union", "product"):
                    for kind in ("unique", "linear"):
                        selected, price = row[mode][key + "_" + kind]
                        self.assertEqual(
                            len(selected),
                            len(I) - (min(ranks) if kind == "linear" else A.rank()),
                        )
                        Y = (
                            Matrix(
                                [
                                    [int((j == i) ^ (key == "union")) for j in I]
                                    for i in selected
                                ]
                            )
                            if selected
                            else Matrix.zeros(0, len(I))
                        )
                        M = A.col_join(Y)
                        self.assertEqual(M.rank(), len(I))
                        self.assertEqual(u.smith(M)[-1], price)
                        if kind == "linear":
                            self.assertEqual(price, 1)

    def test_complex(self):
        with mp.workdps(68):
            n = [(6 * 683 - 1) ** 2 + 2 + 4 * 683 * i - 2 * (i == 5) for i in range(6)]
            b = sum(n) / 6
            # Explicit complex products using actual labels and a common reference.
            gamma = list(map(mp.mpf, [1300, 2700, 4600, 5500, 7000]))
            W = u.matching(n, gamma)
            for k, g in enumerate(gamma):
                x = [mp.exp(1j * g * mp.log(mp.mpf(t) / b)) for t in n]
                z = [prod(x[i] - x[j] for i, j in M) for M in u.diagrams(3)]
                for j, q in enumerate(z):
                    self.assertLess(abs(q / z[0] - W[k, j] / W[k, 0]), mp.mpf("1e-55"))

    def test_scaling(self):
        for d in (0, -2, -4, -6):
            self.assertEqual(u.small(d)[0], str(u.Rational(3 * d - 16, 30240)))
        for macro in (True, False):

            def measure(k, macro=macro):
                n = [
                    (6 * k - 1) ** 2 + 2 + v
                    for v in u.sites(k, -2 * k if macro else -6)
                ]
                return np.array(
                    [
                        u.condition(n, [13, 25, 32, 41, 50]),
                        u.condition(n, [mp.pi * j * 3 * k / 4 for j in range(1, 6)]),
                    ]
                )

            ratio = measure(200000) / measure(100000)
            np.testing.assert_allclose(
                ratio, [256, 1] if macro else [512, 2], rtol=0.001
            )
