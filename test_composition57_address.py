"""Independent address and spectral controls on small cases."""

from itertools import combinations
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyfive.ulamrank import smith
from composition.fiftyseven._address import bounded, exact, profile
from composition.fiftyseven.allfreq import gram, visit
from composition.fiftyseven.closing import compile_solver
from composition.fiftyseven.commonlist import PAIRS, matrices, normed
from composition.fiftyseven.erasedaddress import bundles, census, eligible
from composition.fiftysix import siteaddress


class Address(TestCase):
    def test_integer(self):
        random = np.random.default_rng(5760)
        for n in range(2, 20):
            for m in (3, 10):
                B = random.integers(-2, 3, (n, m))
                d = smith(Matrix(B))
                self.assertEqual(bounded(B.tolist()), d)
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

    def test_deficiency(self):
        for D in (3, 10, 15, 30):
            M = Matrix.diag(0, 0, 2, D, 3 * D, D**2)
            X = np.random.default_rng(D).integers(-2, 4, (7, 6))
            Y = Matrix(X) * M * Matrix(X).T
            self.assertEqual(bounded(Y.tolist()), smith(Y))

    def test_erasure(self):
        keys = ["2_4", "3_5", "1_5"]
        V = dict(siteaddress.schedules(4))
        result = census(8, 448, 487, {k: V[k] for k in keys})
        old = siteaddress.observe(4, 448, 487, set(keys))
        masks = eligible(8)
        cases = {}
        for name, cells in result.items():
            for case, record in cells.items():
                _, level, k = case.split("/")
                box = f"{level}/{name}/{k}"
                self.assertEqual(record["hits"], old["visits"][box][0])
                self.assertEqual(record["absent"], len(old["visits"][box][2]))
                for u, r, j in record["single"]:
                    self.assertEqual(dict(old["labels"][box])[u], [r, j])
                cases[name, case] = {u: (r, j) for u, r, j in record["single"]}
        full = bundles(result, keys)
        for tag in full:
            for n, best, count, _ in full[tag]["prices"]:
                trial = []
                for menu in combinations(keys, n):
                    gaps = 0
                    for c in result[menu[0]]:
                        for i, mask in enumerate(masks[c[-1]]):
                            visits = [result[k][c]["visits"][i] for k in menu]
                            if tag == "intact":
                                gaps += not any(visits)
                            elif tag == "reading":
                                gaps += sum(visits) < 2
                            else:
                                gaps += (
                                    max(visits) < 2
                                    and len(
                                        {
                                            cases[k, c][mask]
                                            for k in menu
                                            if mask in cases[k, c]
                                        }
                                    )
                                    < 2
                                )
                    trial.append(gaps)
                self.assertEqual([best, count], [min(trial), trial.count(min(trial))])
