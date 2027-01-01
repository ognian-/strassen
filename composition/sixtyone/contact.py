"""Signed controls, marked Jones contacts and tangent readings in the physical chart."""

import itertools as it
from fractions import Fraction as F

import numpy as np
from sympy import Matrix, diff, expand, symbols

from ._write import emit
from .lifts import HALVES, OMEGA, E, J, edge_numbers


def symbols_panel():
    t, s, h, w, y, q, H = symbols("t s h w y q H")
    f, g = t * s, t * h * w
    signed = Matrix([[f, g], [f, -g]])
    assert expand(signed.det() + 2 * f * g) == 0
    assert (Matrix([[f, g]]) @ Matrix([h * w, -s])).is_zero_matrix
    u = 1 + t
    q0 = (1 + u**2 * (u**2 - 1)) ** 2 - 1
    assert expand(q0).coeff(t) == 4
    for m in (1, 2, 3, 4):
        P = t * y**m * (2 * H + t * y**m)
        Q = q * y * (20 - y) / 25
        lead = (
            t
            * q
            * y**m
            / 25
            * (
                (m - 1) * (2 * H + t * y**m) * (20 - y)
                + m * t * y**m * (20 - y)
                + y * (2 * H + t * y**m)
            )
        )
        assert expand(Q * diff(P, y) - P * diff(Q, y) - lead) == 0
        assert expand(f.subs(s, y**m) - g.subs(h * w, y) * y ** (m - 1)) == 0
    return {"q": str(expand(q0)), "checked": [1, 2, 3, 4]}


def algebra():
    A, B = HALVES
    H = J @ OMEGA
    for a, b in [(1, 0), (0, 1), (1, -1), (1, 1)]:
        C = a * A + b * B
        for i in range(1, 8):
            target = (
                np.zeros_like(C)
                if i < 4
                else (a + b) * J @ E[i]
                if i < 6
                else (a - b) * H @ E[i]
            )
            assert np.array_equal(C @ E[i] - E[i] @ C, target)
        # One rank-one form per exposed edge with coordinate corrections.
        paid = np.zeros_like(C)
        for i, j in edge_numbers(C):
            u, v = np.eye(8, dtype=int)[[i, j]]
            paid += C[i, j] * np.outer(u + v, v - u)
        assert np.array_equal(paid - np.diag(np.diag(paid)), C)
    return [edge_numbers(Y) for Y in [A, B, J, H]]


def val(x, p):
    assert x

    def order(n):
        k = 0
        while n % p == 0:
            k += 1
            n //= p
        return k

    return order(x.numerator) - order(x.denominator)


def residue(x, D):
    return x.numerator * pow(x.denominator, -1, D) % D


def scales(p, d, m):
    r = F(p**d, 1009)
    t, y = r, r * r
    f = t * y**m
    u = 1 + t
    q = (1 + u**2 * (u**2 - 1)) ** 2 - 1
    Q = q * y * (20 - y) / 25
    l = val(f, p)
    k = val(Q, p)
    N = max(l + 3, k + 2)
    D = p**N
    rad = residue(1 + 4 * q, D)
    # H=1+2x with x(1+x)=q. Choose x in the maximal ideal.
    x = 0
    for i in range(1, N):
        (x,) = [
            x + j * p**i
            for j in range(p)
            if ((x + j * p**i) * (1 + x + j * p**i) - residue(q, D)) % p ** (i + 1) == 0
        ]
    H = 1 + 2 * x
    assert (H * H - rad) % D == 0
    P = residue(f, D) * (2 * H + residue(f, D)) % D
    assert P and val(P, p) == l + int(p == 2)
    return {
        "raw": [l, val(t * y, p)],
        "physical": [val(P, p), k],
        "q_order": val(q, p),
        "radical": [D, rad, H % D],
        "residue": [P, residue(Q, D)],
    }


def survivors(p, e, i, j):
    u, v = max(0, e - i), max(0, e - j)
    # a+b=0 mod p^u and a-b=0 mod p^v
    w = max(0, min(u, v) - int(p == 2))
    dimension = 2 * e - max(u, v) - w
    dirs = [int(not u and not v)] * 2 + [int(u <= int(p == 2)), int(v <= int(p == 2))]
    return {
        "order": dimension,
        "primitive": int(w == 0),
        "least_valuation": w,
        "constants": dirs,
        "price": 4 if w < e else 0,
    }


def brute():
    done = 0
    for p, maxe in ((2, 5), (3, 3), (5, 2)):
        for e in range(1, maxe + 1):
            D = p**e
            for i, j in it.product(range(e + 1), repeat=2):
                out = survivors(p, e, i, j)

                def keep(a, b, p=p, i=i, j=j, D=D):
                    return (a + b) * p**i % D == (a - b) * p**j % D == 0

                T = [(a, b) for a, b in it.product(range(D), repeat=2) if keep(a, b)]
                assert len(T) == p ** out["order"]
                assert all(
                    a % p ** out["least_valuation"]
                    == b % p ** out["least_valuation"]
                    == 0
                    for a, b in T
                )
                assert [keep(*x) for x in ((1, 0), (0, 1), (1, 1), (1, -1))] == out[
                    "constants"
                ]
                assert any(a % p or b % p for a, b in T) == out["primitive"]
                assert (
                    max(2 * int(a > 0) + 2 * int(b > 0) for a, b in T) == out["price"]
                )
                done += 1
    return done


def run():
    data = []
    for p, d, m in it.product((2, 3), (1, 2), (2, 3, 4)):
        R = scales(p, d, m)
        i, j = R["physical"]
        assert [i, j] == (
            [d * (2 * m + 1), 3 * d]
            if p == 3
            else [d * (2 * m + 1) + 1, 10 if d == 1 else 3 * d + 4]
        )
        R.update(
            p=p,
            d=d,
            m=m,
            steps={
                e: survivors(p, e, i, j)
                for e in sorted(
                    {min(i, j), min(i, j) + 1, max(i, j) + 1, max(i, j) + 2}
                )
            },
        )
        data.append(R)
    return {
        "symbols": symbols_panel(),
        "edges": algebra(),
        "cases": brute(),
        "data": data,
    }


if __name__ == "__main__":
    emit(run)
