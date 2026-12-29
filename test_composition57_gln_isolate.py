"""Verify trace selectors via matrices and the odd-moment formula by symmetric functions."""

import unittest
from math import comb

from sympy import Matrix, diag

from composition.lvii_pilot.gln import isolate as f


class IsolateTests(unittest.TestCase):
    def test_linear_action(self):
        for name in ("base", "two", "four", "relative", "regular"):
            labels, M = f.model(name)
            M = Matrix(M)
            self.assertNotEqual(M.det(), 0)
            for x in f.C:
                A = diag(*(f.sign(x, h) for h in labels))
                B = diag(*(f.sign(f.alpha(x), h) for h in labels))
                self.assertEqual(M * A, B * M)
                for d in (1, 2, 3, 4, 5, 6):
                    C = diag(*(f.sign(f.norm(x, d), h) for h in labels))
                    self.assertEqual((A * M) ** d, C * M**d)
            if name in ("base", "relative", "regular"):
                self.assertEqual(M**4, Matrix.eye(M.rows))

    def test_component_orbits(self):
        for d in range(1, 9):

            def transport(x, d=d):
                for _ in range(d):
                    x = f.alpha(x)
                return x

            images = {x ^ transport(x) for x in f.C}
            self.assertEqual(len(images), 4 if d % 2 else 1)
            for x in f.C:
                self.assertEqual(f.goal(d, x), 16 // len(images) if x in images else 0)
                c = x
                t = 0
                for _ in range(d):
                    t ^= c
                    c = f.alpha(c)
                self.assertEqual(t, f.norm(x, d))

    def test_polynomials(self):
        for m in range(1, 10):
            for s in range(1, m + 1):
                Q = f.odd(m, s)
                A = Matrix(
                    [
                        [
                            comb(m, 2 * i + 1 - j) if 0 <= 2 * i + 1 - j <= m else 0
                            for j in range(s + 1)
                        ]
                        for i in range(s)
                    ]
                )
                self.assertEqual([A[:, 1:].det(), A[:, :s].det()], Q["minors"])
                V = Matrix(Q["polynomial"])
                self.assertTrue((A * V).is_zero_matrix)
                # Independent companion powers rather than Newton recursion.
                L = Matrix.zeros(s, s)
                for i in range(s - 1):
                    L[i + 1, i] = 1
                for i in range(s):
                    L[i, s - 1] = -V[s - i]
                self.assertTrue(L.det() != 0)
                for j in range(1, 2 * s, 2):
                    self.assertEqual((L**j).trace(), m)

    def test_cutoffs(self):
        r = f.run()["models"]
        self.assertEqual(
            [t["scalar"] for t in r["four"]["observations"][:5]], [4, 16, 4, 16, 4]
        )
        self.assertEqual(
            [t["scalar"] for t in r["relative"]["observations"]], [4, 8, 4, 12] * 3
        )
        self.assertTrue(
            all(not t["all"] for t in r["four"]["observations"] if t["d"] % 2 == 0)
        )
        self.assertTrue(all(t["all"] for t in r["regular"]["observations"]))


if __name__ == "__main__":
    unittest.main()
