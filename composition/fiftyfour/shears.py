"""Price the expanded coefficients and storage of a bounded Jones shear."""

from itertools import product
from math import isqrt

import sympy as sp

from .. import jones_degree as jd


def deficit(b, alpha, lam, mu, real):
    # Four times the worst deficit. On the integer orthant only squares occur.
    m = max(0, b - mu)
    n = isqrt(m // 2)
    high = m * m if real else 4 * max((m - i * i) * i * i for i in [n, n + 1])
    return high - 4 * (b * (1 + alpha * mu) + lam)


def price(alpha, lam, mu):
    return max(
        2,
        alpha * (alpha + 1),
        1 + alpha,
        abs(lam * lam - 1),
        mu * mu,
        2 * lam * mu,
        2 * lam,
        2 * mu,
    )


def best(b, real, keep="shear"):
    def feasible(h):
        if h < 2:
            return None
        a = 0 if keep != "shear" else (isqrt(4 * h + 1) - 1) // 2
        if keep == "equal":
            mu = lam = isqrt(h // 2)
        else:
            mu = isqrt(h)
            lam = h // (2 * mu)
        assert price(a, lam, mu) <= h
        if deficit(b, a, lam, mu, real) <= 0:
            return a, lam, mu
        return None

    lo, hi = 1, 2 * (b + 1) ** 2
    while lo + 1 < hi:
        m = (lo + hi) // 2
        if feasible(m):
            hi = m
        else:
            lo = m
    ans = feasible(hi)
    assert ans and price(*ans) == hi and not feasible(lo)
    return ans


def charge(b, real, keep):
    params = best(b, real, keep)
    alpha, lam, mu = params
    T = b + 4 * b * b
    V = (b * b + alpha * b) * T
    G = T * max(
        a + t * t - a * t + lam + mu * (t + alpha * a)
        for a, t in product([0, b], [0, b * b])
    )
    return {
        "limit": b,
        "mode": keep,
        "real": real,
        "a_lambda_mu": params,
        "height": price(*params),
        "margin_x4": -deficit(b, *params, real),
        "bits": [z.bit_length() for z in [V, G]],
    }


def run(times, inputs):
    # Exact identities. alpha, lambda, mu are integer parameters.
    u, a = jd.u, jd.a
    s, l, m, A, T, U, J, V, Z = sp.symbols("alpha lambda mu A T U J V Z")
    v = (U + s * a) * T
    z = a * T + (U - (s + 1) * a) * V + s * (s + 1) * A * T + l * T + m * V
    value = z.subs(V, v).xreplace({A: a * a, U: u * u})
    assert sp.expand(value - (a + u**4 - a * u * u + l + m * (u * u + s * a)) * T) == 0
    q = (Z - l * T - m * V) ** 2 - T**2 + 1 - (jd.x + J) ** 2
    assert (
        sp.expand(
            q.subs(Z, z)
            .subs(V, v)
            .xreplace({A: a * a, U: u * u, J: jd.c * u, T: jd.T0})
            - jd.ORIGINAL[10]
        )
        == 0
    )
    checks = 0
    for b in range(31):
        for real in (True, False):
            goal = price(*best(b, real))
            assert all(
                price(i, j, k) >= goal or deficit(b, i, j, k, real) > 0
                for i, j, k in product(range(isqrt(goal + 1) + 1), repeat=3)
            )
            q = price(*best(b, real, "fixed"))
            assert all(
                price(0, j, k) >= q or deficit(b, 0, j, k, real) > 0
                for j, k in product(range(isqrt(q + 1) + 1), repeat=2)
            )
            checks += 2
    return {
        "coordinate": list(map(str, [v, z])),
        "readout": str(q),
        "brute_boxes": checks,
        "rows": [
            charge(b, real, keep)
            for b in (0, 5, 6, 10, 14, 25, 45, 100, 1000, 10**6, 2**256)
            for real in (False, True)
            for keep in ("equal", "fixed", "shear")
        ],
    }
