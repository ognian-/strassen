"""Independent finite-field, multiplicity, jet and integral checks."""

import unittest
from itertools import combinations_with_replacement
from math import comb

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import jets as j
from composition.lvii_pilot.gln import parity as p
from test_composition57_gln_descent import U, V, plus, power, scalar, times
from test_composition57_gln_unramified import evalf


def vals(a):
    return [
        j.v2(abs(int(i))) for i in smith_normal_form(Matrix(a), domain=ZZ).diagonal()
    ]


def pair_product(M):
    P = list(combinations_with_replacement(range(len(M[0])), 2))
    return [
        [M[a][x] * M[b][y] + (M[a][y] * M[b][x] if x != y else 0) for x, y in P]
        for a, b in combinations_with_replacement(range(len(M)), 2)
    ]


def smith2(M, bits):
    mod = 1 << bits
    A = [[x % mod for x in row] for row in M]
    out = []
    while A and A[0]:
        v, r, s = min(
            (j.v2(x), i, l) for i, row in enumerate(A) for l, x in enumerate(row) if x
        )
        out.append(v)
        w = A.pop(r)
        a = pow(w[s] >> v, -1, mod)
        nxt = []
        for row in A:
            f = ((row[s] >> v) * a) % mod
            nxt.append(
                [(x - f * y) % mod for l, (x, y) in enumerate(zip(row, w)) if l != s]
            )
        A = nxt
    return out


def characteristic(m, mod, split, double):
    # Directly multiply all 8m factors over a ring of truncated Taylor series.
    # Moving the first orbit only suffices to read I^2/m I^2.
    h = m // 2
    P = list(combinations_with_replacement(range(h), 2))
    basis = {x: h + 1 + i for i, x in enumerate(P)}
    N = 1 + h + len(P)
    rows = [[1] + [0] * (N - 1)]
    for group in range(2):
        for plane in range(4):
            sign = (-1) ** (group if split else plane % 2)
            for w in range(1 - m, m, 2):
                k = (abs(w) - 1) // 2
                t = sign * pow(17, w, mod)
                a = (int(double) + 1) * ((w > 0) - (w < 0)) * (1 - group)
                rows.append([0] * N)
                for r in range(len(rows) - 1, 0, -1):
                    old = rows[r - 1]
                    x = [(v + t * z) % mod for v, z in zip(rows[r], old)]
                    if a:
                        x[1 + k] += t * a * old[0]
                        x[basis[k, k]] += t * a * (a - 1) // 2 * old[0]
                        for w0 in range(h):
                            x[basis[tuple(sorted((k, w0)))]] += t * a * old[w0 + 1]
                    rows[r] = [v % mod for v in x]
    return rows


def all_prices(m, double):
    n = m // 2
    bits = 215
    mod = 1 << bits
    a = characteristic(m, mod, True, double)
    b = characteristic(m, mod, False, double)
    even = []
    odd = []
    for i, (x, y) in enumerate(zip(a, b)):
        if not i % 2:
            assert x[: n + 1] == y[: n + 1]
            even.append([r - s for r, s in zip(x[n + 1 :], y[n + 1 :])])
        else:
            assert not x[0] and not any(y)
            odd.append(x[1 : n + 1])
    return smith2(even + pair_product(odd), bits)


class JetTests(unittest.TestCase):
    def test_all_prices(self):
        for m in range(2, 10):
            for double in (False, True):
                self.assertEqual(
                    all_prices(m, double), j.quadratic_price(m, double), (m, double)
                )

    def test_quartic(self):
        y = j.Y
        self.assertEqual(power(y, 4), evalf(j.T, 3, 7))
        self.assertEqual(power(j.S, 2), j.T)
        self.assertNotEqual(power(j.T, 289), j.T)
        for t, answer in [(U, 4), (V, 1)]:
            v = times(plus(j.S, t, -1), power(plus(j.S, t), -1))
            self.assertEqual(power(v, (17**4 - 1) // 4), scalar(answer))

    def test_prices(self):
        for m in range(2, 15):
            S = j.powers(m)
            h = m // 2
            odd = list(range(1, 2 * h, 2))
            self.assertEqual(vals(S), j.price(m))
            for n, row in zip(odd, S):
                for v, a in zip(j.exponents(m), row):
                    self.assertEqual(
                        a // (8 * n),
                        17 ** (v * (odd[-1] - n)) * (17 ** (2 * v * n) - 1),
                    )
            if h <= 3:
                e = vals(pair_product(S))
                self.assertEqual(
                    e,
                    sorted(
                        a + b for a, b in combinations_with_replacement(j.price(m), 2)
                    ),
                )

    def test_monomials(self):
        for h in range(1, 5):
            for r in range(5):
                counts = [0, 0]
                for i in range(r + 1):
                    for mon in combinations_with_replacement(range(2 * h), i):
                        lower = sum(k >= h for k in mon)
                        for s in range(2):
                            counts[s] += int(lower <= s)
                self.assertEqual(j.missing(h, r), counts)
                self.assertLessEqual(counts[1], comb(2 * h + r, r))

    def test_orbits(self):
        for k, e, c in j.STATES:
            x, y = [p.rep(k, e, t) for t in (p.V, p.W)]
            pairs = j.pairs(k, e)
            for a, b in pairs:
                self.assertTrue(
                    any(
                        (x[b] - s * y[a]) % 8 == 0 and (y[b] + s * x[a]) % 8 == 0
                        for s in [1, -1]
                    )
                )
            z = j.rotations(k, e, c)
            # Local differential after a chosen lift. Each row is the pair of
            # multiplicities in the two orbits for one signed eigenvalue.
            for u, table in z.items():

                def col(part):
                    return [
                        sum(int(v % 8 == i) + int((-v) % 8 == i) for v in part)
                        for i in range(8)
                    ]

                a, b = col(table[:2]), col(table[2:])
                if u in [(0, 1, 1), (1, 0, 0)]:
                    self.assertNotEqual(a, b)
                    self.assertTrue(
                        any(a[i] + b[i] != a[i + 4] + b[i + 4] for i in range(4))
                    )
            for t in z.values():
                all_changes = [
                    tuple(sorted((v * s + g) % 8 for v in t[:2] for s in [1, -1]))
                    + tuple(sorted((v * s + g) % 8 for v in t[2:] for s in [1, -1]))
                    for g in (0, 4)
                ]
                self.assertEqual(
                    len(set(all_changes)) == 1,
                    all(
                        sorted(t[a : a + 2]) == sorted(4 - x for x in t[a : a + 2])
                        for a in (0, 2)
                    ),
                )
        self.assertEqual(sum(map(len, j.tables()["profiles"].values())), 11)


if __name__ == "__main__":
    unittest.main()
