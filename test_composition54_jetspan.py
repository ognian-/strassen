from math import comb
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.jetspan import measure, upper


class Jets(TestCase):
    def test_upper(self):
        D, P = upper()
        self.assertEqual(list(map(len, P)), [1, 3, 14, 170, 6490])
        for J, (k, u, v) in D.items():
            a = [(u >> i & 1) - (v >> i & 1) for i in range(k + 1)]
            self.assertEqual(a[-1], 1)
            self.assertEqual(a[0], 0)
            self.assertEqual(sum(a[::2]), 0)
            self.assertEqual(sum(a[1::2]), 0)
            # Direct Taylor shift by Horner, independent of comb().
            c = [0] * (k + 2)
            for x in reversed(a):
                for i in reversed(range(1, len(c))):
                    c[i] += c[i - 1]
                c[0] += x
            self.assertTrue(all(c[j] == 0 for j in J))

    def test_lower(self):
        L = past(54, "jetspan")
        self.assertEqual([x[1] for x in L["upper"]], [3, 9, 26, 89])
        for r, s, t, M, u, v, V in L["proof"]:
            J = [j for j in (r, s, t) if j]
            self.assertEqual(measure(u, J), measure(v, J))
            n = min(12, M)
            self.assertEqual(len({measure(x, J) for x in range(1 << n)}), 1 << n)
        self.assertEqual([i for i, n in L["guard"]], list(range(89, 220)))
        self.assertTrue(all(n == 1 for i, n in L["guard"] if i < 179))
        for n, b in L["maxima"]:
            self.assertEqual(b, [comb(n, j + 1).bit_length() for j in (3, 9, 26, 89)])

    def test_upper_volume(self):
        import sympy as sp

        for n, b, d, q, L, U, K, V in past(54, "jetvolume"):
            self.assertEqual(q, int(n == 627))
            self.assertEqual(b, [3, 9, 26, 89])
            self.assertGreaterEqual(U * 57**6, 40**6 * 4 ** (n - 1))
            self.assertGreaterEqual(V, 2 ** (n - 1))
            Z = sp.Matrix(
                [
                    [int(i % 2 == 0), int(i % 2 == 1), *(comb(i, j) for j in b)]
                    for i in range(1, n)
                ]
            )
            D = int((sp.eye(6) + 3 * Z.T * Z).det())
            self.assertEqual(d, D)
            self.assertEqual(D * 57**6 >= 40**6 * 4 ** (n - 1), bool(q))
