"""Exact Taylor coefficients and conditioning checks for the five primitive readings."""

import json
from itertools import pairwise, product
from math import factorial

import mpmath as mp
import sympy as sp

from . import interactions as ix
from .six import MATCHINGS, SIGNED
from .waves import ordinates

D = tuple(2 * i - 5 for i in range(6))
s = sp.Symbol("s")


def row(k):
    def power(m, p):
        return sp.prod(
            sp.binomial(s, e).expand(func=True) * (D[i] ** e - D[j] ** e)
            for (i, j), e in zip(m, p, strict=True)
        )

    terms = [p for p in product(range(1, k), repeat=3) if sum(p) == k]
    return [sp.expand(sum(power(m, p) for p in terms)) for m in MATCHINGS]


def taylor():
    V = sp.Matrix([row(k) for k in range(3, 10)])
    assert V[1, :].is_zero_matrix
    assert V[3, :].col_join(V[5, :]).rank() == 1
    det = sp.factor(V[[0, 2, 3, 4, 6], :].det(method="domain-ge"))
    assert (
        det
        == -(2**32) * s**15 * (s - 2) ** 2 * (s - 1) ** 5 * (s + 1) ** 5 * (s + 2) ** 2
    )
    K = sp.Matrix(SIGNED).T.gauss_jordan_solve(sp.Matrix([ix.A, ix.Z]).T)[0]
    low = V[[0, 2], :] * K
    d = sp.factor(low.det())
    assert d == -1280 * s**6 * (s - 1) * (s + 1)
    return {
        "orders": list(range(3, 10)),
        "rows": [list(map(str, v)) for v in V.tolist()],
        "determinant_35679": str(det),
        "rank_to_order_9": [V.subs(s, j).rank() for j in range(-2, 3)],
        "kernel_basis": K.tolist(),
        "restricted_rows_35": [
            list(map(str, v)) for v in low.applyfunc(sp.factor).tolist()
        ],
        "restricted_determinant": str(d),
    }


def coefficients(t, m):
    # Coefficient of s^(3+2t) after removing the common geometric mean.
    # Return its first two terms after dividing by epsilon^(3+2t).
    w = z = 0
    for p in product(range(t + 1), repeat=3):
        if sum(p) != t:
            continue
        v = sp.prod(
            sp.Rational((D[i] - D[j]) ** (2 * k + 1), 4**k * factorial(2 * k + 1))
            for (i, j), k in zip(m, p, strict=True)
        )
        w += v
        z -= v * sum(
            sp.Rational((D[i] + D[j]) * (2 * k + 1), 2)
            for (i, j), k in zip(m, p, strict=True)
        )
    return w, z


def leading():
    e = sp.Symbol("e")
    A = sp.Matrix(
        [
            [a + e * b for a, b in (coefficients(t, m) for m in MATCHINGS)]
            for t in range(5)
        ]
    )
    q = sp.factor(A.det(method="domain-ge"))
    assert q == -(2**35) * e / 105
    minor = A.subs(e, 0)[:4, [0, 1, 3, 4]].det()
    assert minor == 2**24
    return {
        "rows": [list(map(str, r)) for r in A.tolist()],
        "determinant": str(q),
        "minor": int(minor),
    }


def response(e, exponent, positions=D):
    vals = [mp.power(1 + d * e, exponent) for d in positions]
    return [mp.fprod(vals[i] - vals[j] for i, j in m) for m in MATCHINGS]


def conditioning(k, freq, real, positions=D):
    # Site j=1 and centre 1. No column or row rescaling, no von Mangoldt amplitudes.
    middle = (6 * k - 1) ** 2 + 1 + 10 * k
    eps = mp.mpf(2 * k) / middle
    rows = []
    for t in freq:
        v = response(eps, mp.mpc(real, t), positions)
        rows.extend(([x.real for x in v], [x.imag for x in v]))
    sig = mp.svd_r(mp.matrix(rows), compute_uv=False)
    return {
        "k": k,
        "epsilon": f"{2 * k}/{middle}",
        "singular_values": [mp.nstr(x, 10) for x in sig],
        "condition": mp.nstr(sig[0] / sig[4], 10),
    }


def run():
    with mp.workdps(65):
        g = list(map(mp.mpf, ordinates()[:6]))
        mid = [(a + b) / 2 for a, b in pairwise(g)]
        panels = {
            name: [conditioning(k, freq, r) for k in (11, 43, 171, 682)]
            for name, freq, r in (
                ("normalized5", g[:5], 0),
                ("midpoints5", mid, 0),
                ("raw3", g[:3], 0.5),
                ("midpoints3", mid[:3], 0.5),
            )
        }
    return {"taylor": taylor(), "fixed_frequency": leading(), "panels": panels}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, default=int))
