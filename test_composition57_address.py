"""Independent address and spectral controls on small cases."""

from itertools import combinations
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyfive.ulamrank import smith
from composition.fiftyseven._address import exact, profile
from composition.fiftyseven.allfreq import gram, visit
from composition.fiftyseven.closing import compile_solver
from composition.fiftyseven.commonlist import PAIRS, matrices, normed
from composition.fiftysix import siteaddress


class Address(TestCase):
    def test_integer(self):
        random = np.random.default_rng(5760)
        for n in range(2, 20):
            for m in (3, 10):
                B = random.integers(-2, 3, (n, m))
                d = smith(Matrix(B))
                self.assertEqual(exact(B), (m - len(d), [k for k in d if k != 1]))

    def test_placements(self):
        for m in (3, 4):
            for name, v in siteaddress.schedules(m):
                if not name[:1].isdigit():
                    continue
                P = siteaddress.review(m, v)
                layout = tuple(i for i, t in enumerate(v) if t)
                S = profile(2 * m, layout, tuple(x for x in v if x))
                for a, b in (
                    ("unknowns", "primitive"),
                    ("all", "raw"),
                    ("allowed", "restricted"),
                ):
                    self.assertEqual(tuple(P[a]), S[b])

    def test_grid(self):
        true = normed(matrices())
        for A, p in zip(true, PAIRS, strict=True):
            Q = gram(p)
            expected = Q * 2.0**-50
            np.testing.assert_allclose(expected, A @ A.T, atol=2e-13)
            self.assertAlmostEqual(np.trace(expected), 14)

    def test_bounds(self):
        with TemporaryDirectory() as loc:
            exe = compile_solver(loc, "_frequency")
            rng = np.random.default_rng(5704)
            for n, d in ((10, 4), (12, 5), (21, 3)):
                A = rng.normal(size=(2, n, d))
                B = normed(A)
                G = B @ B.transpose(0, 2, 1)
                Q = np.rint(G * (1 << 50)).astype(np.int64)
                prices = sorted(
                    (
                        (min(abs(np.linalg.det(B[:, J, :]))), list(J))
                        for J in combinations(range(n), d)
                    ),
                    reverse=True,
                )
                answer = visit(exe, Q, prices[len(prices) // 2][1], 500000)
                self.assertTrue(answer["complete"])
                self.assertEqual(answer["kept"][0][2], [i + 1 for i in prices[0][1]])
                self.assertEqual(len(answer["kept"]), len(prices) // 2 + 1)
