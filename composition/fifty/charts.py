"""Joint root labels, cycle gluing, mixed moments and a one-sided Work2 lift."""

from itertools import product
from math import comb, gcd, lcm

import sympy as sp


def run(times, inputs):
    sheets = []
    for m in range(2, 10):
        for n in range(2, 10):
            q = lcm(m, n)
            good = {(i % m, i % n) for i in range(q)}
            assert good == {
                (i, j)
                for i, j in product(range(m), range(n))
                if (i - j) % gcd(m, n) == 0
            }
            a = sp.Rational(3, 2)
            X = sp.Symbol("s")
            V = []
            for j in range(q):
                h = a + sp.Rational(j, q)
                p = sp.Poly(
                    sum((1 + k + j) * sp.rf(h - X, k) / sp.rf(h, k) for k in range(4)),
                    X,
                )
                coeff = []
                for k in reversed(range(4)):
                    z = p.nth(k) * (-1) ** k * sp.rf(h, k)
                    coeff.append(int(z))
                    p -= sp.Poly(z * sp.rf(h - X, k) / sp.rf(h, k), X)
                assert p.is_zero and coeff == [4 + j, 3 + j, 2 + j, 1 + j]
                V.append(coeff[0])
            sheets.append([m, n, q, m * n - q, sum(V)])
    cycles = []
    for q in range(2, 13):
        for r in range(1, q + 1):
            # Two edges disclosed modulo q, the closing edge through power r.
            ok = sum(
                (r * (a + b + c)) % q == 0 for a, b, c in product(range(q), repeat=3)
            )
            assert ok == q * q * gcd(q, r)
            cycles.append([q, r, ok])
    tests = []
    for d in range(1, 7):
        n = d + 2
        support = [sp.Rational(i + 1, n) for i in range(n)]
        V = sp.Matrix([[x**j for x in support] for j in range(n)])
        v = sp.Matrix([(-1) ** i * comb(n - 1, i) for i in range(n)])
        base = sp.ones(n) / n**2
        perturbed = base + v * v.T / (2 * n * n * max(map(abs, v)) ** 2)
        assert min(perturbed) > 0
        delta = V * (perturbed - base) * V.T
        assert all(
            delta[i, j] == 0 for i, j in product(range(n), repeat=2) if min(i, j) <= d
        )
        assert delta[-1, -1] and V.inv() * delta * V.inv().T == perturbed - base
        tests.append([d, str(delta[-1, -1]), str(min(perturbed))])
    # The zero mode, a pair with orthogonal characters and a shared Gamma clock.
    area = []
    for a, m, n in product((1, 2, 3), range(4), range(4)):
        shared = sp.Rational(1, (1 + 2 * m + 2 * n) ** a)
        mean = sp.Rational(1, ((1 + 2 * m) * (1 + 2 * n)) ** a)
        assert (mean == shared) == (m * n == 0)
        area.append([a, m, n, str(shared), str(mean)])
    L = sp.diag(sp.eye(11), sp.ones(3, 1))
    u = sp.Matrix([0] * 11 + [1, -1, 0])
    t = sp.Symbol("t", positive=True)
    lifted = L.row_join(sp.sqrt(t) * u)
    assert lifted * lifted.T == L * L.T + t * u * u.T and L.T * u == sp.zeros(12, 1)
    return {
        "sheets": sheets,
        "cycles": cycles,
        "clocks": tests,
        "area": area,
        "rank": [L.rank(), lifted.rank()],
    }
